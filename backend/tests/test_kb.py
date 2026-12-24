"""KB ingestion: chunking keeps policies retrievable in EN and DE."""

from app.kb import KnowledgeBase, chunk_text
from app.seed_kb import seeded_knowledge_base


def test_empty_document_produces_no_chunks():
    assert chunk_text("") == []
    assert chunk_text("   \n\n  ") == []


def test_short_document_is_one_chunk():
    assert chunk_text("Returns are free within 30 days.") == [
        "Returns are free within 30 days."
    ]


def test_long_document_chunks_with_overlap():
    text = "\n\n".join(f"Paragraph {i} " + "policy wording " * 20 for i in range(6))
    chunks = chunk_text(text, max_chars=400, overlap=50)
    assert len(chunks) > 1
    assert all(len(chunk) <= 450 for chunk in chunks)
    # Overlap: the tail of one chunk reappears at the head of the next.
    assert chunks[0][-30:] in chunks[1]


def test_german_umlauts_survive_chunking():
    text = "Die Rücksendung ist kostenlos. Größe und Maße stehen auf dem Label."
    assert chunk_text(text) == [text]


def test_search_surfaces_returns_policy_in_both_languages():
    kb = seeded_knowledge_base()
    english = kb.search("How long do I have to return an item for a refund?")
    assert english[0]["source"] == "Returns policy"
    german = kb.search("Wie lange habe ich Zeit für eine Rücksendung und Erstattung?")
    assert german[0]["source"] == "Retourenbedingungen"
    assert german[0]["language"] == "de"


def test_ingest_returns_chunk_count_and_search_respects_k():
    kb = KnowledgeBase()
    count = kb.ingest("Shipping policy", "en", "Delivery takes 2-3 business days.")
    assert count == 1
    assert len(kb.search("delivery", k=1)) == 1
    assert KnowledgeBase().search("anything") == []
