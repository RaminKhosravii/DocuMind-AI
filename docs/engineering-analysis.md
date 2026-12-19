# Engineering document analysis

The Engineering Analysis page adds a conservative first-pass workflow for PDF
drawings exported from AutoCAD and Excel schedules.

## Supported analysis

- PDF: extracts selectable text page by page and reports page dimensions,
  vector drawing-object counts, embedded-image counts and likely image-only
  pages. PyMuPDF does not infer the engineering meaning of lines, blocks,
  symbols or dimensions.
- Excel (.xlsx): reads visible and hidden worksheets, cell coordinates,
  stored formula text and cached formula results, merged ranges and Excel
  table metadata.
- Cross-check: checks whether normalized workbook cell values occur in the
  extracted PDF text. It is an explainable text-presence check, not a semantic
  or engineering compliance check.

## Optional OCR

Install the Python dependencies with:
python -m pip install -r requirements-engineering-ocr.txt

Install the Tesseract OCR application separately and add its executable to
PATH. For Persian OCR, install the fas language data and select fas or fas+eng
in the UI. OCR quality depends on scan resolution, skew, font size and drawing
quality.

## Limitations and safety

- Native DWG/DXF parsing is not included; this feature reads PDF exports.
- OCR is opt-in. It does not run automatically on every uploaded PDF.
- Excel formulas are not recalculated. The module reads cached values saved
  by spreadsheet software when available and otherwise shows the formula.
- A value missing from extracted drawing text is not proof of a design error.
  It may be represented by a symbol, block, abbreviation, raster image or
  text not recognized by OCR.
- The module does not validate real-world dimensions, electrical ratings,
  code compliance, quantities or safety-critical engineering decisions.
- Review the original drawing and workbook before acting on any report.

## Text-based engineering insights

The analysis page also scans extracted PDF text for common visible patterns:
- Dimension-like strings (for example, 1200x600 mm)
- Diameter and nominal pipe diameter markers (Ø25, DN50)
- Voltage strings (230V, 11kV)
- Cable-size strings and equipment-tag-like identifiers

For Excel schedules it flags repeated tag-like values and cached formula errors,
then cross-references exact normalized marker strings with workbook cells and
shows matching sheet/cell locations. These are review hints, not design rules:
repeated tags may be intentional, and text extraction may miss rotated, raster,
fragmented or symbol-based labels. Formula values are not recalculated.
