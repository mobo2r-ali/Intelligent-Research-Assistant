# Filtering and Advanced Search

This module provides filtering, sorting, and text-search utilities
for research records.

## Features

- Publication date filtering
- Source filtering
- Language filtering
- Content type filtering
- Category filtering
- Minimum relevance score filtering
- Combined filtering
- Sorting by relevance score or publication date
- Case-insensitive text search
- Partial text matching
- Persian and multilingual text search

## Module Structure

```text
src/filtering/
    __init__.py
    filters.py
    sorting.py
    text_search.py
```

## Usage

### Import functions

```python
from src.filtering import (
    filter_by_date,
    filter_by_source,
    filter_by_language,
    filter_by_content_type,
    filter_by_category,
    filter_by_relevance,
    filter_records,
    sort_records,
    search_records,
)
```

### Filter by publication date

```python
results = filter_by_date(
    records,
    start_date="2024-01-01",
    end_date="2025-12-31",
)
```

### Filter by source

```python
results = filter_by_source(
    records,
    sources=["arxiv", "crossref"],
)
```

### Filter by language

```python
results = filter_by_language(records, languages=["en", "fa"])
```

### Filter by content type and category

```python
results = filter_by_content_type(
    records,
    content_types=["research_paper"],
)

results = filter_by_category(records, categories=["ML", "AI"])
```

### Filter by relevance

```python
results = filter_by_relevance(records, min_score=0.80)
```

Scores must be numeric values between 0 and 1.

### Combine multiple filters

```python
results = filter_records(
    records,
    start_date="2024-01-01",
    sources=["arxiv"],
    languages=["en"],
    categories=["ML"],
    min_score=0.80,
)
```

All specified conditions are applied together.

### Sort records

Sort by relevance:

```python
results = sort_records(
    records,
    sort_by="relevance",
    descending=True,
)
```

Sort by publication date:

```python
results = sort_records(
    records,
    sort_by="date",
    descending=True,
)
```

Missing or invalid sort values are placed at the end.

### Search text

```python
results = search_records(
    records,
    query="machine learning",
)
```

By default, search is performed in the title, snippet, and content
fields. Search is case-insensitive and supports partial matching.

Search selected fields:

```python
results = search_records(
    records,
    query="research",
    fields=["title"],
)
```

## Validation and Behavior

- Input records must be provided as a list of dictionaries.
- Invalid date boundaries raise `ValueError`.
- Invalid relevance thresholds raise `ValueError` or `TypeError`.
- Missing publication dates are excluded when date filtering is active.
- Missing relevance scores are excluded when relevance filtering is active.
- Missing sort values are always placed at the end.
- Empty text queries return an empty list.
- Empty field selections return an empty list.
- Original records are not modified.

## Dependencies

- pandas

## Run Tests

```bash
python -m pytest -v tests/test_filtering.py
```