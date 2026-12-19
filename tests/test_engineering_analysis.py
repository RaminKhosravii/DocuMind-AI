import unittest
from io import BytesIO

import pymupdf
from openpyxl import Workbook

from engineering_analysis import analyze_excel_schedule, analyze_pdf_drawing, compare_drawing_with_workbook


class EngineeringAnalysisTests(unittest.TestCase):
    def make_pdf(self, text="PANEL-01 230V CIRCUIT-A"):
        document = pymupdf.open()
        page = document.new_page(width=595, height=842)
        page.insert_text((72, 72), text)
        page.draw_rect(pymupdf.Rect(60, 90, 180, 150))
        content = document.tobytes()
        document.close()
        return content

    def make_workbook(self):
        workbook = Workbook()
        sheet = workbook.active
        sheet.title = "Equipment"
        sheet.append(["Tag", "Voltage", "Quantity"])
        sheet.append(["PANEL-01", "230V", 4])
        sheet["D2"] = "=C2*2"
        sheet.merge_cells("A4:B4")
        sheet["A4"] = "Notes"
        hidden = workbook.create_sheet("Internal")
        hidden.sheet_state = "hidden"
        hidden["A1"] = "RESERVED-ITEM"
        stream = BytesIO()
        workbook.save(stream)
        workbook.close()
        return stream.getvalue()

    def test_pdf_extracts_text_and_vector_metadata(self):
        result = analyze_pdf_drawing(self.make_pdf())
        self.assertEqual(result["page_count"], 1)
        self.assertIn("PANEL-01", result["text"])
        self.assertGreater(result["total_vector_objects"], 0)
        self.assertEqual(result["pages"][0]["page"], 1)

    def test_pdf_rejects_invalid_input(self):
        with self.assertRaises(ValueError):
            analyze_pdf_drawing(b"not a pdf")

    def test_excel_extracts_cells_formulas_and_hidden_sheets(self):
        result = analyze_excel_schedule(self.make_workbook())
        self.assertEqual(result["sheet_count"], 2)
        self.assertEqual(result["total_formulas"], 1)
        self.assertIn("A2=PANEL-01", result["text"])
        self.assertIn("D2", result["text"])
        internal = next(item for item in result["sheets"] if item["name"] == "Internal")
        self.assertEqual(internal["state"], "hidden")
        self.assertEqual(result["sheets"][0]["merged_ranges"], ["A4:B4"])

    def test_compare_finds_exact_normalized_values(self):
        pdf = analyze_pdf_drawing(self.make_pdf())
        workbook = analyze_excel_schedule(self.make_workbook())
        result = compare_drawing_with_workbook(pdf, workbook)
        self.assertGreaterEqual(result["matched_count"], 2)
        self.assertTrue(any(item["value"] == "PANEL-01" for item in result["matched_values"]))
        self.assertEqual(result["comparison_method"], "exact_normalized_text_presence")

    def test_compare_reports_missing_values(self):
        pdf = analyze_pdf_drawing(self.make_pdf("GENERAL ARRANGEMENT"))
        workbook = analyze_excel_schedule(self.make_workbook())
        result = compare_drawing_with_workbook(pdf, workbook)
        self.assertGreater(result["not_found_count"], 0)


if __name__ == "__main__":
    unittest.main()
