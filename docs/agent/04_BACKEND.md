# Wellio Backend Architecture

Version: 1.0

Framework: FastAPI

Language: Python 3.13

Architecture: Clean Architecture + DDD

---

# Project Structure

```
wellio-back/

├── app/
│
├── api/
│   ├── deps/
│   ├── middleware/
│   ├── exceptions/
│   ├── responses/
│   ├── validators/
│   └── v1/
│       ├── auth/
│       ├── users/
│       ├── health/
│       ├── chat/
│       ├── upload/
│       ├── reminders/
│       ├── dashboard/
│       ├── doctor/
│       ├── appointment/
│       ├── ai/
│       ├── tools/
│       └── admin/
│
├── core/
│   ├── config.py
│   ├── security.py
│   ├── logging.py
│   ├── telemetry.py
│   ├── constants.py
│   ├── exceptions.py
│   ├── rate_limit.py
│   ├── localization.py
│   └── permissions.py
│
├── database/
│   ├── session.py
│   ├── base.py
│   ├── models/
│   └── migrations/
│
├── repositories/
│
├── services/
│
├── schemas/
│
├── ai/
│   ├── prompts/
│   ├── memory/
│   ├── embeddings/
│   ├── retrieval/
│   ├── orchestrator/
│   ├── safety/
│   └── tools/
│
├── workers/
│
├── integrations/
│
├── storage/
│
├── utils/
│
├── tests/
│
└── main.py
```

---

# Principles

- Fully async
- Type-safe
- OpenAPI-first
- Test-driven
- Feature-based
- Dependency Injection
- Repository Pattern
- Service Layer
- No business logic inside routers

---

# Request Lifecycle

```
Request

↓

Middleware

↓

Authentication

↓

Permission Check

↓

Validation

↓

Route

↓

Service

↓

Repository

↓

Database

↓

Response Serializer

↓

Response
```

---

# API Layer

Responsibilities

- Validation
- Authentication
- Response serialization
- Dependency Injection

Never

- SQL
- Business logic
- Tool calling
- AI logic

---

# Service Layer

Responsibilities

- Business rules
- Validation
- Transactions
- Tool orchestration
- Event publishing

Every endpoint has one service.

---

# Repository Layer

Responsibilities

- Database access
- Query optimization
- Pagination
- Transactions

Repositories never know HTTP.

---

# Database Layer

SQLAlchemy 2

AsyncSession

Alembic

PostgreSQL

Rules

No raw SQL unless benchmarked.

---

# Dependency Injection

Every service is injected.

Example

```
Route

↓

HealthService

↓

HealthRepository

↓

Database
```

No global state.

---

# Authentication Module

Endpoints

```
POST /auth/register

POST /auth/login

POST /auth/refresh

POST /auth/logout

GET /auth/me
```

Uses

- JWT
- Refresh Tokens
- Password Hashing
- Session Tracking

---

# User Module

Responsibilities

- Profile
- Settings
- Language
- Country
- Account deletion

Endpoints

```
GET /users/me

PATCH /users/me

DELETE /users/me

GET /users/settings

PATCH /users/settings
```

---

# Health Passport Module

Responsibilities

- Initialization
- Lifestyle
- Diseases
- Allergies
- Medications
- Goals

Endpoints

```
GET /health/passport

PATCH /health/passport

POST /health/initialize

GET /health/history
```

---

# Chat Module

Responsibilities

- Conversation
- AI
- Memory
- Tool execution

Endpoints

```
GET /chat

POST /chat

GET /chat/{id}

DELETE /chat/{id}
```

Chat requests flow

```
User

↓

Conversation

↓

Memory Retrieval

↓

Tool Decision

↓

LLM

↓

Memory Update

↓

Response
```

---

# AI Module

Responsibilities

- Prompt orchestration
- Tool Calling
- MCP
- Safety
- Memory
- Embeddings

Never accessed directly by frontend.

---

# Upload Module

Responsibilities

- Upload
- Virus scan
- OCR
- Classification

Endpoints

```
POST /uploads

GET /uploads

GET /uploads/{id}

DELETE /uploads/{id}
```

Upload pipeline

```
Receive

↓

Validate

↓

Store

↓

OCR

↓

Embedding

↓

Medical Parser

↓

Dashboard Update
```

