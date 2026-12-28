"""Day 8: human approval workflow.

ReplyPilot never auto-sends. A ticket moves through explicit states and
only a human approval can move a drafted reply to ``approved``; sending
is a separate, deliberate step from ``approved``.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum


class TicketState(str, Enum):
    NEW = "new"
    DRAFTED = "drafted"
    APPROVED = "approved"
    SENT = "sent"
    REJECTED = "rejected"
    ESCALATED = "escalated"


# Allowed transitions. Note there is deliberately no NEW -> SENT or
# DRAFTED -> SENT edge: nothing reaches a customer without approval.
ALLOWED: dict[TicketState, set[TicketState]] = {
    TicketState.NEW: {TicketState.DRAFTED, TicketState.ESCALATED},
    TicketState.DRAFTED: {
        TicketState.APPROVED,
        TicketState.REJECTED,
        TicketState.ESCALATED,
    },
    TicketState.APPROVED: {TicketState.SENT, TicketState.DRAFTED},
    TicketState.REJECTED: {TicketState.DRAFTED, TicketState.ESCALATED},
    TicketState.ESCALATED: {TicketState.DRAFTED},
    TicketState.SENT: set(),
}


class InvalidTransition(ValueError):
    pass


@dataclass
class Transition:
    from_state: TicketState
    to_state: TicketState
    actor: str
    at: datetime


@dataclass
class ApprovalWorkflow:
    state: TicketState = TicketState.NEW
    history: list[Transition] = field(default_factory=list)

    def can(self, to_state: TicketState) -> bool:
        return to_state in ALLOWED[self.state]

    def move(self, to_state: TicketState, actor: str) -> TicketState:
        if not self.can(to_state):
            raise InvalidTransition(
                f"{self.state.value} -> {to_state.value} is not allowed; "
                "a human must approve a draft before it can be sent"
            )
        self.history.append(
            Transition(self.state, to_state, actor, datetime.now(timezone.utc))
        )
        self.state = to_state
        return self.state

    def draft_ready(self, actor: str = "ai") -> TicketState:
        return self.move(TicketState.DRAFTED, actor)

    def approve(self, actor: str) -> TicketState:
        return self.move(TicketState.APPROVED, actor)

    def reject(self, actor: str) -> TicketState:
        return self.move(TicketState.REJECTED, actor)

    def escalate(self, actor: str) -> TicketState:
        return self.move(TicketState.ESCALATED, actor)

    def send(self, actor: str) -> TicketState:
        return self.move(TicketState.SENT, actor)
