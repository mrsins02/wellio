"""ORM model registry.

Importing this package registers every model on ``Base.metadata`` so Alembic
autogenerate and ``create_all`` (tests) see the full schema.
"""

from app.database.base import Base
from app.database.models.audit import AuditLog
from app.database.models.clinical import (
    Appointment,
    Diagnosis,
    PhysicianReport,
    Prescription,
    PrescriptionItem,
    Symptom,
)
from app.database.models.conversation import Conversation, Message
from app.database.models.health import (
    Allergy,
    ChronicCondition,
    FamilyHistory,
    HealthGoal,
    HealthPassport,
    Hospitalization,
    Medication,
    Surgery,
    Vaccination,
)
from app.database.models.insight import AiInsight, HealthScore
from app.database.models.notification import Notification
from app.database.models.reminder import (
    CalendarEvent,
    Reminder,
    ReminderOccurrence,
)
from app.database.models.upload import (
    ExtractedDocument,
    ImagingFinding,
    ImagingReport,
    LaboratoryReport,
    LaboratoryResult,
    Upload,
)
from app.database.models.user import Session, User, UserSettings

__all__ = [
    "Base",
    "AuditLog",
    "User",
    "UserSettings",
    "Session",
    "HealthPassport",
    "ChronicCondition",
    "Allergy",
    "Medication",
    "Surgery",
    "Hospitalization",
    "FamilyHistory",
    "Vaccination",
    "HealthGoal",
    "Reminder",
    "ReminderOccurrence",
    "CalendarEvent",
    "Notification",
    "Conversation",
    "Message",
    "Upload",
    "ExtractedDocument",
    "LaboratoryReport",
    "LaboratoryResult",
    "ImagingReport",
    "ImagingFinding",
    "Symptom",
    "Diagnosis",
    "Prescription",
    "PrescriptionItem",
    "PhysicianReport",
    "Appointment",
    "HealthScore",
    "AiInsight",
]
