import unittest

from engineering_insights import (
    analyze_workbook_quality,
    compare_engineering_markers,
    extract_engineering_markers,
)


class EngineeringInsightsTests(unittest.TestCase):
    def test_extracts_dimensions_voltage_and_equipment_tags(self):
        result = extract_engineering_markers("ROOM 1200x600 mm; PANEL-01; 230V; DN50; Ø25mm")
        values = {item["value"] for item in result["items"]}
        self.assertIn("1200x600 mm", values)
        self.assertIn("230V", values)
        self.assertIn("PANEL-01", values)
        self.assertNotIn("ROOM", values)
        self.assertIn("DN50", values)
        self.assertIn("Ø25mm", values)

    def test_workbook_quality_detects_duplicate_tags_and_formula_errors(self):
        workbook = {"sheets": [{
            "name": "Items",
            "content": "A2=PANEL-01 | B2=230V\nA3=PANEL-01",
            "formulas": [{"cell": "C2", "formula": "=1/0", "cached_value": "#DIV/0!"}],
        }]}
        result = analyze_workbook_quality(workbook)
        self.assertEqual(result["duplicate_tag_count"], 1)
        self.assertEqual(result["formula_error_count"], 1)

    def test_marker_comparison_reports_workbook_location(self):
        markers = extract_engineering_markers("PANEL-01 230V")
        workbook = {"sheets": [{"name": "Schedule", "content": "A2=PANEL-01 | B2=230V", "formulas": []}]}
        result = compare_engineering_markers(markers, workbook)
        self.assertEqual(result["matched_count"], 2)
        self.assertTrue(any("Schedule!A2" in item["workbook_locations"] for item in result["items"]))


if __name__ == "__main__":
    unittest.main()
