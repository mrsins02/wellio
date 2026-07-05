# Wellio Database Design

Version: 1.0

Database: PostgreSQL 17

ORM: SQLAlchemy 2

Migration: Alembic

Naming Convention: snake_case

Timezone: UTC

Soft Delete: Yes

Audit: Yes

---

# Design Principles

- UUID primary keys
- Timestamps on every table
- Soft delete where applicable
- Immutable medical history
- FK constraints everywhere
- Indexed search fields
- No duplicated medical data
- Audit every sensitive change

---

# Common Columns

Every table contains

```text
id UUID PK

created_at TIMESTAMP WITH TZ

updated_at TIMESTAMP WITH TZ

deleted_at TIMESTAMP NULL
```

---

# users

Stores authentication.

| Column | Type |
|----------|------|
| id | UUID |
| full_name | TEXT |
| username | TEXT UNIQUE |
| password_hash | TEXT |
| language | VARCHAR(5) |
| country_code | VARCHAR(5) |
| is_active | BOOL |
| last_login_at | TIMESTAMP |

Indexes

- username
- country_code

---

# user_settings

| Column |
|---------|
| id |
| user_id |
| timezone |
| units |
| dark_mode |
| notification_settings |
| ai_preferences |

---

# health_passports

One per user.

| Column |
|---------|
| id |
| user_id |
| age |
| biological_sex |
| gender_identity (optional) |
| height_cm |
| weight_kg |
| bmi |
| occupation |
| work_type |
| activity_level |
| sleep_hours |
| smoking |
| alcohol |
| stress_level |
| diet |
| health_score |
| ai_summary |
| completed |

---

# chronic_conditions

| Column |
|---------|
| id |
| passport_id |
| disease_name |
| diagnosed_at |
| status |
| notes |

---

# allergies

| Column |
|---------|
| id |
| passport_id |
| allergy_type |
| allergen |
| severity |
| reaction |
| notes |

---

# medications

Current medications.

| Column |
|---------|
| id |
| passport_id |
| medication_name |
| dose |
| unit |
| frequency |
| duration |
| prescribed_by |
| started_at |
| ended_at |
| active |

---

# medication_history

Immutable history.

Every medication change creates new row.

---

# surgeries

| Column |
|---------|
| id |
| passport_id |
| surgery_name |
| surgery_date |
| hospital |
| complications |
| notes |

---

# hospitalizations

| Column |
|---------|
| id |
| passport_id |
| hospital |
| admission_date |
| discharge_date |
| diagnosis |

---

# family_history

| Column |
|---------|
| id |
| passport_id |
| relation |
| disease |
| age_of_onset |

---

# vaccinations

| Column |
|---------|
| id |
| passport_id |
| vaccine |
| dose |
| date |

---

# lifestyle

| Column |
|---------|
| id |
| passport_id |
| exercise_type |
| exercise_frequency |
| nutrition |
| water_per_day |
| sleep_schedule |

---

# health_goals

| Column |
|---------|
| id |
| passport_id |
| title |
| description |
| target_date |
| status |

---

# conversations

Conversation list.

| Column |
|---------|
| id |
| user_id |
| title |
| archived |

---

# messages

Every chat message.

| Column |
|---------|
| id |
| conversation_id |
| role |
| content |
| token_count |
| model |
| created_at |

Indexes

conversation_id

role

---

# message_embeddings

| Column |
|---------|
| id |
| message_id |
| embedding_id |
| vector_metadata |

---

# uploads

Original uploaded files.

| Column |
|---------|
| id |
| user_id |
| object_key |
| filename |
| mime_type |
| file_size |
| checksum |
| upload_type |
| upload_status |

---

# extracted_documents

OCR output.

| Column |
|---------|
| id |
| upload_id |
| extracted_text |
| language |
| confidence |

---

# document_embeddings

| Column |
|---------|
| id |
| upload_id |
| vector_id |
| metadata |

---

# laboratory_reports

One uploaded report.

| Column |
|---------|
| id |
| upload_id |
| laboratory |
| report_date |

---

# laboratory_results

Every laboratory marker.

| Column |
|---------|
| id |
| report_id |
| marker |
| value |
| unit |
| reference_min |
| reference_max |
| interpretation |

Indexes

marker

report_id

---

# imaging_reports

| Column |
|---------|
| id |
| upload_id |
| imaging_type |
| body_part |
| report |

---

# imaging_findings

| Column |
|---------|
| id |
| imaging_report_id |
| finding |
| severity |
| confidence |

