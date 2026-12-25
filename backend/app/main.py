"""ReplyPilot EU — FastAPI entry point.

Nothing auto-sends: drafts are created for human approval (Week 2 workflow).
Day 3 adds triage: every ticket in the inbox carries topic, urgency and
detected language from ``app.triage``. Day 4 adds the knowledge base:
policy docs are chunked, embedded and searchable with their source, so
Day 5's drafts can cite them. Day 5 adds cited RAG drafts: grounded in
retrieved policy chunks, or an honest escalation when retrieval is weak.
"""

from dataclasses import asdict

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from app.draft import generate_draft
from app.seed import DEMO_COMPANY, SEED_TICKETS
from app.seed_kb import seeded_knowledge_base
from app.triage import classify

app = FastAPI(title="ReplyPilot EU", version="0.5.0")

# Seeded with the demo company's policies; POST /kb/ingest adds more.
knowledge_base = seeded_knowledge_base()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/tickets")
def list_tickets() -> dict:
    """Seed inbox for the demo company, each ticket triaged on read."""
    tickets = []
    for i, t in enumerate(SEED_TICKETS):
        triage = classify(t["subject"], t["body"])
        tickets.append(
            {
                "id": i + 1,
                **{k: t[k] for k in ("subject", "customer_email", "status")},
                "language": triage.language,
                "topic": triage.topic,
                "urgency": triage.urgency,
            }
        )
    return {"company": DEMO_COMPANY, "count": len(tickets), "tickets": tickets}


class TriageRequest(BaseModel):
    subject: str
    body: str


@app.post("/triage")
def triage_ticket(request: TriageRequest) -> dict:
    """Classify a single inbound message: topic, urgency, language, evidence."""
    return asdict(classify(request.subject, request.body))


class IngestRequest(BaseModel):
    title: str
    language: str = "en"  # "en" | "de"
    text: str


@app.post("/kb/ingest")
def ingest_document(request: IngestRequest) -> dict:
    """Chunk + embed a policy document into the knowledge base."""
    chunks = knowledge_base.ingest(request.title, request.language, request.text)
    return {"source": request.title, "chunks": chunks}


@app.get("/kb/search")
def search_knowledge_base(q: str, k: int = 3) -> dict:
    """Top-k policy chunks for a query, each with source and score."""
    return {"query": q, "results": knowledge_base.search(q, k=k)}


@app.post("/tickets/{ticket_id}/draft")
def draft_reply(ticket_id: int) -> dict:
    """Cited draft reply for a seed ticket; never auto-sends.

    Triage detects the language, KB search retrieves policy chunks, and
    ``generate_draft`` either grounds the reply in them with citations
    or escalates with ``grounded: false``. Stateless for now; storing
    drafts and approval states is Day 8.
    """
    if not 1 <= ticket_id <= len(SEED_TICKETS):
        raise HTTPException(status_code=404, detail="ticket not found")
    ticket = SEED_TICKETS[ticket_id - 1]
    triage = classify(ticket["subject"], ticket["body"])
    text = f"{ticket['subject']}\n{ticket['body']}"
    draft = generate_draft(text, triage.language, knowledge_base.search(text, k=5))
    return {"ticket_id": ticket_id, "topic": triage.topic, **asdict(draft)}
