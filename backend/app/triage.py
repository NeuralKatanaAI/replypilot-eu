"""Triage classifier (Day 3): topic, urgency and language for a ticket.

Deterministic keyword rules for English + German, no LLM call: triage runs
on every inbound message, so it must be cheap, explainable and testable.
The matched keywords are returned as evidence so a human can see *why* a
ticket got its label — the audit story starts here too. An LLM classifier
can replace the rules later behind the same ``classify`` interface.
"""

import re
from dataclasses import dataclass, field

# topic -> keywords (EN + DE). Order matters: first topic with the most
# keyword hits wins, ties break towards the earlier topic in this dict.
TOPIC_KEYWORDS: dict[str, tuple[str, ...]] = {
    "damaged_item": (
        "damaged", "cracked", "broken", "defective", "beschädigt", "riss",
        "kaputt", "defekt",
    ),
    "returns": (
        "return", "refund", "send back", "retoure", "rücksendung",
        "zurücksenden", "erstattung",
    ),
    "invoice": (
        "invoice", "vat", "billing", "rechnung", "mehrwertsteuer", "mwst",
    ),
    "address_change": (
        "address", "moved house", "lieferadresse", "adresse ändern",
        "umgezogen",
    ),
    "shipping": (
        "order", "delivery", "tracking", "parcel", "bestellung",
        "lieferung", "versand", "paket", "ankommen",
    ),
}

URGENT_KEYWORDS = (
    "urgent", "immediately", "as soon as possible", "still not",
    "not arrived", "has not moved", "dringend", "sofort", "noch nicht da",
    "beschädigt", "damaged", "cracked",
)

# Stopword-ish markers that reliably separate German from English support
# mail; umlauts/ß are a strong German signal on their own.
GERMAN_MARKERS = (
    "meine", "mein", "ich", "und", "die", "der", "das", "nicht", "noch",
    "können", "bitte", "hallo", "bestellung", "lieferung", "rechnung",
)
ENGLISH_MARKERS = (
    "my", "the", "i", "and", "not", "please", "hello", "hi", "order",
    "delivery", "can you", "where is",
)


@dataclass
class TriageResult:
    topic: str  # shipping | returns | invoice | damaged_item | address_change | other
    urgency: str  # high | normal
    language: str  # en | de
    evidence: list[str] = field(default_factory=list)


def _hits(text: str, keywords: tuple[str, ...]) -> list[str]:
    return [
        kw
        for kw in keywords
        if re.search(rf"(?<!\w){re.escape(kw)}(?!\w)", text)
    ]


def detect_language(text: str) -> str:
    lowered = text.lower()
    german = len(_hits(lowered, GERMAN_MARKERS)) + (2 if re.search(r"[äöüß]", lowered) else 0)
    english = len(_hits(lowered, ENGLISH_MARKERS))
    return "de" if german > english else "en"


def classify(subject: str, body: str) -> TriageResult:
    """Classify one inbound ticket from its subject + body."""
    text = f"{subject}\n{body}".lower()

    topic, evidence, best = "other", [], 0
    for candidate, keywords in TOPIC_KEYWORDS.items():
        hits = _hits(text, keywords)
        if len(hits) > best:
            topic, evidence, best = candidate, hits, len(hits)

    urgent_hits = _hits(text, URGENT_KEYWORDS)
    return TriageResult(
        topic=topic,
        urgency="high" if urgent_hits else "normal",
        language=detect_language(text),
        evidence=evidence + [f"urgent:{kw}" for kw in urgent_hits],
    )
