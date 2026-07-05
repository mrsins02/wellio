# Wellio Frontend Architecture

Version: 1.0

Framework: Vue 3

Language: TypeScript

Bundler: Vite

Architecture: Feature-Based + Component Driven

---

# Tech Stack

Core

- Vue 3
- TypeScript
- Vite

Routing

- Vue Router

State

- Pinia

Server State

- TanStack Query

Forms

- vee-validate
- zod

Styling

- TailwindCSS
- shadcn-vue
- CSS Variables

Charts

- Apache ECharts

Icons

- Lucide Icons

Animation

- Motion One

Internationalization

- vue-i18n

---

# Goals

- Production Ready
- Responsive
- Accessible
- Fast
- Modular
- Medical-grade UI
- AI-first experience

---

# Folder Structure

```
src/

├── api/
│
├── assets/
│
├── components/
│   ├── common/
│   ├── ui/
│   ├── layout/
│   ├── charts/
│   ├── forms/
│   ├── chat/
│   ├── dashboard/
│   ├── upload/
│   ├── reminder/
│   ├── doctor/
│   └── health/
│
├── composables/
│
├── features/
│   ├── auth/
│   ├── onboarding/
│   ├── chat/
│   ├── dashboard/
│   ├── reminders/
│   ├── uploads/
│   ├── doctor/
│   ├── appointments/
│   ├── profile/
│   └── settings/
│
├── layouts/
│
├── locales/
│
├── router/
│
├── stores/
│
├── styles/
│
├── types/
│
├── utils/
│
├── views/
│
├── App.vue
│
└── main.ts
```

---

# Layout Structure

```
App

↓

Auth Layout

↓

Main Layout

↓

Sidebar

↓

Topbar

↓

Page

↓

Components
```

---

# Application Flow

```
Splash

↓

Login

↓

Register

↓

AI Onboarding

↓

Health Passport

↓

Dashboard

↓

Daily Usage
```

---

# Routing

```
/

login

register

chat

dashboard

passport

timeline

uploads

reminders

calendar

doctor-report

appointments

profile

settings

notifications

404
```

All routes except auth require authentication.

---

# Layouts

## AuthLayout

Contains

- Login
- Register

No sidebar.

---

## MainLayout

Contains

- Sidebar
- Header
- Notification Center
- AI Status
- Main Content

---

# Sidebar

Sections

Dashboard

Chat

Health Passport

Timeline

Uploads

Reminders

Calendar

Doctor Summary

Appointments

Profile

Settings

Logout

---

# Top Navigation

Contains

Search

Notifications

Language Switcher

Profile Menu

AI Status

Connection Status

---

# Pages

## Dashboard

Widgets

Health Score

Recent AI Insights

Upcoming Reminders

Today's Tasks

Medication Status

Recent Uploads

Health Trends

Risk Alerts

Quick Actions

---

## Chat

Features

Streaming

Markdown

Image preview

Upload

Typing indicator

Tool status

Memory indicator

Conversation history

Suggested prompts

---

## Health Passport

Sections

Personal

Lifestyle

Medical History

Allergies

Medications

Vaccinations

Goals

Family History

Risk Factors

Completion Progress

---

## Timeline

Chronological medical events.

Includes

Symptoms

Uploads

Doctor Visits

Diagnoses

Medications

Reminders

Lab Reports

Imaging

---

## Uploads

Features

Drag & Drop

Progress

Preview

OCR Status

Analysis Status

History

Supported Types

---

## Dashboard Charts

Weight

Blood Pressure

Blood Sugar

HbA1c

Vitamin D

CBC

Lipids

Custom

Time filters

Week

Month

6 Months

Year

All

---

## Reminders

Views

List

Cards

Calendar

Features

Create

Edit

Delete

Pause

Resume

Repeat

---

## Calendar

Views

Day

Week

Month

Agenda

Displays

Medication

Appointments

Reminders

Lab Dates

Vaccinations

---

## Doctor Summary

Shows

Printable Report

Download PDF

Copy

Share

Medical Timeline

Latest Results

---

## Appointment Search

Filters

Country

Province

City

Specialty

Search

Shows

Top 10 Physicians

Profile Link

Clinic

Rating (if available)

---

## Profile

