"""Tests for the research data export package."""

import copy
import json

import pytest

from src.export.json_export import export_json


@pytest.fixture
def sample_records():
    """Return sample research records."""
    return [
        {
            "record_id": "EXPORT-001",
            "title": "Machine Learning Research",
            "url": "https://example.com/ml",
            "domain": "example.com",
            "source": "arxiv",
            "content_type": "research_paper",
            "snippet": "Applications of machine learning",
            "content": "Machine learning in scientific research",
            "author": "Author One",
            "published_date": "2025-03-15",
            "retrieved_at": "2026-11-28T10:00:00+00:00",
            "language": "en",
            "relevance_score": 0.95,
            "metadata": {
                "category": "ML",
                "tags": ["AI", "research"],
            },
        },
        {
            "record_id": "EXPORT-002",
            "title": "کاربرد یادگیری ماشین در پژوهش علمی",
            "url": "https://example.com/fa",
            "domain": "example.com",
            "source": "wikipedia",
            "content_type": "article",
            "snippet": "یادگیری ماشین و پژوهش علمی",
            "content": "این متن درباره یادگیری ماشین است.",
            "author": "نویسنده",
            "published_date": "2024-02-12",
            "retrieved_at": "2026-11-28T10:00:00+00:00",
            "language": "fa",
            "relevance_score": 0.93,
            "metadata": {
                "category": "ML",
                "tags": ["هوش مصنوعی", "پژوهش"],
            },
        },
    ]


def test_export_json_creates_file(tmp_path, sample_records):
    output_path = tmp_path / "research.json"

    result = export_json(sample_records, output_path)

    assert result == output_path
    assert output_path.exists()
    assert output_path.stat().st_size > 0


def test_export_json_preserves_all_data(tmp_path, sample_records):
    output_path = tmp_path / "research.json"

    export_json(sample_records, output_path)

    with output_path.open(encoding="utf-8") as file:
        restored = json.load(file)

    assert restored == sample_records


def test_export_json_preserves_unicode_and_metadata(
    tmp_path,
    sample_records,
):
    output_path = tmp_path / "research.json"

    export_json(sample_records, output_path)

    with output_path.open(encoding="utf-8") as file:
        restored = json.load(file)

    assert restored[1]["title"] == "کاربرد یادگیری ماشین در پژوهش علمی"
    assert restored[1]["metadata"]["tags"] == [
        "هوش مصنوعی",
        "پژوهش",
    ]


def test_export_json_does_not_modify_original_records(
    tmp_path,
    sample_records,
):
    original = copy.deepcopy(sample_records)

    export_json(
        sample_records,
        tmp_path / "research.json",
    )

    assert sample_records == original


def test_export_json_accepts_empty_list(tmp_path):
    output_path = tmp_path / "empty.json"

    export_json([], output_path)

    with output_path.open(encoding="utf-8") as file:
        restored = json.load(file)

    assert restored == []


def test_export_json_creates_parent_directories(
    tmp_path,
    sample_records,
):
    output_path = tmp_path / "nested" / "exports" / "research.json"

    export_json(sample_records, output_path)

    assert output_path.exists()


def test_export_json_rejects_invalid_records_type(tmp_path):
    with pytest.raises(TypeError):
        export_json("invalid", tmp_path / "research.json")


def test_export_json_rejects_invalid_record_item(tmp_path):
    with pytest.raises(TypeError):
        export_json(
            [{"title": "Valid"}, "invalid"],
            tmp_path / "research.json",
        )


@pytest.mark.parametrize("indent", [-1, -4])
def test_export_json_rejects_negative_indent(
    tmp_path,
    sample_records,
    indent,
):
    with pytest.raises(ValueError):
        export_json(
            sample_records,
            tmp_path / "research.json",
            indent=indent,
        )


@pytest.mark.parametrize("indent", [True, 2.5, "4"])
def test_export_json_rejects_invalid_indent_type(
    tmp_path,
    sample_records,
    indent,
):
    with pytest.raises(TypeError):
        export_json(
            sample_records,
            tmp_path / "research.json",
            indent=indent,
        )


def test_export_json_rejects_invalid_extension(
    tmp_path,
    sample_records,
):
    with pytest.raises(ValueError):
        export_json(
            sample_records,
            tmp_path / "research.csv",
        )


def test_export_json_rejects_nan(tmp_path):
    records = [{"score": float("nan")}]

    with pytest.raises(ValueError):
        export_json(
            records,
            tmp_path / "research.json",
        )


def test_export_json_rejects_non_serializable_value(tmp_path):
    records = [{"value": object()}]

    with pytest.raises(TypeError):
        export_json(
            records,
            tmp_path / "research.json",
        )



# CSV export


import csv

from src.export.csv_export import export_csv


def test_export_csv_creates_file(tmp_path, sample_records):
    output_path = tmp_path / "research.csv"

    result = export_csv(sample_records, output_path)

    assert result == output_path
    assert output_path.exists()
    assert output_path.stat().st_size > 0


