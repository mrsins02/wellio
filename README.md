# Wellio

**Wellio is an AI-first personal health assistant** — a long-term health
companion that helps people understand and manage their health over time.
Instead of one-off answers, Wellio continuously builds a per-user **Health
Passport** from conversations, uploaded medical records, lab reports, imaging,
symptoms, and reminders, and considers that context in everything it does. It is
designed to inform and support — **not to diagnose or replace a physician** — with
medical-safety guardrails (emergency detection, confidence signalling, and
"see a professional" prompts) built in.

This repository holds the fully-async **FastAPI backend** (Clean Architecture:
routes → services → repositories → database) and a complete **Vue 3 frontend** in
[`frontend/`](frontend).

> ⚠️ **Development stage.** Wellio is under active development and is **not yet
> production-hardened**. APIs, schemas, and features may change without notice,
> and some modules described in the specs (notably long-term **vector memory /
> RAG**) are still in progress. Do not use it for real medical decisions.
> **Contributions are very welcome** — see [Contributing](#contributing).

## What it can do

- **Conversational AI assistant** with a pluggable LLM backend — a safe,
  deterministic rule-based provider by default, or OpenAI / Anthropic models.
- **Health Passport** — a structured, always-current profile (demographics,
  lifestyle, conditions, allergies, medications, vaccinations, family history,
  goals) injected into every AI answer, with a conversational onboarding flow.
- **Medical uploads** — store originals immutably, extract text, classify the
  document, and parse **laboratory** values and **imaging** reports.
- **Labs & trends** — per-marker timelines with abnormal-value detection;
  **imaging** reports and findings.
- **Reminders & calendar** — one-time and recurring (hourly → yearly, custom
  interval), timezone/DST-aware, with a unified calendar and completion tracking.
- **Doctor tools** — generate a physician summary; import prescriptions (auto
  medication reminders + allergy-conflict flags).
- **Dashboard & insights** — health score, passport completion, upcoming
  reminders, recent uploads, and risk alerts.
- **Symptoms, notifications, appointment search, and admin** oversight.
- **Auth & privacy** — JWT access tokens + revocable refresh sessions, Argon2id
  hashing, rate limiting, audit logging, and account export/deletion.
- **Internationalization** — English and Persian (with automatic RTL).

## Tech stack

**Backend** — Python 3.13 · FastAPI (fully async) · SQLAlchemy 2 + Alembic ·
PostgreSQL · Redis · Argon2id + JWT · structlog · Ruff + mypy (strict) · pytest ·
gunicorn/uvicorn.

**Frontend** — Vue 3 (`<script setup>`) · TypeScript · Vite · Pinia ·
TanStack Query · Vue Router · TailwindCSS · Apache ECharts · vee-validate + zod ·
vue-i18n.

**Integrations (behind provider interfaces, with working defaults)** — LLM
(rule-based / OpenAI / Anthropic) · document extraction / OCR · object storage
(local / S3) · physician-directory search · vector store (Qdrant — reserved).

**Infrastructure** — Docker + Docker Compose · Nginx · Alembic migrations ·
health/readiness probes.

## Quick start (local, Docker)

```bash
cp .env.example .env          # then edit secrets
docker compose up --build     # API on http://localhost:8080
```

Frontend: <http://localhost:3000> · Interactive API docs: <http://localhost:8080/api/v1/docs>

## Quick start (local, host Python)

```bash
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt        # runtime + dev/test tooling
# Point the app at a running Postgres/Redis (see .env), then:
alembic upgrade head
uvicorn app.main:app --reload --port 8080
```

Package lists live in `requirements.txt` (runtime), `requirements-dev.txt`
(dev/test), and `requirements-llm.txt` (optional LLM SDKs).

## Development

```bash
ruff check app tests          # lint
ruff format app tests         # format
mypy app                      # type-check (strict)
pytest                        # tests (uses in-memory SQLite)
```

## Frontend

The Vue 3 + TypeScript SPA lives in [`frontend/`](frontend):

```bash
cd frontend && npm install
cp .env.example .env           # VITE_API_BASE_URL=http://localhost:8080
npm run dev                    # http://localhost:5173
npm run build && npm run typecheck && npm run lint
```

## Documentation

- Product & architecture specs: [`docs/agent`](docs/agent)
- Deployment & operations: [`docs/DEPLOYMENT_USAGE.md`](docs/DEPLOYMENT_USAGE.md)

## Contributing

Wellio is early and moving fast, and **contributions are welcome** — bug fixes,
tests, new domains, real provider integrations (OCR, embeddings/RAG, physician
crawler), UI work, docs, and translations.

1. Open an issue to discuss anything non-trivial before you start.
2. Fork, branch from `main`, and keep changes focused.
3. Match the existing architecture (routes → services → repositories) and pass
   the quality gates before opening a PR:
   ```bash
   ruff check app tests && ruff format --check app tests && mypy app && pytest
   # frontend: npm run lint && npm run typecheck && npm run build
   ```
4. Use clear, conventional commit messages and describe the change in the PR.

By contributing, you agree that your contributions are licensed under the
project license below (inbound = outbound).

## License

Wellio is **source-available and free for non-commercial use** under the
**[PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0)**,
together with **Additional Terms** (attribution + no rebranding / trademarks).
See [`LICENSE`](LICENSE) for the full text.

In short — you may:

- ✅ use, run, and self-host Wellio for personal, educational, research, or other
  **non-commercial** purposes;
- ✅ study, modify, and share it, and contribute changes back.

You may **not**:

- ❌ use it for **commercial or business purposes**, or offer it (or a derivative)
  as a paid or revenue-generating product or service;
- ❌ **rebrand** it or pass it off as your own product, or remove attribution and
  the "Wellio" name/branding.

> Note: because it restricts commercial use, PolyForm Noncommercial is a
> *source-available* license, not an OSI-approved "open source" license. The
> Additional Terms are provided in good faith and are **not legal advice** — have
> a lawyer review them if you need airtight terms. A separate commercial license
> may be available on request.
