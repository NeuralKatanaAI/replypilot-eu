"""ReplyPilot EU — FastAPI entry point.

Nothing auto-sends: drafts are created for human approval (Week 2 workflow).
Day 3 adds triage: every ticket in the inbox carries topic, urgency and
detected language from ``app.triage``.
"""

from dataclasses import asdict

from fastapi import FastAPI
from pydantic import BaseModel

from app.seed import DEMO_COMPANY, SEED_TICKETS
from app.triage import classify

app = FastAPI(title="ReplyPilot EU", version="0.3.0")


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
