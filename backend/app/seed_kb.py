"""Seed knowledge base: fictional German store policies (Day 4).

Short and realistic beats long and lorem. Returns exist in English and
German so a query in either language surfaces the returns policy first —
the demo moment Day 5's cited drafts build on.
"""

from app.kb import KnowledgeBase

SEED_DOCS: list[dict] = [
    {
        "title": "Returns policy",
        "language": "en",
        "text": (
            "You can return any item within 30 days of delivery for a full "
            "refund. Items must be unused and in their original packaging. "
            "To start a return, reply to your order confirmation email and "
            "we will send a prepaid return label. Refunds are issued to the "
            "original payment method within 5 business days of the returned "
            "item arriving at our warehouse."
        ),
    },
    {
        "title": "Retourenbedingungen",
        "language": "de",
        "text": (
            "Sie können jeden Artikel innerhalb von 30 Tagen nach der "
            "Lieferung zurücksenden und erhalten eine vollständige "
            "Erstattung. Die Rücksendung ist für Sie kostenlos: Wir senden "
            "Ihnen ein vorfrankiertes Retourenlabel per E-Mail. Die "
            "Erstattung erfolgt innerhalb von 5 Werktagen nach Eingang der "
            "Rücksendung auf die ursprüngliche Zahlungsmethode."
        ),
    },
    {
        "title": "Shipping policy",
        "language": "en",
        "text": (
            "Orders placed before 14:00 CET ship the same business day. "
            "Standard delivery within Germany takes 2-3 business days; "
            "delivery to Austria and the Netherlands takes 3-5 business "
            "days. Every parcel includes tracking, emailed as soon as the "
            "order leaves our warehouse."
        ),
    },
    {
        "title": "Garantiebedingungen",
        "language": "de",
        "text": (
            "Alle Möbel haben eine Garantie von 2 Jahren ab Kaufdatum. "
            "Die Garantie deckt Material- und Verarbeitungsfehler ab, "
            "nicht jedoch Schäden durch unsachgemäße Nutzung. Für einen "
            "Garantiefall senden Sie uns bitte Fotos des Schadens und Ihre "
            "Bestellnummer."
        ),
    },
    {
        "title": "Invoice and VAT",
        "language": "en",
        "text": (
            "A VAT invoice is attached to every shipping confirmation "
            "email. Business customers in the EU can provide a valid VAT "
            "ID at checkout for reverse-charge invoicing without German "
            "VAT. To correct an invoice, reply within 14 days with the "
            "details that should change."
        ),
    },
]


def seeded_knowledge_base() -> KnowledgeBase:
    kb = KnowledgeBase()
    for doc in SEED_DOCS:
        kb.ingest(doc["title"], doc["language"], doc["text"])
    return kb
