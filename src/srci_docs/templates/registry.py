from __future__ import annotations

from srci_docs.models import DocumentType, TemplateDefinition
from srci_docs.templates.audit_report import TEMPLATE as AUDIT_TEMPLATE
from srci_docs.templates.functional_note import TEMPLATE as FUNCTIONAL_TEMPLATE
from srci_docs.templates.meeting_report import TEMPLATE as CR_TEMPLATE
from srci_docs.templates.technical_spec import TEMPLATE as TECH_TEMPLATE


TEMPLATES: dict[DocumentType, TemplateDefinition] = {
    CR_TEMPLATE.document_type: CR_TEMPLATE,
    TECH_TEMPLATE.document_type: TECH_TEMPLATE,
    FUNCTIONAL_TEMPLATE.document_type: FUNCTIONAL_TEMPLATE,
    AUDIT_TEMPLATE.document_type: AUDIT_TEMPLATE,
}


ALIASES: dict[str, DocumentType] = {
    "cr": DocumentType.CR,
    "compte-rendu": DocumentType.CR,
    "compte_rendu": DocumentType.CR,
    "spec-tech": DocumentType.TECHNICAL_SPEC,
    "specification-technique": DocumentType.TECHNICAL_SPEC,
    "spec": DocumentType.TECHNICAL_SPEC,
    "note-fonctionnelle": DocumentType.FUNCTIONAL_NOTE,
    "note_fonctionnelle": DocumentType.FUNCTIONAL_NOTE,
    "fonctionnelle": DocumentType.FUNCTIONAL_NOTE,
    "audit": DocumentType.AUDIT_REPORT,
}


def list_templates() -> list[TemplateDefinition]:
    return list(TEMPLATES.values())


def parse_document_type(raw_value: str) -> DocumentType:
    normalized = raw_value.strip().lower()
    if normalized in ALIASES:
        return ALIASES[normalized]
    try:
        return DocumentType(normalized)
    except ValueError as exc:
        allowed = ", ".join(sorted(ALIASES))
        raise ValueError(f"Type de document invalide: {raw_value}. Valeurs acceptées: {allowed}") from exc


def get_template(document_type: DocumentType) -> TemplateDefinition:
    return TEMPLATES[document_type]
