# Wellio System Architecture

Version: 1.0

---

# 1. Overview

Wellio is an AI-first, event-driven, microservice-ready platform. The system is modular, asynchronous, horizontally scalable, and production-ready.

The backend exposes OpenAPI-first REST APIs. The AI orchestrates all tools through MCP. Long-term user context is stored as vector memory and structured health records.

---

# 2. High-Level Architecture

```text
                        ┌────────────────────────┐
                        │      Vue Frontend      │
                        │ Vue3 + TS + Pinia      │
                        └──────────┬─────────────┘
                                   │
                            HTTPS / REST
                                   │
                     ┌─────────────▼─────────────┐
                     │         Nginx             │
                     └─────────────┬─────────────┘
                                   │
                     ┌─────────────▼─────────────┐
                     │      FastAPI Gateway      │
                     └─────────────┬─────────────┘
                                   │
      ┌──────────────┬─────────────┼──────────────┬──────────────┐
      ▼              ▼             ▼              ▼              ▼
 Authentication   AI Service   Health API   Reminder API   Upload API
      │              │             │              │              │
      └──────────────┴──────┬──────┴──────────────┴──────────────┘
                             │
                   Domain Services Layer
                             │
         ┌──────────┬────────┼────────┬──────────┐
         ▼          ▼        ▼        ▼          ▼
     PostgreSQL   Redis    Qdrant   MinIO     Celery
```

---

# 3. Core Components

## Frontend

Responsibilities

- Authentication
- Chat
- Dashboard
- Calendar
- Upload
- Profile
- Health Passport
- Doctor Summary
- Appointment Search
- Settings

Technology

- Vue 3
- TypeScript
- TailwindCSS
- Pinia
- Vue Router
- TanStack Query
- Apache ECharts

---

## API Gateway

Responsibilities

- JWT validation
- Rate limiting
- Request validation
- OpenAPI
- Logging
- Tracing
- Versioning

Never contains business logic.

---

## AI Service

Responsibilities

- Conversation orchestration
- Prompt management
- Tool calling
- MCP orchestration
- Memory retrieval
- Response generation
- Health Passport updates
- Reminder suggestions

Never accesses database directly.

---

## Health Service

Responsible for

- Health Passport
- Diseases
- Allergies
- Medications
- Lifestyle
- Goals
- Risk Factors

---

## Upload Service

Responsible for

- File upload
- Virus scan
- OCR
- Metadata extraction
- Storage
- Embedding requests

---

## Reminder Service

Responsible for

- Scheduling
- Repeating reminders
- Notifications
- Calendar integration
- Timezone handling

---

## Doctor Service

Responsible for

- Physician summaries
- Prescriptions
- Visit history
- Diagnoses

---

## Appointment Service

Responsible for

- Specialty selection
- City/province lookup
- Crawler integration
- Ranking
- External links

---

## Dashboard Service

Responsible for

- Health score
- Timelines
- Trends
- Charts
- KPIs

---

# 4. AI Architecture

```text
User

↓

Conversation

↓

System Prompt

↓

Conversation Memory

↓

Health Passport

↓

Vector Retrieval

↓

Relevant Memories

↓

Tool Decision

↓

Tool Calling

↓

LLM

↓

Response

↓

Memory Update

↓

Database + Vector Store
```

---

# 5. MCP Architecture

Every external capability is exposed as an MCP tool.

The LLM never calls APIs directly.

```text
AI

↓

MCP

↓

Weather Tool

↓

Reminder Tool

↓

OCR Tool

↓

Lab Tool

↓

Imaging Tool

↓

Crawler Tool

↓

Calendar Tool

↓

Medication Tool

↓

Search Tool
```

Rules

- One tool per responsibility
- Stateless execution
- Permission validation
- Execution logging
- Timeout handling
- Retry policy

---

# 6. Backend Layering

```text
API

↓

DTO

↓

Service

↓

Repository

↓

ORM

↓

Database
```

Rules

- No business logic inside routes
- No SQL inside services
- No ORM inside routes
- Repository owns persistence
- Service owns business rules

---

# 7. Event Flow

Major events

UserRegistered

InitializationCompleted

HealthPassportUpdated

MedicalFileUploaded

EmbeddingCreated

ReminderCreated

ReminderTriggered

DoctorReportGenerated

PrescriptionAdded

MedicationStarted

MedicationStopped

LabAnalyzed

ImagingAnalyzed

AppointmentSuggested

EmergencyDetected

Every event is logged.

---

# 8. Authentication Flow

```text
Login

↓

JWT

↓

Access Token

↓

Refresh Token

↓

Authenticated Request

↓

Permission Check

↓

Business Logic
```

