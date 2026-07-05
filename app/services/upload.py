"""Upload pipeline service (FR-009, FR-010, FR-017, FR-018).

Receive → validate → store original → extract text → classify → parse
laboratory/imaging structure. The original bytes are always preserved; parsing
failures never lose the upload (status becomes ``failed`` with an error note).
"""

from __future__ import annotations

import hashlib
import uuid
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.constants import UploadStatus, UploadType
from app.core.exceptions import NotFoundError, ValidationError
from app.core.logging import get_logger
from app.database.models.upload import (
    ExtractedDocument,
    ImagingReport,
    LaboratoryReport,
    LaboratoryResult,
    Upload,
)
from app.integrations.extraction import (
    DocumentExtractor,
    ExtractionResult,
    build_document_extractor,
)
from app.integrations.storage import StorageBackend, build_storage_backend
from app.repositories.upload import UploadRepository

logger = get_logger(__name__)


class UploadService:
    def __init__(
        self,
        session: AsyncSession,
        settings: Settings,
        *,
        storage: StorageBackend | None = None,
        extractor: DocumentExtractor | None = None,
    ) -> None:
        self._session = session
        self._settings = settings
        self._uploads = UploadRepository(session)
        self._storage = storage or build_storage_backend(settings)
        self._extractor = extractor or build_document_extractor()

    async def create(
        self, user_id: uuid.UUID, *, filename: str, mime_type: str, data: bytes
    ) -> Upload:
        if not data:
            raise ValidationError("Uploaded file is empty.")
        if len(data) > self._settings.max_upload_bytes:
            raise ValidationError(
                "File exceeds the maximum allowed size.",
                details={"max_bytes": self._settings.max_upload_bytes},
            )

        checksum = hashlib.sha256(data).hexdigest()
        existing = await self._uploads.get_by_checksum(user_id, checksum)
        if existing is not None:
            # Idempotent: the same bytes are stored once.
            return existing

        object_key = f"{user_id}/{checksum}{self._extension(filename)}"
        await self._storage.save(object_key, data)

        upload = Upload(
            user_id=user_id,
            object_key=object_key,
            filename=filename,
            mime_type=mime_type,
            file_size=len(data),
            checksum=checksum,
            upload_status=UploadStatus.PROCESSING,
        )
        await self._uploads.add(upload)

        try:
            extraction = await self._extractor.extract(
                filename=filename, mime_type=mime_type, data=data
            )
            await self._apply_extraction(upload, user_id, extraction)
            upload.upload_status = UploadStatus.PROCESSED
        except Exception as exc:  # never lose the original on a parsing failure
            upload.upload_status = UploadStatus.FAILED
            upload.error = "Extraction failed; the original file is stored safely."
            logger.warning("upload_extraction_failed", upload_id=str(upload.id), error=str(exc))

        await self._session.flush()
        await self._session.refresh(upload, attribute_names=["created_at", "updated_at"])
        logger.info("upload_received", upload_id=str(upload.id), type=upload.upload_type.value)
        return upload

    async def list_for_user(self, user_id: uuid.UUID) -> list[Upload]:
        return await self._uploads.list_for_user(user_id)

    async def get(self, upload_id: uuid.UUID, user_id: uuid.UUID) -> Upload:
        upload = await self._uploads.get_owned(upload_id, user_id)
        if upload is None:
            raise NotFoundError("Upload not found.")
        return upload

    async def delete(self, upload_id: uuid.UUID, user_id: uuid.UUID) -> None:
        upload = await self.get(upload_id, user_id)
        # Soft delete the record (medical linkage retained); remove the blob.
        upload.deleted_at = datetime.now(UTC)
        await self._storage.delete(upload.object_key)
        await self._session.flush()

    async def _apply_extraction(
        self, upload: Upload, user_id: uuid.UUID, extraction: ExtractionResult
    ) -> None:
        upload.upload_type = extraction.upload_type
        if extraction.text:
            self._session.add(
                ExtractedDocument(
                    upload_id=upload.id,
                    extracted_text=extraction.text,
                    language=extraction.language,
                    confidence=extraction.confidence,
                )
            )

        if extraction.upload_type is UploadType.LAB_REPORT and extraction.lab_results:
            report = LaboratoryReport(
                upload_id=upload.id,
                user_id=user_id,
                report_date=extraction.report_date,
            )
            self._session.add(report)
            await self._session.flush()
            for parsed in extraction.lab_results:
                self._session.add(
                    LaboratoryResult(
                        report_id=report.id,
                        marker=parsed.marker,
                        value=parsed.value,
                        text_value=parsed.text_value,
                        unit=parsed.unit,
                        reference_min=parsed.reference_min,
                        reference_max=parsed.reference_max,
                        interpretation=self._interpret(
                            parsed.value, parsed.reference_min, parsed.reference_max
                        ),
                    )
                )

        if extraction.upload_type is UploadType.RADIOLOGY and extraction.imaging_type:
            self._session.add(
                ImagingReport(
                    upload_id=upload.id,
                    user_id=user_id,
                    imaging_type=extraction.imaging_type,
                    report=extraction.text or None,
                )
            )

    @staticmethod
    def _interpret(value: float | None, ref_min: float | None, ref_max: float | None) -> str | None:
        if value is None:
            return None
        if ref_min is not None and value < ref_min:
            return "low"
        if ref_max is not None and value > ref_max:
            return "high"
        if ref_min is not None or ref_max is not None:
            return "normal"
        return None

    @staticmethod
    def _extension(filename: str) -> str:
        _, dot, ext = filename.rpartition(".")
        return f".{ext.lower()}" if dot and len(ext) <= 8 else ""