---

# Laboratory Module

Endpoints

```
GET /labs

GET /labs/timeline

GET /labs/{id}
```

Features

Trend analysis

Abnormal detection

Timeline generation

Reminder suggestions

---

# Imaging Module

Endpoints

```
GET /imaging

GET /imaging/{id}
```

Supports

MRI

CT

X-ray

Ultrasound

Skin

Eye

---

# Reminder Module

Endpoints

```
POST /reminders

PATCH /reminders/{id}

DELETE /reminders/{id}

GET /reminders

GET /calendar
```

Supports

One-time

Recurring

Timezone-aware

---

# Dashboard Module

Endpoints

```
GET /dashboard

GET /dashboard/timeline

GET /dashboard/charts
```

Returns

Health score

Charts

Insights

Upcoming reminders

---

# Doctor Module

Endpoints

```
GET /doctor/report

POST /doctor/prescription

GET /doctor/history
```

Responsibilities

Generate physician summary

Store diagnosis

Store medications

---

# Appointment Module

Endpoints

```
GET /appointments/search

GET /appointments/specialties

GET /appointments/cities
```

Uses crawler.

No persistent physician database except cache.

---

# Tool Layer

Each tool implements

```
Tool Interface
```

Methods

```
execute()

validate()

authorize()

log()
```

Examples

WeatherTool

ReminderTool

OCRTool

CrawlerTool

VisionTool

MedicationTool

CalendarTool

SearchTool

---

# AI Orchestrator

Responsibilities

- Select memories
- Select tools
- Merge results
- Update memory
- Produce response

Never directly performs HTTP requests.

---

# Embedding Pipeline

```
Text

↓

Cleaner

↓

Chunker

↓

Embedding

↓

Qdrant

↓

Metadata
```

---

# Background Workers

Celery Queues

```
ocr

embedding

notifications

dashboard

crawler

cleanup

reports

reminders
```

Every worker is idempotent.

---

# Event Bus

Internal events

```
UserRegistered

PassportCompleted

ReminderCreated

MedicationAdded

FileUploaded

OCRCompleted

EmbeddingCompleted

ReportGenerated

EmergencyDetected
```

Subscribers react independently.

---

# Validation

Pydantic v2

Strict mode

Forbidden

```
extra="allow"
```

Always

```
extra="forbid"
```

---

# Error Handling

Global exception handlers

Standard format

```json
{
  "success": false,
  "error": {
    "code": "...",
    "message": "...",
    "details": {}
  }
}
```

---

# Logging

Every request logs

- Request ID
- User ID
- Route
- Latency
- Status
- Tool usage
- AI model
- Token usage

---

# Caching

Redis

Cache

Weather

Country data

Doctor cache

Medical guidelines

Dashboard summaries

Never cache

JWT

Medical records

Passwords

---

# Security

Middleware

- HTTPS only
- Secure headers
- CORS
- CSP
- Rate limit
- JWT validation
- Input sanitization

---

# Configuration

Loaded from

```
.env
```

Never hardcode

- Secrets
- Keys
- Tokens
- Passwords

Configuration class

```
Settings
```

Using Pydantic Settings.

---

# OpenAPI

Generated automatically.

Every endpoint includes

- Summary
- Description
- Request example
- Response example
- Error responses
- Authentication

Frontend client generated from schema.

---

# Testing Strategy

Unit

Repository

Service

API

Integration

AI orchestration

Worker

Performance

Security

Coverage requirement

```
>=90%
```

---

# Coding Standards

- Ruff
- Black
- mypy (strict)
- pre-commit
- Conventional Commits

No `print()`.

No `TODO` in production.

No commented dead code.

Functions should generally remain under ~50 lines unless justified.

---

# Performance Targets

Authentication

<100ms

Simple CRUD

<150ms

Dashboard

<500ms

Chat (excluding LLM latency)

<300ms

File upload acknowledgement

<500ms

Reminder creation

<150ms

---

# Definition of Done

A backend feature is complete only if:

- API implemented
- Service implemented
- Repository implemented
- Tests passing
- OpenAPI updated
- Migrations created
- Logging added
- Authorization enforced
- Documentation complete
- Async implementation
- Type checking passes
- Lint passes
- Docker build succeeds
- No security findings remain