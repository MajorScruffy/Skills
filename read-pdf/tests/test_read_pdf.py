from pathlib import Path
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
import unittest

import pymupdf


SCRIPT = Path(__file__).resolve().parents[1] / "read_pdf.py"
SPEC = importlib.util.spec_from_file_location("read_pdf", SCRIPT)
reader = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = reader
SPEC.loader.exec_module(reader)


class ReadPdfTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="read-pdf-test-")
        self.addCleanup(self.tmp.cleanup)
        self.folder = Path(self.tmp.name)

    def make_pdf(self, name: str, pages: list[str], **save_options) -> Path:
        path = self.folder / name
        with pymupdf.open() as doc:
            for body in pages:
                page = doc.new_page()
                if body:
                    page.insert_text((72, 72), body)
            doc.save(path, **save_options)
        return path

    def test_redacts_sensitive_financial_data_and_pii_while_keeping_structure(self):
        # Generate a synthetic Luhn-valid 16-digit PAN at runtime so no static PAN appears in source.
        base = "453914880343646"
        digits = [int(c) for c in base]
        total = sum((d * 2 - 9 if d * 2 > 9 else d * 2) if idx % 2 == 0 else d for idx, d in enumerate(digits[::-1]))
        check = (10 - (total % 10)) % 10
        pan = f"{base[:4]} {base[4:8]} {base[8:12]} {base[12:]}{check}"

        redact_file = self.folder / "redact.txt"
        redact_file.write_text("# comment\nJane Synthetic Doe\n", encoding="utf-8")

        pdf = self.make_pdf(
            "statement.pdf",
            [
                "\n".join([
                    "Monthly Statement - Period 2026-11-30",
                    "Jane Synthetic Doe",
                    "123 Maple Street, Apt 4B",
                    "M5V 2T6",
                    "Email: person@example.com",
                    "Phone: (416)555-0199",
                    "Account # 987654321",
                    "Card number: XXXX XXXX XXXX 2138",
                    f"Card: {pan}",
                    "IBAN: DE89370400440532013000",
                    "SIN: 123-456-789",
                    "Opening Balance: $1,234.56",
                    "Reference ID: 8877665544",
                ])
            ],
        )

        proc = subprocess.run(
            [
                sys.executable, "-X", "utf8", str(SCRIPT),
                "--file", str(pdf), "--redact-file", str(redact_file),
            ],
            capture_output=True, text=True, timeout=30,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["status"], "COMPLETE")
        text = payload["pagesContent"][0]["text"]

        # Structure and date remain readable
        self.assertIn("Monthly Statement - Period 2026-11-30", text)
        self.assertIn("Opening Balance:", text)

        # Sensitive values are removed. Account and card numbers keep the last four digits.
        pan_digits = re.sub(r"\D", "", pan)
        for secret in [
            "Jane Synthetic Doe",
            "123 Maple Street",
            "M5V 2T6",
            "person@example.com",
            "416)555-0199",
            "987654321",
            pan,
            pan_digits,
            "DE89370400440532013000",
            "123-456-789",
            "$1,234.56",
            "8877665544",
            "****5544",
        ]:
            self.assertNotIn(secret, text)
        self.assertIn("****4321", text)
        self.assertIn(f"****{pan_digits[-4:]}", text)
        self.assertIn("XXXX XXXX XXXX 2138", text)

        self.assertNotIn(str(self.folder), proc.stdout)

    def test_account_and_card_numbers_keep_last_four(self):
        text = "\n".join([
            "Account number: 0012345586",
            "Account: HQ39R0101CAD",
            "Card number: XXXX XXXX XXXX 2138",
            "Card number: •••• •••• •••• 6580",
            "Folio: AB-123456789",
            "Transit: 12345",
            "Reference ID: 8877665544",
            "Institution: 0001234",
            "SWIFT: ROYCCAT2",
            "Confirmation #: 9988776655",
            "Account Holder Agreement",
            "Account Opening Balance: $10.00",
        ])
        cleaned = reader.sanitize_text(text)
        self.assertIn("Account number: ****5586", cleaned)
        self.assertIn("Account: ****0101", cleaned)
        self.assertIn("Card number: XXXX XXXX XXXX 2138", cleaned)
        self.assertIn("Card number: •••• •••• •••• 6580", cleaned)
        self.assertIn("Folio: ****6789", cleaned)
        self.assertIn("Transit: [REDACTED:ACCOUNT]", cleaned)
        self.assertIn("Reference ID: [REDACTED:ACCOUNT]", cleaned)
        self.assertIn("Institution: [REDACTED:ACCOUNT]", cleaned)
        self.assertIn("SWIFT: [REDACTED:ACCOUNT]", cleaned)
        self.assertIn("Confirmation #: [REDACTED:ACCOUNT]", cleaned)
        self.assertIn("Account Holder Agreement", cleaned)
        self.assertIn("Account Opening Balance: [REDACTED:AMOUNT]", cleaned)
        for secret in ["0012345586", "HQ39R0101CAD", "123456789", "12345", "8877665544", "ROYCCAT2", "9988776655"]:
            self.assertNotIn(secret, cleaned)

    def test_multicolumn_addresses_po_boxes_and_labeled_names(self):
        text = "\n".join([
            "Prepared for: Jordan Example   Statement Date: 2026-11-30",
            "Cardholder: Alex Sample,   Page 1 of 2",
            "Dear Jordan Example,",
            "4B-123 Maple Ave   Opening Balance: $100.00",
            "Unit 9, 456 Oakwood Crescent, Suite 2   Total: $200.00",
            "PO Box 98765   Date: 2026-11-30",
        ])
        cleaned = reader.sanitize_text(text)
        self.assertIn("Prepared for: [REDACTED:NAME]   Statement Date: 2026-11-30", cleaned)
        self.assertIn("Cardholder: [REDACTED:NAME]", cleaned)
        self.assertIn("Dear [REDACTED:NAME],", cleaned)
        self.assertIn("[REDACTED:ADDRESS]   Opening Balance: [REDACTED:AMOUNT]", cleaned)
        self.assertIn("[REDACTED:ADDRESS]   Total: [REDACTED:AMOUNT]", cleaned)
        self.assertIn("[REDACTED:ADDRESS]   Date: 2026-11-30", cleaned)
        for secret in ["Jordan Example", "Alex Sample", "123 Maple Ave", "456 Oakwood Crescent", "98765"]:
            self.assertNotIn(secret, cleaned)

    def test_sin_and_ssn_variants_redacted(self):
        text = "\n".join([
            "SIN: 123-456-789",
            "S.I.N.: 123456789",
            "Social Insurance Number: 123  456  789",
            "Social Security Number: 123.45.6789",
            "SSN 123 45 6789",
            "XXX-XXX-789",
            "S.I.N.: XXX-XXX-789",
            "Phone: 416 555 0199",
            "Amount $123.45 5400",
        ])
        cleaned = reader.sanitize_text(text, keep_amounts=True)
        self.assertIn("SIN: [REDACTED:GOV_ID]", cleaned)
        self.assertIn("S.I.N.: [REDACTED:GOV_ID]", cleaned)
        self.assertIn("Social Insurance Number: [REDACTED:GOV_ID]", cleaned)
        self.assertIn("Social Security Number: [REDACTED:GOV_ID]", cleaned)
        self.assertIn("SSN [REDACTED:GOV_ID]", cleaned)
        self.assertIn("Phone: [REDACTED:PHONE]", cleaned)
        self.assertIn("Amount $123.45 5400", cleaned)
        for secret in ["123-456-789", "123456789", "123  456  789", "123.45.6789", "123 45 6789", "XXX-XXX-789", "789"]:
            self.assertNotIn(secret, cleaned)

    def test_cra_business_numbers_and_program_accounts(self):
        text = "\n".join([
            "123456789RT0001",
            "123456789 RT 0001",
            "123456789RT 0001",
            "123456789 RT0001",
            "123456789-RT-0001",
            "123456789\u00a0RT\u00a00001",
            "123456789rt0001",
            "123456789RC0001",
            "123456789 RC 0002",
            "123456789RP0001",
            "123456789 RP 0001",
            "123456789RM0001",
            "123456789 RM 0001",
            "123456789RZ0001",
            "123456789 RZ 0001",
            "123456789RR0001",
            "123456789 RR 0001",
            "123 456 789 RT 0001",
            "123-456-789 RC 0002",
            "12345 6789 RP 0001",
            "BN: 123456789",
            "BN#123456789",
            "BN-123456789RT0001",
            "B.N.: 123 456 789",
            "BN/NE: 123456789",
            "Business Number: 123456789",
            "Business Number (BN): 123456789RT0001",
            "CRA Business Number: 123-456-789",
            "Numéro d'entreprise: 123456789",
            "GST/HST #: 123456789RT0001",
            "GST/HST # 123456789 RT 0001",
            "GST/HST Registration No.: 123456789",
            "GST/HST Account # 123456789 RT 0001",
            "GST #: 123456789",
            "HST #: 123456789",
            "TPS/TVH #: 123456789RT0001",
            "Account: 123456789RT0001",
            "Tax ID: 123456789 RT 0001",
            "Reference ID: 123456789RT0001",
            "SIN: 123-456-789",
            "123-456-789",
            "987654321",
            "RR 2",
            "Date: 2026-11-30",
            "GST/HST: 2026-11-30",
            "GST/HST (5%): $5.00",
            "GST/HST: $12.34",
            "HST 13%: $13.00",
            "Total: $123456789.00",
            "Balance: $1,234.56",
        ])

        expected_lines = [
            "****6789RT0001",
            "****6789RT0001",
            "****6789RT0001",
            "****6789RT0001",
            "****6789RT0001",
            "****6789RT0001",
            "****6789RT0001",
            "****6789RC0001",
            "****6789RC0002",
            "****6789RP0001",
            "****6789RP0001",
            "****6789RM0001",
            "****6789RM0001",
            "****6789RZ0001",
            "****6789RZ0001",
            "****6789RR0001",
            "****6789RR0001",
            "****6789RT0001",
            "****6789RC0002",
            "****6789RP0001",
            "BN: ****6789",
            "BN#****6789",
            "BN-****6789RT0001",
            "B.N.: ****6789",
            "BN/NE: ****6789",
            "Business Number: ****6789",
            "Business Number (BN): ****6789RT0001",
            "CRA Business Number: ****6789",
            "Numéro d'entreprise: ****6789",
            "GST/HST #: ****6789RT0001",
            "GST/HST # ****6789RT0001",
            "GST/HST Registration No.: ****6789",
            "GST/HST Account # ****6789RT0001",
            "GST #: ****6789",
            "HST #: ****6789",
            "TPS/TVH #: ****6789RT0001",
            "Account: ****6789RT0001",
            "Tax ID: [REDACTED:ACCOUNT]",
            "Reference ID: [REDACTED:ACCOUNT]",
            "SIN: [REDACTED:GOV_ID]",
            "[REDACTED:GOV_ID]",
            "[REDACTED:NUMBER]",
            "[REDACTED:ADDRESS]",
            "Date: 2026-11-30",
            "GST/HST: 2026-11-30",
            "GST/HST (5%): [REDACTED:AMOUNT]",
            "GST/HST: [REDACTED:AMOUNT]",
            "HST 13%: [REDACTED:AMOUNT]",
            "Total: [REDACTED:AMOUNT]",
            "Balance: [REDACTED:AMOUNT]",
        ]

        cleaned = reader.sanitize_text(text)
        self.assertEqual(cleaned.splitlines(), expected_lines)
        self.assertEqual(reader.sanitize_text(cleaned), cleaned)

        for secret in ["123456789", "12345", "123 456", "123-456", "987654321", "$5.00", "$12.34", "$13.00"]:
            self.assertNotIn(secret, cleaned)

        cleaned_keep = reader.sanitize_text(text, keep_amounts=True)
        self.assertEqual(reader.sanitize_text(cleaned_keep, keep_amounts=True), cleaned_keep)
        for line in [
            "Date: 2026-11-30",
            "GST/HST: 2026-11-30",
            "GST/HST (5%): $5.00",
            "GST/HST: $12.34",
            "HST 13%: $13.00",
            "Balance: $1,234.56",
            "GST/HST # ****6789RT0001",
            "****6789RR0001",
        ]:
            self.assertIn(line, cleaned_keep)
        # Long unformatted decimal amount is not misclassified as a BN.
        self.assertNotIn("****6789.00", cleaned_keep)

    def test_keep_amounts_and_page_selection_and_truncation(self):
        pdf = self.make_pdf("multi.pdf", ["Page 1 $10.00", "Page 2 $20.00", "Page 3 $30.00"])
        res = reader.read_pdf_sanitized(pdf, pages_spec="2-3", keep_amounts=True, max_chars=18)
        self.assertEqual(res.status, "COMPLETE")
        self.assertTrue(res.truncated)
        self.assertEqual([p["page"] for p in res.pagesContent], [2, 3])
        self.assertIn("$20.00", res.pagesContent[0]["text"])

    def test_password_protected_pdf_fails_closed(self):
        pdf = self.make_pdf(
            "locked.pdf",
            ["Secret $999.00"],
            encryption=pymupdf.PDF_ENCRYPT_AES_256,
            user_pw="open-secret",
            owner_pw="owner-secret",
        )
        res = reader.read_pdf_sanitized(pdf)
        self.assertEqual(res.exit_code(), 2)
        self.assertEqual(res.errors, ["PASSWORD_PROTECTED"])
        self.assertEqual(res.pagesContent, [])


if __name__ == "__main__":
    unittest.main()
