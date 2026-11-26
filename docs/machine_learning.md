# Machine Learning and Semantic Search

This module provides machine learning and information retrieval
capabilities for the Intelligent Research Assistant.

## Features

- TF-IDF text vectorization
- Document keyword extraction
- Cosine similarity
- Lexical document retrieval
- Multilingual semantic embeddings
- Semantic document retrieval
- Text classification
- Ranking evaluation metrics

## Modules

| Module | Responsibility |
|---|---|
| vectorizer.py | TF-IDF vectorization and keyword extraction |
| similarity.py | Cosine similarity and lexical retrieval |
| semantic_search.py | Multilingual embeddings and semantic search |
| classifier.py | Text classification with Logistic Regression |
| ranking.py | Information retrieval evaluation metrics |

## TF-IDF Usage

```python
from src.ml import (
    fit_tfidf,
    create_tfidf_vectorizer,
    extract_document_keywords,
)

documents = [
    "Artificial intelligence improves research.",
    "Machine learning analyzes scientific data.",
]

vectorizer, matrix = fit_tfidf(
    documents,
    create_tfidf_vectorizer(),
)

keywords = extract_document_keywords(
    matrix,
    vectorizer,
    top_n=5,
)

print(keywords)
```

## Lexical Search

```python
from src.ml import search_tfidf

results = search_tfidf(
    query="artificial intelligence",
    vectorizer=vectorizer,
    document_matrix=matrix,
    document_ids=["DOC-001", "DOC-002"],
    top_k=5,
)

print(results)
```

## Semantic Search

The default model is:

`sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`

The model supports multilingual semantic representations.

```python
from src.ml import semantic_search

results = semantic_search(
    query="How does machine learning help research?",
    documents=documents,
    document_ids=["DOC-001", "DOC-002"],
    top_k=5,
)

print(results)
```

The model is loaded lazily when semantic search is first requested.
Its weights are downloaded from Hugging Face when they are not
already available locally.

For repeated searches, pass a previously loaded model through
the `model` argument to avoid loading it repeatedly.

## Text Classification

```python
from src.ml import train_classifier, predict_documents

training_documents = [
    "Artificial intelligence automates decisions.",
    "Machine learning trains predictive models.",
    "Natural language processing analyzes text.",
    "Data visualization presents statistical results.",
]

labels = ["AI", "ML", "NLP", "DS"]

model = train_classifier(
    training_documents,
    labels,
)

predictions = predict_documents(
    model,
    ["Deep learning recognizes complex patterns."],
    include_probabilities=True,
)

print(predictions)
```

For reliable production classification, use a sufficiently
large and representative labeled dataset.

## Ranking Evaluation

Available metrics:

- Precision@K
- Recall@K
- Mean Reciprocal Rank
- Normalized Discounted Cumulative Gain

```python
from src.ml import (
    precision_at_k,
    recall_at_k,
    reciprocal_rank,
    ndcg_at_k,
)

relevances = [2, 2, 1, 0, 0]

print(precision_at_k(relevances, 3))
print(recall_at_k(relevances, 3))
print(reciprocal_rank(relevances))
print(ndcg_at_k(relevances, 3))
```

Relevance scores are expected to be non-negative.
Scores greater than zero are considered relevant by Precision,
Recall, and MRR. NDCG uses graded relevance.

## Dependencies

- NumPy
- Pandas
- SciPy
- Scikit-learn
- Sentence Transformers
- PyTorch

Install dependencies using:

```bash
pip install -r requirements.txt
```

## Testing

Run ML-specific tests:

```bash
python -m pytest -v tests/test_ml.py
```

Run the complete test suite:

```bash
python -m pytest -v
```

## Limitations

- TF-IDF relies on lexical overlap and may miss semantic relationships.
- Semantic similarity scores are not calibrated probabilities.
- The selected multilingual model should be evaluated on representative
  Persian, English, and other supported-language datasets.
- The current classification dataset is small and partly synthetic.
- Ranking evaluation depends on manually assigned relevance judgments.
- Model weights are not stored in the Git repository.