from srci_docs.models import DocumentType, TemplateDefinition


TEMPLATE = TemplateDefinition(
    document_type=DocumentType.TECHNICAL_SPEC,
    title="Spécification technique",
    required_sections=["Contexte", "Objectif", "Architecture", "Contraintes techniques", "Critères d'acceptation"],
    optional_sections=["Hypothèses", "Risques"],
    detection_keywords=["spécification", "architecture", "contrainte", "technique", "acceptation"],
    guidance="Rédiger de façon précise, avec vocabulaire technique stable et critères vérifiables.",
)
