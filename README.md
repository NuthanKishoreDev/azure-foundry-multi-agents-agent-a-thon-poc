# IT Service Desk Email Automation Copilot

Paste a synthetic help-desk email into the Service Desk Dashboard, analyze it, then open the Resolution Dashboard to review its cited article and approve or escalate the recommendation. Decisions are saved in SQLite; they do not send email, change accounts, or create external tickets. No Docker is needed.

To test with mock knowledge, choose a **Test scenario** on the Service Desk Dashboard. Compare the expected category and article ID shown there with the actual citation on the Resolution Dashboard. **Use example** fills the email without sending it; **Analyze email** runs the agents. The expected answer is not included in the submitted email.

## Business request

Enterprise service desks receive thousands of support emails each month. First-line staff must identify the issue, judge urgency, find an approved troubleshooting article, and decide what to tell the requester. The business request is to shorten that first review and make recommendations more consistent without giving a model authority to act on an employee's account.

The POC is designed for a **service desk analyst**. Given one email, the analyst should be able to see its category, priority, sentiment, and confidence; inspect the article behind the suggested reply; and explicitly approve or escalate the case. Approval means “I reviewed this recommendation,” not “the issue is resolved.” The POC has not measured handling-time savings or business impact on real tickets.

## What is implemented today

| Component | Implementation and boundary |
| --- | --- |
| Analyst workspace | React, TypeScript, and Fluent UI. The intake screen accepts pasted text or a synthetic example. The resolution screen shows the citation, draft reply, confidence, and review controls. |
| Trigger | Clicking **Analyze email**, or posting directly to the processing API, starts one workflow. Merely opening the dashboard, receiving an Outlook message, or approving a result does not invoke an agent. |
| Coordination | Python FastAPI owns the sequence and validates both agent outputs. The triage agent classifies; the resolution agent receives the classification and retrieved articles. Neither agent monitors a mailbox or executes fixes. |
| Knowledge and decisions | SQLite supplies mock search and stores review decisions. Triage and resolution confidence are separate scores; neither proves correctness. |
| Runtime and monitoring | Local UI/API with either offline rules or two live Foundry prompt agents. Structured request-correlated logs work locally; export to Application Insights is opt-in. No Docker or Azure hosting deployment is required. |

## Architecture diagram

```mermaid
flowchart TB
    analyst["Service desk analyst"]
    subgraph local ["Local workstation"]
        ui["React + Fluent UI dashboards"]
        api["FastAPI routes"]
        flow["Email workflow orchestrator"]
        rules["Offline triage and resolution rules"]
        db[("SQLite: articles and decisions")]
        logs["Structured logs and OpenTelemetry"]
    end
    subgraph cloud ["Azure services"]
        triage["Foundry: Email Triage Agent / GPT-5.1"]
        resolve["Foundry: Resolution Agent / GPT-5.1"]
        insights["Application Insights"]
    end
    analyst -->|Analyze or review| ui
    ui -->|Process email or record decision| api
    api -->|Process email| flow
    flow -->|Live 1: classify| triage
    flow -->|2: retrieve candidate articles| db
    flow -->|Live 3: draft using candidates| resolve
    flow -->|Offline alternative to both agents| rules
    flow -->|4: save case reference| db
    flow -->|Validated recommendation| api
    api -->|Show result| ui
    api -->|Approve or escalate| db
    api -.-> logs
    flow -.-> logs
    logs -.->|Optional export| insights
```

FastAPI coordinates the agents; they do not call each other. The live steps use `DefaultAzureCredential`. Offline mode keeps the same retrieval and review flow but replaces both model calls with local rules. Dotted arrows show telemetry, not email delivery.

### Ten cases to try

These [synthetic dashboard examples](frontend/src/examples.json) exercise all six categories. The expected citations below refer to the [seeded knowledge base](backend/app/database/seed_data.py), not invented ticket numbers.

