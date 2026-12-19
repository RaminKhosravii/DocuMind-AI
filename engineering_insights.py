"""Rule-based engineering markers and workbook quality checks.

These helpers extract visible text patterns only. They do not interpret CAD
geometry, infer drawing scale, or certify engineering correctness.
"""
from __future__ import annotations

import re
import unicodedata
from collections import defaultdict
from typing import Any


_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("dimension", re.compile(r"(?<!\w)(\d+(?:[.,]\d+)?)\s*[x×]\s*(\d+(?:[.,]\d+)?)(?:\s*[x×]\s*(\d+(?:[.,]\d+)?))?\s*(mm|cm|m)?\b", re.I)),
    ("diameter", re.compile(r"(?:Ø|⌀|DIA\.?\s*)(\d+(?:[.,]\d+)?)\s*(mm|cm|m)?\b", re.I)),
    ("voltage", re.compile(r"(?<!\w)(\d+(?:[.,]\d+)?)\s*(kV|V)\b", re.I)),
    ("nominal_diameter", re.compile(r"\bDN\s*[-:]?\s*(\d+(?:[.,]\d+)?)\b", re.I)),
    ("cable_size", re.compile(r"\b(\d{1,3})\s*[x×]\s*(\d+(?:[.,]\d+)?)\s*(?:mm\s*[²2]|mm2)\b", re.I)),
    ("equipment_tag", re.compile(r"\b(?=[A-Z0-9_/-]*\d)[A-Z]{1,8}[-_/]?[A-Z0-9]{1,12}(?:[-_/]?[A-Z0-9]{1,8})?\b", re.I)),
)


def _normalize(value: Any) -> str:
    text = unicodedata.normalize("NFKC", str(value or "")).casefold()
    return re.sub(r"[^\w]+", "", text.replace("ي", "ی").replace("ك", "ک"), flags=re.UNICODE)


def extract_engineering_markers(text: str) -> dict[str, Any]:
    """Find dimensions, diameters, voltage, DN, cable-size and tag-like text."""
    found: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for category, pattern in _PATTERNS:
        for match in pattern.finditer(text or ""):
            raw = match.group(0).strip()
            key = (category, _normalize(raw))
            if key in seen:
                continue
            seen.add(key)
            found.append({
                "type": category,
                "value": raw,
                "context": (text[max(0, match.start()-45):min(len(text), match.end()+45)]).replace("\n", " "),
            })
    return {
        "items": found,
        "counts_by_type": {category: sum(item["type"] == category for item in found) for category, _ in _PATTERNS},
        "total": len(found),
        "method": "regular_expression_over_extracted_text",
        "warning": "این موارد فقط الگوهای متنی هستند؛ صحت واحد، مقیاس، محل و معنای مهندسی آن‌ها تأیید نشده است.",
    }


def analyze_workbook_quality(workbook_analysis: dict[str, Any]) -> dict[str, Any]:
    """Report repeated tag-like values and cached Excel formula errors."""
    occurrences: dict[str, list[dict[str, str]]] = defaultdict(list)
    formula_errors: list[dict[str, str]] = []
    tag_pattern = re.compile(r"^(?=[A-Z0-9_/-]*\d)[A-Z]{1,8}[-_/]?[A-Z0-9]{1,12}(?:[-_/]?[A-Z0-9]{1,8})?$", re.I)
    for sheet in workbook_analysis.get("sheets", []):
        sheet_name = str(sheet.get("name", ""))
        for line in str(sheet.get("content", "")).splitlines():
            for cell in line.split(" | "):
                if "=" not in cell:
                    continue
                coordinate, value = cell.split("=", 1)
                candidate = value.strip()
                if tag_pattern.fullmatch(candidate):
                    occurrences[_normalize(candidate)].append({"sheet": sheet_name, "cell": coordinate, "value": candidate})
        for formula in sheet.get("formulas", []):
            cached = str(formula.get("cached_value", ""))
            if cached.startswith(("#REF!", "#DIV/0!", "#VALUE!", "#NAME?", "#N/A", "#NUM!", "#NULL!")):
                formula_errors.append({
                    "sheet": sheet_name,
                    "cell": str(formula.get("cell", "")),
                    "formula": str(formula.get("formula", "")),
                    "cached_error": cached,
                })
    duplicates = [items for items in occurrences.values() if len(items) > 1]
    return {
        "duplicate_tags": duplicates,
        "duplicate_tag_count": len(duplicates),
        "formula_errors": formula_errors,
        "formula_error_count": len(formula_errors),
        "warning": "تکرار شناسه یا خطای ذخیره‌شده‌ی فرمول نیازمند بررسی انسانی است؛ ممکن است تکرار در پروژه عمدی باشد.",
    }


def compare_engineering_markers(
    markers: dict[str, Any], workbook_analysis: dict[str, Any]
) -> dict[str, Any]:
    """Cross-reference extracted marker strings against workbook cell values."""
    cells: list[dict[str, str]] = []
    for sheet in workbook_analysis.get("sheets", []):
        for line in str(sheet.get("content", "")).splitlines():
            for cell in line.split(" | "):
                if "=" not in cell:
                    continue
                coordinate, value = cell.split("=", 1)
                cells.append({"sheet": str(sheet.get("name", "")), "cell": coordinate, "value": value})
    results: list[dict[str, str]] = []
    for marker in markers.get("items", []):
        normalized = _normalize(marker.get("value"))
        if len(normalized) < 3:
            continue
        matches = [cell for cell in cells if normalized == _normalize(cell["value"])]
        results.append({
            "type": marker.get("type", ""),
            "drawing_value": marker.get("value", ""),
            "status": "matched" if matches else "not_found_in_workbook",
            "workbook_locations": ", ".join(f"{item['sheet']}!{item['cell']}" for item in matches),
        })
    return {
        "items": results,
        "matched_count": sum(item["status"] == "matched" for item in results),
        "not_found_count": sum(item["status"] != "matched" for item in results),
        "warning": "عدم تطبیق متنی، به‌تنهایی نشانه‌ی مغایرت طراحی نیست؛ تفاوت قالب، OCR یا نام‌گذاری می‌تواند علت باشد.",
    }
