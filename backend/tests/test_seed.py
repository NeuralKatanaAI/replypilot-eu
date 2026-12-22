"""Seed data sanity: the demo inbox must stay bilingual and complete."""

from app.seed import SEED_TICKETS


def test_seed_has_ten_tickets_split_en_de():
    assert len(SEED_TICKETS) == 10
    assert sum(t["language"] == "en" for t in SEED_TICKETS) == 5
    assert sum(t["language"] == "de" for t in SEED_TICKETS) == 5


def test_every_seed_ticket_has_subject_and_body():
    for ticket in SEED_TICKETS:
        assert ticket["subject"].strip()
        assert ticket["body"].strip()
        assert ticket["status"] == "new"
