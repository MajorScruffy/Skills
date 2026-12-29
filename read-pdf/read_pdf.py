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
CARD_CANDIDATE_RE = re.compile(r"(?<![A-Za-z0-9])(\d(?:[ -]?\d){12,18})(?![A-Za-z0-9])")
GOV_ID_LABEL_RE = re.compile(
    r"(?i)\b((?:s\.?[ \t]*i\.?[ \t]*n\.?|s\.?[ \t]*s\.?[ \t]*n\.?|"
    r"social[ \t]+insurance(?:[ \t]+number|[ \t]+no\.?)?|"
    r"social[ \t]+security(?:[ \t]+number|[ \t]+no\.?)?|"
    r"num[eé]ro[ \t]+d['’]assurance[ \t]+sociale|nas)"
    r"[ \t]*(?:no\.?|number|num|id|#)?[ \t]*[:#-]?[ \t]*)"
    r"((?=[0-9*•Xx \t.-]*\d)(?:[*•Xx0-9]{3}(?:[-.]|[ \t]+)[*•Xx0-9]{2,3}(?:[-.]|[ \t]+)[*•Xx0-9]{3,4}|[*•Xx0-9]{9}))\b"
)
GOV_ID_RE = re.compile(
    r"(?<![A-Za-z0-9.-])(?:"
    r"\d{3}(?:-\d{2}-\d{4}|\.\d{2}\.\d{4}|[ \t]+\d{2}[ \t]+\d{4})"
    r"|"
    r"\d{3}(?:-\d{3}-\d{3}|\.\d{3}\.\d{3}|[ \t]+\d{3}[ \t]+\d{3})"
    r"|"
    r"(?:\*{3}|•{3}|[Xx]{3})(?:[-.]|[ \t]+)(?:\*{2,3}|•{2,3}|[Xx]{2,3})(?:[-.]|[ \t]+)\d{3,4}"
    r")(?![A-Za-z0-9.-])"
)
_CA_BN_PROGRAM = r"(?:RT|RC|RP|RM|RZ|RR)"
_CA_BN_SEP = r"[ \t\u00a0-]*"
_CA_BN9 = r"(?:\d{9}|\d{3}[ \t\u00a0-]\d{3}[ \t\u00a0-]\d{3}|\d{5}[ \t\u00a0-]\d{4})"
CA_BN_PROGRAM_RE = re.compile(
    rf"(?i)(?<![A-Za-z0-9$€£¥.,])({_CA_BN9}){_CA_BN_SEP}({_CA_BN_PROGRAM}){_CA_BN_SEP}(\d{{4}})(?![A-Za-z0-9]|\.\d|,\d)"
)
CA_BN_LABEL_RE = re.compile(
    r"(?i)\b((?:cra[ \t\u00a0]+)?(?:business[ \t\u00a0]+(?:number|no\.?|id)|b\.?n\.?(?:[ \t\u00a0]*/[ \t\u00a0]*n\.?e\.?)?|"
    r"num[eé]ro[ \t\u00a0]+d['’]entreprise|"
    r"(?:gst(?:[ \t\u00a0]*[/\\-][ \t\u00a0]*hst)?|hst|tps(?:[ \t\u00a0]*[/\\-][ \t\u00a0]*tvh)?)"
    r"(?:[ \t\u00a0]*(?:reg(?:istration|\.)?|account|acct|business|bn))?)"
    r"(?:[ \t\u00a0]*\((?:bn|gst/hst|ne)\))?"
    r"(?:[ \t\u00a0]*(?:no\.?|number|num|id|#))?[ \t\u00a0]*[:#-]?[ \t\u00a0]*)"
    rf"({_CA_BN9})(?![A-Za-z0-9]|\.\d|,\d)"
)
CA_BN_MASKED_RE = re.compile(rf"^\*{{4}}\d{{4}}{_CA_BN_PROGRAM}\d{{4}}$", re.IGNORECASE)
PHONE_RE = re.compile(r"(?<!\d)(?:\+?1[-.\s]?)?(?:\(\d{3}\)[-.\s]?|\d{3}[-.\s])\d{3}[-.\s]\d{4}(?!\d)")
CA_POSTAL_RE = re.compile(r"\b[ABCEGHJ-NPRSTVXY]\d[ABCEGHJ-NPRSTV-Z][ -]?\d[ABCEGHJ-NPRSTV-Z]\d\b", re.IGNORECASE)
US_ZIP_RE = re.compile(r"\b\d{5}-\d{4}\b")

