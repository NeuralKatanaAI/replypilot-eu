"""Triage rules: every seed ticket must land in a sensible bucket."""

from app.seed import SEED_TICKETS
from app.triage import classify, detect_language

EXPECTED_TOPICS = [
    "shipping",        # Where is my order #NW-1042?
    "returns",         # Return of the linen curtains
    "invoice",         # Invoice for VAT reclaim
    "damaged_item",    # Chair arrived damaged
    "address_change",  # Change delivery address
    "shipping",        # Wo bleibt meine Bestellung #NW-1043?
    "returns",         # Retoure: Wolldecke
    "invoice",         # Rechnung mit ausgewiesener MwSt.
    "damaged_item",    # Regal beschädigt angekommen
    "address_change",  # Lieferadresse ändern
]


def test_seed_tickets_classify_to_expected_topics():
    for ticket, expected in zip(SEED_TICKETS, EXPECTED_TOPICS):
        result = classify(ticket["subject"], ticket["body"])
        assert result.topic == expected, ticket["subject"]
        assert result.evidence, ticket["subject"]


def test_language_detection_matches_seed_labels():
    for ticket in SEED_TICKETS:
        result = classify(ticket["subject"], ticket["body"])
        assert result.language == ticket["language"], ticket["subject"]


def test_damaged_and_missing_orders_are_high_urgency():
    damaged = classify("Chair arrived damaged", "One leg is cracked.")
    assert damaged.urgency == "high"
    missing = classify("Wo bleibt meine Bestellung?", "Sie ist noch nicht da.")
    assert missing.urgency == "high"
    calm = classify("Invoice please", "Could you send the invoice?")
    assert calm.urgency == "normal"


def test_unknown_ticket_falls_back_to_other():
    result = classify("Hello", "Just saying thanks for the great service!")
    assert result.topic == "other"
    assert detect_language("Vielen Dank für Ihre Hilfe") == "de"
