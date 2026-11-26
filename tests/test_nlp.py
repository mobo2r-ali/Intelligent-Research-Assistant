import pytest
import pandas as pd

from src.nlp.tokenizer import (
    tokenize_words,
    tokenize_sentences,
    tokenize_text,
)
from src.nlp.stopwords import (
    get_stopwords,
    remove_stopwords,
)


# =========================
# Tokenization Tests
# =========================

@pytest.mark.parametrize(
    "text",
    [
        "Artificial intelligence improves research.",
        "پژوهشگران هوش مصنوعی را بررسی می‌کنند.",
        "Die künstliche Intelligenz ist wichtig.",
        "L'intelligence artificielle est importante.",
    ],
)
def test_tokenize_words_multilingual(text):
    tokens = tokenize_words(text)

    assert isinstance(tokens, list)
    assert len(tokens) > 0
    assert all(isinstance(token, str) for token in tokens)


def test_tokenize_words_empty():
    assert tokenize_words("") == []
    assert tokenize_words("   ") == []


def test_tokenize_words_invalid_type():
    with pytest.raises(TypeError):
        tokenize_words(None)


def test_tokenize_sentences():
    text = "First sentence. Second sentence."

    sentences = tokenize_sentences(text)

    assert len(sentences) == 2
    assert sentences[0] == "First sentence."
    assert sentences[1] == "Second sentence."


def test_tokenize_sentences_empty():
    assert tokenize_sentences("") == []


def test_tokenize_text():
    result = tokenize_text("Artificial intelligence is useful.")

    assert "words" in result
    assert "sentences" in result
    assert len(result["words"]) > 0
    assert len(result["sentences"]) == 1


# =========================
# Stopword Removal Tests
# =========================

@pytest.mark.parametrize(
    "language,text,expected",
    [
        (
            "en",
            "The researchers study artificial intelligence and science.",
            ["researchers", "study", "artificial", "intelligence", "science"],
        ),
        (
            "fa",
            "پژوهشگران از هوش مصنوعی برای تحلیل داده‌ها استفاده می‌کنند.",
            ["پژوهشگران", "هوش", "مصنوعی", "تحلیل", "داده‌ها", "می‌کنند"],
        ),
        (
            "de",
            "Die Forscher untersuchen künstliche Intelligenz und Wissenschaft.",
            ["Forscher", "untersuchen", "künstliche", "Intelligenz", "Wissenschaft"],
        ),
        (
            "fr",
            "Les chercheurs étudient l'intelligence artificielle et la science.",
            ["chercheurs", "étudient", "intelligence", "artificielle", "science"],
        ),
    ],
)
def test_remove_stopwords_multilingual(language, text, expected):
    assert remove_stopwords(text, language) == expected


def test_get_stopwords_supported_languages():
    for language in ["en", "fa", "de", "fr"]:
        words = get_stopwords(language)

        assert isinstance(words, set)
        assert len(words) > 0


def test_remove_stopwords_empty():
    assert remove_stopwords("", "en") == []


def test_remove_stopwords_invalid_type():
    with pytest.raises(TypeError):
        remove_stopwords(None, "en")


def test_remove_stopwords_unsupported_language():
    with pytest.raises(ValueError):
        remove_stopwords("Some text", "es")
from src.nlp.normalizer import normalize_tokens
from src.nlp.ngrams import (
    get_ngram_frequencies,
    get_ngram_statistics,
)


# =========================
# Normalization Tests
# =========================

@pytest.mark.parametrize(
    "language,tokens,expected",
    [
        (
            "en",
            ["researchers", "are", "studies", "running"],
            ["researcher", "be", "study", "run"],
        ),
        (
            "de",
            ["Forschung", "Wissenschaft", "Lernen"],
            ["forschung", "wissenschaft", "lern"],
        ),
        (
            "fr",
            ["recherche", "scientifique", "automatisation"],
            ["recherch", "scientif", "automatis"],
        ),
        (
            "fa",
            ["پژوهشگران", "هوش", "مصنوعی"],
            ["پژوهشگران", "هوش", "مصنوعی"],
        ),
    ],
)
def test_normalize_tokens_multilingual(language, tokens, expected):
    assert normalize_tokens(tokens, language) == expected


def test_normalize_tokens_empty():
    assert normalize_tokens([], "en") == []


def test_normalize_tokens_invalid_type():
    with pytest.raises(TypeError):
        normalize_tokens("research", "en")


