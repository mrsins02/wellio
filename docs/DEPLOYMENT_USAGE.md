# Wellio Backend — Deployment & Usage Guide

This guide covers running the Wellio backend locally, operating it in
production, and using the currently-implemented API. It is the practical
companion to the architectural spec in
[`docs/agent/11_DEPLOYMENT.md`](agent/11_DEPLOYMENT.md).

> **Implemented:** the full backend — auth, users, health passport,
> reminders/calendar, notifications, chat/AI, uploads (OCR-ready pipeline with
> lab/imaging parsing), labs, imaging, symptoms, doctor summaries &
> prescription import, appointments, dashboard/insights, and admin — plus a
> complete Vue 3 frontend in [`frontend/`](../frontend). External capabilities
> (LLM, OCR, physician crawler, object storage) sit behind provider interfaces
> with working defaults, so the platform runs end-to-end with no external keys;
> production providers are swapped in via configuration.

---

## 1. Prerequisites

| Tool | Version | Notes |
|------|---------|-------|
| Docker + Compose | recent | Recommended path for local & single-host prod |
| Python | 3.13 | Only for host-based (non-Docker) development |
| PostgreSQL | 17 | Provided by Compose; managed instance in prod |
| Redis | 7 | Provided by Compose; managed instance in prod |

---

## 2. Configuration

All configuration is environment-driven with the `WELLIO_` prefix (see
[`app/core/config.py`](../app/core/config.py)). Start from the template:

```bash
cp .env.example .env
```

**You must set before anything else:**

```bash
# Generate a strong secret (>= 16 chars; 64+ recommended in production):
python -c "import secrets; print(secrets.token_urlsafe(64))"
# then set WELLIO_JWT_SECRET to the output.
```

Key variables:

| Variable | Purpose | Prod guidance |
|----------|---------|---------------|
| `WELLIO_ENV` | `development` / `staging` / `production` | Set `production` to enable JSON logs & HSTS behaviour |
| `WELLIO_JWT_SECRET` | Signs access tokens | Long random value; store in a secret manager |
| `WELLIO_ACCESS_TOKEN_EXPIRE_MINUTES` | Access token lifetime | Keep short (10–15 min) |
| `WELLIO_REFRESH_TOKEN_EXPIRE_DAYS` | Refresh session lifetime | 7–30 days |
| `WELLIO_POSTGRES_*` | Database connection | Point at managed Postgres |
| `WELLIO_REDIS_*` | Cache / rate limiting | Point at managed Redis |
| `WELLIO_CORS_ORIGINS` | Comma-separated allowed origins | Exact frontend origins only |
| `WELLIO_RATE_LIMIT_*` | Fixed-window throttle | Tune per traffic profile |

Secrets are **never** committed. In production, inject them via Docker
secrets / Vault / your platform's secret store rather than a plaintext
`.env`.

---

## 3. Run locally with Docker Compose

The fastest path. Brings up Postgres, Redis, the API (behind Gunicorn), and
Nginx:

```bash
cp .env.example .env          # set WELLIO_JWT_SECRET first
docker compose up --build
```

- Frontend (Vue SPA): <http://localhost:3000>
- API via Nginx: <http://localhost:8080>
- Interactive docs (Swagger UI): <http://localhost:8080/api/v1/docs>
- ReDoc: <http://localhost:8080/api/v1/redoc>
- OpenAPI JSON: <http://localhost:8080/api/v1/openapi.json>

Database migrations run **automatically** on container start (the entrypoint
runs `alembic upgrade head` before Gunicorn boots).

Stop and wipe local data:

```bash
docker compose down          # stop
docker compose down -v       # stop and delete Postgres/Redis volumes
```

---

## 4. Run locally on host Python

Use this for a fast edit/test loop. You still need Postgres and Redis reachable
(e.g. `docker compose up postgres redis`).

