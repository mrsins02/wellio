"""Upload, OCR, laboratory, and imaging models (FR-009, FR-010, FR-017, FR-018)."""

from __future__ import annotations

import uuid
from datetime import date

from sqlalchemy import Date, ForeignKey, Integer, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.constants import ImagingType, UploadStatus, UploadType
from app.database.base import GUID, BaseModel, SoftDeleteMixin, StrEnumType


class Upload(BaseModel, SoftDeleteMixin):
    """An original uploaded file. Originals are immutable and never overwritten."""

    __tablename__ = "uploads"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    object_key: Mapped[str] = mapped_column(String(512), nullable=False, unique=True)
    filename: Mapped[str] = mapped_column(String(255), nullable=False)
    mime_type: Mapped[str] = mapped_column(String(120), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    checksum: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    upload_type: Mapped[UploadType] = mapped_column(
        StrEnumType(UploadType, 20), default=UploadType.UNKNOWN, nullable=False, index=True
    )
    upload_status: Mapped[UploadStatus] = mapped_column(
        StrEnumType(UploadStatus, 12), default=UploadStatus.RECEIVED, nullable=False
    )
    error: Mapped[str | None] = mapped_column(Text, nullable=True)

    extracted: Mapped[ExtractedDocument | None] = relationship(
        back_populates="upload", uselist=False, cascade="all, delete-orphan"
    )
    lab_report: Mapped[LaboratoryReport | None] = relationship(
        back_populates="upload", uselist=False, cascade="all, delete-orphan"
    )
    imaging_report: Mapped[ImagingReport | None] = relationship(
        back_populates="upload", uselist=False, cascade="all, delete-orphan"
    )


class ExtractedDocument(BaseModel):
    """OCR / text-extraction output for an upload."""

    __tablename__ = "extracted_documents"

    upload_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False, unique=True
    )
    extracted_text: Mapped[str] = mapped_column(Text, nullable=False)
    language: Mapped[str | None] = mapped_column(String(10), nullable=True)
    confidence: Mapped[float | None] = mapped_column(Numeric(4, 3), nullable=True)

    upload: Mapped[Upload] = relationship(back_populates="extracted")


class LaboratoryReport(BaseModel):
    """A parsed laboratory report derived from an upload (FR-017)."""

    __tablename__ = "laboratory_reports"

    upload_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    laboratory: Mapped[str | None] = mapped_column(String(160), nullable=True)
    report_date: Mapped[date | None] = mapped_column(Date, nullable=True, index=True)

    upload: Mapped[Upload] = relationship(back_populates="lab_report")
    results: Mapped[list[LaboratoryResult]] = relationship(
        back_populates="report", cascade="all, delete-orphan"
    )


class LaboratoryResult(BaseModel):
    """A single laboratory marker value within a report."""

    __tablename__ = "laboratory_results"

    report_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("laboratory_reports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    marker: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    value: Mapped[float | None] = mapped_column(Numeric(12, 4), nullable=True)
    text_value: Mapped[str | None] = mapped_column(String(120), nullable=True)
    unit: Mapped[str | None] = mapped_column(String(40), nullable=True)
    reference_min: Mapped[float | None] = mapped_column(Numeric(12, 4), nullable=True)
    reference_max: Mapped[float | None] = mapped_column(Numeric(12, 4), nullable=True)
    interpretation: Mapped[str | None] = mapped_column(String(40), nullable=True)

    report: Mapped[LaboratoryReport] = relationship(back_populates="results")


class ImagingReport(BaseModel):
    """A parsed imaging report derived from an upload (FR-018)."""

    __tablename__ = "imaging_reports"

    upload_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("uploads.id", ondelete="CASCADE"), nullable=False, index=True
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    imaging_type: Mapped[ImagingType] = mapped_column(
        StrEnumType(ImagingType, 12), default=ImagingType.OTHER, nullable=False
    )
    body_part: Mapped[str | None] = mapped_column(String(120), nullable=True)
    report: Mapped[str | None] = mapped_column(Text, nullable=True)

    upload: Mapped[Upload] = relationship(back_populates="imaging_report")
    findings: Mapped[list[ImagingFinding]] = relationship(
        back_populates="imaging_report", cascade="all, delete-orphan"
    )


class ImagingFinding(BaseModel):
    """A single finding within an imaging report."""

    __tablename__ = "imaging_findings"

    imaging_report_id: Mapped[uuid.UUID] = mapped_column(
        GUID,
        ForeignKey("imaging_reports.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    finding: Mapped[str] = mapped_column(Text, nullable=False)
    severity: Mapped[str | None] = mapped_column(String(20), nullable=True)
    confidence: Mapped[float | None] = mapped_column(Numeric(4, 3), nullable=True)

    imaging_report: Mapped[ImagingReport] = relationship(back_populates="findings")