_LABEL_SUFFIX = r"(?:[ \t]*(?:no\.?|number|num|id|#))?[ \t]*[:#]?[ \t]*"
_LABEL_TOKEN = r"(?:[A-Z0-9*•/-]{1,24}(?:[ \t]+(?:\d{2,6}|[*•Xx]{2,4}|[A-Z0-9*•]{2,6}\d)){0,4})"
_LAST4_VALUE = rf"((?=[A-Z0-9*• \t/-]*\d[A-Z0-9*• \t/-]*\d){_LABEL_TOKEN})"
_SECRET_VALUE = rf"((?=[A-Z0-9*• \t/-]*\d){_LABEL_TOKEN})"

# Account, card, and folio numbers are how a statement names the account. Keep the last four digits.
LAST4_LABEL_RE = re.compile(rf"(?i)\b((?:folio|account|acct|card){_LABEL_SUFFIX}){_LAST4_VALUE}")
# These labels are not the account key. Hide the whole value.
SECRET_LABEL_RE = re.compile(
    rf"(?i)\b((?:customer|client|institution|transit|routing|branch|reference|ref|inst|sin|ssn|tin|"
    rf"tax[ \t]*id|member|user|iban|swift|bic|aba|wire|confirmation|conf|trace|auth(?:orization)?|approval)"
    rf"{_LABEL_SUFFIX}){_SECRET_VALUE}"
)
BANK_CODE_LABEL_RE = re.compile(r"(?i)\b((?:swift|bic)\s*(?:code)?\s*[:#-]\s*)([A-Z0-9]{8,11})\b")
NAME_LABEL_RE = re.compile(
    r"(?im)\b((?:prepared[ \t]+for[ \t]*[:#-]?|"
    r"(?:cardholder|account[ \t]*holder|account[ \t]*owner|client[ \t]*name|customer[ \t]*name|"
    r"member[ \t]*name|holder[ \t]*name|primary[ \t]*cardholder|beneficiary)[ \t]*(?:name)?[ \t]*[:#-])[ \t]*)"
    r"([^\n,;]{2,60}?)(?=$|\n|,|;|[ \t]{2,})"
)
DEAR_NAME_RE = re.compile(
    r"(?im)(^[ \t]*Dear[ \t]+)([A-Z][A-Za-z.'-]+(?:[ \t]+[A-Z][A-Za-z.'-]+){0,3})([ \t]*[,:])"
)
_MASK_CHAR_RE = re.compile(r"[Xx*•]+")

