from srci_docs.detector import detect_document_type, resolve_document_type
from srci_docs.models import DocumentType


def test_detect_document_type_for_meeting_report() -> None:
    raw_text = "Présents : A, B. Ordre du jour : suivi. Décision validée. Actions à mener."
    assert detect_document_type(raw_text) == DocumentType.CR


def test_explicit_type_has_priority() -> None:
    assert resolve_document_type("texte quelconque", "audit") == DocumentType.AUDIT_REPORT


def test_detect_document_type_handles_unaccented_functional_keywords() -> None:
    raw_text = "Regles de gestion: validation metier. Perimetre: module usagers."
    assert detect_document_type(raw_text) == DocumentType.FUNCTIONAL_NOTE
