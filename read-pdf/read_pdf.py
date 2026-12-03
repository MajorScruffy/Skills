"""Read-only PDF text extractor that sanitizes financial data and PII before output."""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass, field
import json
import os
from pathlib import Path
import re
import sys


DEFAULT_MAX_CHARS = 20_000


class InputError(ValueError):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise InputError("INVALID_ARGUMENTS")


@dataclass
class ReadResult:
    status: str = "INCOMPLETE"
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)
    pages: int | None = None
    truncated: bool = False
    pagesContent: list[dict[str, object]] = field(default_factory=list)

    def exit_code(self) -> int:
        if self.status == "FAILED":
            return 1
        if self.status != "COMPLETE" or self.errors or self.warnings:
            return 2
        return 0


# Order matters: more specific patterns run before generic number/amount sweeps.
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
IBAN_RE = re.compile(r"\b[A-Z]{2}\d{2}[A-Z0-9]{11,30}\b")
MASKED_CARD_RE = re.compile(r"(?:\*{4}|•{4}|X{4})(?:[\s-]?(?:\*{4}|•{4}|X{4})){1,2}[\s-]?\d{4}\b", re.IGNORECASE)
CARD_CANDIDATE_RE = re.compile(r"(?<![A-Za-z0-9])(\d(?:[ -]?\d){14,18})(?![A-Za-z0-9])")
GOV_ID_RE = re.compile(r"\b(?:\d{3}[-\s]\d{2}[-\s]\d{4}|\d{3}[-\s]\d{3}[-\s]\d{3})\b")
PHONE_RE = re.compile(r"(?<!\d)(?:\+?1[-.\s]?)?(?:\(\d{3}\)|\d{3})[-.\s]\d{3}[-.\s]\d{4}(?!\d)")
CA_POSTAL_RE = re.compile(r"\b[ABCEGHJ-NPRSTVXY]\d[ABCEGHJ-NPRSTV-Z][ -]?\d[ABCEGHJ-NPRSTV-Z]\d\b", re.IGNORECASE)
US_ZIP_RE = re.compile(r"\b\d{5}-\d{4}\b")
LABELED_ACCOUNT_RE = re.compile(
    r"(?i)\b((?:account|acct|card|client|customer|transit|routing|institution|inst|branch|folio|reference|ref)"
    r"(?:\s*(?:no\.?|number|num|id|#))?\s*[:#]?\s*)"
    r"([A-Z0-9][A-Z0-9\s-]{2,24}\d{2,})"
)
STREET_ADDRESS_RE = re.compile(
    r"(?im)^\s*\d{1,6}\s+[A-Za-z0-9.'-]+(?:\s+[A-Za-z0-9.'-]+){0,4}\s+"
    r"(?:Street|St|Avenue|Ave|Boulevard|Blvd|Road|Rd|Drive|Dr|Lane|Ln|Way|Crescent|Cres|Court|Ct|Place|Pl|Terrace|Terr)\.?"
    r"(?:\s*(?:,|#|\bApt\b|\bSuite\b|\bSte\b|\bUnit\b)[^\n]*)?$"
)
CURRENCY_AMOUNT_RE = re.compile(
    r"(?i)(?:[$€£¥]\s*-?\d[\d,]*(?:\.\d{2})?|-?\d[\d,]*\.\d{2}(?:\s*(?:CAD|USD|EUR|GBP|CR|DR))?|\b(?:CAD|USD|EUR|GBP)\s*-?\d[\d,]*(?:\.\d{2})?)"
)
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
LONG_NUMBER_RE = re.compile(r"(?<![A-Za-z0-9-])\d{6,}(?![A-Za-z0-9-])")


def luhn_valid(digits: str) -> bool:
    total = 0
    for idx, ch in enumerate(digits[::-1]):
        n = int(ch)
        if idx % 2 == 1:
            n *= 2
            if n > 9:
                n -= 9
        total += n
    return total % 10 == 0