Edit

Name

Country

Language

Timezone

Units

Preferences

---

## Settings

Notifications

Privacy

Security

Theme

Language

AI Preferences

Export Data

Delete Account

---

# State Management

Pinia Stores

```
auth

user

chat

passport

dashboard

uploads

reminders

calendar

settings

notifications
```

Server state always managed by TanStack Query.

Pinia only stores UI state and session state.

---

# API Layer

```
src/api/

auth.ts

user.ts

passport.ts

chat.ts

upload.ts

dashboard.ts

reminder.ts

doctor.ts

appointment.ts
```

Generated from OpenAPI whenever possible.

Never duplicate DTOs manually.

---

# Components

Reusable UI

```
Button

Input

Card

Dialog

Modal

Drawer

Badge

Avatar

Tooltip

Tabs

Dropdown

Toast

Alert

Progress

Skeleton

Spinner

```

---

# Medical Components

HealthScoreCard

RiskCard

MedicationCard

LabValueCard

TimelineCard

SymptomCard

ReminderCard

DoctorCard

InsightCard

TrendChart

PassportSection

MedicalUploadCard

---

# Chat Components

Conversation

Message

AssistantMessage

UserMessage

TypingIndicator

StreamingText

UploadPreview

SuggestedQuestions

MemoryBadge

ToolExecutionBadge

---

# Form Components

Validated using

- vee-validate
- zod

Forms

Registration

Profile

Reminder

Medication

Health Passport

Upload Metadata

Doctor Notes

---

# Internationalization

Supported

Persian

English

RTL automatically enabled for Persian.

Language switch updates

- Routes
- Dates
- Numbers
- Calendar
- Direction

---

# Theme

Medical Dark

Primary

Blue

Secondary

Teal

Accent

Green

Critical

Red

Warning

Amber

Background

Dark Gray

Cards slightly lighter than background.

No pure black.

---

# Typography

Persian

Vazirmatn

English

Inter

Hierarchy

Display

Heading

Title

Body

Caption

---

# Responsive Breakpoints

Mobile

0–767px

Tablet

768–1023px

Desktop

1024–1439px

Large Desktop

1440px+

---

# Accessibility

WCAG AA

Keyboard Navigation

Screen Reader Labels

Focus Indicators

Reduced Motion Support

Minimum contrast ratio 4.5:1

---

# Error Handling

Global Error Boundary

Network Error Screen

Offline Screen

Unauthorized Redirect

Retry Actions

Graceful Degradation

---

# Loading States

Skeletons

Streaming Responses

Progress Indicators

Optimistic Updates (where safe)

No blocking UI.

---

# Notifications

Toast

In-App Inbox

Reminder Popups

Critical Medical Alerts

Background Sync Notifications

---

# Security

Never store

JWT in LocalStorage.

Store refresh token in secure HttpOnly cookie (preferred) or follow backend policy.

Escape all rendered HTML.

Sanitize Markdown.

Validate uploads client-side before sending.

---

# Performance

Lazy Loading

Route Splitting

Image Lazy Loading

Virtualized Lists

Component Code Splitting

Tree Shaking

Memoized Computations

---

# Testing

Unit

Vitest

Component

Vue Test Utils

E2E

Playwright

Coverage

>=90%

---

# Coding Standards

- Strict TypeScript
- ESLint
- Prettier
- No `any` (unless justified)
- Composition API only
- `<script setup>`
- Reusable composables
- Feature-first organization

---

# User Journey

```
Login

↓

AI Welcome

↓

Country

↓

Language

↓

Health Initialization

↓

Health Passport Created

↓

Dashboard

↓

Daily Conversation

↓

Medical Uploads

↓

Trend Monitoring

↓

Doctor Visit

↓

Summary Generation

↓

Continuous Health Companion
```

---

# Definition of Done

A frontend feature is complete only if:

- UI implemented
- Responsive
- Accessible
- Connected to API
- Loading state implemented
- Error state implemented
- Empty state implemented
- Dark theme compatible
- Internationalized
- Typed with TypeScript
- Unit tested
- E2E scenario covered
- No console errors
- Lighthouse Performance ≥ 90
- Lighthouse Accessibility ≥ 95
- Lighthouse Best Practices ≥ 95