---

# reminders

| Column |
|---------|
| id |
| user_id |
| title |
| description |
| reminder_type |
| schedule_type |
| timezone |
| start_at |
| end_at |
| priority |
| active |

---

# reminder_occurrences

Stores execution history.

| Column |
|---------|
| id |
| reminder_id |
| scheduled_for |
| executed_at |
| completed |

---

# calendar_events

| Column |
|---------|
| id |
| user_id |
| title |
| event_type |
| starts_at |
| ends_at |

---

# symptoms

Every symptom user reports.

| Column |
|---------|
| id |
| user_id |
| symptom |
| started_at |
| duration |
| severity |
| notes |

---

# diagnoses

Doctor diagnoses.

| Column |
|---------|
| id |
| user_id |
| physician |
| diagnosis |
| diagnosed_at |

---

# physician_reports

Generated summaries.

| Column |
|---------|
| id |
| user_id |
| report |
| generated_at |

---

# prescriptions

| Column |
|---------|
| id |
| diagnosis_id |
| physician |
| created_at |

---

# prescription_items

| Column |
|---------|
| id |
| prescription_id |
| medication |
| dose |
| interval |
| duration |
| reminder_enabled |

---

# appointments

| Column |
|---------|
| id |
| user_id |
| physician_name |
| specialty |
| city |
| appointment_time |
| source_url |

---

# health_scores

Historical score.

| Column |
|---------|
| id |
| user_id |
| score |
| calculated_at |
| explanation |

---

# ai_insights

| Column |
|---------|
| id |
| user_id |
| insight |
| confidence |
| urgency |
| generated_at |

---

# tool_execution_logs

| Column |
|---------|
| id |
| tool_name |
| user_id |
| execution_time |
| success |
| latency |
| request_hash |

---

# audit_logs

Immutable.

| Column |
|---------|
| id |
| actor |
| action |
| resource |
| resource_id |
| ip |
| user_agent |
| timestamp |

---

# notifications

| Column |
|---------|
| id |
| user_id |
| title |
| body |
| type |
| sent |
| read |

---

# sessions

| Column |
|---------|
| id |
| user_id |
| refresh_token_hash |
| expires_at |
| revoked |

---

# api_keys (Future)

For MCP integrations.

---

# countries

Reference table.

Contains

- ISO
- Name
- Timezone
- Language
- Units

---

# provinces

Reference table.

---

# cities

Reference table.

---

# specialties

Medical specialties.

Used by crawler.

---

# hospitals

Future.

---

# physician_cache

Crawler cache.

| Column |
|---------|
| id |
| physician_name |
| specialty |
| city |
| source |
| url |
| last_crawled |

---

# weather_cache

Temporary cache.

---

# vector_memory_index

Metadata only.

Actual vectors stored in Qdrant.

| Column |
|---------|
| id |
| user_id |
| vector_id |
| source_type |
| source_id |
| created_at |

---

# Relationships

```text
User
 ├── HealthPassport
 │      ├── Allergies
 │      ├── Conditions
 │      ├── Lifestyle
 │      ├── Goals
 │      ├── Vaccinations
 │      ├── Medications
 │      ├── Surgeries
 │      └── FamilyHistory
 │
 ├── Conversations
 │      └── Messages
 │              └── Embeddings
 │
 ├── Uploads
 │      ├── OCR
 │      ├── Embeddings
 │      ├── LaboratoryReports
 │      │       └── LaboratoryResults
 │      └── ImagingReports
 │              └── ImagingFindings
 │
 ├── Reminders
 │      └── ReminderOccurrences
 │
 ├── CalendarEvents
 │
 ├── Diagnoses
 │      └── Prescriptions
 │              └── PrescriptionItems
 │
 ├── Appointments
 │
 ├── Symptoms
 │
 ├── Notifications
 │
 ├── Sessions
 │
 └── HealthScores
```

# Indexing Strategy

Critical indexes

- username
- user_id
- passport_id
- conversation_id
- report_date
- marker
- reminder execution time
- appointment_time
- diagnosis date
- upload_type
- created_at
- vector_id

# Partitioning (Future)

Partition by month:

- messages
- audit_logs
- notifications
- reminder_occurrences
- tool_execution_logs

# Retention

Never delete:

- Medical history
- Lab history
- Diagnoses
- Prescriptions

Soft delete:

- Chats
- Reminders
- Uploads (logical)

Hard delete only after verified account deletion request and retention policy compliance.