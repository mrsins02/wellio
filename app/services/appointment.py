"""Appointment service (FR-023): specialty catalogue and physician search."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.integrations.appointments import (
    SPECIALTIES,
    AppointmentProvider,
    build_appointment_provider,
)
from app.schemas.clinical import AppointmentSearchResponse, PhysicianResultPublic


class AppointmentService:
    def __init__(self, session: AsyncSession, provider: AppointmentProvider | None = None) -> None:
        self._session = session
        self._provider = provider or build_appointment_provider()

    @staticmethod
    def specialties() -> list[str]:
        return list(SPECIALTIES)

    async def search(
        self, *, specialty: str, city: str | None, limit: int = 10
    ) -> AppointmentSearchResponse:
        results = await self._provider.search(specialty=specialty, city=city, limit=limit)
        note = (
            None
            if results
            else "No physician directory provider is configured, so no physicians "
            "were returned. Wellio never fabricates doctors."
        )
        return AppointmentSearchResponse(
            specialty=specialty,
            city=city,
            results=[PhysicianResultPublic.model_validate(r) for r in results],
            note=note,
        )
