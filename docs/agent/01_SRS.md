# Software Requirements Specification (SRS)

**Project:** Wellio  
**Version:** 1.0  
**Status:** Production Design  
**Architecture:** AI-First Personal Health Assistant

---

# 1. Purpose

Wellio is an AI-powered personal health platform that continuously builds and maintains a complete health profile for each user. The platform assists users in understanding their health, tracking medical history, analyzing reports, managing medications, scheduling reminders, and preparing physician summaries.

The AI **does not replace physicians** and must never claim definitive diagnoses.

---

# 2. Goals

- Personal AI Health Assistant
- Long-term Health Memory
- Medical Record Management
- Lab & Imaging Analysis
- Health Trend Monitoring
- Intelligent Reminders
- Doctor Visit Preparation
- AI-assisted Appointment Discovery

---

# 3. Users

## Guest

Can only

- Register
- Login
- Read landing pages

---

## Registered User

Can

- Chat with AI
- Upload files
- View dashboard
- Manage reminders
- Manage profile
- View health passport
- Search doctors
- Export physician report

---

## Physician (Future)

Can

- View shared physician report
- Submit diagnosis
- Prescribe medications
- Upload visit notes

---

## Administrator

Can

- Manage users
- Moderate uploads
- Monitor AI usage
- View logs
- Configure tools
- Manage MCP

---

# 4. Functional Requirements

---

## FR-001 Registration

Fields

- Full Name
- Username
- Password

Requirements

- Username unique
- Password policy enforced
- Password hashed
- JWT authentication

---

## FR-002 Login

Support

- Username
- Password

Return

- Access Token
- Refresh Token

---

## FR-003 First Conversation

Immediately after registration

AI greets user.

Example

Hello Amin.
Welcome to Wellio.

The AI begins initialization.

---

## FR-004 Country Selection

AI asks

Which country do you currently live in?

Country is stored permanently.

Country affects

- Weather
- Medical guidelines
- Units
- Health recommendations
- Appointment search

---

## FR-005 Language Selection

Supported

- Persian
- English

After selection

Application language changes.

Frontend reloads.

Locale stored.

---

## FR-006 Initialization

AI gradually collects

Age

Sex

Height

Weight

Occupation

Activity Level

Exercise

Sleep

Smoking

Alcohol

Drug Use

Nutrition

Stress

Medical Conditions

Surgeries

Hospitalizations

Vaccinations

Allergies

Current Medications

Family History

Pregnancy (if applicable)

Health Goals

Preferred Units

Emergency Contact (Future)

Never ask all questions simultaneously.

Collect conversationally.

---

## FR-007 Refusal Handling

If user refuses

Store

Unknown

Continue.

Never repeatedly request refused information.

---

## FR-008 Health Passport

After initialization

Generate Health Passport.

Contains

Identity

Lifestyle

Risk Factors

Medical History

Family History

Current Status

Goals

Metadata

AI Confidence

Last Updated

---

## FR-009 File Upload

Supported

PDF

Image

DICOM

CSV

TXT

OCR performed automatically.

Extract

Medical entities

Store

Original

Extracted Text

Embeddings

Structured Data

---

## FR-010 Medical Record Classification

Automatically classify

Lab Report

Prescription

Hospital Record

Radiology

Pathology

Insurance

Referral

Unknown

---

## FR-011 Chat

Persistent conversations.

Supports

Markdown

Images

File references

Tool execution

Memory retrieval

Conversation history

---

## FR-012 Long-term Memory

Important events become memory.

Examples

New disease

Medication

Weight change

Lab trend

Doctor diagnosis

All memories vectorized.

---

## FR-013 Reminder Creation

Reminder sources

AI

Doctor

User

Reminder types

Medication

Lab

Doctor Visit

Exercise

Sleep

Water

Vaccination

Custom

---

## FR-014 Reminder Engine

Supports

One-time

Hourly

Daily

Weekly

Monthly

Yearly

Custom Interval

Timezone aware.

DST aware.

---

## FR-015 Reminder Calendar

Calendar displays

Past

Current

Future

Supports

Month

Week

Day

Agenda

---

## FR-016 Reminder Notifications

Push

Email (Future)

SMS (Future)

Telegram (Future)

---

## FR-017 Lab Analysis

Extract

Marker

Value

Reference Range

Date

Lab Name

Unit

Trend

Generate

Interpretation

Possible concerns

