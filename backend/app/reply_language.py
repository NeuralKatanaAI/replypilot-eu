"""Language-matched reply generation settings for ReplyPilot EU (Day 12).

German and English are the launch languages. A draft must answer the
customer in their own language, in the tone the company configured:

- ``detect_language``: lightweight stopword/umlaut heuristic used when a
  ticket carries no stored language (triage normally sets one).
- ``resolve_language``: explicit ticket language wins, then detection,
  then the company default; unsupported codes fall through safely.
- ``build_reply_instructions``: the prompt fragment handed to the LLM so
  the generated draft matches language and tone.
- ``wrap_reply``: deterministic localised greeting/closing around a
  draft body, so sign-off wording never depends on the model.
"""

import re
from dataclasses import dataclass
from enum import Enum


class Language(str, Enum):
    ENGLISH = "en"
    GERMAN = "de"


class Tone(str, Enum):
    FORMAL = "formal"
    FRIENDLY = "friendly"
    CONCISE = "concise"


@dataclass(frozen=True)
class ReplySettings:
    """Company-level defaults for generated replies."""

    default_language: Language = Language.ENGLISH
    tone: Tone = Tone.FRIENDLY

    def __post_init__(self) -> None:
        # Accept plain strings from config/JSON, reject anything else.
        object.__setattr__(self, "default_language",
                           Language(self.default_language))
        object.__setattr__(self, "tone", Tone(self.tone))


_GERMAN_WORDS = {
    "und", "die", "der", "das", "ich", "nicht", "meine", "mein",
    "bestellung", "lieferung", "vielen", "dank", "bitte", "wann",
    "wo", "ist", "haben", "sie", "mit", "für", "von", "den", "ein",
    "eine", "noch", "schon", "leider", "frage", "rechnung",
}
_ENGLISH_WORDS = {
    "the", "and", "my", "order", "delivery", "please", "thank",
    "thanks", "where", "when", "is", "have", "with", "for", "from",
    "a", "an", "still", "question", "invoice", "hello", "hi",
}


def detect_language(text: str) -> Language | None:
    """Return the likely language of ``text``, or None if unclear."""
    words = re.findall(r"[a-zäöüß]+", text.lower())
    if not words:
        return None
    german = sum(w in _GERMAN_WORDS for w in words)
    english = sum(w in _ENGLISH_WORDS for w in words)
    if any(c in text for c in "äöüÄÖÜß"):
        german += 2
    if german == english:
        return None
    return Language.GERMAN if german > english else Language.ENGLISH


def resolve_language(
    ticket_language: str | None = None,
    customer_text: str = "",
    settings: ReplySettings | None = None,
) -> Language:
    """Pick the reply language: ticket > detection > company default."""
    settings = settings or ReplySettings()
    if ticket_language:
        try:
            return Language(ticket_language.lower()[:2])
        except ValueError:
            pass  # unsupported stored code: fall through, never crash
    return detect_language(customer_text) or settings.default_language


_TONE_GUIDANCE = {
    (Language.ENGLISH, Tone.FORMAL):
        "Use a formal, professional tone and complete sentences.",
    (Language.ENGLISH, Tone.FRIENDLY):
        "Use a warm, friendly tone; contractions are fine.",
    (Language.ENGLISH, Tone.CONCISE):
        "Be brief and direct; short sentences, no filler.",
    (Language.GERMAN, Tone.FORMAL):
        "Verwenden Sie einen formellen, professionellen Ton und die "
        "Anredeform 'Sie'.",
    (Language.GERMAN, Tone.FRIENDLY):
        "Verwenden Sie einen freundlichen, warmen Ton und die "
        "Anredeform 'Sie'.",
    (Language.GERMAN, Tone.CONCISE):
        "Antworten Sie kurz und direkt, ohne Füllwörter, in der "
        "Anredeform 'Sie'.",
}


def build_reply_instructions(
    language: Language, tone: Tone = Tone.FRIENDLY
) -> str:
    """Prompt fragment pinning the draft to one language and tone."""
    language, tone = Language(language), Tone(tone)
    name = "German" if language is Language.GERMAN else "English"
    return (
        f"Write the reply only in {name}, matching the customer's "
        f"language. {_TONE_GUIDANCE[(language, tone)]} "
        "Keep any citations from the knowledge base unchanged."
    )


_GREETINGS = {
    (Language.ENGLISH, Tone.FORMAL): ("Dear {name},", "Dear customer,"),
    (Language.ENGLISH, Tone.FRIENDLY): ("Hi {name},", "Hello,"),
    (Language.ENGLISH, Tone.CONCISE): ("Hi {name},", "Hello,"),
    (Language.GERMAN, Tone.FORMAL):
        ("Guten Tag {name},", "Sehr geehrte Damen und Herren,"),
    (Language.GERMAN, Tone.FRIENDLY): ("Hallo {name},", "Hallo,"),
    (Language.GERMAN, Tone.CONCISE): ("Hallo {name},", "Hallo,"),
}

_CLOSINGS = {
    (Language.ENGLISH, Tone.FORMAL): "Kind regards",
    (Language.ENGLISH, Tone.FRIENDLY): "Best regards",
    (Language.ENGLISH, Tone.CONCISE): "Regards",
    (Language.GERMAN, Tone.FORMAL): "Mit freundlichen Grüßen",
    (Language.GERMAN, Tone.FRIENDLY): "Viele Grüße",
    (Language.GERMAN, Tone.CONCISE): "Grüße",
}


def wrap_reply(
    body: str,
    language: Language,
    tone: Tone = Tone.FRIENDLY,
    customer_name: str | None = None,
    sign_off_name: str | None = None,
) -> str:
    """Add the localised greeting and closing around a draft body."""
    language, tone = Language(language), Tone(tone)
    named, unnamed = _GREETINGS[(language, tone)]
    greeting = named.format(name=customer_name) if customer_name else unnamed
    closing = _CLOSINGS[(language, tone)]
    parts = [greeting, body.strip(), closing]
    if sign_off_name:
        parts[-1] = f"{closing},\n{sign_off_name}"
    return "\n\n".join(parts)