```bash
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt

# Point the app at your services in .env, then apply migrations:
alembic upgrade head

# Run with autoreload:
uvicorn app.main:app --reload --port 8000
```

---

## 5. Database migrations (Alembic)

The schema is versioned with Alembic; the URL is derived from settings, so no
credentials live in `alembic.ini`.

```bash
alembic upgrade head              # apply all migrations
alembic downgrade -1              # roll back one revision
alembic current                  # show applied revision
alembic history                  # list revisions

# After changing ORM models, autogenerate a new revision:
alembic revision --autogenerate -m "describe change"
```

> Autogenerate and `downgrade` require a reachable database. Review every
> generated migration before committing it.

**Deploy ordering** (matches the spec): *Startup → migration check → run
migrations → start API*. In Compose this is handled by
[`docker/entrypoint.sh`](../docker/entrypoint.sh). To run migrations as a
separate step instead (e.g. a one-shot job in Kubernetes), set
`WELLIO_RUN_MIGRATIONS=false` on the API containers and run
`alembic upgrade head` in a dedicated migration job.

---

## 6. Health & readiness probes

| Endpoint | Purpose | Semantics |
|----------|---------|-----------|
| `GET /health` | Liveness | Always `200` while the process is up |
| `GET /ready` | Readiness | `200` only when Postgres **and** Redis respond; `503` otherwise |

Wire `/health` to your orchestrator's liveness check and `/ready` to the
readiness check / load-balancer target group so traffic only reaches instances
that can serve it.

---

## 7. Using the API

All responses use a consistent envelope:

```jsonc
// success
{ "success": true, "data": { /* ... */ } }
// error
{ "success": false, "error": { "code": "invalid_credentials", "message": "…", "details": {} } }
```

Authenticate with `Authorization: Bearer <access_token>`. A worked flow
(against the Compose stack on `:8080`):

```bash
BASE=http://localhost:8080/api/v1

# 1) Register
curl -sX POST $BASE/auth/register -H 'content-type: application/json' -d '{
  "full_name": "Amin Dehghan", "username": "amin", "password": "Str0ng-Passphrase!"
}'

# 2) Login -> capture tokens
TOKENS=$(curl -sX POST $BASE/auth/login -H 'content-type: application/json' -d '{
  "username": "amin", "password": "Str0ng-Passphrase!"
}')
ACCESS=$(echo "$TOKENS"  | python -c 'import sys,json;print(json.load(sys.stdin)["data"]["access_token"])')
REFRESH=$(echo "$TOKENS" | python -c 'import sys,json;print(json.load(sys.stdin)["data"]["refresh_token"])')

# 3) Current user
curl -s $BASE/auth/me -H "authorization: Bearer $ACCESS"

# 4) Drive the health-passport initialization
curl -sX POST $BASE/health/initialize -H "authorization: Bearer $ACCESS" \
  -H 'content-type: application/json' -d '{
    "updates": {"age": 34, "height_cm": 180, "weight_kg": 81, "smoking": "never"},
    "complete": true
  }'

# 5) Read the passport (BMI is computed server-side)
curl -s $BASE/health/passport -H "authorization: Bearer $ACCESS"

# 6) Rotate tokens (old refresh token is revoked)
curl -sX POST $BASE/auth/refresh -H 'content-type: application/json' \
  -d "{\"refresh_token\": \"$REFRESH\"}"
```

Available endpoints (44 total — see `/api/v1/docs` for the full contract):

