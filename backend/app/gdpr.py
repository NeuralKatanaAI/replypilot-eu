"""
GDPR controls for ReplyPilot EU (Day 11).

Three data-subject operations, all keyed by the customer's email address
(the identifier stored on Ticket):

- export_customer_data: everything held about one customer, as plain
  JSON-serialisable dicts (GDPR Art. 15 access / Art. 20 portability).
- delete_customer_data: erase that customer's tickets, messages, drafts
  and the audit entries tied to those tickets (Art. 17 erasure).
- purge_expired: retention job — delete tickets (and their messages,
  drafts and audit entries) older than the configured retention window,
  so personal data is not kept longer than necessary (Art. 5(1)(e)).

Deletion is explicit row-by-row because the models define no cascade;
the counts returned make each run auditable by the caller.
"""

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import AuditLog, Draft, Message, Ticket

DEFAULT_RETENTION_DAYS = 365


@dataclass(frozen=True)
class RetentionPolicy:
    """How long ticket data may be kept before the purge job removes it."""

    retention_days: int = DEFAULT_RETENTION_DAYS

    def __post_init__(self) -> None:
        if self.retention_days <= 0:
            raise ValueError("retention_days must be positive")

    def cutoff(self, now: datetime | None = None) -> datetime:
        now = now or datetime.now(timezone.utc)
        return now - timedelta(days=self.retention_days)


def _tickets_for(session: Session, customer_email: str) -> list[Ticket]:
    return list(
        session.scalars(
            select(Ticket)
            .where(Ticket.customer_email == customer_email)
            .order_by(Ticket.id)
        )
    )


def export_customer_data(session: Session, customer_email: str) -> dict:
    """Return all data held about one customer (empty lists if none)."""
    tickets = []
    for ticket in _tickets_for(session, customer_email):
        tickets.append(
            {
                "id": ticket.id,
                "subject": ticket.subject,
                "customer_email": ticket.customer_email,
                "language": ticket.language,
                "topic": ticket.topic,
                "urgency": ticket.urgency,
                "status": ticket.status,
                "created_at": ticket.created_at.isoformat(),
                "messages": [
                    {
                        "id": m.id,
                        "direction": m.direction,
                        "body": m.body,
                        "created_at": m.created_at.isoformat(),
                    }
                    for m in sorted(ticket.messages, key=lambda m: m.id)
                ],
                "drafts": [
                    {
                        "id": d.id,
                        "body": d.body,
                        "citations": d.citations,
                        "model": d.model,
                        "status": d.status,
                        "created_at": d.created_at.isoformat(),
                    }
                    for d in sorted(ticket.drafts, key=lambda d: d.id)
                ],
            }
        )
    return {"customer_email": customer_email, "tickets": tickets}


def _delete_tickets(session: Session, tickets: list[Ticket]) -> dict:
    counts = {"tickets": 0, "messages": 0, "drafts": 0, "audit_logs": 0}
    for ticket in tickets:
        for model, key in (
            (Message, "messages"),
            (Draft, "drafts"),
            (AuditLog, "audit_logs"),
        ):
            rows = list(
                session.scalars(select(model).where(model.ticket_id == ticket.id))
            )
            for row in rows:
                session.delete(row)
            counts[key] += len(rows)
        session.delete(ticket)
        counts["tickets"] += 1
    session.flush()
    return counts


def delete_customer_data(session: Session, customer_email: str) -> dict:
    """Erase everything held about one customer; return deletion counts."""
    return _delete_tickets(session, _tickets_for(session, customer_email))


def purge_expired(
    session: Session,
    policy: RetentionPolicy | None = None,
    now: datetime | None = None,
) -> dict:
    """Retention job: delete tickets created before the policy cutoff."""
    policy = policy or RetentionPolicy()
    expired = list(
        session.scalars(
            select(Ticket)
            .where(Ticket.created_at < policy.cutoff(now))
            .order_by(Ticket.id)
        )
    )
    return _delete_tickets(session, expired)
