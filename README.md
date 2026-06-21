# Incident Response Runbook Simulator

A FastAPI service for practicing incident response (IR) decision-making.
Players work through realistic security incidents one stage at a time,
choosing how to respond, and receive a scored post-incident report mapped
to the **MITRE ATT&CK** framework.

It is a **defensive, educational** tool: there is no exploit code or
malware — only decision trees that reward sound IR practice.

---

## Incident Response Concepts Demonstrated

The simulator is structured around the classic IR lifecycle
(NIST SP 800-61 / SANS PICERL). Each scenario walks a player through these
phases:

| Phase | What it means | Where it appears |
| ----- | ------------- | ---------------- |
| **Triage / Identification** | Validate the alert and understand what happened | `initial_alert`, `initial_detection` |
| **Containment** | Limit the blast radius before it spreads | `isolate endpoint`, `segment the network`, `isolate affected systems` |
| **Eradication** | Remove the threat and root out persistence | `reset credentials`, `block exfiltration`, `analyze variant in sandbox` |
| **Recovery** | Restore systems safely to normal operation | `restore from verified clean backup`, `rebuild from scratch` |
| **Lessons Learned** | Post-incident review to prevent recurrence | `full forensic investigation`, `root cause analysis` |

Good decisions (containment before monitoring, preserving evidence,
verifying backups before restoring) score positively; shortcuts that a real
attacker would exploit (paying ransom, ignoring lateral movement, skipping
forensics) score negatively.

---

## Scenarios & MITRE ATT&CK Mapping

### 1. Phishing (`phishing`)

A user clicks a malicious link and submits credentials. Five stages:
initial alert → credential check → lateral movement → data exfiltration →
post-incident.

| Stage | IR Phase | MITRE ATT&CK Technique |
| ----- | -------- | ---------------------- |
| Initial Alert | Triage / Containment | **T1566** – Phishing |
| Credential Check | Eradication | **T1078** – Valid Accounts |
| Lateral Movement | Containment | **T1021** – Remote Services |
| Data Exfiltration | Containment / Eradication | **T1048** – Exfiltration Over Alternative Protocol · **T1567** – Exfiltration Over Web Service |
| Post-Incident | Lessons Learned | — |

### 2. Ransomware (`ransomware`)

Encrypted files and a ransom note appear across multiple hosts. Five stages:
initial detection → scope assessment → threat actor ID → recovery decision →
post-incident.

| Stage | IR Phase | MITRE ATT&CK Technique |
| ----- | -------- | ---------------------- |
| Initial Detection | Triage / Containment | **T1486** – Data Encrypted for Impact |
| Scope Assessment | Identification / Recovery | **T1490** – Inhibit System Recovery |
| Threat Actor ID | Eradication | **T1083** – File and Directory Discovery |
| Recovery Decision | Recovery | **T1489** – Service Stop |
| Post-Incident | Lessons Learned | **T1567** – Exfiltration Over Web Service (double-extortion) |

---

## Grading Rubric

Your `total_score` is compared against the `max_possible_score` (the sum of
the **best** option at every stage — 50 for each scenario). The percentage
maps to a letter grade:

| Grade | Percentage |
| ----- | ---------- |
| **A** | ≥ 90% |
| **B** | ≥ 80% |
| **C** | ≥ 70% |
| **D** | ≥ 60% |
| **F** | < 60% |

The report also lists **strengths** (stages where you chose the best
option), **improvements** (stages where you did not), the MITRE techniques
encountered, and a grade-based recommendation.

---

## API Flow

Base URL (local): `http://localhost:8000`. Interactive docs are served at
`/docs` (Swagger UI) and `/redoc`.

| Method | Path | Purpose |
| ------ | ---- | ------- |
| `GET` | `/health` | Liveness + loaded scenario count |
| `GET` | `/scenarios` | List scenario summaries |
| `GET` | `/scenarios/{id}` | Full scenario (study mode — includes scores/feedback) |
| `POST` | `/sessions` | Start a new simulation session |
| `GET` | `/sessions/{id}` | Current session state (next stage + options) |
| `POST` | `/sessions/{id}/decide` | Submit a decision for the current stage |
| `GET` | `/sessions/{id}/report` | Post-incident report (after completion) |

### Walkthrough with curl

```bash
# 1. Check the service is up
curl -s http://localhost:8000/health
# {"status":"ok","version":"1.0.0","scenarios_loaded":2}

# 2. Browse available scenarios
curl -s http://localhost:8000/scenarios

# 3. Start a phishing session (save the returned session_id)
SESSION=$(curl -s -X POST http://localhost:8000/sessions \
  -H 'Content-Type: application/json' \
  -d '{"scenario_id": "phishing"}' | python -c 'import sys,json;print(json.load(sys.stdin)["session_id"])')

# 4. Inspect the current stage and its options
curl -s http://localhost:8000/sessions/$SESSION

# 5. Make a decision (repeat for each stage)
curl -s -X POST http://localhost:8000/sessions/$SESSION/decide \
  -H 'Content-Type: application/json' \
  -d '{"decision_id": "isolate_endpoint"}'
# {"feedback":"Correct...","score_delta":10,"total_score":10,
#  "next_stage_id":"credential_check","completed":false,"percentage":20.0}

# ...continue with: reset_all, segment_network, block_and_preserve, full_forensics

# 6. Once completed, fetch the post-incident report
curl -s http://localhost:8000/sessions/$SESSION/report
```

A decision on an unknown option, or on an already-completed session,
returns `400`. Requesting a report before the session is complete returns
`400`; an unknown session returns `404`.

---

## Running Locally

Requires Python 3.11+.

```bash
# 1. Create a virtual environment and install dependencies
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# 2. (Optional) configure environment
cp .env.example .env

# 3. Run the API with hot reload
uvicorn main:app --reload --port 8000
```

Then open http://localhost:8000/docs.

### Running the tests

```bash
pytest -q
```

---

## Running with Docker

```bash
# Build the image
docker build -t ir-simulator .

# Run it (maps container port 8000 to localhost:8000)
docker run --rm -p 8000:8000 ir-simulator

# Or override the port
docker run --rm -e PORT=9000 -p 9000:9000 ir-simulator
```

The container starts uvicorn bound to `0.0.0.0:$PORT`, so it works directly
on platforms that inject a `$PORT` (Cloud Run, Render, Heroku).

---

## Project Structure

```
ir-simulator/
├── main.py                 # FastAPI app: lifespan, CORS, rate limiting, routers
├── api/
│   ├── limiter.py          # Shared slowapi Limiter
│   ├── schemas.py          # Pydantic request/response models
│   └── routes/
│       ├── health.py       # GET /health
│       ├── scenarios.py    # GET /scenarios, GET /scenarios/{id}
│       └── sessions.py     # session lifecycle + decisions + report
├── engine/
│   ├── loader.py           # Scenario loading & validation
│   ├── session.py          # In-memory session store & decision engine
│   └── scorer.py           # Post-incident report generation
├── scenarios/
│   ├── phishing.json
│   └── ransomware.json
├── tests/                  # loader, session, scorer, and API tests
├── Dockerfile
├── requirements.txt
├── README.md
└── SECURITY.md
```

See [SECURITY.md](SECURITY.md) for deployment hardening guidance.