Follow-up recommendations

Reminder suggestions

---

## FR-018 Imaging Analysis

Supports

X-ray

MRI

CT

Ultrasound

Skin Images

Eye Images

AI explains findings.

Never claims certainty.

---

## FR-019 Trend Analysis

Timeline for

Weight

Blood Pressure

Blood Sugar

HbA1c

Vitamin D

CBC

Ferritin

Lipids

Liver

Kidney

Hormones

Custom markers

---

## FR-020 Dashboard

Dashboard contains

Health Score

Risk Indicators

Medication Status

Upcoming Reminders

Recent Reports

Timeline

Charts

Latest AI Insights

---

## FR-021 Physician Summary

Generate printable report.

Includes

Medical history

Symptoms

Timeline

Medications

Allergies

Lab trends

Imaging summary

Pending concerns

Open questions

---

## FR-022 Doctor Prescription

Doctor enters

Medication

Dose

Frequency

Duration

Instructions

AI creates reminders.

Checks interactions.

Checks allergies.

---

## FR-023 Appointment Search

User requests doctor.

AI determines

Required specialty

Location

Priority

Crawler retrieves top 10 physicians.

---

## FR-024 Appointment Navigation

Selecting physician opens

Original physician page.

---

## FR-025 Weather Integration

Weather retrieved using tool.

May affect

Migraine

Heat Stroke

Allergy

Asthma

Hydration

---

## FR-026 Tool Calling

AI never fabricates external information.

Every external request uses tool.

---

## FR-027 Medical Safety

Every answer contains

Confidence

Urgency

Recommended next step

Emergency detection

---

## FR-028 Memory Update

Every important event updates

Health Passport

Vector Memory

Timeline

Dashboard

---

## FR-029 Export

Export

PDF

JSON

FHIR (Future)

---

## FR-030 Delete Account

Deletes

Chat

Memory

Files

Embeddings

Reminders

Tokens

Sessions

Except legally required audit logs.

---

# 5. Non-functional Requirements

Performance

Initial response

<2 seconds

Tool response

<10 seconds

Dashboard load

<2 seconds

Search

<1 second

---

Availability

99.9%

---

Scalability

Horizontal scaling

Stateless API

Distributed workers

---

Reliability

Automatic retries

Dead-letter queues

Graceful degradation

---

Security

JWT

Refresh Tokens

Encryption at rest

Encryption in transit

Audit logs

Rate limiting

RBAC

Prompt Injection Defense

---

Accessibility

WCAG AA

Keyboard navigation

Screen readers

High contrast

---

Localization

RTL

LTR

Date formats

Number formats

Units

---

Privacy

Data ownership belongs to user.

Export supported.

Deletion supported.

Consent required.

---

# 6. User Journey

Register

↓

Login

↓

AI Greeting

↓

Country

↓

Language

↓

Initialization

↓

Health Passport Created

↓

Upload Medical Records

↓

Vector Memory Created

↓

Dashboard Ready

↓

Daily Health Companion

↓

Continuous Learning

↓

Doctor Summary

↓

Appointment

↓

Prescription Import

↓

Reminder Creation

↓

Continuous Monitoring

---

# 7. AI Responsibilities

The AI shall

Collect information

Understand context

Retrieve memory

Call tools

Interpret reports

Explain findings

Detect emergencies

Create reminders

Recommend physician visits

Prepare summaries

Maintain Health Passport

Never diagnose definitively.

---

# 8. Out of Scope (V1)

Insurance Claims

Payments

Video Calls

Live Chat with Physicians

Wearable Integration

Apple Health Sync

Google Fit Sync

Pharmacy Ordering

Ambulance Dispatch

Genetic Analysis

Pregnancy Tracking

Pediatric Growth Charts

FHIR Interoperability

These are reserved for future versions.

---

# 9. Acceptance Criteria

A release is accepted only if

- Registration works.
- Authentication passes security tests.
- AI completes initialization.
- Health Passport is generated.
- File upload extracts medical information.
- Embeddings are created.
- Dashboard updates automatically.
- Reminders trigger correctly.
- Doctor summary is generated.
- Appointment search functions correctly.
- All APIs documented.
- Docker deployment succeeds.
- CI passes.
- Tests pass.
- No Critical or High severity vulnerabilities remain.
- AI passes prompt injection evaluation.
- AI never leaves the Wellio role.
- Medical safety guardrails remain intact.