# ReplyPilot EU
GDPR-first, multilingual AI customer-service copilot for European SMEs.
## Problem
Small European businesses drown in repetitive support email/chat, but generic AI chatbots create GDPR and EU AI Act risk: no citations, no human approval, no audit trail.
## Solution
- Triages incoming email/chat
- Drafts RAG replies with citations for human approval before sending
- AI disclosure + one-click human escalation (EU AI Act Article 50)
- Audit logs, retention controls, EU data hosting
- English + German first, then Dutch/French/Spanish
## Stack
Python, FastAPI, Postgres + pgvector, React, Docker, LangGraph
## 21-Day Build Plan
Week 1: scaffold, demo inbox, triage, knowledge-base ingestion, cited RAG drafts, inbox UI
Week 2: human approval, disclosure/escalation, audit log, GDPR retention/export/delete, German+English, guardrails
Week 3: eval dataset + runner, CI, cost/latency dashboard, landing page, demo
## Status
Day 1 (21 Dec 2026): project plan + README. Building in public, one commit a day.