```
# Auth
POST   /api/v1/auth/register     POST /api/v1/auth/login
POST   /api/v1/auth/refresh      POST /api/v1/auth/logout      GET /api/v1/auth/me
# Users
GET    /api/v1/users/me          PATCH /api/v1/users/me        DELETE /api/v1/users/me
GET    /api/v1/users/settings    PATCH /api/v1/users/settings
# Health passport
GET    /api/v1/health/passport   PATCH /api/v1/health/passport   POST /api/v1/health/initialize
# Chat / AI
GET    /api/v1/chat              POST /api/v1/chat             GET /api/v1/chat/{id}
POST   /api/v1/chat/{id}/messages            DELETE /api/v1/chat/{id}
# Uploads / labs / imaging / symptoms
POST   /api/v1/uploads           GET /api/v1/uploads           GET/DELETE /api/v1/uploads/{id}
GET    /api/v1/labs              GET /api/v1/labs/timeline     GET /api/v1/labs/{id}
GET    /api/v1/imaging           GET /api/v1/imaging/{id}
GET    /api/v1/symptoms          POST /api/v1/symptoms         DELETE /api/v1/symptoms/{id}
# Dashboard
GET    /api/v1/dashboard         GET /api/v1/dashboard/timeline   GET /api/v1/dashboard/charts
# Doctor & appointments
GET    /api/v1/doctor/report     GET /api/v1/doctor/history    POST /api/v1/doctor/prescription
GET    /api/v1/appointments/specialties      GET /api/v1/appointments/search
# Reminders & calendar
POST   /api/v1/reminders         GET  /api/v1/reminders        GET /api/v1/reminders/{id}
PATCH  /api/v1/reminders/{id}    DELETE /api/v1/reminders/{id}
GET    /api/v1/reminders/{id}/occurrences    POST /api/v1/reminders/{id}/complete
GET    /api/v1/calendar          POST /api/v1/calendar/events  DELETE /api/v1/calendar/events/{id}
# Notifications
GET    /api/v1/notifications     GET  /api/v1/notifications/unread-count
POST   /api/v1/notifications/{id}/read       POST /api/v1/notifications/read-all
# Admin (admin only)
GET    /api/v1/admin/users       GET /api/v1/admin/stats
# System
GET    /health                   GET  /ready
```

### AI, OCR, and physician-search providers

The default `WELLIO_LLM_PROVIDER=rule_based` is a deterministic, safety-first
assistant (emergency detection, out-of-scope redirection, onboarding) that needs
no API key. To use a real model, pick a provider:

```bash
# Anthropic
pip install anthropic          # or: pip install -r requirements-llm.txt
WELLIO_LLM_PROVIDER=anthropic  WELLIO_LLM_MODEL=claude-sonnet-5  WELLIO_ANTHROPIC_API_KEY=sk-ant-...

# OpenAI (e.g. GPT-5.5)
pip install openai             # or: pip install -r requirements-llm.txt
WELLIO_LLM_PROVIDER=openai     WELLIO_LLM_MODEL=gpt-5.5          WELLIO_OPENAI_API_KEY=sk-...
# optional: WELLIO_OPENAI_BASE_URL=... for Azure OpenAI / a gateway / a proxy
```

The SDKs are lazy-imported, so only the one you configure is required; if it is
missing, the app logs a warning and falls back to the rule-based provider rather
than failing to start. Document text extraction
handles TXT/CSV natively and parses laboratory values; binary formats
(PDF/image/DICOM) are stored safely and await a real OCR/vision provider behind
the same interface. The physician-search provider returns no results by default
— Wellio never fabricates doctors — and a crawler provider slots in behind
`AppointmentProvider`.

### Frontend

The Vue 3 app lives in [`frontend/`](../frontend). Local dev:

```bash
cd frontend && npm install
cp .env.example .env          # VITE_API_BASE_URL=http://localhost:8080
npm run dev                   # http://localhost:5173
npm run build                 # production static build to dist/
```

In the Docker stack it is served by nginx on <http://localhost:3000> (the API
base URL is baked in at build time via the `VITE_API_BASE_URL` build arg).

---

## 8. Production deployment

### 8.1 Topology

Follow the reference stack in
[`docs/agent/11_DEPLOYMENT.md`](agent/11_DEPLOYMENT.md): load balancer → Nginx →
2+ API instances → managed Postgres + Redis + object storage. The API is
stateless, so scale it horizontally behind the load balancer.

