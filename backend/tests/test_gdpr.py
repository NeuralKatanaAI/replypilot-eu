"""Tests for the Day 11 GDPR controls (export, erasure, retention purge)."""

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.gdpr import (
    RetentionPolicy,
    delete_customer_data,
    export_customer_data,
    purge_expired,
)
from app.models import AuditLog, Base, Draft, Message, Ticket

NOW = datetime(2026, 12, 31, tzinfo=timezone.utc)


@pytest.fixture()
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


def _ticket(session, email, created_at, subject="Where is my parcel?"):
    ticket = Ticket(
        subject=subject, customer_email=email, created_at=created_at,
        updated_at=created_at,
    )
    session.add(ticket)
    session.flush()
    session.add_all(
        [
            Message(ticket_id=ticket.id, direction="inbound",
                    body="Hello", created_at=created_at),
            Draft(ticket_id=ticket.id, body="Draft reply",
                  created_at=created_at),
            AuditLog(ticket_id=ticket.id, actor="ai", action="draft_created",
                     created_at=created_at),
        ]
    )
    session.flush()
    return ticket


def test_export_returns_only_that_customer(session):
    _ticket(session, "anna@example.de", NOW)
    _ticket(session, "bob@example.com", NOW)
    data = export_customer_data(session, "anna@example.de")
    assert data["customer_email"] == "anna@example.de"
    assert len(data["tickets"]) == 1
    assert data["tickets"][0]["messages"][0]["body"] == "Hello"
    assert data["tickets"][0]["drafts"][0]["body"] == "Draft reply"
    assert export_customer_data(session, "nobody@example.com")["tickets"] == []


def test_delete_erases_customer_and_children(session):
    _ticket(session, "anna@example.de", NOW)
    _ticket(session, "bob@example.com", NOW)
    counts = delete_customer_data(session, "anna@example.de")
    assert counts == {"tickets": 1, "messages": 1, "drafts": 1,
                      "audit_logs": 1}
    assert export_customer_data(session, "anna@example.de")["tickets"] == []
    assert len(export_customer_data(session, "bob@example.com")["tickets"]) == 1


def test_purge_expired_respects_retention_window(session):
    _ticket(session, "old@example.de", NOW - timedelta(days=400),
            subject="Ancient ticket")
    _ticket(session, "new@example.de", NOW - timedelta(days=10))
    counts = purge_expired(session, RetentionPolicy(retention_days=365),
                           now=NOW)
    assert counts["tickets"] == 1
    assert export_customer_data(session, "old@example.de")["tickets"] == []
    assert len(export_customer_data(session, "new@example.de")["tickets"]) == 1


def test_retention_policy_rejects_non_positive_window():
    with pytest.raises(ValueError):
        RetentionPolicy(retention_days=0)
