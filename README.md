# SOCGPT — Enterprise AI Security Copilot

A full-stack security operations platform that ingests raw security logs
(Windows Event Logs, Sysmon, CloudTrail, Azure Activity Logs, and more),
automatically detects threats, maps findings to MITRE ATT&CK, enriches
them with live threat intelligence, and — starting in Phase 6 — lets an
analyst ask an LLM to explain what happened and what to do about it.

Think of it as a scaled-down, from-scratch combination of a SIEM
(Splunk/Sentinel), an EDR console (CrowdStrike), and an AI analyst
assistant, built end-to-end to understand every layer of how those tools
actually work.

**Status: Phases 1–5 complete and tested. Phase 6 (LLM Integration) is next.**

---

## Progress

| Phase | What it adds | Status |
|---|---|---|
| 1 | Foundation — auth, roles, dashboard shell | ✅ Done |
| 2 | Log ingestion — 7 formats, background parsing | ✅ Done |
| 3 | Threat detection — rule engine, alerts | ✅ Done |
| 4 | MITRE ATT&CK mapping + coverage view | ✅ Done |
| 5 | Threat intelligence — VirusTotal/AbuseIPDB/Shodan/OTX | ✅ Done |
| 6 | LLM integration — natural-language alert explanations | 🚧 In progress |
| 7 | RAG over security knowledge bases (MITRE, NIST, CIS, OWASP docs) | 📋 Planned |
| 8 | Conversation memory (follow-up questions on an alert) | 📋 Planned |
| 9 | Automated incident report generation (PDF/Word export) | 📋 Planned |
| 10 | Multi-agent pipeline (analyst → MITRE → CVE → writer → remediation) | 📋 Planned |
| 11 | Deployment — Docker, CI/CD, Azure, custom domain | 📋 Planned |
| 12 | Polish — dark theme refinement, notifications, final UI pass | 📋 Planned |

---

## What's actually built (Phases 1–5)

**Auth & platform**
- JWT-based auth with three roles (`admin`, `manager`, `analyst`)
- A dashboard that reflects real numbers, not mock data — log events
  ingested, open alerts by severity, recent alerts feed

**Log ingestion**
- Upload Windows EVTX, Sysmon (EVTX), CSV, JSON, plain text/syslog, AWS
  CloudTrail, and Azure Activity Log files
- Background parsing normalizes every format onto the same fields
  (timestamp, hostname, user, IP, process, command line, event ID)
- Live status polling in the UI (queued → processing → completed/failed)

**Threat detection**
- A rule engine (`app/detection/`) evaluates every newly-ingested event:
  brute-force logons (5+ failed logins, same host/user, 10-minute window),
  obfuscated PowerShell, known credential-dumping tool signatures (e.g.
  Mimikatz), cleared audit logs, suspicious service installs
- Alerts are their own concept — severity, status (open/acknowledged/
  resolved), linked back to the exact events that triggered them
- Duplicate suppression: an already-open alert for the same rule+host+user
  won't re-fire, but a resolved one can recur

**MITRE ATT&CK mapping**
- Every alert is tagged with a real technique ID, name, and tactic —
  verified against attack.mitre.org, not guessed (several rules map to a
  specific sub-technique, e.g. Mimikatz detection → T1003.001 *LSASS
  Memory*, not just the parent T1003)
- A dedicated **ATT&CK Coverage** page groups techniques by tactic and
  shows real alert counts per technique, including techniques that are
  covered but haven't fired yet

**Threat intelligence**
- On-demand IP enrichment from four real providers: VirusTotal,
  AbuseIPDB, Shodan, AlienVault OTX — click "Look up" on any alert's
  source IP
- Results are cached in Redis (24h TTL) so the same IP isn't re-queried
  against tight free-tier rate limits
- Providers without an API key configured show up honestly as "not
  configured" instead of silently disappearing

---

## Architecture

```
                    React + TypeScript (Vite, Tailwind)
                                │
                       FastAPI backend (JWT auth)
                                │
        ┌───────────────────────┼───────────────────────┐
        │                       │                        │
   PostgreSQL              Redis (cache)         External threat intel
 (users, uploads,        (IP enrichment          (VirusTotal, AbuseIPDB,
  events, alerts)          24h cache)              Shodan, OTX)
        │
        │
  ┌─────┴──────┐
  │            │
Parsers    Detection engine → MITRE ATT&CK mapping
(EVTX, CSV,   (rule-based)
 JSON, TXT,
 CloudTrail,
 Azure)
```

