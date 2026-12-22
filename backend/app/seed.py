"""Seed inbox for the demo company.

Fictional German e-commerce store ("Nordwind Wohnen") with 10 sample
tickets — 5 English, 5 German — covering shipping, returns, invoices,
damaged items and address changes. Grows to 30 later in Week 1.
"""

DEMO_COMPANY = {
    "name": "Nordwind Wohnen GmbH",
    "sector": "e-commerce (home goods)",
    "languages": ["de", "en"],
}

SEED_TICKETS = [
    {"subject": "Where is my order #NW-1042?", "customer_email": "anna@example.com",
     "language": "en", "status": "new",
     "body": "Hi, I ordered a desk lamp last Monday and tracking has not moved since Wednesday. Can you check?"},
    {"subject": "Return of the linen curtains", "customer_email": "ben@example.com",
     "language": "en", "status": "new",
     "body": "The curtains are the wrong shade. How do I return them and who pays for shipping?"},
    {"subject": "Invoice for VAT reclaim", "customer_email": "clara@example.com",
     "language": "en", "status": "new",
     "body": "Could you send a VAT invoice for order #NW-0987 for my company records?"},
    {"subject": "Chair arrived damaged", "customer_email": "david@example.com",
     "language": "en", "status": "new",
     "body": "One leg of the oak chair is cracked. Photo attached. Replacement or refund?"},
    {"subject": "Change delivery address", "customer_email": "emma@example.com",
     "language": "en", "status": "new",
     "body": "I moved house yesterday — can order #NW-1051 go to my new address instead?"},
    {"subject": "Wo bleibt meine Bestellung #NW-1043?", "customer_email": "fritz@example.de",
     "language": "de", "status": "new",
     "body": "Hallo, meine Bestellung sollte am Freitag ankommen, ist aber noch nicht da. Können Sie nachsehen?"},
    {"subject": "Retoure: Wolldecke", "customer_email": "greta@example.de",
     "language": "de", "status": "new",
     "body": "Die Wolldecke gefällt mir farblich nicht. Wie funktioniert die Rücksendung?"},
    {"subject": "Rechnung mit ausgewiesener MwSt.", "customer_email": "hans@example.de",
     "language": "de", "status": "new",
     "body": "Bitte senden Sie mir eine Rechnung mit ausgewiesener Mehrwertsteuer zu Bestellung #NW-0990."},
    {"subject": "Regal beschädigt angekommen", "customer_email": "ina@example.de",
     "language": "de", "status": "new",
     "body": "Eine Seitenwand des Regals hat einen Riss. Wie geht es jetzt weiter?"},
    {"subject": "Lieferadresse ändern", "customer_email": "jonas@example.de",
     "language": "de", "status": "new",
     "body": "Kann ich die Lieferadresse für Bestellung #NW-1052 noch ändern? Ich bin umgezogen."},
]
