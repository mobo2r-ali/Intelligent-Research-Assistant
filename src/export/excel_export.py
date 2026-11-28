import json
import math
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill


def export_excel(
    records: list[dict],
    output_path: str | Path,
) -> Path:
    """
    Export research records to a formatted Excel workbook.

    Nested dictionaries and lists are serialized as JSON strings.
    """

    if not isinstance(records, list):
        raise TypeError("records must be a list.")

    if not all(isinstance(record, dict) for record in records):
        raise TypeError("Every record must be a dictionary.")

    output_path = Path(output_path)

    if output_path.suffix.lower() != ".xlsx":
        raise ValueError("Output file must have a .xlsx extension.")

    fieldnames = list(
        dict.fromkeys(
            key
            for record in records
            for key in record
        )
    )

    # Validate and prepare all values before creating the workbook.
    rows = []

    for record in records:
        row = []

        for key in fieldnames:
            value = record.get(key)

            if isinstance(value, (dict, list)):
                value = json.dumps(
                    value,
                    ensure_ascii=False,
                    allow_nan=False,
                )

            elif isinstance(value, float) and not math.isfinite(value):
                raise ValueError(
                    f"Non-finite float value in field: {key}"
                )

            row.append(value)

        rows.append(row)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Research Results"

    if fieldnames:
        worksheet.append(fieldnames)

        for cell in worksheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                fill_type="solid",
                fgColor="1F4E78",
            )
            cell.alignment = Alignment(horizontal="center")

        for row in rows:
            worksheet.append(row)

        worksheet.freeze_panes = "A2"
        worksheet.auto_filter.ref = worksheet.dimensions

        for column_cells in worksheet.columns:
            column_letter = column_cells[0].column_letter

            max_length = max(
                len(str(cell.value)) if cell.value is not None else 0
                for cell in column_cells
            )

            worksheet.column_dimensions[column_letter].width = min(
                max(max_length + 2, 12),
                50,
            )

    workbook.save(output_path)

    return output_path
