from pathlib import Path
import importlib.util
import json
import os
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
                    "Phone: 416-555-0199",
                    "Account # 987654321",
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

        # Sensitive values are removed
        for secret in [
            "Jane Synthetic Doe",
            "123 Maple Street",
            "M5V 2T6",
            "person@example.com",
            "416-555-0199",
            "987654321",
            pan,
            "DE89370400440532013000",
            "123-456-789",
            "$1,234.56",
            "8877665544",
        ]:
            self.assertNotIn(secret, text)

        self.assertNotIn(str(self.folder), proc.stdout)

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
