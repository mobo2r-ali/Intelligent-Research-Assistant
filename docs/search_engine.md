# Search Engine Documentation

## 1. Overview

The search engine collects research results from five independent sources:

- GitHub
- Wikipedia
- OpenAlex
- arXiv
- Crossref

It validates queries, normalizes results, calculates lexical relevance scores,
removes duplicate URLs, and ranks the final results.

## 2. Usage

```python
from src.search.search_engine import search_all

results = search_all(
    query="Python Machine Learning",
    max_results_per_source=5
)

print("Total results:", results["total_results"])

for item in results["all_results"]:
    print(item["title"])
    print(item["url"])
    print(item["relevance_score"])
```

## 3. Parameters

| Parameter | Description | Default |
|---|---|---|
| query | Research search query | Required |
| max_results_per_source | Maximum results requested from each source | 5 |

Queries must be strings containing at least two characters after whitespace normalization.

## 4. Result Structure

The search function returns a dictionary containing:

| Field | Description |
|---|---|
| query | Normalized search query |
| total_results | Number of unique results |
| source_results | Normalized results grouped by source |
| source_errors | Errors reported by failed sources |
| all_results | Deduplicated and ranked results |
| validation_error | Query validation error, or None |

Each normalized result contains:

- id
- title
- url
- domain
- snippet
- source
- retrieved_at
- metadata
- title_score
- snippet_score
- relevance_score

## 5. Relevance Scoring

The current relevance algorithm uses lexical token overlap.

When a snippet is available:

- Title score weight: 60%
- Snippet score weight: 40%

When no snippet is available, the title score is used directly.

Scores range from 0.0 to 1.0.

This is a baseline lexical scoring method, not semantic similarity.

## 6. Duplicate Removal

Results are deduplicated using normalized URLs.

The current implementation lowercases URLs and removes trailing slashes.

It does not yet detect all DOI variants, tracking parameters, or near-duplicate titles.

## 7. Error Handling

Each search source is handled independently.

If one source fails, the remaining sources continue.

Errors are recorded in `source_errors`.

GitHub retries request failures up to three times.
Other sources currently make one attempt per search call.

If every source fails, the engine returns an empty result set and records the errors instead of crashing.

## 8. Testing

Run the automated test suite:

```bash
python -m pytest tests/test_search_engine.py -v
```

Run tests with coverage:

```bash
python -m pytest tests/test_search_engine.py \
    --cov=src.search.search_engine \
    --cov=src.search.result_processing \
    --cov-report=term-missing -v
```

The current test suite contains 19 passing tests.

`result_processing.py` has 100% test coverage.
The remaining uncovered lines in `search_engine.py` belong to its direct execution block.

## 9. Current Limitations

- Relevance scoring is lexical, not semantic.
- Duplicate detection is URL-based and relatively simple.
- Search results depend on external API availability and rate limits.
- Some sources may not provide snippets or abstracts.
- Search source coverage and returned metadata can vary.