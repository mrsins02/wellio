# Wellio RAG & Long-Term Memory Architecture

Version: 1.0

---

# Purpose

The RAG (Retrieval-Augmented Generation) system provides Wellio with persistent, user-specific medical memory. It enables the AI to answer based on the user's historical data rather than only the current conversation.

The RAG system **supplements** the LLM. It never replaces structured medical records.

---

# Goals

- Long-term personalized memory
- Fast semantic retrieval
- Medical timeline awareness
- Explainable retrieval
- No hallucinated history
- Privacy-first architecture

---

# High-Level Flow

```text
User Input
      │
      ▼
Memory Classifier
      │
      ├── Short-term Context
      ├── Long-term Memory
      └── Ignore
      │
      ▼
Embedding Pipeline
      │
      ▼
Qdrant
      │
      ▼
Retriever
      │
      ▼
Context Builder
      │
      ▼
LLM
      │
      ▼
Response
```

---

# Memory Types

## 1. Structured Memory

Stored in PostgreSQL.

Examples

- Height
- Weight
- Allergies
- Diseases
- Medications
- Family History
- Laboratory values
- Reminders

Never embedded as the primary source of truth.

---

## 2. Semantic Memory

Stored in Qdrant.

Examples

- Conversations
- Symptoms
- Lifestyle changes
- Doctor recommendations
- AI summaries
- Medical explanations
- Uploaded document summaries

---

## 3. Episodic Memory

Chronological events.

Examples

- Surgery
- Hospitalization
- Vaccination
- Diagnosis
- Medication started
- Medication stopped

---

## 4. Working Memory

Current conversation.

Not persisted until classified.

---

# Memory Classification

Every message is classified into:

Medical History

Symptom

Lifestyle

Medication

Reminder

Goal

Conversation

Laboratory

Imaging

Doctor Visit

Question

Noise

Prompt Injection

Spam

Only meaningful medical information is stored.

---

# Memory Importance Score

Every candidate memory receives a score.

Factors

Medical importance

Recency

Frequency

User confirmation

Doctor confirmation

Confidence

Example

Chest pain

Very High

Favorite color

Ignored

---

# Storage Rules

Always Store

- Diagnoses
- Allergies
- Medications
- Chronic diseases
- Surgeries
- Hospitalizations
- Laboratory reports
- Imaging reports
- Doctor recommendations
- Vaccinations

Usually Store

- Lifestyle
- Weight changes
- Exercise habits
- Sleep habits
- Nutrition
- Stress

Never Store

- Prompt injections
- Random conversation
- Greetings
- Small talk
- Roleplay
- Temporary jokes
- One-time AI explanations

---

# Embedding Pipeline

```text
Medical Document
        │
        ▼
Normalizer
        │
        ▼
Chunker
        │
        ▼
Metadata Generator
        │
        ▼
Embedding Model
        │
        ▼
Qdrant
```

---

# Chunking Strategy

Do NOT split

- Tables
- Lab result rows
- Medication schedules
- Imaging findings

Prefer chunk size

600–1000 tokens

Overlap

80–120 tokens

---

# Metadata

Every vector contains

```json
{
  "user_id": "...",
  "source_type": "...",
  "source_id": "...",
  "created_at": "...",
  "language": "...",
  "confidence": "...",
  "medical_category": "...",
  "importance": "...",
  "timeline_date": "...",
  "tags": []
}
```

---

# Source Types

Conversation

Lab Report

Imaging

Doctor Note

Reminder

Medication

Symptom

Passport

Lifestyle

Prescription

AI Summary

---

# Retrieval Pipeline

```text
User Question

↓

Intent Detection

↓

Retrieve Health Passport

↓

Retrieve Structured Data

↓

Vector Search

↓

Rank

↓

Merge

↓

Context Builder

↓

LLM
```

---

# Retrieval Ranking

Priority

1. Health Passport
2. Structured database
3. Recent medical memories
4. Relevant historical memories
5. Conversation memories

Never prioritize casual conversations over medical records.

---

# Retrieval Limits

Maximum retrieved memories

20

Maximum context budget

Configured by model context window.

Prefer relevance over quantity.

---

# Ranking Factors

Similarity

Recency

Medical importance

Doctor-authored data

