"""Engineering-document analysis for PDF drawings and Excel schedules."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from io import BytesIO
import re
import shutil
import unicodedata
from typing import Any

import pymupdf
from openpyxl import load_workbook


@dataclass
class PdfPageAnalysis:
    page: int
    text: str
    text_characters: int
    drawing_objects: int
    embedded_images: int
    page_width: float
    page_height: float
    likely_scanned: bool


@dataclass
class WorkbookSheetAnalysis:
    name: str
    state: str
    rows: int
    columns: int
    non_empty_cells: int
    merged_ranges: list[str]
    content: str
    formulas: list[dict[str, str]]
    tables: list[dict[str, Any]]


def _clean_text(value: Any) -> str:
    if value is None:
        return ""
    return " ".join(str(value).replace("\u00a0", " ").split()).strip()


def _number(value: float) -> float:
    return round(float(value), 2)


def analyze_pdf_drawing(
    file_bytes: bytes,
    *,
    ocr: bool = False,
    ocr_language: str = "eng",
    min_text_characters: int = 25,
) -> dict[str, Any]:
    """Extract page text and vector/image indicators; optionally run OCR."""
    if not file_bytes:
        raise ValueError("PDF خالی است.")
    if not file_bytes.startswith(b"%PDF-"):
        raise ValueError("فایل ورودی امضای معتبر PDF ندارد.")

    pages: list[PdfPageAnalysis] = []
    ocr_pages: list[int] = []
    ocr_error: str | None = None

    try:
        with pymupdf.open(stream=file_bytes, filetype="pdf") as document:
            if document.is_encrypted and not document.authenticate(""):
                raise ValueError("PDF رمزگذاری شده است و رمز عبور ارائه نشده.")
            for index, page in enumerate(document, start=1):
                text = page.get_text("text", sort=True) or ""
                drawings = page.get_drawings()
                images = page.get_images(full=True)
                scanned = len(text.strip()) < min_text_characters and bool(images)

                if ocr and len(text.strip()) < min_text_characters:
                    try:
                        import pytesseract
                        from PIL import Image

                        if not shutil.which("tesseract"):
                            raise RuntimeError("Tesseract executable is not installed or not on PATH.")
                        pixmap = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), alpha=False)
                        image = Image.open(BytesIO(pixmap.tobytes("png")))
                        recognized = pytesseract.image_to_string(image, lang=ocr_language)
                        if recognized.strip():
                            text = (text.rstrip() + "\n" + recognized).strip()
                            ocr_pages.append(index)
                    except Exception as error:
                        ocr_error = str(error)

                rect = page.rect
                pages.append(PdfPageAnalysis(
                    page=index,
                    text=text.strip(),
                    text_characters=len(text.strip()),
                    drawing_objects=len(drawings),
                    embedded_images=len(images),
                    page_width=_number(rect.width),
                    page_height=_number(rect.height),
                    likely_scanned=scanned,
                ))
    except ValueError:
        raise
    except Exception as error:
        raise ValueError(f"خواندن نقشه PDF ناموفق بود: {error}") from error

    all_text = "\n\n".join(
        f"[صفحه {item.page}]\n{item.text}" for item in pages if item.text
    )
    return {
        "file_type": "pdf_drawing",
        "page_count": len(pages),
        "pages": [asdict(item) for item in pages],
        "text": all_text,
        "total_text_characters": sum(item.text_characters for item in pages),
        "total_vector_objects": sum(item.drawing_objects for item in pages),
        "total_embedded_images": sum(item.embedded_images for item in pages),
        "likely_scanned_pages": [item.page for item in pages if item.likely_scanned],
        "ocr_pages": ocr_pages,
        "ocr_error": ocr_error,
        "limitations": [
            "تشخیص خطوط و نمادها به معنی تفسیر قطعی معنای مهندسی آن‌ها نیست.",
            "ابعاد هندسی صفحه PDF به‌عنوان ابعاد واقعی قطعات یا ساختمان تفسیر نمی‌شوند.",
        ],
    }


def analyze_excel_schedule(file_bytes: bytes) -> dict[str, Any]:
    """Read workbook values, formulas, hidden sheets, merged cells and tables."""
    if not file_bytes:
        raise ValueError("فایل Excel خالی است.")
    try:
        formula_book = load_workbook(BytesIO(file_bytes), read_only=False, data_only=False)
        value_book = load_workbook(BytesIO(file_bytes), read_only=False, data_only=True)
    except Exception as error:
        raise ValueError(f"خواندن فایل Excel ناموفق بود: {error}") from error

    sheets: list[WorkbookSheetAnalysis] = []
    try:
        for formula_sheet in formula_book.worksheets:
            value_sheet = value_book[formula_sheet.title]
            rows: list[str] = []
            formulas: list[dict[str, str]] = []
            non_empty = 0
            max_row = formula_sheet.max_row or 0
            max_column = formula_sheet.max_column or 0

            for row in formula_sheet.iter_rows():
                cells: list[str] = []
                for cell in row:
                    raw = cell.value
                    cached = value_sheet[cell.coordinate].value
                    if raw is not None:
                        non_empty += 1
                    if isinstance(raw, str) and raw.startswith("="):
                        formulas.append({
                            "cell": cell.coordinate,
                            "formula": raw,
                            "cached_value": _clean_text(cached),
                        })
                        display = _clean_text(cached) or f"[فرمول: {raw}]"
                    else:
                        display = _clean_text(raw)
                    if display:
                        cells.append(f"{cell.coordinate}={display}")
                if cells:
                    rows.append(" | ".join(cells))

            table_items: list[dict[str, Any]] = []
            for table in formula_sheet.tables.values():
                table_items.append({
                    "name": table.displayName,
                    "range": table.ref,
                    "columns": [column.name for column in table.tableColumns],
                })

            sheets.append(WorkbookSheetAnalysis(
                name=formula_sheet.title,
                state=formula_sheet.sheet_state,
                rows=max_row,
                columns=max_column,
                non_empty_cells=non_empty,
                merged_ranges=[str(item) for item in formula_sheet.merged_cells.ranges],
                content="\n".join(rows),
                formulas=formulas,
                tables=table_items,
            ))
    finally:
        formula_book.close()
        value_book.close()

    combined = "\n\n".join(
        f"[برگه: {sheet.name} | وضعیت: {sheet.state}]\n{sheet.content}"
        for sheet in sheets
    )
    return {
        "file_type": "excel_schedule",
        "sheet_count": len(sheets),
        "sheets": [asdict(sheet) for sheet in sheets],
        "text": combined,
        "total_non_empty_cells": sum(sheet.non_empty_cells for sheet in sheets),
        "total_formulas": sum(len(sheet.formulas) for sheet in sheets),
        "limitations": [
            "فرمول‌ها استخراج می‌شوند؛ محاسبه مجدد فرمول‌ها توسط این ماژول انجام نمی‌شود.",
            "مقادیر ذخیره‌شده محاسبه‌شده در فایل، در صورت وجود، نمایش داده می‌شوند.",
        ],
    }


def _normalize_token(value: Any) -> str:
    text = unicodedata.normalize("NFKC", _clean_text(value)).casefold()
    text = text.replace("ي", "ی").replace("ك", "ک")
    return re.sub(r"[\s\W_]+", "", text, flags=re.UNICODE)


def compare_drawing_with_workbook(
    drawing_analysis: dict[str, Any],
    workbook_analysis: dict[str, Any],
) -> dict[str, Any]:
    """Compare normalized workbook cell values with extracted drawing text."""
    drawing_text = _normalize_token(drawing_analysis.get("text", ""))
    matches: list[dict[str, str]] = []
    missing: list[dict[str, str]] = []
    for sheet in workbook_analysis.get("sheets", []):
        for line in sheet.get("content", "").splitlines():
            for cell in line.split(" | "):
                if "=" not in cell:
                    continue
                coordinate, value = cell.split("=", 1)
                normalized = _normalize_token(value)
                if len(normalized) < 3 or value.startswith("[فرمول:"):
                    continue
                item = {"sheet": sheet.get("name", ""), "cell": coordinate, "value": value}
                (matches if normalized in drawing_text else missing).append(item)

    return {
        "matched_values": matches,
        "values_not_found_in_drawing_text": missing,
        "matched_count": len(matches),
        "not_found_count": len(missing),
        "comparison_method": "exact_normalized_text_presence",
        "warning": (
            "عدم تطبیق متنی الزاماً مغایرت مهندسی نیست؛ مقدار ممکن است در نقشه به شکل "
            "نماد، بلوک، تصویر، مخفف یا متن OCR نشده باشد."
        ),
    }
