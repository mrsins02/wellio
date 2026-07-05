"""Upload, laboratory, and imaging schemas."""

from __future__ import annotations

import uuid
from datetime import date, datetime

from pydantic import Field

from app.core.constants import ImagingType, UploadStatus, UploadType
from app.schemas.common import SchemaBase


class UploadPublic(SchemaBase):
    id: uuid.UUID
    filename: str
    mime_type: str
    file_size: int
    upload_type: UploadType
    upload_status: UploadStatus
    error: str | None = None
    created_at: datetime


class LabResultPublic(SchemaBase):
    id: uuid.UUID
    marker: str
    value: float | None
    text_value: str | None
    unit: str | None
    reference_min: float | None
    reference_max: float | None
    interpretation: str | None


class LabReportPublic(SchemaBase):
    id: uuid.UUID
    upload_id: uuid.UUID
    laboratory: str | None
    report_date: date | None
    created_at: datetime
    results: list[LabResultPublic] = Field(default_factory=list)


class LabTimelinePoint(SchemaBase):
    report_date: date | None
    value: float | None
    unit: str | None
    interpretation: str | None


class LabTimeline(SchemaBase):
    marker: str
    points: list[LabTimelinePoint] = Field(default_factory=list)


class ImagingFindingPublic(SchemaBase):
    id: uuid.UUID
    finding: str
    severity: str | None
    confidence: float | None


class ImagingReportPublic(SchemaBase):
    id: uuid.UUID
    upload_id: uuid.UUID
    imaging_type: ImagingType
    body_part: str | None
    report: str | None
    created_at: datetime
    findings: list[ImagingFindingPublic] = Field(default_factory=list)
