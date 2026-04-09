import srci_docs

from srci_docs.models import DocumentType
from srci_docs.templates.registry import get_template, list_templates


def test_import_from_installed_namespace() -> None:
    assert srci_docs.__name__ == "srci_docs"


def test_all_templates_are_registered() -> None:
    document_types = {template.document_type for template in list_templates()}
    assert document_types == {
        DocumentType.CR,
        DocumentType.TECHNICAL_SPEC,
        DocumentType.FUNCTIONAL_NOTE,
        DocumentType.AUDIT_REPORT,
    }


def test_meeting_report_template_has_expected_sections() -> None:
    template = get_template(DocumentType.CR)
    assert "Présents" in template.required_sections
    assert "Actions" in template.required_sections
