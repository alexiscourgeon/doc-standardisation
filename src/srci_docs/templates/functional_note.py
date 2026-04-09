from srci_docs.models import DocumentType, TemplateDefinition


TEMPLATE = TemplateDefinition(
    document_type=DocumentType.FUNCTIONAL_NOTE,
    title="Note fonctionnelle",
    required_sections=["Contexte", "Besoin métier", "Périmètre", "Règles de gestion", "Impacts"],
    optional_sections=["Cas limites", "Questions ouvertes"],
    detection_keywords=["fonctionnel", "métier", "règles de gestion", "périmètre", "impact"],
    guidance="Privilégier un langage métier clair et une séparation nette entre besoin et impacts.",
)