def load_redact_terms(redact_file: Path | None) -> list[str]:
    terms: list[str] = []
    target = redact_file
    if target is None:
        env_path = os.environ.get("READ_PDF_REDACT_FILE", "").strip()
        if env_path:
            target = Path(env_path)
    if target is None:
        return terms
    try:
        content = target.read_text(encoding="utf-8")
    except OSError:
        raise InputError("REDACT_FILE_UNAVAILABLE") from None
    for line in content.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        terms.append(stripped)
    # Longest first so multi-word names match before individual tokens.
    terms.sort(key=len, reverse=True)
    return terms


def parse_pages_spec(spec: str | None, total_pages: int) -> list[int]:
    if spec is None:
        return list(range(1, total_pages + 1))
    selected: list[int] = []
    seen: set[int] = set()
    for part in spec.split(","):
        token = part.strip()
        if not token:
            raise InputError("INVALID_ARGUMENTS")
        if "-" in token:
            bounds = token.split("-", 1)
            if not bounds[0].isdigit() or not bounds[1].isdigit():
                raise InputError("INVALID_ARGUMENTS")
            start, end = int(bounds[0]), int(bounds[1])
            if start < 1 or end < start or end > total_pages:
                raise InputError("INVALID_PAGE_RANGE")
            rng = range(start, end + 1)
        else:
            if not token.isdigit():
                raise InputError("INVALID_ARGUMENTS")
            page_num = int(token)
            if page_num < 1 or page_num > total_pages:
                raise InputError("INVALID_PAGE_RANGE")
            rng = (page_num,)
        for n in rng:
            if n not in seen:
                seen.add(n)
                selected.append(n)
    return selected


def sanitize_text(
    text: str,
    custom_terms: list[str] | None = None,
    keep_amounts: bool = False,
) -> str:
    """Redact financial identifiers, amounts, and PII from extracted PDF text."""
    result = text
    for term in custom_terms or ():
        result = re.sub(re.escape(term), "[REDACTED:CUSTOM]", result, flags=re.IGNORECASE)

    result = EMAIL_RE.sub("[REDACTED:EMAIL]", result)
    result = IBAN_RE.sub("[REDACTED:IBAN]", result)
    result = MASKED_CARD_RE.sub("[REDACTED:CARD]", result)

    def _replace_card(match: re.Match[str]) -> str:
        digits = re.sub(r"[ -]", "", match.group(1))
        if 15 <= len(digits) <= 19 and luhn_valid(digits):
            return "[REDACTED:CARD]"
        return match.group(0)

    result = CARD_CANDIDATE_RE.sub(_replace_card, result)
    result = GOV_ID_RE.sub("[REDACTED:GOV_ID]", result)
    result = PHONE_RE.sub("[REDACTED:PHONE]", result)
    result = CA_POSTAL_RE.sub("[REDACTED:POSTAL]", result)
    result = US_ZIP_RE.sub("[REDACTED:POSTAL]", result)
    result = STREET_ADDRESS_RE.sub("[REDACTED:ADDRESS]", result)
    result = LABELED_ACCOUNT_RE.sub(lambda m: f"{m.group(1)}[REDACTED:ACCOUNT]", result)
    if not keep_amounts:
        result = CURRENCY_AMOUNT_RE.sub("[REDACTED:AMOUNT]", result)

    def _replace_long_num(match: re.Match[str]) -> str:
        token = match.group(0)
        if ISO_DATE_RE.match(token):
            return token
        return "[REDACTED:NUMBER]"

    result = LONG_NUMBER_RE.sub(_replace_long_num, result)
    return result