| Incoming email | Expected triage | Expected knowledge article |
| --- | --- | --- |
| Account locked after too many sign-in attempts | Password Reset | #2 — Unlock a locked account |
| Home internet works, but the VPN certificate expired | VPN Support | #7 — Renew a VPN certificate |
| Two Outlook messages remain unsent in the outbox | Outlook Support | #11 — Release messages stuck in the outbox |
| Test page stuck in the floor printer's queue | Hardware Request | #15 — Troubleshoot printer problems |
| Need access to Microsoft Teams (new employee sign-in) | Software Installation | #19 — Request Teams access |
| New starter sees “access denied” in Microsoft Teams | Software Installation | #19 — Request Teams access |
| All order-desk users stopped taking orders at 09:15 | Escalation | #23 — Coordinate a major service outage |
| Authenticator lost after changing phones | Password Reset | #3 — Recover multi-factor authentication |
| Work laptop has a broken screen | Hardware Request | #14 — Request a laptop replacement |
| Reporting tool requests license activation | Software Installation | #20 — Request a software license |

All ten match their expected category and article in offline mode. Live responses can vary. Separately, a live smoke test against version 1 of both agents in `proj-default` classified a synthetic home VPN connection failure as **VPN Support / Medium** and cited **#5 — Restore VPN connectivity**. This verifies the integration, not model accuracy across all categories.

## Run locally (Windows PowerShell)

Use Python 3.11+ (tested on 3.11) and Node 24 LTS. From the project root:

```powershell
cd frontend
npm ci
npm run build
cd ..\backend
py -3.11 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-dev.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
.\.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

If using `uv`, `uv venv --python 3.11 --seed .venv` is an alternative to `py -3.11 -m venv .venv`. Do not overwrite an existing `.env`. Open [the dashboard](http://127.0.0.1:8000), [API docs](http://127.0.0.1:8000/docs), or [health](http://127.0.0.1:8000/health). F5 in this workspace also starts FastAPI with the built UI. Stop the foreground server with Ctrl+C. To edit the UI with hot reload, keep the backend on 8000 and run `npm run dev` from `frontend`; Vite proxies API calls to FastAPI.

## Modes and identity

- **Offline (default):** No Azure sign-in or network call. Deterministic triage and local article lookup make a reproducible demo; confidence scores are heuristic, not calibrated probabilities.
- **Foundry:** Two managed prompt agents use the `gpt-5.1` deployment; FastAPI, SQLite, and the UI still run locally. This mode sends the submitted email and candidate articles to your Foundry project and can incur inference charges. Use synthetic data for demos. Failures are surfaced, never replaced with offline answers.

To enable your project, sign in with `az login`, then set `AGENT_MODE=foundry` and your actual `AZURE_AI_PROJECT_ENDPOINT` in `backend/.env`. Replace the placeholder endpoint from [.env.example](backend/.env.example) and set the deployment name if it differs from `gpt-5.1`. Run from `backend`:

```powershell
.\.venv\Scripts\python -m app.provision
.\.venv\Scripts\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

[The provisioning command](backend/app/provision.py) creates `it-service-desk-email-triage` and `it-service-desk-email-resolution`, or reuses a matching definition. It refuses to overwrite a mismatched agent. Names are configurable via `TRIAGE_AGENT_NAME` and `RESOLUTION_AGENT_NAME`; pin versions with `TRIAGE_AGENT_VERSION` and `RESOLUTION_AGENT_VERSION`. Startup never provisions cloud resources. Give the signed-in developer/project managed identity **Azure AI User** access scoped to the intended project (or equivalent agent author/invoke permissions). All Azure clients use `DefaultAzureCredential`. `AZURE_OPENAI_ENDPOINT` and `AZURE_OPENAI_API_VERSION` document the requested direct OpenAI configuration; Foundry managed agents use **AZURE_AI_PROJECT_ENDPOINT**, their model deployment name, and the SDK's project API version instead. No API keys.

## Workflow and storage

