"""Physician-directory search abstraction (FR-023).

Real physician discovery requires an external crawler/provider (e.g. Paziresh24)
with network access, caching, and robots.txt compliance. The default provider
returns no fabricated physicians — per the spec, Wellio never invents doctors —
and exposes a static specialty catalogue used by the UI's filters.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

SPECIALTIES: tuple[str, ...] = (
    "General Practitioner",
    "Internal Medicine",
    "Cardiology",
    "Dermatology",
    "Endocrinology",
    "Gastroenterology",
    "Neurology",
    "Oncology",
    "Ophthalmology",
    "Orthopedics",
    "Pediatrics",
    "Psychiatry",
    "Pulmonology",
    "Rheumatology",
    "Urology",
    "Gynecology",
    "ENT",
    "Nephrology",
)


@dataclass(frozen=True, slots=True)
class PhysicianResult:
    name: str
    specialty: str
    city: str | None
    clinic: str | None
    rating: float | None
    profile_url: str


class AppointmentProvider(Protocol):
    async def search(
        self, *, specialty: str, city: str | None, limit: int = 10
    ) -> list[PhysicianResult]: ...


class NullAppointmentProvider:
    """Default provider: returns no results rather than fabricating physicians."""

    async def search(
        self, *, specialty: str, city: str | None, limit: int = 10
    ) -> list[PhysicianResult]:
        return []


def build_appointment_provider() -> AppointmentProvider:
    return NullAppointmentProvider()
