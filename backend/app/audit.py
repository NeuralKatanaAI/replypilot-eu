"""Day 10: audit log.

Every AI draft, human edit, approval, rejection, escalation and send is
recorded with a timestamp and actor, so a reviewer (or a GDPR / EU AI Act
auditor) can reconstruct exactly what happened to a ticket, in order.

Design choices:
- Append-only: entries are never edited or deleted through this API.
  Corrections are new entries, so history cannot be quietly rewritten.
- No message bodies are stored here -- only event type, actor, ticket id
  and small metadata. The audit trail proves *what happened* without
  becoming a second copy of customer data (data minimisation, GDPR
  Article 5). Retention/deletion of the underlying ticket is Day 11.
- Timestamps are timezone-aware UTC; display layers convert to local time.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class AuditEvent(str, Enum):
    DRAFT_CREATED = "draft_created"      # AI produced a draft
    DRAFT_EDITED = "draft_edited"        # human changed the draft text
    APPROVED = "approved"                # human approved for sending
    REJECTED = "rejected"                # human rejected the draft
    ESCALATED = "escalated"              # handed to a human / human requested
    SENT = "sent"                        # reply actually sent to customer
    DISCLOSURE_SHOWN = "disclosure_shown"  # AI-disclosure banner attached


@dataclass(frozen=True)
class AuditEntry:
    ticket_id: int
    event: AuditEvent
    actor: str  # "ai", or a human identifier such as "agent:subho"
    at: datetime
    detail: str = ""  # short, non-personal note, e.g. "language=de"

    def to_dict(self) -> dict:
        return {
            "ticket_id": self.ticket_id,
            "event": self.event.value,
            "actor": self.actor,
            "at": self.at.isoformat(),
            "detail": self.detail,
        }


@dataclass
class AuditLog:
    """In-memory append-only log; persistence swaps in behind this API."""

    _entries: list[AuditEntry] = field(default_factory=list)

    def record(
        self,
        ticket_id: int,
        event: AuditEvent,
        actor: str,
        detail: str = "",
        at: datetime | None = None,
    ) -> AuditEntry:
        if not actor.strip():
            raise ValueError("audit entries need an actor -- 'ai' or a human id")
        entry = AuditEntry(
            ticket_id=ticket_id,
            event=event,
            actor=actor.strip(),
            at=at or datetime.now(timezone.utc),
            detail=detail.strip(),
        )
        self._entries.append(entry)
        return entry

    # Convenience wrappers matching the workflow in workflow.py, so call
    # sites read like the story they are recording.
    def draft_created(self, ticket_id: int, detail: str = "") -> AuditEntry:
        return self.record(ticket_id, AuditEvent.DRAFT_CREATED, "ai", detail)

    def draft_edited(self, ticket_id: int, actor: str) -> AuditEntry:
        return self.record(ticket_id, AuditEvent.DRAFT_EDITED, actor)

    def approved(self, ticket_id: int, actor: str) -> AuditEntry:
        return self.record(ticket_id, AuditEvent.APPROVED, actor)

    def rejected(self, ticket_id: int, actor: str, detail: str = "") -> AuditEntry:
        return self.record(ticket_id, AuditEvent.REJECTED, actor, detail)

    def escalated(self, ticket_id: int, actor: str, detail: str = "") -> AuditEntry:
        return self.record(ticket_id, AuditEvent.ESCALATED, actor, detail)

    def sent(self, ticket_id: int, actor: str) -> AuditEntry:
        return self.record(ticket_id, AuditEvent.SENT, actor)

    def for_ticket(self, ticket_id: int) -> list[AuditEntry]:
        """Full history for one ticket, oldest first."""
        return [e for e in self._entries if e.ticket_id == ticket_id]

    def was_human_approved(self, ticket_id: int) -> bool:
        """True only if a human approved before any send -- the core
        'nothing auto-sends' claim, provable from the log alone."""
        approved_at = None
        for entry in self.for_ticket(ticket_id):
            if entry.event is AuditEvent.APPROVED and entry.actor != "ai":
                approved_at = entry.at
            if entry.event is AuditEvent.SENT:
                return approved_at is not None and approved_at <= entry.at
        return approved_at is not None
