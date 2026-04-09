from __future__ import annotations

from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path


class DocumentType(StrEnum):
    CR = "cr"
    TECHNICAL_SPEC = "spec-tech"
    FUNCTIONAL_NOTE = "note-fonctionnelle"
    AUDIT_REPORT = "audit"


class OutputMode(StrEnum):
    DOCX = "docx"
    PDF = "pdf"
    BOTH = "both"


class LlmMode(StrEnum):
    ANTHROPIC = "anthropic"
    FALLBACK = "fallback"


@dataclass(slots=True)
class TemplateDefinition:
    document_type: DocumentType
    title: str
    required_sections: list[str]
    optional_sections: list[str] = field(default_factory=list)
    detection_keywords: list[str] = field(default_factory=list)
    guidance: str = ""


@dataclass(slots=True)
class GenerationRequest:
    input_path: Path
    output_dir: Path
    requested_type: DocumentType | None
    output_mode: OutputMode
    llm_mode: LlmMode


@dataclass(slots=True)
class GeneratedDocument:
    document_type: DocumentType
    title: str
    markdown: str


@dataclass(slots=True)
class GenerationResult:
    document_type: DocumentType
    markdown: str
    docx_path: Path
    pdf_path: Path | None
