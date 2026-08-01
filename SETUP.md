# SOCGPT — Setup & Walkthrough

Detailed setup instructions, a full feature walkthrough, and the complete
list of known simplifications. See the main [`README.md`](./README.md)
for the project overview and phase roadmap.

---

## 1. Project layout

```
SOCGPT/
├── backend/           FastAPI app
│   ├── app/
│   │   ├── main.py         entry point, CORS, router registration
│   │   ├── config.py       env-based settings
│   │   ├── database.py     SQLAlchemy engine/session
│   │   ├── models.py       User, LogUpload, LogEvent, Alert + enums
│   │   ├── schemas.py      Pydantic request/response shapes
│   │   ├── security.py     password hashing + JWT
│   │   ├── dependencies.py get_current_user, require_role
│   │   ├── cache.py        Redis wrapper (fail-soft if Redis is down)
│   │   ├── seed.py         CLI script to create the first admin
│   │   ├── parsers/        one module per log format
│   │   │   ├── base.py         shared ParsedEvent type + field normalization
│   │   │   ├── csv_parser.py
│   │   │   ├── json_parser.py   generic JSON, CloudTrail, Azure shapes
│   │   │   ├── txt_parser.py    syslog-style plain text
│   │   │   ├── evtx_parser.py   real Windows Event Log / Sysmon binary parsing
│   │   │   └── registry.py      maps LogType -> parser, extension auto-detect
│   │   ├── detection/      the rule engine
│   │   │   ├── base.py          shared DetectionResult type
│   │   │   ├── pattern_rules.py single-event rules (encoded PS, credential dumping, etc.)
│   │   │   ├── aggregate_rules.py cross-event correlation (brute force)
│   │   │   ├── mitre.py          static rule -> MITRE ATT&CK technique mapping
│   │   │   └── engine.py        runs rules, persists Alerts, dedupes, tags MITRE
│   │   ├── threat_intel/   external IP enrichment
│   │   │   ├── base.py          shared ProviderResult type
│   │   │   ├── virustotal.py, abuseipdb.py, shodan.py, otx.py
│   │   │   └── engine.py        runs all 4, Redis-caches the combined result
│   │   └── routers/
│   │       ├── auth.py
│   │       ├── dashboard.py
│   │       ├── logs.py     upload, list, detail, events, delete
│   │       ├── alerts.py   list, detail, status update
│   │       ├── mitre.py    ATT&CK coverage view
│   │       └── threat_intel.py  on-demand IP lookup
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/          React + TypeScript + Tailwind (Vite)
│   ├── src/
│   │   ├── api/client.ts       axios instance, attaches JWT
│   │   ├── context/AuthContext.tsx
│   │   ├── components/         Sidebar, StatCard, ProtectedRoute,
│   │   │                       FileDropzone, UploadStatusBadge, EventsTable,
│   │   │                       SeverityBadge, MitreBadge, ThreatIntelPanel
│   │   ├── pages/               Login, Signup, Dashboard, Logs, Alerts,
│   │   │                       MitreCoverage
│   │   └── App.tsx, main.tsx
│   ├── package.json
│   ├── Dockerfile
│   └── .env.example
└── docker-compose.yml
```

---

## 2. Fastest path: Docker Compose

**Prerequisite:** Docker Desktop installed and running.

```bash
cd SOCGPT
cp backend/.env.example backend/.env     # edit SECRET_KEY (see below)
docker compose up --build
```

This starts:
- Postgres on `localhost:5432`
- Redis on `localhost:6379` (used for threat intel caching — Phase 5)
- FastAPI backend on `http://localhost:8000`
- A production-style build of the frontend on `http://localhost:5173`

Generate a real secret key instead of the placeholder:

```bash
openssl rand -hex 32
```

Put that value in `backend/.env` as `SECRET_KEY`, or export it before
running compose: `SECRET_KEY=<value> docker compose up --build`.

Open `http://localhost:5173`, click **Create one**, sign up, and you'll land
on the dashboard.

To stop: `docker compose down` (add `-v` to also wipe the Postgres volume).

---

## 3. Manual setup (better for active development)

Run Postgres and Redis via Docker even in this mode — it's the least
painful option:

```bash
docker run --name socgpt-postgres -e POSTGRES_USER=socgpt \
  -e POSTGRES_PASSWORD=socgpt -e POSTGRES_DB=socgpt \
  -p 5432:5432 -d postgres:16-alpine

docker run --name socgpt-redis -p 6379:6379 -d redis:7-alpine
```

### Backend

Requires Python 3.11+.

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
# edit .env: set SECRET_KEY to the output of `openssl rand -hex 32`
# DATABASE_URL and REDIS_URL can stay as-is since both are on localhost
# Threat intel API keys are optional — leave blank to start

uvicorn app.main:app --reload --port 8000
```

Tables are created automatically on first startup. Visit
`http://localhost:8000/docs` for interactive API docs (Swagger UI) — useful
for testing endpoints without the frontend.

