import json
from pathlib import Path


def export_json(
    records: list[dict],
    output_path: str | Path,
    indent: int = 4,
) -> Path:
    """
    Export research records to a UTF-8 JSON file.

    Args:
        records: List of research record dictionaries.
        output_path: Destination JSON file path.
        indent: JSON indentation level.

    Returns:
        Path to the generated JSON file.
    """
    if not isinstance(records, list):
        raise TypeError("records must be a list.")

    if not all(isinstance(record, dict) for record in records):
        raise TypeError("Every record must be a dictionary.")

    if isinstance(indent, bool) or not isinstance(indent, int):
        raise TypeError("indent must be an integer.")

    if indent < 0:
        raise ValueError("indent cannot be negative.")

    output_path = Path(output_path)

    if output_path.suffix.lower() != ".json":
        raise ValueError("Output file must have a .json extension.")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        json.dump(
            records,
            file,
            ensure_ascii=False,
            indent=indent,
            allow_nan=False,
        )

    return output_path
