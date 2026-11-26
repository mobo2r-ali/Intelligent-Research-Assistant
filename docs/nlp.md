# Natural Language Processing (NLP)

## Overview

The NLP module provides multilingual text processing capabilities for the Intelligent Research Assistant.

It supports English, Persian, German, and French for core text processing tasks.

## Features

**1. Tokenization**

- Word tokenization
- Sentence tokenization
- Multilingual text support
- Persian Zero-Width Non-Joiner (ZWNJ) preservation

**2. Stopword Removal**

Stopword removal uses language-specific resources:

|Language| Code| Resource|
|---|---|---|
English| en| NLTK
Persian| fa| StopwordsISO
German| de| NLTK
French| fr| NLTK

**3. Stemming and Lemmatization**

Language| Method
|---|---|
English| spaCy lemmatization
Persian| Original tokens are preserved
German| NLTK Snowball stemming
French| NLTK Snowball stemming

**4. N-gram Extraction**

Uses Scikit-learn's "CountVectorizer" to extract:

- Unigrams
- Bigrams
- Trigrams
- N-gram frequencies
- Document frequencies

**5. Keyword Extraction**

Uses TF-IDF to identify important words and phrases.

Features:

- Unigram and bigram extraction
- Configurable number of keywords
- Language-aware processing
- Persian tokenization with ZWNJ preservation
- Stable keyword ranking

**6. Named Entity Recognition (NER)**

Uses spaCy's "en_core_web_sm" model to extract English entities.

Supported entity categories depend on the spaCy model, including:

- PERSON
- ORG
- GPE
- DATE
- PRODUCT

Limitation: NER is currently enabled only for English. For Persian, German, and French, the pipeline returns an empty entity list.

**7. Text Statistics**

Calculates:

- Character count
- Word count
- Sentence count
- Unique word count
- Average word length

**8. NLP Pipeline**

The pipeline provides two main functions:

- "process_nlp_document()": Processes one document.
- "process_nlp_collection()": Processes multiple documents, groups them by language, and extracts keywords and entities.

The pipeline integrates language detection from the preprocessing module.

## Project Structure
```
src/nlp/
    __init__.py
    tokenizer.py
    stopwords.py
    normalizer.py
    ngrams.py
    keywords.py
    ner.py
    statistics.py
    pipeline.py
```
## Installation and Requirements

Install project dependencies:
```
pip install -r requirements.txt
```
Download the English spaCy model:
```
python -m spacy download en_core_web_sm
```
Download required NLTK resources:
```
import nltk

resources = [
    "punkt",
    "punkt_tab",
    "stopwords",
    "wordnet",
    "omw-1.4",
    "averaged_perceptron_tagger_eng",
]

for resource in resources:
    nltk.download(resource)
```
## Usage Examples

**Process a Single Document**
```
from src.nlp.pipeline import process_nlp_document

document = {
    "document_id": "doc-1",
    "text": "Artificial intelligence improves scientific research.",
    "language": "en"
}

result = process_nlp_document(document)

print(result)
```
**Process Multiple Documents**
```
from src.nlp.pipeline import process_nlp_collection

documents = [
    {
        "document_id": "doc-1",
        "text": "Artificial intelligence improves scientific research.",
        "language": "en"
    },
    {
        "document_id": "doc-2",
        "text": "هوش مصنوعی به تحلیل داده‌های علمی کمک می‌کند.",
        "language": "fa"
    }
]

results = process_nlp_collection(documents)

print(results["documents"])
print(results["keywords"])
print(results["entities"])
```
## Limitations and Considerations

- Language detection may be unreliable for very short texts. Providing an explicit language code is recommended when available.
- Persian stemming and lemmatization are not currently implemented.
- NER currently supports English only.
- Persian TF-IDF uses a custom tokenizer to preserve ZWNJ.
- The current N-gram implementation uses Scikit-learn's default tokenization and may not preserve Persian ZWNJ in the same way as the TF-IDF tokenizer.
- Entity recognition results depend on the underlying spaCy model and may contain classification errors.

## Testing

NLP functionality is covered by:
```
tests/test_nlp.py
```
Run NLP tests:
```
python -m pytest tests/test_nlp.py -v
```
Run NLP tests with coverage:
```
python -m pytest tests/test_nlp.py --cov=src.nlp --cov-report=term-missing -v
```
Run the complete project test suite:
```
python -m pytest -v
```
Latest validation results:

- NLP tests: 71 passed
- NLP code coverage: 90%
- Full project tests: 136 passed

## Status

The NLP module is implemented and tested. It is ready to be integrated into the next stages of the Intelligent Research Assistant project.