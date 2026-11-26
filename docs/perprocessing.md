# Data Cleaning and Preprocessing

## Overview

The preprocessing module transforms raw research data collected from
different sources into a consistent, clean, and structured format.

It prepares search results and scraped webpage content for subsequent
NLP, machine learning, filtering, and database operations.

## Features

- Standardized research record creation
- Missing value handling
- Text field normalization
- Date and timezone normalization
- Language detection
- URL normalization
- Duplicate record detection
- Batch preprocessing
- Retention of the most complete duplicate record

## Project Structure

```text
src/
└── preprocessing/
    ├── __init__.py
    ├── record.py
    ├── cleaner.py
    ├── date_utils.py
    ├── language.py
    ├── deduplicator.py
    └── pipeline.py
```

## Standard Record Schema

Each research record contains the following fields:

| Field | Description |
|---|---|
| record_id | Unique record identifier |
| title | Research title |
| url | Original URL |
| domain | Website domain |
| source | Data source |
| content_type | Type of content |
| snippet | Short description |
| content | Extracted main content |
| author | Author name |
| published_date | Publication date |
| retrieved_at | Retrieval timestamp |
| language | Detected language |
| relevance_score | Search relevance score |
| metadata | Additional source metadata |

## Modules

### 1. record.py

Creates standardized records from raw search and scraping results.

Main function:

- `create_standard_record(data)`

It also determines the content type based on the source.

### 2. cleaner.py

Handles missing values and normalizes record fields.

Main functions:

- `is_missing(value)`
- `handle_missing_values(record)`

Features:

- Converts missing text values to empty strings.
- Strips unnecessary whitespace.
- Normalizes date fields.
- Converts valid relevance scores to floats.
- Rejects invalid and infinite relevance scores.
- Validates metadata.

### 3. date_utils.py

Provides date and timezone normalization.

Main function:

- `normalize_datetime(value)`

All valid dates are converted to timezone-aware UTC datetime objects.

Naive datetime values are assumed to be UTC.

### 4. language.py

Detects the language of research content.

Main functions:

- `detect_language(text, min_chars=20)`
- `add_language_detection(record)`

Uses the `langdetect` library.

Language detection is deterministic through a fixed random seed.

Supported examples include:

- English: `en`
- Persian: `fa`
- German: `de`
- French: `fr`

### 5. deduplicator.py

Normalizes URLs and identifies duplicate records.

Main functions:

- `normalize_url(url)`
- `remove_duplicate_records(records)`

Tracking parameters such as `utm_source`, `fbclid`, and `gclid`
are removed during URL normalization.

When duplicate records are found, the most complete record is retained.

Source identifiers are scoped by source to avoid accidental
cross-source deduplication.

### 6. pipeline.py

Combines preprocessing operations into reusable pipelines.

Main functions:

- `preprocess_record(raw_data)`
- `preprocess_records(raw_records)`

The single-record pipeline performs:

1. Standard record creation
2. Missing value handling
3. Date and score normalization
4. Language detection

The batch pipeline additionally removes duplicate records.

## Usage

### Single Record

```python
from src.preprocessing import preprocess_record

raw_data = {
    "title": "Machine Learning with Python",
    "url": "https://github.com/example/ml-project",
    "source": "github",
    "snippet": "A Python machine learning repository.",
    "relevance_score": "0.95"
}

result = preprocess_record(raw_data)

print(result)
```

### Multiple Records

```python
from src.preprocessing import preprocess_records

raw_records = [
    {
        "title": "Machine Learning",
        "url": "https://example.com/ml",
        "source": "web"
    },
    {
        "title": "Deep Learning",
        "url": "https://example.org/deep-learning",
        "source": "arxiv"
    }
]

results = preprocess_records(raw_records)

print(f"Processed records: {len(results)}")
```

## Dependencies

- pandas
- langdetect

## Testing

Run preprocessing tests:

```bash
python -m pytest tests/test_preprocessing.py -v
```

Run preprocessing coverage:

```bash
python -m pytest tests/test_preprocessing.py \
    --cov=src.preprocessing \
    --cov-report=term-missing
```

Run the complete project test suite:

```bash
python -m pytest -v
```

## Test Results

- Preprocessing tests: 30 passed
- Total project tests: 65 passed
- Preprocessing code coverage: 87%

## Status

Stage 3 — Data Cleaning and Preprocessing: Completed.

The module is ready to support the next stages of the
Intelligent Research Assistant project.