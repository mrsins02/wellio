# Wellio Design System

Version: 1.0

Theme: Medical Dark

Design Language: Calm • Professional • Trustworthy • Minimal

---

# Design Philosophy

Wellio is not a social network.

It is not a gaming application.

It is not a crypto dashboard.

The interface should immediately communicate

- Trust
- Calmness
- Medical professionalism
- Precision
- Cleanliness

The UI should feel similar to the quality level of

- Apple Health
- Linear
- Notion Calendar
- Arc Browser
- Stripe Dashboard

without copying any product.

---

# Design Principles

- Minimal
- Calm
- Information First
- Large whitespace
- Rounded corners
- Soft shadows
- Soft gradients
- Glass effect only where useful
- Motion should communicate state
- Never distract from medical data

---

# Color Palette

## Background

Primary

```
#0F172A
```

Secondary

```
#111827
```

Surface

```
#1E293B
```

Card

```
#1B2536
```

Elevated Card

```
#243247
```

Border

```
#334155
```

Divider

```
#293548
```

---

# Primary

Medical Blue

```
#3B82F6
```

Hover

```
#60A5FA
```

Pressed

```
#2563EB
```

---

# Secondary

Medical Teal

```
#14B8A6
```

---

# Accent

Healthy Green

```
#22C55E
```

---

# Warning

```
#F59E0B
```

---

# Critical

```
#EF4444
```

---

# Information

```
#38BDF8
```

---

# Success

```
#10B981
```

---

# Text Colors

Primary

```
#F8FAFC
```

Secondary

```
#CBD5E1
```

Muted

```
#94A3B8
```

Disabled

```
#64748B
```

---

# Medical Status Colors

Normal

Green

Observation

Blue

Needs Attention

Amber

Urgent

Orange

Critical

Red

Resolved

Gray

Unknown

Slate

---

# Typography

English

Inter

Persian

Vazirmatn

---

# Font Sizes

Display

48

Heading 1

36

Heading 2

30

Heading 3

24

Title

20

Subtitle

18

Body

16

Small

14

Caption

12

---

# Font Weight

Regular

400

Medium

500

SemiBold

600

Bold

700

---

# Border Radius

Small

8px

Medium

12px

Large

16px

XL

24px

Full

999px

---

# Shadows

Cards

Very soft

Dialogs

Medium

Floating Panels

Soft blur

No heavy shadows.

---

# Grid

12 Columns

Max Width

1600px

Container Padding

32px

Gap

24px

---

# Spacing Scale

4

8

12

16

20

24

32

40

48

64

96

---

# Motion

Duration

Fast

150ms

Normal

250ms

Slow

400ms

Easing

ease-out

No bouncing animations.

---

# Icons

Lucide

Medical-specific icons where appropriate.

Icon Sizes

16

20

24

32

---

# Buttons

Primary

Blue Filled

Secondary

Outlined

Ghost

Transparent

Danger

Red

Success

Green

Loading state mandatory.

Disabled state mandatory.

---

# Inputs

Rounded

12px

Always include

Focus state

Error state

Disabled state

Helper text

Validation message

Prefix/Suffix support

---

# Cards

Cards are the primary building block.

Variants

Default

Elevated

Interactive

Medical

Insight

Warning

Critical

---

# Dashboard Cards

Health Score

Risk Summary

Today's Tasks

Medication

Upcoming Appointment

Water Intake

Sleep

Exercise

Stress

Weight

---

# Badges

Normal

Blue

Success

Green

Warning

Amber

Critical

Red

Inactive

Gray

---

# Chips

Interactive

Filter

Medication

Disease

Allergy

Goal

Timeline Tags

---

# Tables

Medical tables must support

Sorting

Filtering

Searching

Sticky Header

Pagination

CSV Export

---

# Timeline

Vertical timeline

Events

Medication

Diagnosis

Symptoms

Doctor Visit

Lab Report

Imaging

Reminder

Vaccination

Weight Change

---

# Charts

Library

Apache ECharts

Chart Types

