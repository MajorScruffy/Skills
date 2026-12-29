---
name: read-pdf
description: Extract and read text from a PDF while masking card and account numbers to the last four digits and redacting other financial identifiers, amounts, and PII before exposing output to the agent. Use when debugging or inspecting PDF layout/text instead of raw pdftotext or unredacted Python scripts.
---

# Read PDF (Sanitized)

Use [read_pdf.py](read_pdf.py) whenever you need to read text from a PDF that may contain sensitive personal or financial information.

- **Never** run `pdftotext`, `strings`, or ad-hoc `pymupdf` one-liners on financial or personal PDFs.
- **Supply custom PII terms when available:** Pass `--redact-file <path>` (or set `READ_PDF_REDACT_FILE`) pointing to a private file outside any repository containing personal names, employer names, or custom identifiers (one literal per line) so free-form names are redacted too.

## Setup

Create a dedicated Python virtual environment inside this skill directory (run from the folder containing this `SKILL.md`):

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
```

## Usage

Run from this skill directory (or pass absolute paths to `.venv/bin/python` and `read_pdf.py`):

```bash
.venv/bin/python -X utf8 read_pdf.py --file /path/to/document.pdf --pages 1-2
```

Options:
- `--file PATH`: Exact local PDF file path (required).
- `--pages SPEC`: Optional one-based page selection (e.g. `1`, `1-3`, `1,3`).
- `--redact-file PATH`: Optional private file of extra literal strings to redact (one per line; `#` lines ignored). Also reads `READ_PDF_REDACT_FILE` env var if set.
- `--keep-amounts`: Keep currency amounts unredacted (by default amounts are replaced with `[REDACTED:AMOUNT]`).
- `--max-chars N`: Maximum total sanitized characters returned (default `20000`).

## Output and safety rules

- Returns a single JSON object with `status`, `warnings`, `errors`, `pages`, `truncated`, and `pagesContent` (`[{ "page": 1, "text": "..." }]`).
- Card numbers are masked to the last four digits (`****1234`). A value that is already masked, such as `XXXX XXXX XXXX 1234`, is left as printed. Labeled account, card, and folio numbers (including alphanumeric IDs) are masked the same way, so the account can still be identified.
- Canadian Business Numbers (BNs) and program accounts (`RT`/`RC`/`RP`/`RM`/`RZ`/`RR`, spaced or unspaced, and labeled BN / Business Number / GST/HST values) are masked to the last four digits of the 9-digit BN plus any normalized program suffix (`****6789` or `****6789RT0001`).
- IBANs, SWIFT/BIC codes, routing, transit, institution, client, member, tax/SIN/SSN, confirmation, and reference numbers, labeled holder/recipient names, emails, phone numbers, postal codes, street addresses (including multi-column lines and PO Boxes), other long numbers, and currency amounts are redacted. Dates and headings stay.
- Password-protected PDFs fail closed with `PASSWORD_PROTECTED` and return no text.
- Source PDFs are never modified, and no images or raw text files are written to disk.
