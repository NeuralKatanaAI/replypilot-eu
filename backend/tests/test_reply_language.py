"""Tests for Day 12 language-matched replies and tone settings."""

import pytest

from app.reply_language import (
    Language,
    ReplySettings,
    Tone,
    build_reply_instructions,
    detect_language,
    resolve_language,
    wrap_reply,
)


def test_detects_german_and_english():
    assert detect_language(
        "Wo ist meine Bestellung? Vielen Dank für die Hilfe."
    ) is Language.GERMAN
    assert detect_language(
        "Where is my order? Thank you for the delivery update."
    ) is Language.ENGLISH
    assert detect_language("12345") is None


def test_resolve_prefers_ticket_then_detection_then_default():
    german = "Wo ist meine Bestellung, bitte?"
    assert resolve_language("en", german) is Language.ENGLISH
    assert resolve_language(None, german) is Language.GERMAN
    assert resolve_language(
        None, "", ReplySettings(default_language="de")
    ) is Language.GERMAN


def test_unsupported_ticket_language_falls_through():
    assert resolve_language("fr", "Where is my order please?") \
        is Language.ENGLISH


def test_settings_reject_unknown_tone():
    with pytest.raises(ValueError):
        ReplySettings(tone="sarcastic")


def test_instructions_pin_language_and_tone():
    text = build_reply_instructions(Language.GERMAN, Tone.FORMAL)
    assert "only in German" in text
    assert "formellen" in text


def test_wrap_reply_localises_greeting_and_closing():
    german = wrap_reply(
        "Ihre Bestellung ist unterwegs.", Language.GERMAN, Tone.FORMAL,
        customer_name="Frau Müller", sign_off_name="Support-Team",
    )
    assert german.startswith("Guten Tag Frau Müller,")
    assert german.endswith("Mit freundlichen Grüßen,\nSupport-Team")

    english = wrap_reply("Your parcel is on its way.", Language.ENGLISH)
    assert english.startswith("Hello,")
    assert english.endswith("Best regards")