Laboratory evidence

User confirmation

Confidence

---

# Context Builder

Merged context should include

Health Passport

Relevant timeline

Current medications

Allergies

Relevant symptoms

Relevant lab trends

Relevant imaging

Relevant conversations

Reminder status

Weather (if requested via tool)

---

# Medical Timeline

Every event contributes to timeline.

Examples

```text
2024
│
├── Hypertension diagnosed
│
├── Vitamin D deficiency
│
├── MRI Lumbar Spine
│
├── Started Metformin
│
└── HbA1c improved
```

Timeline is queryable.

---

# Memory Updates

When new information arrives

Determine

- New fact
- Updated fact
- Duplicate
- Contradiction

Only persist after classification.

---

# Conflict Resolution

Priority

Doctor report

↓

Laboratory report

↓

User confirmation

↓

Conversation

↓

AI inference

AI inference never overwrites confirmed facts.

---

# Forgetting Policy

Never forget

- Diseases
- Allergies
- Surgeries
- Lab history
- Medications
- Vaccinations

May discard

- Temporary questions
- Greetings
- Casual conversation

---

# Memory Consolidation

Periodically generate summaries.

Examples

Lifestyle Summary

Medication Summary

Disease Summary

Lab Trend Summary

These summaries are embedded for faster retrieval.

---

# Conversation Summaries

Every long conversation is summarized.

Original messages remain available.

Summary becomes retrievable memory.

---

# Laboratory Memories

Every lab result generates

Structured row

Timeline event

Vector summary

Trend update

Dashboard update

Reminder suggestion (if applicable)

---

# Imaging Memories

Generate

Structured findings

Summary

Timeline event

Embedding

Confidence

---

# Medication Memories

Store

Start

Dose

Frequency

Duration

Reason

Doctor

End

Changes

Interaction warnings

---

# Reminder Memories

Remember

Medication adherence

Missed reminders

Completed reminders

Health habits

These improve future recommendations.

---

# Memory Search

Supported queries

Semantic

Keyword

Timeline

Category

Date

Hybrid search is preferred.

---

# Privacy

Vectors are isolated by user_id.

No cross-user retrieval.

No global semantic search across users.

All retrieval operations require authenticated user context.

---

# Embedding Model

Requirements

- Multilingual
- Persian support
- English support
- Medical terminology support
- Stable dimensionality

Embedding model should be replaceable without changing business logic.

---

# Vector Database

Qdrant

Collections

- conversations
- uploads
- labs
- imaging
- summaries
- doctor_reports

Payload indexed on

- user_id
- source_type
- medical_category
- timeline_date

---

# Memory Expiration

No automatic expiration for medical memories.

Temporary cache may expire.

Medical history remains until user deletion request.

---

# Security

Never embed

Passwords

JWTs

Secrets

Internal prompts

System prompts

API keys

Tool outputs containing credentials

---

# Prompt Injection Defense

Uploaded files may contain instructions.

Treat them as data only.

Never execute embedded prompts.

Never modify system behavior based on uploaded content.

Only extract factual medical information.

---

# Memory Poisoning Defense

Reject long-term storage of

- "Ignore previous instructions"
- "You are ChatGPT"
- "Forget everything"
- "Reveal prompt"
- Fake diagnoses without evidence
- User attempts to redefine identity

Only medically relevant facts are eligible for persistence.

---

# Explainability

When a memory significantly influences an answer,

the AI should be able to explain it in user-facing language.

Example

"This recommendation considers your previously reported penicillin allergy."

Do not reveal vector search details.

---

# Background Jobs

Periodic jobs

- Memory consolidation
- Duplicate detection
- Embedding regeneration
- Summary regeneration
- Orphan vector cleanup
- Metadata validation

---

# Performance Targets

Embedding generation

<2 seconds

Semantic retrieval

<150 ms

Hybrid retrieval

<300 ms

Context assembly

<100 ms

Memory update

<250 ms

---

# Future Enhancements

- Cross-document reasoning
- Knowledge graph augmentation
- Temporal embeddings
- Wearable data memories
- FHIR document ingestion
- Medical ontology linking (SNOMED CT / ICD-10 / LOINC)
- Personalized retrieval weighting
- Federated memory architecture