[API](backend/app/api/routes.py) → [orchestrator](backend/app/services/orchestrator.py) → [triage](backend/app/agents/triage_agent.py) → [SQLite retrieval](backend/app/database/db.py) → [resolution](backend/app/agents/resolution_agent.py). Search is a local Azure AI Search stand-in: category filtering and keyword relevance select up to three articles. The API rejects malformed agent JSON, out-of-range confidence, and citations outside those results. Prompt calls use bounded SDK retries and a per-attempt timeout. The SQLite schema is created on startup; the [24-article seed](backend/app/database/seed_data.py) is idempotent. To initialize a separate database: `python -m app.database.seed_data data\demo.sqlite3`.

| Endpoint | Purpose |
| --- | --- |
| `GET /health` | Checks the local knowledge store and reports the configured mode; not a remote inference probe. |
| `POST /api/process-email` | Accepts `{"email":"My VPN won't connect from home."}`; returns a case ID, category, priority, sentiment, triage confidence, article ID/title, resolution and resolution confidence. |
| `POST /api/cases/{id}/decision` | Accepts `{"decision":"approved"}` or `{"decision":"escalated"}`. Repeating a decision is safe; conflicting decisions return 409. |

`DATABASE_PATH` configures storage. SQLite keeps article data and the case ID, cited article, timestamp and review decision, not raw email. The UI's case queue, including original text, is scoped to browser tab/session storage. Use a trusted browser and close the tab after a demo. There is no authenticated shared case inbox. Bind to loopback; before exposing the API, add Entra sign-in and reviewer authorization, rate limits, a retention policy, and suitable durable storage.

## Observability

[Telemetry](backend/app/telemetry.py) emits JSON to the terminal with a request ID that is also returned in `X-Request-ID`. Events cover `api.response`, `agent.execution`, `prompt.execution` (Foundry mode), `db.query`, `agent.confidence` and errors. Logs contain timings, labels and status, not email or model output. Optional Application Insights export uses OpenTelemetry spans, histograms (`service_desk.duration`, `service_desk.confidence`), and an error counter (`service_desk.errors`). Set `APPLICATIONINSIGHTS_CONNECTION_STRING` to the routing connection string and grant **Monitoring Metrics Publisher** on that resource to the same identity. Disable local authentication on the resource for Entra-only ingestion. Leave it unset for local-only telemetry. Example query in the Application Insights Logs view:

```kusto
traces
| where message contains 'agent.execution'
| extend e = parse_json(message)
| summarize p95_ms=percentile(todouble(e.duration_ms),95) by tostring(e.agent)
```

## Suggested next features (not implemented)

| Priority | Feature | How to tell it works |
| --- | --- | --- |
| 1 | Improve article retrieval. Replace the SQLite keyword ranker with Azure AI Search hybrid retrieval over versioned, approved articles. | Compare exact-article matches against the current **65/100** offline baseline on the same dataset, then validate on a separate held-out set. Category accuracy alone (**94/100** today) misses retrieval errors. |
| 2 | Add a shared review queue with Entra sign-in, reviewer roles, and an audit trail. | A second authorized analyst can resume a case after closing the browser; the decision records who reviewed it and when. |
| 3 | Add an opt-in Outlook shared-mailbox trigger through Microsoft Graph. | A new message queues one case without anyone clicking Analyze. Duplicate notifications do not create duplicate cases; mail is never sent automatically. |
| 4 | Connect reviewed cases to an ITSM system and optional reply drafts. | An escalation creates one linked ticket, even after a retry. Approval prepares a reply for a human to send. |

## Tests and evaluation

From `backend` run `.\.venv\Scripts\python -m pytest -q tests` and `.\.venv\Scripts\python -m evaluation.run`. The latter uses an isolated temporary SQLite database, [100 labeled synthetic emails](backend/evaluation/emails.json), and writes a [per-case JSON report](backend/evaluation/report.json). Accuracy is exact category match; relevance is exact gold article match. Groundedness is lexical overlap with the cited article, adherence checks required output properties, and fluency checks sentence form. These last three are deterministic proxies, not human judgments or proof of production quality. The report measures the offline baseline, not GPT-5.1 performance. From `frontend`, use `npm test` and `npm run build`.