def test_export_csv_preserves_all_fields(tmp_path, sample_records):
    output_path = tmp_path / "research.csv"

    export_csv(sample_records, output_path)

    with output_path.open(encoding="utf-8", newline="") as file:
        restored = list(csv.DictReader(file))

    assert len(restored) == len(sample_records)

    for original, exported in zip(sample_records, restored):
        for key in original:
            if isinstance(original[key], (dict, list)):
                assert json.loads(exported[key]) == original[key]
            else:
                expected = (
                    ""
                    if original[key] is None
                    else str(original[key])
                )
                assert exported[key] == expected


def test_export_csv_preserves_unicode_and_metadata(
    tmp_path,
    sample_records,
):
    output_path = tmp_path / "research.csv"

    export_csv(sample_records, output_path)

    with output_path.open(encoding="utf-8", newline="") as file:
        restored = list(csv.DictReader(file))

    assert restored[1]["title"] == sample_records[1]["title"]
    assert json.loads(restored[1]["metadata"]) == (
        sample_records[1]["metadata"]
    )


def test_export_csv_does_not_modify_original_records(
    tmp_path,
    sample_records,
):
    original = copy.deepcopy(sample_records)

    export_csv(sample_records, tmp_path / "research.csv")

    assert sample_records == original


def test_export_csv_accepts_empty_list(tmp_path):
    output_path = tmp_path / "empty.csv"

    export_csv([], output_path)

    assert output_path.exists()
    assert output_path.read_text(encoding="utf-8") == ""


def test_export_csv_creates_parent_directories(
    tmp_path,
    sample_records,
):
    output_path = tmp_path / "nested" / "exports" / "research.csv"

    export_csv(sample_records, output_path)

    assert output_path.exists()


def test_export_csv_handles_additional_fields(tmp_path):
    records = [
        {"title": "First", "source": "arxiv"},
        {"title": "Second", "extra": "Additional"},
    ]

    output_path = tmp_path / "research.csv"

    export_csv(records, output_path)

    with output_path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        restored = list(reader)

    assert "title" in reader.fieldnames
    assert "source" in reader.fieldnames
    assert "extra" in reader.fieldnames
    assert restored[1]["extra"] == "Additional"


def test_export_csv_rejects_invalid_records_type(tmp_path):
    with pytest.raises(TypeError):
        export_csv("invalid", tmp_path / "research.csv")


def test_export_csv_rejects_invalid_record_item(tmp_path):
    with pytest.raises(TypeError):
        export_csv(
            [{"title": "Valid"}, "invalid"],
            tmp_path / "research.csv",
        )


def test_export_csv_rejects_invalid_extension(
    tmp_path,
    sample_records,
):
    with pytest.raises(ValueError):
        export_csv(sample_records, tmp_path / "research.json")


def test_export_csv_rejects_nan(tmp_path):
    records = [{"score": float("nan")}]

    with pytest.raises(ValueError):
        export_csv(records, tmp_path / "research.csv")


# ============================================================
# Excel Export Tests
# ============================================================

from openpyxl import load_workbook

from src.export.excel_export import export_excel


def test_export_excel_creates_file(tmp_path):
    records = [{"title": "Research"}]
    output = tmp_path / "results.xlsx"

    result = export_excel(records, output)

    assert result.exists()
    assert result == output


def test_export_excel_preserves_all_fields(tmp_path):
    records = [
        {
            "record_id": "001",
            "title": "Research",
            "score": 0.95,
        }
    ]

    output = tmp_path / "results.xlsx"
    export_excel(records, output)

    worksheet = load_workbook(output).active

    assert next(iter(worksheet.values)) == (
        "record_id", "title", "score"
    )
    assert worksheet["A2"].value == "001"
    assert worksheet["B2"].value == "Research"
    assert worksheet["C2"].value == 0.95


def test_export_excel_preserves_unicode_and_metadata(tmp_path):
    records = [
        {
            "title": "هوش مصنوعی",
            "metadata": {
                "language": "fa",
                "tags": ["AI", "یادگیری ماشین"],
            },
        }
    ]

    output = tmp_path / "results.xlsx"
    export_excel(records, output)

    worksheet = load_workbook(output).active

    assert worksheet["A2"].value == "هوش مصنوعی"

    metadata = json.loads(worksheet["B2"].value)
    assert metadata == records[0]["metadata"]


def test_export_excel_handles_additional_fields(tmp_path):
    records = [
        {"title": "First"},
        {"title": "Second", "extra": "Additional"},
    ]

    output = tmp_path / "results.xlsx"
    export_excel(records, output)

    worksheet = load_workbook(output).active

    assert worksheet.max_column == 2
    assert worksheet["B1"].value == "extra"
    assert worksheet["B2"].value is None
    assert worksheet["B3"].value == "Additional"


def test_export_excel_does_not_modify_original_records(tmp_path):
    records = [
        {"title": "Research", "metadata": {"tags": ["AI"]}}
    ]
    original = [
        {"title": "Research", "metadata": {"tags": ["AI"]}}
    ]

    export_excel(records, tmp_path / "results.xlsx")

    assert records == original


