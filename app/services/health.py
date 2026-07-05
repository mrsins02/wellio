"""Health Passport service (FR-006, FR-008, FR-028)."""

from __future__ import annotations

from decimal import Decimal

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logging import get_logger
from app.database.models.health import HealthPassport
from app.database.models.user import User
from app.repositories.health import HealthPassportRepository
from app.schemas.health import HealthPassportUpdate, InitializeStepRequest

logger = get_logger(__name__)


class HealthService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._passports = HealthPassportRepository(session)

    async def get_or_create_passport(self, user: User) -> HealthPassport:
        """Return the user's passport (with child collections), creating an empty
        one on first access so the initialization flow always has a target."""
        passport = await self._passports.get_by_user(user.id, with_children=True)
        if passport is None:
            passport = HealthPassport(user_id=user.id)
            await self._passports.add(passport)
            # Re-fetch with children eagerly loaded for a consistent response shape.
            passport = await self._passports.get_by_user(user.id, with_children=True)
            assert passport is not None  # just created
            logger.info("passport_created", user_id=str(user.id))
        return passport

    async def update_passport(self, user: User, payload: HealthPassportUpdate) -> HealthPassport:
        passport = await self.get_or_create_passport(user)
        self._apply_updates(passport, payload)
        await self._persist(passport)
        return passport

    async def initialize_step(self, user: User, payload: InitializeStepRequest) -> HealthPassport:
        """Apply one conversational initialization step (FR-006).

        Refusals are represented by the caller simply not sending a field, so a
        step never overwrites known data with nulls. Marking ``complete`` stops
        the initialization loop (FR-007 respects refusals).
        """
        passport = await self.get_or_create_passport(user)
        self._apply_updates(passport, payload.updates)
        if payload.complete:
            passport.completed = True
            logger.info("passport_initialization_completed", user_id=str(user.id))
        await self._persist(passport)
        return passport

    async def _persist(self, passport: HealthPassport) -> None:
        """Flush changes and refresh server-side columns (e.g. ``updated_at``).

        Refreshing the scalar columns eagerly avoids a lazy load during response
        serialization, which would occur outside the async context.
        """
        await self._session.flush()
        # Refresh only the server-managed timestamp so already-loaded child
        # collections are not expired (which would trigger async lazy loads).
        await self._session.refresh(passport, attribute_names=["updated_at"])

    def _apply_updates(self, passport: HealthPassport, payload: HealthPassportUpdate) -> None:
        data = payload.model_dump(exclude_unset=True)
        for field, value in data.items():
            setattr(passport, field, value)
        self._recompute_bmi(passport)

    @staticmethod
    def _recompute_bmi(passport: HealthPassport) -> None:
        """Derive BMI = weight(kg) / height(m)^2 when both are known."""
        if passport.height_cm and passport.weight_kg:
            height_m = Decimal(passport.height_cm) / Decimal(100)
            if height_m > 0:
                bmi = Decimal(passport.weight_kg) / (height_m * height_m)
                passport.bmi = float(round(bmi, 2))
        else:
            passport.bmi = None

    #: Top-level fields counted toward passport completion.
    _COMPLETION_FIELDS = (
        "age",
        "biological_sex",
        "height_cm",
        "weight_kg",
        "occupation",
        "activity_level",
        "sleep_hours",
        "smoking",
        "alcohol",
        "diet",
    )
    _UNKNOWN_VALUES = frozenset({"unknown"})

    @classmethod
    def completion_percentage(cls, passport: HealthPassport) -> int:
        """Return how complete the passport is (0–100) over key fields."""
        known = 0
        for field in cls._COMPLETION_FIELDS:
            value = getattr(passport, field)
            if value is None:
                continue
            if isinstance(value, str) and value in cls._UNKNOWN_VALUES:
                continue
            known += 1
        return round(known / len(cls._COMPLETION_FIELDS) * 100)

    @staticmethod
    def summarize(passport: HealthPassport) -> str:
        """Build a compact, LLM-ready summary of the passport and its context."""
        lines: list[str] = []

        def add(label: str, value: object) -> None:
            if value not in (None, "", "unknown"):
                lines.append(f"- {label}: {value}")

        add("Age", passport.age)
        add("Biological sex", passport.biological_sex.value)
        add("Height (cm)", passport.height_cm)
        add("Weight (kg)", passport.weight_kg)
        add("BMI", passport.bmi)
        add("Activity level", passport.activity_level.value)
        add("Sleep (hours)", passport.sleep_hours)
        add("Smoking", passport.smoking.value)
        add("Alcohol", passport.alcohol.value)
        add("Diet", passport.diet)

        if passport.conditions:
            add("Chronic conditions", ", ".join(c.disease_name for c in passport.conditions))
        if passport.allergies:
            add("Allergies", ", ".join(a.allergen for a in passport.allergies))
        if passport.medications:
            active = [m.medication_name for m in passport.medications if m.active]
            if active:
                add("Current medications", ", ".join(active))
        if passport.goals:
            add("Health goals", ", ".join(g.title for g in passport.goals))

        return "\n".join(lines)
