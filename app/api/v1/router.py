"""Aggregate router mounting every v1 module."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1 import (
    admin,
    appointments,
    auth,
    chat,
    dashboard,
    doctor,
    health,
    imaging,
    labs,
    notifications,
    reminders,
    symptoms,
    uploads,
    users,
)

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(health.router)
api_router.include_router(reminders.router)
api_router.include_router(notifications.router)
api_router.include_router(chat.router)
api_router.include_router(uploads.router)
api_router.include_router(labs.router)
api_router.include_router(imaging.router)
api_router.include_router(symptoms.router)
api_router.include_router(doctor.router)
api_router.include_router(appointments.router)
api_router.include_router(dashboard.router)
api_router.include_router(admin.router)