### 8.2 Serving the app

The container runs Gunicorn with Uvicorn workers (async):

```
gunicorn app.main:app --worker-class uvicorn.workers.UvicornWorker \
  --workers 4 --bind 0.0.0.0:8000 --graceful-timeout 30 --timeout 60
```

Rule of thumb: `workers ≈ 2 × vCPU`. Gunicorn handles graceful shutdown; the
app's lifespan disposes the DB pool and Redis connection on exit.

### 8.3 TLS & the edge

Terminate TLS at Nginx (or the managed load balancer) with Let's Encrypt,
enforce HTTP→HTTPS redirect, and keep the edge rate limit in
[`docker/nginx.conf`](../docker/nginx.conf). The app also sets
`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, and HSTS, and
applies its own Redis-backed rate limiting.

### 8.4 Secrets

Do not ship a plaintext `.env` to production. Provide `WELLIO_JWT_SECRET`,
`WELLIO_POSTGRES_PASSWORD`, and any provider keys through Docker secrets, Vault,
or your platform's secret manager. Rotating `WELLIO_JWT_SECRET` invalidates all
outstanding access tokens (refresh sessions remain until they expire or are
revoked).

### 8.5 Zero-downtime releases

Because the API is stateless and migrations run before boot, use rolling or
blue-green deploys: bring up new instances, wait for `/ready`, shift traffic,
then retire the old ones. Ensure migrations are backward-compatible for the
window where both versions run (expand-then-contract).

### 8.6 Rollback

Tag every release image. To roll back, redeploy the previous tag. If a
migration must be reverted, `alembic downgrade <rev>` — every revision in this
project ships a working `downgrade()`.

---

## 9. Observability

- **Logs:** structured JSON in production (`WELLIO_ENV=production`), console-
  friendly in development. Every request logs a `request_id`, method, path,
  status, and latency. Ship stdout to Loki/ELK. Secrets are never logged.
- **Metrics/alerting:** wire the probes and your platform metrics per the
  alerting matrix in the deployment spec (error rate, latency, DB/Redis
  failures).
- **Request tracing:** clients may send `X-Request-Id`; it is echoed back and
  bound to every log line for that request.

---

## 10. Backups & disaster recovery

Follow the spec targets (RPO ≤ 1h, RTO ≤ 2h): daily full Postgres backups +
hourly WAL archiving, daily object-storage backup, Redis persistence enabled.
Validate backups by restoring into staging on a schedule — an unverified backup
is not a backup.

---

## 11. Quality gates (CI)

Run the same checks CI should enforce before building an image:

```bash
ruff check app tests          # lint
ruff format --check app tests # formatting
mypy app                      # strict type-checking
pytest --cov=app              # tests + coverage (in-memory SQLite, no services needed)
```

Suggested pipeline: **lint → type-check → tests → security scan → docker build →
push → deploy → smoke test (`/ready`)**. The pipeline stops on the first
failure.

---

## 12. Troubleshooting

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| App exits on boot: validation error for `jwt_secret` | `WELLIO_JWT_SECRET` unset or < 16 chars | Set a strong secret in the environment |
| `/ready` returns `503` | Postgres or Redis unreachable | Check `checks` in the JSON body; verify host/port/credentials |
| `alembic upgrade` hangs or errors | DB unreachable or drifted schema | Verify `WELLIO_POSTGRES_*`; inspect `alembic current` vs `history` |
| `429 Too Many Requests` | Rate limit tripped | Raise `WELLIO_RATE_LIMIT_*` or check the client; limiter fails open if Redis is down |
| CORS errors in the browser | Origin not allowed | Add the exact origin to `WELLIO_CORS_ORIGINS` |
| Migrations run twice across replicas | Every replica runs the entrypoint | Set `WELLIO_RUN_MIGRATIONS=false` and use a dedicated migration job |
