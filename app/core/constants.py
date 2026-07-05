"""Shared enums and constants used across the domain."""

from __future__ import annotations

from enum import StrEnum


class Language(StrEnum):
    """Supported application languages (FR-005)."""

    ENGLISH = "en"
    PERSIAN = "fa"


class MessageRole(StrEnum):
    """Chat message author role."""

    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
    TOOL = "tool"


class UploadType(StrEnum):
    """Classification of an uploaded medical document (FR-010)."""

    LAB_REPORT = "lab_report"
    PRESCRIPTION = "prescription"
    HOSPITAL_RECORD = "hospital_record"
    RADIOLOGY = "radiology"
    PATHOLOGY = "pathology"
    INSURANCE = "insurance"
    REFERRAL = "referral"
    UNKNOWN = "unknown"


class UploadStatus(StrEnum):
    """Lifecycle of an upload through the processing pipeline."""

    RECEIVED = "received"
    PROCESSING = "processing"
    PROCESSED = "processed"
    FAILED = "failed"


class ImagingType(StrEnum):
    XRAY = "xray"
    MRI = "mri"
    CT = "ct"
    ULTRASOUND = "ultrasound"
    SKIN = "skin"
    EYE = "eye"
    OTHER = "other"


class Confidence(StrEnum):
    """Confidence level attached to AI outputs (LLM system prompt)."""

    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class Urgency(StrEnum):
    ROUTINE = "routine"
    SOON = "soon"
    URGENT = "urgent"
    EMERGENCY = "emergency"


class SymptomSeverity(StrEnum):
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"


class BiologicalSex(StrEnum):
    MALE = "male"
    FEMALE = "female"
    INTERSEX = "intersex"
    UNKNOWN = "unknown"


class ActivityLevel(StrEnum):
    SEDENTARY = "sedentary"
    LIGHT = "light"
    MODERATE = "moderate"
    ACTIVE = "active"
    VERY_ACTIVE = "very_active"
    UNKNOWN = "unknown"


class SmokingStatus(StrEnum):
    NEVER = "never"
    FORMER = "former"
    CURRENT = "current"
    UNKNOWN = "unknown"


class AlcoholUse(StrEnum):
    NONE = "none"
    OCCASIONAL = "occasional"
    REGULAR = "regular"
    UNKNOWN = "unknown"


class UnitSystem(StrEnum):
    METRIC = "metric"
    IMPERIAL = "imperial"


# Password policy (FR-001)
class ReminderType(StrEnum):
    """Category of a reminder (FR-013)."""

    MEDICATION = "medication"
    LAB = "lab"
    DOCTOR_VISIT = "doctor_visit"
    EXERCISE = "exercise"
    SLEEP = "sleep"
    WATER = "water"
    VACCINATION = "vaccination"
    CUSTOM = "custom"


class ScheduleType(StrEnum):
    """Recurrence pattern of a reminder (FR-014)."""

    ONE_TIME = "one_time"
    HOURLY = "hourly"
    DAILY = "daily"
    WEEKLY = "weekly"
    MONTHLY = "monthly"
    YEARLY = "yearly"
    CUSTOM_INTERVAL = "custom_interval"


class Priority(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    URGENT = "urgent"


class CalendarEventType(StrEnum):
    REMINDER = "reminder"
    APPOINTMENT = "appointment"
    DOCTOR_VISIT = "doctor_visit"
    LAB = "lab"
    CUSTOM = "custom"


class NotificationType(StrEnum):
    REMINDER = "reminder"
    LAB_FOLLOW_UP = "lab_follow_up"
    MEDICATION = "medication"
    DOCTOR_VISIT = "doctor_visit"
    AI_RECOMMENDATION = "ai_recommendation"
    SYSTEM = "system"


PASSWORD_MIN_LENGTH = 10
PASSWORD_MAX_LENGTH = 128

# Username policy
USERNAME_MIN_LENGTH = 3
USERNAME_MAX_LENGTH = 32
USERNAME_PATTERN = r"^[a-zA-Z0-9_.-]+$"
