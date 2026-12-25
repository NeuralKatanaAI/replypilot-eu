"""Day 5 tests: grounded drafts cite, weak retrieval escalates."""

from app.draft import generate_draft
from app.kb import KnowledgeBase
from app.seed_kb import seeded_knowledge_base


def draft_for(question: str, language: str, kb=None):
    kb = kb or seeded_knowledge_base()
    return generate_draft(question, language, kb.search(question, k=5))


def test_english_returns_question_is_grounded_and_cited():
    draft = draft_for("How long do I have to return an item?", "en")
    assert draft.grounded
    assert draft.citations[0].source == "Returns policy"
    assert "[Returns policy]" in draft.body
    assert "30 days" in draft.body  # the actual window from the seed doc


def test_german_returns_question_gets_german_draft():
    draft = draft_for("Wie lange habe ich Zeit für eine Rücksendung?", "de")
    assert draft.grounded
    assert draft.language == "de"
    assert draft.citations[0].source == "Retourenbedingungen"
    assert "30 Tagen" in draft.body
    assert "Vielen Dank" in draft.body


def test_off_topic_question_escalates_instead_of_guessing():
    draft = draft_for("Do you sell bicycles?", "en")
    assert not draft.grounded
    assert draft.citations == []
    assert "don't have a confirmed answer" in draft.body


def test_empty_knowledge_base_falls_back_without_crashing():
    draft = draft_for("How long do I have to return an item?", "en", kb=KnowledgeBase())
    assert not draft.grounded
    assert draft.citations == []


def test_german_fallback_is_in_german():
    draft = draft_for("Verkaufen Sie Fahrräder?", "de")
    assert not draft.grounded
    assert "keine bestätigte Antwort" in draft.body