Optional: create an admin user directly instead of through signup:

```bash
python -m app.seed
```

### Frontend

Requires Node.js 18+.

```bash
cd frontend
npm install
cp .env.example .env       # VITE_API_URL=http://localhost:8000 is correct as-is
npm run dev
```

Open `http://localhost:5173`.

---

## 4. Full walkthrough

### Auth & dashboard

1. Go to `/signup`, create an account (any role — see known simplifications below).
2. You're redirected to `/dashboard`. Stat cards render at zero — expected,
   nothing's been uploaded yet.
3. Refresh the page — you should stay logged in (JWT persisted in
   `localStorage`, session restored via `GET /auth/me`).

### Log ingestion

1. Click **Logs** in the sidebar.
2. Drop in any CSV, JSON, or `.txt` log file — or grab a real sample
   Windows attack log to try the EVTX parser, e.g. from
   [sbousseaden/EVTX-ATTACK-SAMPLES](https://github.com/sbousseaden/EVTX-ATTACK-SAMPLES)
   (used to test this build).
3. Leave **Log type** on "Auto-detect" unless you want to override it.
4. Watch the status badge go Queued → Processing → Completed (polls every
   2 seconds).
5. Click the upload to see its parsed events.

### Threat detection

Upload a CSV with these headers:
`timestamp,hostname,username,ip,process,command,event_id`, including:

- Five rows with `event_id=4625` (failed logon) for the same
  hostname/username within a few minutes → brute-force alert
- A row with `command` containing `powershell.exe -enc <base64>` →
  obfuscated PowerShell alert
- A row with `process` = `mimikatz.exe` → critical credential-dumping alert
- A row with `event_id=1102` → audit-log-cleared alert

Then:

1. Click **Alerts** — you should see all four, each with real severity.
2. Click into one to see its matched events, then try Acknowledge / Resolve.
3. Go back to `/dashboard` — severity cards and "recent open alerts" update.
4. Click **ATT&CK Coverage** — the technique that fired jumps from 0 to a
   real count, grouped by tactic.
5. Re-upload the same CSV: still-open alerts won't duplicate; a resolved
   one is allowed to re-fire.

### Threat intelligence

Works with zero setup — every provider shows "not configured" until you
add a key.

1. Get a free API key from any of: [virustotal.com](https://www.virustotal.com),
   [abuseipdb.com](https://www.abuseipdb.com), [shodan.io](https://www.shodan.io),
   [otx.alienvault.com](https://otx.alienvault.com).
2. Add it to `backend/.env` (e.g. `VIRUSTOTAL_API_KEY=your-key`) and
   restart the backend.
3. Open an alert with a source IP and click **Look up `<ip>`**.
4. Configured providers show real data; unconfigured ones stay honestly
   labeled instead of disappearing.
5. Click **Look up** again — the response comes back instantly, tagged
   "cached", instead of hitting the provider's rate limit again.

Redis needs to be running for caching (Docker Compose starts it
automatically). If Redis isn't reachable, lookups still work — they just
aren't cached.

---

## 5. Known simplifications

Worth reading before demoing this to anyone:

- **Self-service admin signup.** The signup form lets anyone pick `admin`.
  Fine for a solo dev project; before multiple real users touch this,
  restrict role assignment to an admin-only invite flow.
- **No DB migrations yet.** Tables are created with
  `Base.metadata.create_all`. Fine while the schema is still moving fast;
  introduce Alembic before this needs to run against data you can't just
  drop and recreate.
- **JWT in localStorage.** Simple and standard for a project like this; an
  httpOnly cookie is more XSS-resistant for real production data.
- **Background processing is in-process** (FastAPI `BackgroundTasks`), not
  a durable job queue. A job is lost if the backend restarts mid-parse,
  and it doesn't scale across multiple backend instances. Redis is
  already in place for an RQ/Celery upgrade later.
- **No per-role restriction on log upload/delete/alert-status yet.** Any
  authenticated user (any role) can do all of this. `require_role()` in
  `dependencies.py` already supports locking this down.
- **25 MB upload limit, single file at a time.** A deliberate demo-scale
  limit, not a hard architectural one.
- **Detection rules are portfolio-scale, not production SIEM rules.** Five
  rules covering brute force, obfuscated PowerShell, known credential-dump
  tool names, cleared audit logs, and suspicious service paths. Real SOC
  rule sets (Sigma, MITRE-mapped detections) are much larger — the point
  here is a working, extensible rule *engine*, not exhaustive coverage.
- **MITRE mapping is one technique per rule.** Real intrusions often touch
  several techniques at once. The mapping table in
  `app/detection/mitre.py` is easy to extend to a list per rule later.
- **Threat intel is on-demand, not automatic.** Every alert's source IP
  isn't auto-enriched at ingestion time — that would burn through free-tier
  API quotas fast across four providers. An analyst clicks to enrich.