def test_normalize_tokens_invalid_element():
    with pytest.raises(TypeError):
        normalize_tokens(["research", 123], "en")


def test_normalize_tokens_unsupported_language():
    with pytest.raises(ValueError):
        normalize_tokens(["research"], "es")


# =========================
# N-gram Tests
# =========================

SAMPLE_DOCUMENTS = [
    "Artificial intelligence improves machine learning systems.",
    "Machine learning is widely used in scientific research.",
    "Deep learning is an important area of artificial intelligence.",
    "Researchers use machine learning for scientific experiments.",
]


def test_get_ngram_frequencies_unigrams():
    result = get_ngram_frequencies(
        SAMPLE_DOCUMENTS,
        ngram_range=(1, 1),
        top_n=10,
    )

    assert not result.empty
    assert list(result.columns) == ["ngram", "frequency"]
    assert result.iloc[0]["frequency"] >= result.iloc[-1]["frequency"]


def test_get_ngram_frequencies_bigrams():
    result = get_ngram_frequencies(
        SAMPLE_DOCUMENTS,
        ngram_range=(2, 2),
        top_n=20,
    )

    assert "machine learning" in result["ngram"].values
    assert "artificial intelligence" in result["ngram"].values


def test_get_ngram_statistics():
    result = get_ngram_statistics(
        SAMPLE_DOCUMENTS,
        ngram_range=(2, 2),
    )

    machine_learning = result[
        result["ngram"] == "machine learning"
    ].iloc[0]

    assert machine_learning["total_frequency"] == 3
    assert machine_learning["document_frequency"] == 3


def test_get_ngram_frequencies_invalid_documents():
    with pytest.raises(TypeError):
        get_ngram_frequencies("not a list")


def test_get_ngram_frequencies_empty_documents():
    with pytest.raises(ValueError):
        get_ngram_frequencies([])


def test_get_ngram_frequencies_invalid_top_n():
    with pytest.raises(ValueError):
        get_ngram_frequencies(SAMPLE_DOCUMENTS, top_n=0)


def test_get_ngram_frequencies_invalid_range():
    with pytest.raises(ValueError):
        get_ngram_frequencies(
            SAMPLE_DOCUMENTS,
            ngram_range=(3, 1),
        )


def test_get_ngram_frequencies_invalid_document_type():
    with pytest.raises(TypeError):
        get_ngram_frequencies(
            ["valid document", 123]
        )
from src.nlp.keywords import extract_tfidf_keywords
from src.nlp.ner import extract_entities
from src.nlp.statistics import calculate_text_statistics
from src.nlp.pipeline import (
    process_nlp_document,
    process_nlp_collection,
    extract_document_entities,
)


# =========================
# TF-IDF Keyword Tests
# =========================

def test_extract_tfidf_keywords_basic():
    result = extract_tfidf_keywords(
        SAMPLE_DOCUMENTS,
        top_n=5
    )

    assert not result.empty
    assert list(result.columns) == [
        "document_id",
        "keyword",
        "tfidf_score",
    ]

    assert result["document_id"].nunique() > 0
    assert result["tfidf_score"].between(0, 1).all()


def test_extract_tfidf_keywords_document_ids():
    result = extract_tfidf_keywords(
        SAMPLE_DOCUMENTS,
        top_n=5
    )

    assert set(result["document_id"]).issubset(
        {1, 2, 3, 4}
    )


def test_extract_tfidf_keywords_bigrams():
    result = extract_tfidf_keywords(
        SAMPLE_DOCUMENTS,
        top_n=20
    )

    assert "machine learning" in result["keyword"].values


def test_extract_tfidf_keywords_persian_zwnj():
    documents = [
        "پژوهشگران داده‌های علمی را تحلیل می‌کنند.",
        "یادگیری ماشین به پیشرفت پژوهش کمک می‌کند.",
    ]

    result = extract_tfidf_keywords(
        documents,
        top_n=30,
        stop_words=None,
        ngram_range=(1, 2),
        language="fa",
    )

    keywords = set(result["keyword"])

    assert "داده\u200cهای" in keywords
    assert "می\u200cکنند" in keywords
    assert "می\u200cکند" in keywords

    assert "دادههای" not in keywords
    assert "میکنند" not in keywords
    assert "میکند" not in keywords


def test_extract_tfidf_keywords_english_compatibility():
    result = extract_tfidf_keywords(
        SAMPLE_DOCUMENTS,
        top_n=5,
        language="en",
    )

    assert not result.empty


