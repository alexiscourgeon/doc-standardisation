from __future__ import annotations

from collections import Counter
import re
import unicodedata

from srci_docs.models import DocumentType
from srci_docs.templates.registry import get_template, list_templates, parse_document_type


def resolve_document_type(raw_text: str, explicit_type: str | None) -> DocumentType:
    if explicit_type:
        return parse_document_type(explicit_type)
    return detect_document_type(raw_text)


def detect_document_type(raw_text: str) -> DocumentType:
    lowered = _normalize_text(raw_text)
    scores: Counter[DocumentType] = Counter()
    for template in list_templates():
        for keyword in template.detection_keywords:
            if _normalize_text(keyword) in lowered:
                scores[template.document_type] += 1
        for section in template.required_sections:
            if _normalize_text(section) in lowered:
                scores[template.document_type] += 2
    if not scores:
        return DocumentType.CR
    return scores.most_common(1)[0][0]


def required_sections_for(document_type: DocumentType) -> list[str]:
    return get_template(document_type).required_sections


def _normalize_text(text: str) -> str:
    lowered = text.lower().strip()
    without_accents = "".join(
        char
        for char in unicodedata.normalize("NFD", lowered)
        if unicodedata.category(char) != "Mn"
    )
    return re.sub(r"\s+", " ", without_accents)
