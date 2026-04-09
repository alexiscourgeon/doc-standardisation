from srci_docs.anthropic_client import AnthropicMarkdownGenerator
from srci_docs.config import Settings
from srci_docs.markdown_service import MarkdownService
from srci_docs.models import DocumentType, LlmMode
from srci_docs.templates.registry import get_template


def test_markdown_service_generates_required_sections_without_api() -> None:
    settings = Settings(
        anthropic_api_key=None,
        logo_path=None,
        heading_font_path=None,
        body_font_path=None,
    )
    service = MarkdownService(AnthropicMarkdownGenerator(settings))
    template = get_template(DocumentType.CR)
    raw_text = "Présents : Alice. Ordre du jour : point rapide. Décision : lancer le lot. Action : livrer vendredi."
    result = service.generate_document(raw_text, template, DocumentType.CR, LlmMode.FALLBACK)
    assert "## Présents" in result.markdown
    assert "## Actions" in result.markdown


def _build_service() -> MarkdownService:
    settings = Settings(
        anthropic_api_key=None,
        logo_path=None,
        heading_font_path=None,
        body_font_path=None,
    )
    return MarkdownService(AnthropicMarkdownGenerator(settings))


def test_validate_sections_accepts_h1_headings() -> None:
    service = _build_service()
    template = get_template(DocumentType.CR)
    markdown = """# Compte-rendu SRCI

# Contexte
Texte

# Présents
Texte

# Ordre du jour
Texte

# Décisions
Texte

# Actions
Texte
"""

    service._validate_sections(markdown, template)  # noqa: SLF001


def test_validate_sections_accepts_case_and_spacing_variants() -> None:
    service = _build_service()
    template = get_template(DocumentType.CR)
    markdown = """# Compte-rendu SRCI

##   CONTEXTE
Texte

##  Présents
Texte

## ORDRE DU JOUR
Texte

## Décisions
Texte

## Actions
Texte
"""

    service._validate_sections(markdown, template)  # noqa: SLF001


def test_fallback_preserves_source_lines_when_sections_are_sparse() -> None:
    service = _build_service()
    template = get_template(DocumentType.TECHNICAL_SPEC)
    source_lines = [f"Ligne technique {index}" for index in range(1, 21)]
    raw_text = "\n".join(source_lines)

    result = service.generate_document(raw_text, template, DocumentType.TECHNICAL_SPEC, LlmMode.FALLBACK)

    present = [line for line in source_lines if line in result.markdown]
    assert len(present) >= 18


def test_fallback_preserves_numbered_list_structure() -> None:
    service = _build_service()
    template = get_template(DocumentType.TECHNICAL_SPEC)
    raw_text = """Contexte de traitement
1. Lire les metadonnees
2) Valider les champs
3. Appliquer les regles
"""

    result = service.generate_document(raw_text, template, DocumentType.TECHNICAL_SPEC, LlmMode.FALLBACK)

    assert "1. Lire les metadonnees" in result.markdown
    assert "1. Valider les champs" in result.markdown
    assert "1. Appliquer les regles" in result.markdown


def test_fallback_cleans_markdown_artifacts_and_separates_lines() -> None:
    service = _build_service()
    template = get_template(DocumentType.TECHNICAL_SPEC)
    raw_text = """# Titre brut
> Ligne citee
---
Ligne A
Ligne B
"""

    result = service.generate_document(raw_text, template, DocumentType.TECHNICAL_SPEC, LlmMode.FALLBACK)

    assert "# Titre brut" not in result.markdown
    assert "> Ligne citee" not in result.markdown
    assert "\n\nLigne A\n\nLigne B" in result.markdown