def test_extract_tfidf_keywords_invalid_documents():
    with pytest.raises(TypeError):
        extract_tfidf_keywords("not a list")


def test_extract_tfidf_keywords_empty_documents():
    with pytest.raises(ValueError):
        extract_tfidf_keywords([])


def test_extract_tfidf_keywords_invalid_top_n():
    with pytest.raises(ValueError):
        extract_tfidf_keywords(
            SAMPLE_DOCUMENTS,
            top_n=0
        )


def test_extract_tfidf_keywords_invalid_language():
    with pytest.raises(ValueError):
        extract_tfidf_keywords(
            SAMPLE_DOCUMENTS,
            language="es"
        )


# =========================
# Named Entity Recognition Tests
# =========================

SAMPLE_NER_TEXT = """
Dr. John Smith works at Stanford University.
He collaborates with Google DeepMind on artificial intelligence research.
The project started in January 2024 in California.
Microsoft announced a research initiative in 2025.
"""


def test_extract_entities_basic():
    entities = extract_entities(
        SAMPLE_NER_TEXT,
        language="en",
        document_id="NER-001",
    )

    assert isinstance(entities, list)
    assert len(entities) > 0

    for entity in entities:
        assert set(entity.keys()) == {
            "document_id",
            "entity",
            "label",
            "description",
        }


def test_extract_entities_expected_entities():
    entities = extract_entities(
        SAMPLE_NER_TEXT,
        language="en",
        document_id="NER-002",
    )

    entity_names = {
        item["entity"] for item in entities
    }

    assert "John Smith" in entity_names
    assert "Stanford University" in entity_names
    assert "Microsoft" in entity_names


def test_extract_entities_document_id():
    entities = extract_entities(
        SAMPLE_NER_TEXT,
        document_id="NER-003",
    )

    assert all(
        item["document_id"] == "NER-003"
        for item in entities
    )


@pytest.mark.parametrize("language", ["fa", "de", "fr"])
def test_extract_entities_non_english(language):
    entities = extract_entities(
        "Some sample text for testing.",
        language=language,
    )

    assert entities == []


def test_extract_entities_empty_text():
    assert extract_entities("") == []


def test_extract_entities_invalid_text():
    with pytest.raises(TypeError):
        extract_entities(None)


def test_extract_entities_unsupported_language():
    with pytest.raises(ValueError):
        extract_entities(
            "Some text",
            language="es",
        )


# =========================
# Text Statistics Tests
# =========================

def test_calculate_text_statistics():
    text = (
        "Artificial intelligence improves research. "
        "Researchers analyze scientific data."
    )

    result = calculate_text_statistics(text)

    assert result["character_count"] == len(text)
    assert result["word_count"] == 8
    assert result["sentence_count"] == 2
    assert result["unique_word_count"] == 8
    assert result["average_word_length"] > 0


def test_calculate_text_statistics_empty():
    result = calculate_text_statistics("")

    assert result == {
        "character_count": 0,
        "word_count": 0,
        "sentence_count": 0,
        "unique_word_count": 0,
        "average_word_length": 0,
    }


def test_calculate_text_statistics_punctuation_only():
    result = calculate_text_statistics("... !!! ???")

    assert result["word_count"] == 0
    assert result["unique_word_count"] == 0
    assert result["average_word_length"] == 0


def test_calculate_text_statistics_invalid_type():
    with pytest.raises(TypeError):
        calculate_text_statistics(None)


# =========================
# NLP Pipeline Tests
# =========================

SAMPLE_NLP_DOCUMENT = {
    "document_id": "NLP-001",
    "language": "en",
    "text": (
        "Artificial intelligence improves scientific research. "
        "Researchers use machine learning to analyze complex data."
    ),
}


def test_process_nlp_document():
    result = process_nlp_document(
        SAMPLE_NLP_DOCUMENT
    )

    assert result["document_id"] == "NLP-001"
    assert result["language"] == "en"

    assert len(result["tokens"]) > 0
    assert len(result["filtered_tokens"]) > 0
    assert len(result["normalized_tokens"]) > 0

    assert "statistics" in result
    assert "entities" in result


def test_process_nlp_document_statistics():
    result = process_nlp_document(
        SAMPLE_NLP_DOCUMENT
    )

    statistics = result["statistics"]

    assert statistics["word_count"] > 0
    assert statistics["sentence_count"] == 2


