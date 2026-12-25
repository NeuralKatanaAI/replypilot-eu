"""RAG draft replies with citations (Day 5).

Day 4 finds the policy; this module turns retrieved chunks into a draft
a human can approve. Generation sits behind the ``generate_draft``
interface: tonight's fallback is extractive — the body is composed only
from retrieved chunk text, so it cannot invent a policy. A hosted LLM
(Gemini/Groq) can replace the composer later; the grounded-or-escalate
contract below stays the same. Nothing auto-sends.

Grounded-or-escalate: a draft is only ``grounded`` when a same-language
chunk clears both bars — cosine score at/above ``MIN_SCORE`` *and* at
least one shared content word with the ticket. The lexical bar matters
because the dev HashEmbedder can give an off-topic question ("Do you
sell bicycles?") a deceptively high cosine from hash collisions alone;
requiring real word overlap keeps that an honest "I don't know".
Weak retrieval returns the fallback body with zero citations, so a
colleague follows up instead of the copilot guessing.
"""

import re
from dataclasses import dataclass, field

MIN_SCORE = 0.08
# The extractive composer quotes the single best-matching policy;
# multi-source synthesis arrives with the LLM composer behind this
# same interface. One precise citation beats two fuzzy ones.
MAX_CITATIONS = 1

# Function words carry no policy signal; overlap is counted on the rest.
STOPWORDS = {
    # English
    "the", "a", "an", "i", "you", "we", "my", "your", "is", "are", "do",
    "does", "can", "could", "please", "how", "what", "when", "where",
    "have", "has", "to", "of", "for", "in", "on", "and", "or", "me",
    # German
    "die", "der", "das", "ich", "sie", "wir", "meine", "mein", "ist",
    "sind", "kann", "können", "bitte", "wie", "was", "wann", "wo",
    "habe", "haben", "zu", "von", "für", "in", "und", "oder", "eine",
    "einen", "einem", "mit", "nach", "bei",
}

TEMPLATES = {
    "en": {
        "greeting": "Hello,",
        "intro": "Thanks for your message. Based on our policy:",
        "closing": "Let us know if you need anything else.\nBest regards,\nSupport team",
        "fallback": (
            "Hello,\n\nThanks for your message. I don't have a confirmed "
            "answer for this yet — a colleague will follow up shortly.\n\n"
            "Best regards,\nSupport team"
        ),
    },
    "de": {
        "greeting": "Hallo,",
        "intro": "Vielen Dank für Ihre Nachricht. Laut unserer Regelung:",
        "closing": "Melden Sie sich gern, wenn Sie noch etwas brauchen.\nMit freundlichen Grüßen,\nIhr Support-Team",
        "fallback": (
            "Hallo,\n\nvielen Dank für Ihre Nachricht. Dazu habe ich noch "
            "keine bestätigte Antwort — ein Kollege meldet sich in Kürze "
            "bei Ihnen.\n\nMit freundlichen Grüßen,\nIhr Support-Team"
        ),
    },
}


@dataclass
class Citation:
    source: str
    language: str
    score: float


@dataclass
class Draft:
    body: str
    citations: list[Citation] = field(default_factory=list)
    grounded: bool = False
    language: str = "en"


def _content_tokens(text: str) -> set[str]:
    return {t for t in re.findall(r"\w+", text.lower()) if t not in STOPWORDS}


def _rank(ticket_text: str, language: str, chunks: list[dict]) -> list[dict]:
    """Same-language chunks clearing both bars, best evidence first."""
    ticket_tokens = _content_tokens(ticket_text)
    ranked = []
    for chunk in chunks:
        if chunk.get("language") != language:
            continue
        overlap = len(ticket_tokens & _content_tokens(chunk["text"]))
        if chunk.get("score", 0.0) >= MIN_SCORE and overlap >= 1:
            ranked.append({**chunk, "overlap": overlap})
    return sorted(ranked, key=lambda c: (c["overlap"], c["score"]), reverse=True)


def generate_draft(ticket_text: str, language: str, chunks: list[dict]) -> Draft:
    """Compose a cited draft from retrieved chunks, or escalate honestly.

    ``chunks`` are ``KnowledgeBase.search`` results (source, language,
    text, score). Every factual paragraph in a grounded body is chunk
    text verbatim and ends with its ``[Source]`` citation marker.
    """
    lang = language if language in TEMPLATES else "en"
    template = TEMPLATES[lang]
    evidence = _rank(ticket_text, lang, chunks)[:MAX_CITATIONS]
    if not evidence:
        return Draft(body=template["fallback"], grounded=False, language=lang)

    paragraphs = [f"{c['text'].strip()} [{c['source']}]" for c in evidence]
    body = "\n\n".join(
        [template["greeting"], template["intro"], *paragraphs, template["closing"]]
    )
    return Draft(
        body=body,
        citations=[
            Citation(source=c["source"], language=c["language"], score=c["score"])
            for c in evidence
        ],
        grounded=True,
        language=lang,
    )
