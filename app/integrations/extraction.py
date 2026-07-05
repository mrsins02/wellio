"""Document text extraction, classification, and laboratory parsing.

The default extractor handles text-based uploads (TXT/CSV) directly and records
binary uploads (PDF/image/DICOM) as received-but-not-yet-OCR'd, so the pipeline
never fabricates content it cannot read. A real OCR/vision provider (Tesseract,
cloud OCR) plugs in behind :class:`DocumentExtractor`.

All extracted text is treated as untrusted and passed through injection
sanitisation before it is used anywhere near the LLM.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from typing import Protocol

from app.ai import safety
from app.core.constants import ImagingType, UploadType

_TEXT_MIME_PREFIXES = ("text/",)
_TEXT_MIME_TYPES = {"application/csv", "application/json"}


@dataclass(frozen=True, slots=True)
class ParsedLabResult:
    marker: str
    value: float | None
    text_value: str | None
    unit: str | None
    reference_min: float | None
    reference_max: float | None


@dataclass(slots=True)
class ExtractionResult:
    text: str
    language: str | None
    confidence: float
    upload_type: UploadType
    imaging_type: ImagingType | None = None
    report_date: date | None = None
    lab_results: list[ParsedLabResult] = field(default_factory=list)


class DocumentExtractor(Protocol):
    async def extract(self, *, filename: str, mime_type: str, data: bytes) -> ExtractionResult: ...


# --- Classification heuristics ---
_TYPE_KEYWORDS: tuple[tuple[UploadType, tuple[str, ...]], ...] = (
    (UploadType.LAB_REPORT, ("laboratory", "lab report", "hematology", "cbc", "reference range")),
    (UploadType.PRESCRIPTION, ("prescription", "rx", "sig", "take ", "mg daily")),
    (UploadType.RADIOLOGY, ("radiology", "x-ray", "mri", "ct scan", "ultrasound", "impression")),
    (UploadType.PATHOLOGY, ("pathology", "biopsy", "histology", "cytology")),
    (UploadType.HOSPITAL_RECORD, ("discharge summary", "admission", "hospital")),
    (UploadType.INSURANCE, ("insurance", "policy number", "claim")),
    (UploadType.REFERRAL, ("referral", "refer to", "referred by")),
)

_IMAGING_KEYWORDS: tuple[tuple[ImagingType, tuple[str, ...]], ...] = (
    (ImagingType.XRAY, ("x-ray", "xray", "radiograph")),
    (ImagingType.MRI, ("mri", "magnetic resonance")),
    (ImagingType.CT, ("ct scan", "computed tomography")),
    (ImagingType.ULTRASOUND, ("ultrasound", "sonograph", "echo")),
)

# marker: value unit (ref-lo - ref-hi) — e.g. "Hemoglobin: 13.5 g/dL (13.0-17.0)"
_LAB_LINE_RE = re.compile(
    r"^\s*(?P<marker>[A-Za-z][A-Za-z0-9 /()\-]{1,40}?)\s*[:=]\s*"
    r"(?P<value>-?\d+(?:\.\d+)?)\s*(?P<unit>[A-Za-z%/µu]+(?:/[A-Za-z]+)?)?"
    r"(?:\s*\(?\s*(?P<lo>-?\d+(?:\.\d+)?)\s*[-–]\s*(?P<hi>-?\d+(?:\.\d+)?)\s*\)?)?\s*$"
)


class DefaultDocumentExtractor:
    """Text-native extraction with heuristic classification and lab parsing."""

    async def extract(self, *, filename: str, mime_type: str, data: bytes) -> ExtractionResult:
        is_text = mime_type.startswith(_TEXT_MIME_PREFIXES) or mime_type in _TEXT_MIME_TYPES
        if not is_text:
            # Binary formats (PDF/image/DICOM) require a real OCR/vision provider.
            return ExtractionResult(
                text="",
                language=None,
                confidence=0.0,
                upload_type=self._classify(filename.lower()),
            )

        text = safety.sanitize_untrusted(data.decode("utf-8", errors="replace"))
        lowered = text.lower()
        upload_type = self._classify(lowered + " " + filename.lower())
        result = ExtractionResult(
            text=text,
            language=self._detect_language(text),
            confidence=1.0,
            upload_type=upload_type,
        )
        if upload_type is UploadType.LAB_REPORT:
            result.lab_results = self._parse_lab_results(text)
        if upload_type is UploadType.RADIOLOGY:
            result.imaging_type = self._classify_imaging(lowered)
        return result

    @staticmethod
    def _classify(haystack: str) -> UploadType:
        for upload_type, keywords in _TYPE_KEYWORDS:
            if any(keyword in haystack for keyword in keywords):
                return upload_type
        return UploadType.UNKNOWN

    @staticmethod
    def _classify_imaging(haystack: str) -> ImagingType:
        for imaging_type, keywords in _IMAGING_KEYWORDS:
            if any(keyword in haystack for keyword in keywords):
                return imaging_type
        return ImagingType.OTHER

    @staticmethod
    def _detect_language(text: str) -> str:
        # Persian block presence is a reliable, cheap signal; default to English.
        return "fa" if re.search(r"[؀-ۿ]", text) else "en"

    @staticmethod
    def _parse_lab_results(text: str) -> list[ParsedLabResult]:
        results: list[ParsedLabResult] = []
        for line in text.splitlines():
            match = _LAB_LINE_RE.match(line)
            if not match:
                continue
            groups = match.groupdict()
            results.append(
                ParsedLabResult(
                    marker=groups["marker"].strip(),
                    value=float(groups["value"]),
                    text_value=None,
                    unit=groups["unit"],
                    reference_min=float(groups["lo"]) if groups["lo"] else None,
                    reference_max=float(groups["hi"]) if groups["hi"] else None,
                )
            )
        return results


def build_document_extractor() -> DocumentExtractor:
    return DefaultDocumentExtractor()
