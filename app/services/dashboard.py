"""Dashboard aggregation service (FR-020).

Assembles the dashboard payload from multiple domains: a live health score,
passport completion, upcoming reminder fires, recent uploads, AI insights, and
risk alerts derived from abnormal laboratory results. Also serves the timeline
and lab-chart views.
"""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.constants import Urgency
from app.database.models.user import User
from app.repositories.clinical import DiagnosisRepository, SymptomRepository
from app.repositories.insight import InsightRepository
from app.repositories.reminder import ReminderRepository
from app.repositories.upload import LabRepository, UploadRepository
from app.schemas.dashboard import (
    ChartPoint,
    ChartSeries,
    DashboardResponse,
    HealthScorePublic,
    InsightPublic,
    RecentUpload,
    RiskAlert,
    TimelineItem,
    UpcomingReminder,
)
from app.services.health import HealthService
from app.services.health_score import compute_health_score
from app.services.reminder import ReminderService

_UPCOMING_LIMIT = 5


class DashboardService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._health = HealthService(session)
        self._reminders = ReminderService(session)
        self._reminder_repo = ReminderRepository(session)
        self._uploads = UploadRepository(session)
        self._labs = LabRepository(session)
        self._insights = InsightRepository(session)
        self._symptoms = SymptomRepository(session)
        self._diagnoses = DiagnosisRepository(session)

    async def get_dashboard(self, user: User) -> DashboardResponse:
        passport = await self._health.get_or_create_passport(user)
        score = compute_health_score(passport)

        upcoming = await self._collect_upcoming_reminders(user)
        uploads = await self._uploads.list_for_user(user.id, limit=_UPCOMING_LIMIT)
        insights = await self._insights.recent_for_user(user.id, limit=_UPCOMING_LIMIT)
        risk_alerts = await self._collect_risk_alerts(user)

        return DashboardResponse(
            health_score=HealthScorePublic(
                score=score.score,
                calculated_at=datetime.now(UTC),
                explanation=score.explanation,
            ),
            passport_completion=self._health.completion_percentage(passport),
            upcoming_reminders=upcoming,
            recent_uploads=[
                RecentUpload(
                    id=u.id,
                    filename=u.filename,
                    upload_type=u.upload_type.value,
                    created_at=u.created_at,
                )
                for u in uploads
            ],
            insights=[InsightPublic.model_validate(i) for i in insights],
            risk_alerts=risk_alerts,
        )

    async def timeline(self, user: User) -> list[TimelineItem]:
        items: list[TimelineItem] = []
        for symptom in await self._symptoms.list_for_user(user.id):
            items.append(
                TimelineItem(
                    kind="symptom",
                    title=symptom.symptom,
                    occurred_at=symptom.started_at or symptom.created_at,
                    detail=symptom.notes,
                )
            )
        for upload in await self._uploads.list_for_user(user.id):
            items.append(
                TimelineItem(
                    kind="upload",
                    title=upload.filename,
                    occurred_at=upload.created_at,
                    detail=upload.upload_type.value,
                )
            )
        for diagnosis in await self._diagnoses.list_for_user(user.id):
            items.append(
                TimelineItem(
                    kind="diagnosis",
                    title=diagnosis.diagnosis,
                    occurred_at=diagnosis.created_at,
                    detail=diagnosis.physician,
                )
            )
        items.sort(key=lambda item: item.occurred_at, reverse=True)
        return items

    async def chart(self, user: User, marker: str) -> ChartSeries:
        rows = await self._labs.marker_timeline(user.id, marker)
        unit = rows[0][1].unit if rows else None
        points = [
            ChartPoint(
                at=report.report_date,
                value=float(result.value) if result.value is not None else None,
            )
            for report, result in rows
        ]
        return ChartSeries(marker=marker, unit=unit, points=points)

    async def _collect_upcoming_reminders(self, user: User) -> list[UpcomingReminder]:
        reminders = await self._reminder_repo.list_for_user(user.id, active_only=True)
        upcoming: list[UpcomingReminder] = []
        for reminder in reminders:
            fires = await self._reminders.upcoming_occurrences(reminder, count=1)
            if fires:
                upcoming.append(
                    UpcomingReminder(
                        reminder_id=reminder.id,
                        title=reminder.title,
                        reminder_type=reminder.reminder_type,
                        priority=reminder.priority,
                        next_fire_at=fires[0],
                    )
                )
        upcoming.sort(key=lambda item: item.next_fire_at)
        return upcoming[:_UPCOMING_LIMIT]

    async def _collect_risk_alerts(self, user: User) -> list[RiskAlert]:
        alerts: list[RiskAlert] = []
        for report in await self._labs.list_for_user(user.id):
            for result in report.results:
                if result.interpretation in ("high", "low"):
                    alerts.append(
                        RiskAlert(
                            marker=result.marker,
                            message=f"{result.marker} is {result.interpretation} "
                            f"({result.value} {result.unit or ''})".strip(),
                            urgency=Urgency.SOON,
                        )
                    )
        return alerts[:_UPCOMING_LIMIT]
