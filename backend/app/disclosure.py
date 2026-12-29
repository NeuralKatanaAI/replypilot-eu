"""Day 9: AI disclosure + "talk to a human" escalation.

EU AI Act Article 50 transparency: a customer must be told, in plain
language and in their own language, when a reply was drafted with AI
assistance, and must always have a clear path to a human. This module
provides:

- ``disclosure_banner(language)`` -- the short banner shown with a draft
  or sent reply, in English or German.
- ``with_disclosure(reply, language)`` -- append the disclosure footer
  to a reply exactly once (idempotent, so re-approving a draft never
  stacks footers).
- ``wants_human(text)`` -- detect an explicit request for a human in
  EN/DE customer messages, so the workflow can escalate immediately
  (``TicketState.ESCALATED`` in ``workflow.py``) instead of drafting
  another AI reply at someone who has asked not to receive one.
"""
from __future__ import annotations

import re

SUPPORTED_LANGUAGES = ("en", "de")

_BANNERS = {
    "en": (
        "This reply was drafted with AI assistance and reviewed by a "
        "member of our team before sending. Reply \"human\" at any time "
        "to talk to a person instead."
    ),
    "de": (
        "Diese Antwort wurde mit KI-Unterstutzung erstellt und vor dem "
        "Versand von einem Mitglied unseres Teams gepruft. Antworten "
        "Sie jederzeit mit \"Mensch\", um stattdessen mit einer Person "
        "zu sprechen."
    ),
}

# Explicit human-escalation requests. Deliberately narrow: we escalate
# on a clear ask, not on the word "human" appearing in passing.
_HUMAN_REQUEST_PATTERNS = (
    r"\btalk to (a |an )?(human|person|agent|someone real)\b",
    r"\bspeak (to|with) (a |an )?(human|person|agent)\b",
    r"\breal (human|person)\b",
    r"^\s*human\s*$",
    r"\bmit einem menschen sprechen\b",
    r"\bmit einer person sprechen\b",
    r"\bechter mensch\b",
    r"^\s*mensch\s*$",
    r"\bkundenservice\b.*\b(bitte|anrufen)\b",
)

_COMPILED = tuple(
    re.compile(pattern, re.IGNORECASE | re.MULTILINE)
    for pattern in _HUMAN_REQUEST_PATTERNS
)


def _normalise(language: str) -> str:
    lang = (language or "en").strip().lower()[:2]
    return lang if lang in SUPPORTED_LANGUAGES else "en"


def disclosure_banner(language: str = "en") -> str:
    """Return the AI-disclosure banner in the customer's language."""
    return _BANNERS[_normalise(language)]


def with_disclosure(reply: str, language: str = "en") -> str:
    """Append the disclosure footer to ``reply`` exactly once."""
    banner = disclosure_banner(language)
    body = reply.rstrip()
    if banner in body:
        return body
    return f"{body}\n\n---\n{banner}"


def wants_human(text: str) -> bool:
    """True if the customer explicitly asked for a human (EN/DE)."""
    if not text or not text.strip():
        return False
    return any(pattern.search(text) for pattern in _COMPILED)
