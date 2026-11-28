# Export Module Documentation

The export module provides tools for exporting research records
into common file formats.

It supports JSON, CSV, Excel, and PDF reports.

## Features

- JSON export with Unicode preservation
- CSV export with UTF-8 encoding
- Excel export with basic worksheet formatting
- PDF report generation
- Persian and multilingual text support
- Nested dictionary and list serialization
- Automatic output directory creation
- Input validation and error handling

## Project Structure

```text
src/export/
    __init__.py
    json_export.py
    csv_export.py
    excel_export.py
    pdf_export.py
```

## Quick Start

The recommended public API is available directly from `src.export`:

```python
from src.export import (
    export_json,
    export_csv,
    export_excel,
    export_pdf,
)

records = [
    {
        "record_id": "R-001",
        "title": "Machine Learning Research",
        "source": "arxiv",
        "language": "en",
        "relevance_score": 0.95,
        "metadata": {
            "category": "ML",
            "tags": ["AI", "research"],
        },
    }
]

export_json(records, "data/exports/results.json")
export_csv(records, "data/exports/results.csv")
export_excel(records, "data/exports/results.xlsx")
export_pdf(records, "data/exports/results.pdf")
```

Each function returns the `Path` of the generated file.

## JSON Export

Function:

```python
export_json(records, output_path, indent=4)
```

JSON export preserves the complete record structure, including
nested dictionaries and lists.

Features:

- UTF-8 encoding
- Persian and Unicode text preservation
- Configurable indentation
- Nested metadata preservation
- Rejection of non-standard NaN and Infinity values

The default indentation is 4 spaces.

## CSV Export

Function:

```python
export_csv(records, output_path)
```

CSV export writes records as rows and record fields as columns.

Features:

- UTF-8 encoding
- Automatic field discovery
- Support for additional fields
- Nested dictionaries and lists serialized as JSON strings
- Compatible with standard CSV readers

CSV stores values as text. Nested structures are therefore
serialized rather than stored as native Python objects.

## Excel Export

Function:

```python
export_excel(records, output_path)
```

Excel export generates an `.xlsx` workbook using OpenPyXL.

Features:

- Formatted header row
- Frozen header row
- Automatic column filters
- Automatic column width adjustment
- Nested dictionaries and lists serialized as JSON strings
- Support for Unicode text

The worksheet is named `Research Results`.

## PDF Export

Function:

```python
export_pdf(
    records,
    output_path,
    title="Research Report",
)
```

PDF export generates a readable research report.

The report includes:

- Report title
- Generation date and time
- Total number of records
- Record titles
- Sources and URLs
- Authors and publication dates
- Language and relevance scores
- Available snippets
- Page numbers

Persian text is processed using `arabic-reshaper` and
`python-bidi`.

### Font Requirements

The current implementation uses Arial fonts at:

```text
/mnt/c/Windows/Fonts/arial.ttf
/mnt/c/Windows/Fonts/arialbd.ttf
```

These paths are suitable for the current Windows/WSL setup.

If the fonts are unavailable, PDF generation raises
`FileNotFoundError`.

For another operating system or environment, update the font
paths in `src/export/pdf_export.py` to valid regular and bold
TrueType font files.

## Input Validation

All export functions expect:

- `records` to be a list
- Every record to be a dictionary
- The output file extension to match the selected format

JSON additionally validates the indentation parameter.

PDF validates the report title.

Non-finite floating-point values are rejected by the
JSON, CSV, and Excel exporters.

Output parent directories are created automatically.

The original input records are not modified.

## Dependencies

The export module uses:

- `openpyxl` for Excel workbooks
- `reportlab` for PDF generation
- `arabic-reshaper` for Arabic-script character shaping
- `python-bidi` for bidirectional text handling

JSON and CSV use Python's standard library.

## Testing

Run export tests:

```bash
pytest tests/test_export.py -v
```

Run export tests with coverage:

```bash
pytest tests/test_export.py \
    --cov=src.export \
    --cov-report=term-missing
```

Run the complete project test suite:

```bash
pytest -v
```

The export test module covers all four formats,
input validation, Unicode handling, nested metadata,
and input immutability.

## Notes

- Export functions receive research records as a list of dictionaries.
- Export operations do not modify the database.
- Generated exports are stored under `data/exports/` by convention.
- The `data/exports/` directory is excluded from Git.
- PDF font availability depends on the configured font paths.