STREET_ADDRESS_RE = re.compile(
    r"(?im)(?:^|(?<=[\s,;|]))"
    r"(?:(?:Apt\.?|Apartment|Unit|Suite|Ste\.?)[ \t]*[A-Za-z0-9-]+[\s,-]+|\d{1,4}[A-Za-z]?[ \t]*-[ \t]*)?"
    r"\d{1,6}[ \t]+[A-Za-z0-9.'-]+(?:[ \t]+[A-Za-z0-9.'-]+){0,4}[ \t]+"
    r"(?:Street|St|Avenue|Ave|Boulevard|Blvd|Road|Rd|Drive|Dr|Lane|Ln|Way|Crescent|Cres|Court|Ct|Place|Pl|"
    r"Terrace|Terr|Circle|Cir|Trail|Trl|Parkway|Pkwy|Square|Sq|Close|Gate|Path|Mews|Rue|Chemin|Ch|Boul|Av)\.?"
    r"(?:[ \t]*,?[ \t]*(?:#|Apt\.?|Apartment|Suite|Ste\.?|Unit|Fl\.?|Floor)[ \t]*[A-Za-z0-9-]+)?"
    r"(?=$|[\s,;|])"
)
PO_BOX_RE = re.compile(
    r"(?i)\b(?:P\.?[ \t]*O\.?[ \t]*Box|Postal[ \t]+Box|Rural[ \t]+Route|R\.?[ \t]*R\.?)[ \t]*#?[ \t]*[A-Z0-9-]*\d[A-Z0-9-]*\b"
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


def stars_last4(digits: str) -> str:
    """Mask a full account or card number. The last four digits stay visible."""
    return f"****{digits[-4:]}"


def mask_business_number(raw: str) -> str:
    """Mask a 9-digit CRA Business Number to its last four digits."""
    return stars_last4(re.sub(r"\D", "", raw))


def mask_labeled_account(raw: str) -> str:
    """Keep a bank's own mask when it already shows only the last four digits."""
    stripped = raw.strip()
    if ISO_DATE_RE.fullmatch(stripped) or CA_BN_MASKED_RE.fullmatch(stripped):
        return raw
    digits = re.sub(r"\D", "", raw)
    if len(digits) < 4:
        return "[REDACTED:ACCOUNT]"
    leftover = re.sub(r"[\d\s-]+", "", raw)
    if len(digits) == 4 and (leftover == "" or _MASK_CHAR_RE.fullmatch(leftover)):
        return raw
    return stars_last4(digits)


def sanitize_text(
    text: str,
    custom_terms: list[str] | None = None,
    keep_amounts: bool = False,
) -> str:
    """Mask card and account numbers to the last four digits, and redact other identifiers, amounts, and PII."""
    result = text
    for term in custom_terms or ():
        result = re.sub(re.escape(term), "[REDACTED:CUSTOM]", result, flags=re.IGNORECASE)

    result = EMAIL_RE.sub("[REDACTED:EMAIL]", result)
    result = IBAN_RE.sub("[REDACTED:IBAN]", result)

    def _replace_card(match: re.Match[str]) -> str:
        digits = re.sub(r"[ -]", "", match.group(1))
        if 13 <= len(digits) <= 19 and luhn_valid(digits):
            return stars_last4(digits)
        return match.group(0)

    result = CARD_CANDIDATE_RE.sub(_replace_card, result)
    result = GOV_ID_LABEL_RE.sub(lambda m: f"{m.group(1)}[REDACTED:GOV_ID]", result)
    result = CA_BN_PROGRAM_RE.sub(
        lambda m: f"{mask_business_number(m.group(1))}{m.group(2).upper()}{m.group(3)}",
        result,
    )
    result = CA_BN_LABEL_RE.sub(lambda m: f"{m.group(1)}{mask_business_number(m.group(2))}", result)
    result = PHONE_RE.sub("[REDACTED:PHONE]", result)
    result = GOV_ID_RE.sub("[REDACTED:GOV_ID]", result)
    result = CA_POSTAL_RE.sub("[REDACTED:POSTAL]", result)
    result = US_ZIP_RE.sub("[REDACTED:POSTAL]", result)
    result = PO_BOX_RE.sub("[REDACTED:ADDRESS]", result)
    result = STREET_ADDRESS_RE.sub("[REDACTED:ADDRESS]", result)
    result = NAME_LABEL_RE.sub(lambda m: f"{m.group(1)}[REDACTED:NAME]", result)
    result = DEAR_NAME_RE.sub(lambda m: f"{m.group(1)}[REDACTED:NAME]{m.group(3)}", result)
    result = LAST4_LABEL_RE.sub(lambda m: f"{m.group(1)}{mask_labeled_account(m.group(2))}", result)
    result = SECRET_LABEL_RE.sub(
        lambda m: m.group(0) if ISO_DATE_RE.fullmatch(m.group(2).strip()) else f"{m.group(1)}[REDACTED:ACCOUNT]",
        result,
    )
    result = BANK_CODE_LABEL_RE.sub(lambda m: f"{m.group(1)}[REDACTED:ACCOUNT]", result)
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