Future

- MFA
- Passkeys
- OAuth

---

# 9. Upload Pipeline

```text
Upload

↓

Virus Scan

↓

Metadata

↓

OCR

↓

Classification

↓

Medical Extraction

↓

Embedding

↓

Object Storage

↓

Structured Data

↓

Memory Update
```

Supported

- PDF
- PNG
- JPG
- HEIC
- DICOM
- CSV
- TXT

---

# 10. OCR Pipeline

Extract

- Text
- Tables
- Lab Values
- Dates
- Doctor Names
- Hospital Names
- Units

Normalize

↓

Validate

↓

Store

↓

Embed

---

# 11. Laboratory Pipeline

Document

↓

OCR

↓

Medical Parser

↓

Structured Values

↓

Reference Range

↓

Timeline

↓

Trend Analysis

↓

Dashboard Update

↓

Reminder Suggestions

---

# 12. Imaging Pipeline

Image

↓

Metadata

↓

AI Vision

↓

Findings

↓

Confidence

↓

Recommendation

↓

Memory

↓

Dashboard

---

# 13. Vector Memory Architecture

```text
Conversation

↓

Chunking

↓

Metadata

↓

Embedding

↓

Qdrant

↓

Semantic Retrieval

↓

LLM Context
```

Metadata

- Date
- Category
- Confidence
- Source
- Tags
- User ID

---

# 14. Health Passport Lifecycle

Initialization

↓

Medical Uploads

↓

Doctor Visits

↓

Medications

↓

Lifestyle Changes

↓

Symptoms

↓

Lab Trends

↓

Continuous Updates

The passport is always current.

---

# 15. Reminder Lifecycle

AI detects need

↓

Create Draft

↓

User Confirmation

↓

Persist

↓

Scheduler

↓

Notification

↓

Completion

↓

History

---

# 16. Dashboard Architecture

Widgets

- Health Score
- Risk Cards
- Medication Status
- Timeline
- Calendar
- Upcoming Reminders
- Latest Reports
- Laboratory Trends
- Lifestyle Metrics

Charts

- Line
- Area
- Bar
- Scatter
- Timeline

---

# 17. Doctor Summary Pipeline

Health Passport

+

Memory

+

Latest Labs

+

Imaging

+

Symptoms

↓

AI Summarization

↓

Structured Report

↓

Export

---

# 18. Appointment Architecture

```text
Symptoms

↓

AI

↓

Determine Specialty

↓

Crawler Tool

↓

Province

↓

City

↓

Top 10 Physicians

↓

External Profile
```

---

# 19. Notification Architecture

Sources

- Reminder
- Lab Follow-up
- Medication
- Doctor Visit
- AI Recommendation

Channels

- In-app
- Push

Future

- SMS
- Email
- Telegram

---

# 20. Database Architecture

Primary Database

PostgreSQL

Stores

- Users
- Health Passport
- Medical History
- Reminders
- Chats
- Events
- Settings

---

# 21. Object Storage

MinIO

Stores

- Original uploads
- Images
- DICOM
- PDFs
- Exports

Files are immutable.

---

# 22. Cache

Redis

Stores

- Sessions
- Rate limits
- Temporary tool results
- Background jobs
- AI response cache

Never stores sensitive medical records permanently.

---

# 23. Background Workers

Celery Workers execute

- OCR
- Embeddings
- Reminder scheduling
- Notifications
- Dashboard regeneration
- Report generation
- Crawling
- Cleanup

---

# 24. Observability

Logging

Metrics

Tracing

Health checks

Audit logs

Performance metrics

Prompt/tool execution logs

Alerting

---

# 25. Security Boundaries

Frontend never accesses database.

AI never bypasses services.

Tools never access unrelated resources.

Every request is authenticated unless explicitly public.

Every upload is validated.

Every tool execution is audited.

---

# 26. Scalability Strategy

Horizontal API scaling

Independent AI workers

Independent OCR workers

Independent embedding workers

Dedicated vector database

Dedicated scheduler workers

CDN for static assets

Stateless application containers

---

# 27. Disaster Recovery

Nightly database backups

Object storage replication

Vector snapshot backups

Infrastructure as Code

Health checks

Automatic restart

Graceful degradation if AI or tools are unavailable

---

# 28. Future Architecture Extensions

- Wearable integrations (Apple Health, Google Fit)
- FHIR interoperability
- HL7 support
- Multi-tenant healthcare organizations
- Physician portal
- Telemedicine
- Insurance integrations
- Pharmacy integrations
- Multi-model AI routing
- Offline-first mobile clients
- Federated learning (subject to regulatory approval)