def test_export_excel_accepts_empty_list(tmp_path):
    output = tmp_path / "empty.xlsx"

    result = export_excel([], output)

    assert result.exists()

    workbook = load_workbook(result)
    assert workbook.active.max_row == 1
    assert workbook.active.max_column == 1


def test_export_excel_creates_parent_directories(tmp_path):
    output = tmp_path / "nested" / "folder" / "results.xlsx"

    export_excel([{"title": "Research"}], output)

    assert output.exists()


def test_export_excel_formats_header_and_filters(tmp_path):
    output = tmp_path / "results.xlsx"

    export_excel(
        [{"title": "Research", "score": 0.9}],
        output,
    )

    worksheet = load_workbook(output).active

    assert worksheet.freeze_panes == "A2"
    assert worksheet.auto_filter.ref == "A1:B2"
    assert worksheet["A1"].font.bold is True
    assert worksheet["A1"].font.color.rgb.endswith("FFFFFF")
    assert worksheet["A1"].fill.fgColor.rgb.endswith("1F4E78")


def test_export_excel_rejects_invalid_records_type(tmp_path):
    with pytest.raises(TypeError):
        export_excel("invalid", tmp_path / "results.xlsx")


def test_export_excel_rejects_invalid_record_item(tmp_path):
    with pytest.raises(TypeError):
        export_excel([{"title": "Valid"}, "invalid"], tmp_path / "results.xlsx")


def test_export_excel_rejects_invalid_extension(tmp_path):
    with pytest.raises(ValueError):
        export_excel([{"title": "Research"}], tmp_path / "results.csv")


@pytest.mark.parametrize("value", [float("nan"), float("inf"), float("-inf")])
def test_export_excel_rejects_non_finite_float(tmp_path, value):
    with pytest.raises(ValueError):
        export_excel(
            [{"score": value}],
            tmp_path / "results.xlsx",
        )


def test_export_excel_rejects_nested_nan(tmp_path):
    with pytest.raises(ValueError):
        export_excel(
            [{"metadata": {"score": float("nan")}}],
            tmp_path / "results.xlsx",
        )


def test_export_excel_rejects_non_serializable_nested_value(tmp_path):
    with pytest.raises(TypeError):
        export_excel(
            [{"metadata": {"invalid": object()}}],
            tmp_path / "results.xlsx",
        )


# ============================================================
# PDF Export Tests
# ============================================================

from pypdf import PdfReader

from src.export.pdf_export import export_pdf


def test_export_pdf_creates_file(tmp_path):
    output = tmp_path / "report.pdf"

    result = export_pdf(
        [{"title": "Research"}],
        output,
    )

    assert result.exists()
    assert result.stat().st_size > 0


def test_export_pdf_contains_report_content(tmp_path):
    records = [
        {
            "title": "Artificial Intelligence",
            "source": "Wikipedia",
            "author": "Research Team",
            "snippet": "An introduction to AI.",
        }
    ]

    output = tmp_path / "report.pdf"
    export_pdf(records, output)

    reader = PdfReader(output)
    text = "\\n".join(
        page.extract_text() or ""
        for page in reader.pages
    )

    assert "Artificial Intelligence" in text
    assert "Wikipedia" in text
    assert "Research Team" in text


def test_export_pdf_supports_persian(tmp_path):
    records = [
        {"title": "هوش مصنوعی"}
    ]

    output = tmp_path / "persian.pdf"
    export_pdf(records, output, title="گزارش پژوهشی")

    reader = PdfReader(output)
    text = "\\n".join(
        page.extract_text() or ""
        for page in reader.pages
    )

    assert output.exists()
    assert len(text) > 0


def test_export_pdf_accepts_empty_list(tmp_path):
    output = tmp_path / "empty.pdf"

    export_pdf([], output)

    reader = PdfReader(output)
    assert len(reader.pages) >= 1


def test_export_pdf_creates_parent_directories(tmp_path):
    output = tmp_path / "nested" / "folder" / "report.pdf"

    export_pdf([{"title": "Research"}], output)

    assert output.exists()


def test_export_pdf_does_not_modify_original_records(tmp_path):
    records = [
        {"title": "Research", "metadata": {"tags": ["AI"]}}
    ]

    original = [
        {"title": "Research", "metadata": {"tags": ["AI"]}}
    ]

    export_pdf(records, tmp_path / "report.pdf")

    assert records == original


def test_export_pdf_rejects_invalid_records_type(tmp_path):
    with pytest.raises(TypeError):
        export_pdf("invalid", tmp_path / "report.pdf")


def test_export_pdf_rejects_invalid_record_item(tmp_path):
    with pytest.raises(TypeError):
        export_pdf([{"title": "Valid"}, "invalid"], tmp_path / "report.pdf")


def test_export_pdf_rejects_invalid_title_type(tmp_path):
    with pytest.raises(TypeError):
        export_pdf([], tmp_path / "report.pdf", title=123)


def test_export_pdf_rejects_empty_title(tmp_path):
    with pytest.raises(ValueError):
        export_pdf([], tmp_path / "report.pdf", title="  ")


def test_export_pdf_rejects_invalid_extension(tmp_path):
    with pytest.raises(ValueError):
        export_pdf([], tmp_path / "report.csv")