Line

Area

Bar

Scatter

Timeline

Radar

Gauge

---

# Chart Rules

Never use pie charts for medical trends.

Always label axes.

Show units.

Support zoom.

Support export.

---

# Dashboard Layout

```
------------------------------------------------

Health Score

------------------------------------------------

Risk Cards

------------------------------------------------

Trend Charts

------------------------------------------------

Recent Reports

------------------------------------------------

Upcoming Reminders

------------------------------------------------

Timeline

------------------------------------------------
```

---

# Chat Design

Assistant

Blue Accent

User

Neutral Surface

Streaming animation

Cursor

Tool execution indicators

Memory indicators

Upload previews

Conversation grouping

---

# AI Message

Contains

Avatar

Markdown

Charts

Tables

Medical Warning Boxes

Suggested Actions

Sources (when applicable)

---

# Medical Warning Component

Types

Information

Recommendation

Warning

Critical

Each has

Icon

Title

Description

Action Button

---

# Upload Area

Drag & Drop

Animated Border

Progress Bar

Thumbnail Preview

OCR Status

Analysis Status

Extraction Results

---

# Reminder Cards

Displays

Title

Time

Repeat

Priority

Medication Icon

Completion Button

---

# Calendar

Views

Day

Week

Month

Agenda

Medical events have color coding.

---

# Doctor Summary

Printable

A4

Professional

Minimal

Hospital-friendly

No unnecessary colors.

---

# Appointment Cards

Display

Doctor Name

Specialty

Clinic

City

Available Time (if available)

Open Profile Button

---

# Empty States

Every page has custom empty state.

Examples

No reminders

No uploads

No reports

No conversations

No appointments

Include

Illustration

Helpful text

Primary Action

---

# Skeleton Loaders

Every async page

Cards

Tables

Chat

Timeline

Dashboard

---

# Error Pages

401

403

404

500

Offline

Medical service unavailable

---

# Notifications

Toast

Snackbar

Persistent Alert

Critical Banner

Reminder Popup

---

# Accessibility

Keyboard navigation

Visible focus

Screen reader labels

High contrast mode

Reduced motion

Touch targets ≥44px

---

# Mobile Design

Bottom Navigation

Dashboard

Chat

Calendar

Passport

Profile

Sidebar becomes Drawer.

Charts become swipeable.

---

# Desktop Design

Persistent Sidebar

Resizable Panels

Multi-column Dashboard

Floating Chat Composer

---

# Component Naming

```
BaseButton

BaseCard

HealthCard

HealthScoreCard

TrendChart

ReminderCard

MedicationCard

DoctorCard

TimelineItem

UploadCard

InsightCard

RiskCard

PassportSection

ChatMessage

AIMessage

UserMessage

ToolExecutionBadge
```

---

# Design Tokens

```
--color-primary
--color-secondary
--color-surface
--color-card
--color-success
--color-warning
--color-danger
--radius-md
--radius-lg
--shadow-sm
--shadow-md
--spacing-4
--spacing-6
--spacing-8
```

Never hardcode colors.

Always consume tokens.

---

# Brand Identity

Logo Style

Simple

Medical

Rounded

Modern

No medical cross.

Prefer abstract health-inspired symbol.

Possible inspirations

- Pulse line
- Shield
- Leaf
- Heartbeat
- Neural connection
- Human silhouette
- Circular wellness ring

---

# UX Principles

- One primary action per screen
- Never overwhelm users
- Explain medical terms on demand
- Always display units
- Never hide critical information
- Confirm destructive actions
- Minimize typing
- Prefer selection over free text
- Preserve user progress
- Maintain visual consistency

---

# Definition of Done

A UI feature is complete only if:

- Matches design tokens
- Responsive on mobile, tablet, desktop
- Supports dark theme
- Supports RTL/LTR
- Accessible (WCAG AA)
- Keyboard navigable
- Includes loading, empty, and error states
- Uses reusable components
- No hardcoded colors or spacing
- Performance remains smooth at 60 FPS during common interactions