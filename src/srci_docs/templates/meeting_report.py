from srci_docs.models import DocumentType, TemplateDefinition


TEMPLATE = TemplateDefinition(
    document_type=DocumentType.CR,
    title="Compte-rendu",
    required_sections=["Contexte", "Présents", "Ordre du jour", "Décisions", "Actions"],
    optional_sections=["Points ouverts", "Prochaine échéance"],
    detection_keywords=["compte-rendu", "réunion", "présents", "ordre du jour", "actions"],
    guidance="Mettre l'accent sur les décisions prises, les responsables et les échéances.",
)
