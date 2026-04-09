from __future__ import annotations

import re
import unicodedata

from srci_docs.anthropic_client import AnthropicMarkdownGenerator
from srci_docs.models import DocumentType, GeneratedDocument, LlmMode, TemplateDefinition


class MarkdownService:
    def __init__(self, generator: AnthropicMarkdownGenerator) -> None:
        self._generator = generator

    def generate_document(
        self,
        raw_text: str,
        template: TemplateDefinition,
        document_type: DocumentType,
        llm_mode: LlmMode,
    ) -> GeneratedDocument:
        prompt = self._build_prompt(raw_text, template)
        if llm_mode is LlmMode.ANTHROPIC:
            if not self._generator.available:
                raise RuntimeError(
                    "ANTHROPIC_API_KEY est requise pour le mode anthropic. "
                    "Utilisez --llm-mode fallback uniquement pour une démonstration locale."
                )
            generated = self._generator.generate(prompt)
            markdown = generated.strip()
        else:
            markdown = self._fallback_markdown(raw_text, template)
        self._validate_sections(markdown, template)
        return GeneratedDocument(document_type=document_type, title=template.title, markdown=markdown)

    def _build_prompt(self, raw_text: str, template: TemplateDefinition) -> str:
        sections = "\n".join(f"- {section}" for section in template.required_sections)
        return (
            f"Type de document: {template.title}\n"
            f"Sections obligatoires:\n{sections}\n\n"
            "Contraintes rédactionnelles:\n"
            "- Supprimer les redondances\n"
            "- Reformuler les tournures passives ou lourdes\n"
            "- Harmoniser la terminologie métier SRCI\n"
            "- Répondre exclusivement en français\n"
            "- Produire un Markdown propre avec un titre principal et des titres ## pour chaque section obligatoire\n\n"
            f"Consigne spécifique: {template.guidance}\n\n"
            f"Texte brut source:\n{raw_text.strip()}"
        )

    def _validate_sections(self, markdown: str, template: TemplateDefinition) -> None:
        headings = self._extract_headings(markdown)
        missing_sections = [
            section
            for section in template.required_sections
            if self._normalize_heading(section) not in headings
        ]
        if missing_sections:
            missing_text = ", ".join(missing_sections)
            raise ValueError(f"Sections obligatoires absentes du Markdown généré : {missing_text}")

    def _extract_headings(self, markdown: str) -> set[str]:
        headings: set[str] = set()
        for raw_line in markdown.splitlines():
            line = raw_line.strip()
            if not line.startswith("#"):
                continue
            heading_text = line.lstrip("#").strip()
            if heading_text:
                headings.add(self._normalize_heading(heading_text))
        return headings

    def _normalize_heading(self, value: str) -> str:
        lowered = value.strip().lower()
        without_accents = "".join(
            char
            for char in unicodedata.normalize("NFD", lowered)
            if unicodedata.category(char) != "Mn"
        )
        return re.sub(r"\s+", " ", without_accents)

    def _fallback_markdown(self, raw_text: str, template: TemplateDefinition) -> str:
        lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
        normalized_lines = self._deduplicate(lines)
        title = f"# {template.title} SRCI"
        body_sections: list[str] = []
        for section in template.required_sections:
            content = self._extract_section_content(section, normalized_lines)
            body_sections.append(f"## {section}\n{content}")
        return "\n\n".join([title, *body_sections]).strip()

    def _extract_section_content(self, section: str, lines: list[str]) -> str:
        section_key = section.lower()
        matched = [line for line in lines if section_key in line.lower()]
        if matched:
            return "\n".join(self._to_markdown_items(matched))
        if section_key == "actions":
            action_lines = [line for line in lines if any(token in line.lower() for token in ["action", "faire", "à prévoir", "todo"])]
            if action_lines:
                return "\n".join(self._to_markdown_items(action_lines))
        if section_key == "décisions":
            decision_lines = [line for line in lines if any(token in line.lower() for token in ["décision", "retenu", "validé", "choix"])]
            if decision_lines:
                return "\n".join(self._to_markdown_items(decision_lines))
        excerpt = lines[:3] if lines else ["Non précisé dans le texte source."]
        return "\n".join(self._to_markdown_items(excerpt))

    def _deduplicate(self, lines: list[str]) -> list[str]:
        seen: set[str] = set()
        result: list[str] = []
        for line in lines:
            normalized = re.sub(r"\s+", " ", line).strip().lower()
            if normalized and normalized not in seen:
                seen.add(normalized)
                result.append(line)
        return result

    def _to_markdown_items(self, lines: list[str]) -> list[str]:
        formatted: list[str] = []
        for line in lines:
            cleaned = re.sub(r"^[\-*•]+\s*", "", line).strip()
            if cleaned:
                formatted.append(f"- {cleaned}")
        return formatted or ["- Non précisé dans le texte source."]
