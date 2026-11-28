import csv
import json
import math
from pathlib import Path


def export_csv(
    records: list[dict],
    output_path: str | Path,
) -> Path:
    """
    Export research records to a UTF-8 CSV file.

    Nested dictionaries and lists are serialized as JSON strings.

    Args:
        records: List of research record dictionaries.
        output_path: Destination CSV file path.

    Returns:
        Path to the generated CSV file.
    """
    if not isinstance(records, list):
        raise TypeError("records must be a list.")

    if not all(isinstance(record, dict) for record in records):
        raise TypeError("Every record must be a dictionary.")

    output_path = Path(output_path)

    if output_path.suffix.lower() != ".csv":
        raise ValueError("Output file must have a .csv extension.")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    fieldnames = list(
        dict.fromkeys(
            key
            for record in records
            for key in record
        )
    )

    with output_path.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as file:

        if not fieldnames:
            return output_path

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames,
        )

        writer.writeheader()

        for record in records:
            serialized_record = {}

            for key, value in record.items():

                if isinstance(value, (dict, list)):
                    serialized_record[key] = json.dumps(
                        value,
                        ensure_ascii=False,
                        allow_nan=False,
                    )

                elif isinstance(value, float) and not math.isfinite(value):
                    raise ValueError(
                        f"Non-finite float value in field: {key}"
                    )

                else:
                    serialized_record[key] = value

            writer.writerow(serialized_record)

    return output_path
