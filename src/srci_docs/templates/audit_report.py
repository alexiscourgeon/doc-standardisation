from srci_docs.models import DocumentType, TemplateDefinition


TEMPLATE = TemplateDefinition(
    document_type=DocumentType.AUDIT_REPORT,
    title="Rapport d'audit",
    required_sections=["Contexte", "Périmètre", "Constats", "Risques", "Recommandations"],
    optional_sections=["Plan de remédiation", "Synthèse exécutive"],
    detection_keywords=["audit", "constat", "risque", "recommandation", "conformité"],
    guidance="Mettre en avant les constats factuels, les risques et les recommandations actionnables.",
)
