"""Downloadable export service for the research assistant."""

from pathlib import Path
from tempfile import TemporaryDirectory

from src.export import (
    export_csv,
    export_excel,
    export_json,
    export_pdf,
)

EXPORT_CONFIG = {
    "JSON": {
        "extension": ".json",
        "mime": "application/json",
        "exporter": export_json,
    },
    "CSV": {
        "extension": ".csv",
        "mime": "text/csv",
        "exporter": export_csv,
    },
    "Excel": {
        "extension": ".xlsx",
        "mime": (
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        "exporter": export_excel,
    },
    "PDF": {
        "extension": ".pdf",
        "mime": "application/pdf",
        "exporter": export_pdf,
    },
}


def generate_export_bytes(
    records: list[dict],
    export_format: str,
) -> bytes:
    """Generate an export file and return its contents as bytes."""
    if export_format not in EXPORT_CONFIG:
        raise ValueError(
            f"Unsupported export format: {export_format}"
        )

    config = EXPORT_CONFIG[export_format]

    with TemporaryDirectory() as temp_dir:
        output_path = (
            Path(temp_dir)
            / f"research_export{config['extension']}"
        )

        config["exporter"](records, output_path)
        file_bytes = output_path.read_bytes()

    return file_bytes
