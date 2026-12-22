"""ReplyPilot EU — FastAPI entry point (Day 2 scaffold).

Nothing auto-sends: drafts are created for human approval (Week 2 workflow).
"""

from fastapi import FastAPI

from app.seed import DEMO_COMPANY, SEED_TICKETS

app = FastAPI(title="ReplyPilot EU", version="0.2.0")


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/tickets")
def list_tickets() -> dict:
    """Seed inbox for the demo company until the DB layer lands."""
    tickets = [
        {"id": i + 1, **{k: t[k] for k in ("subject", "customer_email", "language", "status")}}
        for i, t in enumerate(SEED_TICKETS)
    ]
    return {"company": DEMO_COMPANY, "count": len(tickets), "tickets": tickets}