def read_pdf_sanitized(
    path: Path,
    pages_spec: str | None = None,
    redact_file: Path | None = None,
    keep_amounts: bool = False,
    max_chars: int = DEFAULT_MAX_CHARS,
) -> ReadResult:
    result = ReadResult()
    if max_chars <= 0:
        result.errors.append("INVALID_ARGUMENTS")
        return result

    custom_terms = load_redact_terms(redact_file)

    try:
        import pymupdf
    except ModuleNotFoundError:
        result.errors.append("DEPENDENCY_MISSING")
        return result
    except (ImportError, OSError):
        result.errors.append("DEPENDENCY_UNAVAILABLE")
        return result

    pdf_errors = (RuntimeError, ValueError, pymupdf.mupdf.FzErrorBase)
    pymupdf.TOOLS.mupdf_display_errors(False)
    pymupdf.TOOLS.mupdf_display_warnings(False)
    pymupdf.TOOLS.mupdf_warnings(reset=True)

    try:
        if not path.exists():
            result.errors.append("FILE_NOT_FOUND")
            return result
        if not path.is_file():
            result.errors.append("INPUT_NOT_FILE")
            return result
        if path.stat().st_size == 0:
            result.status = "FAILED"
            result.errors.append("EMPTY_FILE")
            return result
        document = pymupdf.open(path)
    except OSError:
        result.errors.append("FILE_UNREADABLE")
        return result
    except ValueError:
        result.errors.append("INVALID_PATH")
        return result
    except pdf_errors:
        result.status = "FAILED"
        result.errors.append("PDF_OPEN_FAILED")
        return result
    except MemoryError:
        result.errors.append("RESOURCE_LIMIT")
        return result

    with document:
        if not document.is_pdf:
            result.status = "FAILED"
            result.errors.append("NOT_PDF")
            return result
        try:
            result.pages = document.page_count
            password_protected = bool(document.needs_pass)
            repaired = bool(document.is_repaired)
        except pdf_errors:
            result.status = "FAILED"
            result.errors.append("PDF_METADATA_FAILED")
            return result

        if result.pages == 0:
            result.status = "FAILED"
            result.errors.append("NO_PAGES")
            return result
        if repaired:
            result.warnings.append("PDF_REPAIRED")
        if password_protected:
            result.errors.append("PASSWORD_PROTECTED")
            return result

        selected_pages = parse_pages_spec(pages_spec, result.pages)
        remaining = max_chars
        for page_num in selected_pages:
            if remaining <= 0:
                result.truncated = True
                break
            try:
                page = document.load_page(page_num - 1)
                raw_text = page.get_text()
                try:
                    cleaned = sanitize_text(raw_text, custom_terms=custom_terms, keep_amounts=keep_amounts)
                finally:
                    del raw_text
            except (MemoryError, *pdf_errors):
                result.errors.append("TEXT_EXTRACTION_FAILED")
                continue

            if len(cleaned) > remaining:
                cleaned = cleaned[:remaining]
                result.truncated = True
            remaining -= len(cleaned)
            result.pagesContent.append({"page": page_num, "text": cleaned})

        if pymupdf.TOOLS.mupdf_warnings(reset=True):
            result.warnings.append("PDF_ENGINE_WARNINGS")

    result.errors = list(dict.fromkeys(result.errors))
    result.warnings = list(dict.fromkeys(result.warnings))
    if not result.errors and not result.warnings:
        result.status = "COMPLETE"
    return result


def main(argv: list[str] | None = None) -> int:
    parser = Parser(description=__doc__)
    parser.add_argument("--file", type=Path, required=True, help="Exact local PDF path")
    parser.add_argument("--pages", help="Optional one-based page spec, e.g. 1, 1-3, 1,3")
    parser.add_argument("--redact-file", type=Path, help="Optional file of extra literals to redact")
    parser.add_argument("--keep-amounts", action="store_true", help="Do not redact currency amounts")
    parser.add_argument("--max-chars", type=int, default=DEFAULT_MAX_CHARS, help="Max sanitized output chars")

    try:
        args = parser.parse_args(argv)
        result = read_pdf_sanitized(
            args.file,
            pages_spec=args.pages,
            redact_file=args.redact_file,
            keep_amounts=args.keep_amounts,
            max_chars=args.max_chars,
        )
    except InputError as error:
        result = ReadResult(errors=[str(error)])
    print(json.dumps(asdict(result), ensure_ascii=True))
    return result.exit_code()


if __name__ == "__main__":
    raise SystemExit(main())
