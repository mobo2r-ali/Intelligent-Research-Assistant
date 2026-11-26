from .record import create_standard_record
from .cleaner import handle_missing_values
from .language import add_language_detection
from .deduplicator import remove_duplicate_records


def preprocess_record(raw_data: dict) -> dict:
    """
    Run the complete preprocessing pipeline for one record.

    Steps:
    1. Create a standard record.
    2. Handle missing values.
    3. Normalize fields.
    4. Detect language.
    """
    record = create_standard_record(raw_data)
    record = handle_missing_values(record)
    record = add_language_detection(record)

    return record


def preprocess_records(raw_records: list) -> list:
    """
    Preprocess multiple records and remove duplicates.
    """
    if not isinstance(raw_records, list):
        raise TypeError("Input must be a list.")

    processed_records = [
        preprocess_record(record)
        for record in raw_records
    ]

    return remove_duplicate_records(processed_records)