def test_process_nlp_document_persian():
    document = {
        "document_id": "FA-501",
        "language": "fa",
        "text": (
            "پژوهشگران هوش مصنوعی را بررسی می‌کنند. "
            "یادگیری ماشین به پیشرفت پژوهش کمک می‌کند."
        ),
    }

    result = process_nlp_document(document)

    assert result["language"] == "fa"
    assert len(result["tokens"]) > 0
    assert len(result["normalized_tokens"]) > 0


def test_extract_document_entities():
    document = {
        "document_id": "NER-PIPELINE",
        "language": "en",
        "text": SAMPLE_NER_TEXT,
    }

    entities = extract_document_entities(document)

    assert isinstance(entities, list)
    assert len(entities) > 0


def test_process_nlp_document_invalid_type():
    with pytest.raises(TypeError):
        process_nlp_document("invalid document")


def test_process_nlp_document_missing_text():
    with pytest.raises(ValueError):
        process_nlp_document({
            "document_id": "INVALID-001"
        })


def test_process_nlp_document_empty_text():
    with pytest.raises(ValueError):
        process_nlp_document({
            "document_id": "INVALID-002",
            "text": "",
            "language": "en",
        })


def test_process_nlp_document_unsupported_language():
    with pytest.raises(ValueError):
        process_nlp_document({
            "document_id": "INVALID-003",
            "text": "Some research text.",
            "language": "es",
        })


# =========================
# NLP Collection Tests
# =========================

SAMPLE_NLP_COLLECTION = [
    {
        "document_id": "EN-101","language": "en",
        "text": (
            "Artificial intelligence improves research. "
            "Researchers use machine learning."
        ),
    },
    {
        "document_id": "EN-102",
        "language": "en",
        "text": (
            "Machine learning helps researchers analyze data. "
            "Artificial intelligence supports science."
        ),
    },
    {
        "document_id": "FA-201",
        "language": "fa",
        "text": (
            "پژوهشگران داده‌های علمی را تحلیل می‌کنند. "
            "یادگیری ماشین به پیشرفت پژوهش کمک می‌کند."
        ),
    },
]


def test_process_nlp_collection():
    result = process_nlp_collection(
        SAMPLE_NLP_COLLECTION,
        top_n=10,
    )

    assert len(result["documents"]) == 3
    assert not result["keywords"].empty

    assert set(result["keywords"]["document_id"]).issubset(
        {"EN-101", "EN-102", "FA-201"}
    )


def test_process_nlp_collection_language_groups():
    result = process_nlp_collection(
        SAMPLE_NLP_COLLECTION,
        top_n=10,
    )

    languages = set(result["keywords"]["language"])

    assert "en" in languages
    assert "fa" in languages


def test_process_nlp_collection_persian_zwnj():
    result = process_nlp_collection(
        SAMPLE_NLP_COLLECTION,
        top_n=30,
    )

    persian_keywords = set(
        result["keywords"].loc[
            result["keywords"]["language"] == "fa",
            "keyword",
        ]
    )

    assert "داده\u200cهای" in persian_keywords
    assert "می\u200cکنند" in persian_keywords
    assert "می\u200cکند" in persian_keywords


def test_process_nlp_collection_entities():
    collection = [
        {
            "document_id": "ENTITY-001",
            "language": "en",
            "text": SAMPLE_NER_TEXT,
        },
        {
            "document_id": "ENTITY-002",
            "language": "fa",
            "text": "پژوهشگران هوش مصنوعی را بررسی می‌کنند.",
        },
    ]

    result = process_nlp_collection(
        collection,
        top_n=10,
    )

    assert isinstance(result["entities"], pd.DataFrame)
    assert "document_id" in result["entities"].columns
    assert "entity" in result["entities"].columns


def test_process_nlp_collection_invalid_type():
    with pytest.raises(TypeError):
        process_nlp_collection("invalid collection")


def test_process_nlp_collection_empty():
    with pytest.raises(ValueError):
        process_nlp_collection([])


def test_process_nlp_collection_duplicate_ids():
    documents = [
        {
            "document_id": "DUP-001",
            "language": "en",
            "text": "Artificial intelligence improves research.",
        },
        {
            "document_id": "DUP-001",
            "language": "en",
            "text": "Machine learning supports research.",
        },
    ]

    with pytest.raises(ValueError):
        process_nlp_collection(documents)


def test_process_nlp_collection_invalid_top_n():
    with pytest.raises(ValueError):
        process_nlp_collection(
            SAMPLE_NLP_COLLECTION,
            top_n=0,
        )