---

## Tech stack

**Frontend** — React, TypeScript, Vite, Tailwind CSS, Recharts, React Router, Axios
**Backend** — Python, FastAPI, SQLAlchemy, Pydantic, JWT (python-jose), bcrypt (passlib)
**Data** — PostgreSQL, Redis
**Log parsing** — python-evtx (real Windows Event Log binary parsing), custom CSV/JSON/syslog parsers
**Threat intel** — VirusTotal, AbuseIPDB, Shodan, AlienVault OTX (via httpx)
**Deployment (Phase 11)** — Docker, Docker Compose, GitHub Actions, Azure

---

## Quick start

```bash
cd SOCGPT
cp backend/.env.example backend/.env    # set SECRET_KEY: openssl rand -hex 32
docker compose up --build
```

Open `http://localhost:5173`, sign up, and you're in. Threat intel
providers work with zero setup (they show "not configured" until you add
a free API key — see `backend/.env.example`).

Full manual (non-Docker) setup, a step-by-step walkthrough of every
feature, and the complete list of known simplifications are in
[`SETUP.md`](./SETUP.md).

---

## Testing approach

Every phase was integration-tested with a real FastAPI TestClient against
a real database before being handed off — not just "it imports without
errors." Some specific things this caught:

- A real Windows attack-sample `.evtx` file (from a public forensics
  sample repository) was parsed end-to-end to catch binary-format bugs a
  synthetic test file never would have — this is how an EVTX timestamp
  format bug and a UUID cross-session handling bug were actually found.
- CloudTrail's nested `userIdentity` object wasn't being unpacked
  correctly on first pass — caught by testing against a realistic
  CloudTrail JSON shape, not an idealized one.
- MITRE ATT&CK technique IDs were checked against attack.mitre.org rather
  than trusted from memory.
- Threat intel provider response parsing was verified against each
  provider's official documented schema (VirusTotal, AbuseIPDB, Shodan,
  OTX all have different, undocumented-until-you-read-carefully response
  shapes); the Redis caching layer was verified against a real local
  Redis instance, confirming a second lookup for the same IP is actually
  served from cache and doesn't re-hit the (rate-limited) provider.

---

## Known simplifications

Worth reading before demoing this to anyone — see the full list with
context in [`SETUP.md`](./SETUP.md#known-simplifications). Highlights:

- Self-service signup currently allows picking `admin` — fine solo, needs
  an invite-only flow for real multi-user use.
- No DB migrations yet (`Base.metadata.create_all`); Alembic is a
  straightforward next step once the schema stabilizes.
- Background job processing is in-process (FastAPI `BackgroundTasks`),
  not a durable queue — Redis is already in place for an RQ/Celery upgrade
  if this ever needs to survive a process restart mid-job.
- Five detection rules is a real, extensible engine — not a production
  SIEM's-worth of coverage.

---

## What's next — Phase 6: LLM Integration

The first AI layer. The plan:

- An "Explain this alert" action on the alert detail view that sends the
  alert + its matched events to an LLM (OpenAI/Azure OpenAI) and gets back
  a structured response: plain-language explanation of what happened, a
  risk assessment, and concrete remediation steps (e.g. "5 failed logons
  targeting an Administrator account in 2 minutes → likely brute force →
  enable MFA, block the source IP, force a password reset")
- The MITRE technique and threat intel data already on the alert get
  passed into the prompt as context, so the model isn't reasoning from the
  raw log alone
- This sets up Phase 7 (RAG over MITRE/NIST/CIS/OWASP docs), which is what
  turns these explanations from "plausible-sounding" into "grounded in an
  actual source," and Phase 8 (conversation memory), which lets an analyst
  ask follow-up questions about a specific alert

---

## Resume line

> Built an AI-augmented security operations platform (FastAPI, React,
> PostgreSQL, Redis) that ingests multi-format security logs, detects
> threats via a custom rule engine, automatically maps findings to MITRE
> ATT&CK, and enriches alerts with live threat intelligence from
> VirusTotal/AbuseIPDB/Shodan/OTX — with an LLM-powered analyst assistant
> layer in progress.
