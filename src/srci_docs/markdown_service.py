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
        section_lines = self._allocate_lines_to_sections(normalized_lines, template)
        body_sections: list[str] = []
        for section in template.required_sections:
            content = "\n\n".join(self._to_markdown_items(section_lines[section]))
            body_sections.append(f"## {section}\n{content}")
        return "\n\n".join([title, *body_sections]).strip()

    def _allocate_lines_to_sections(self, lines: list[str], template: TemplateDefinition) -> dict[str, list[str]]:
        sections = {section: [] for section in template.required_sections}
        if not template.required_sections:
            return sections
        aliases = self._section_aliases(template)
        unassigned: list[str] = []
        for line in lines:
            best_section = self._best_section_for_line(line, template.required_sections, aliases)
            if best_section is None:
                unassigned.append(line)
                continue
            sections[best_section].append(line)
        if unassigned:
            sections[template.required_sections[0]].extend(unassigned)
        return sections

    def _best_section_for_line(
        self,
        line: str,
        required_sections: list[str],
        aliases: dict[str, list[str]],
    ) -> str | None:
        normalized_line = self._normalize_heading(line)
        best_section: str | None = None
        best_score = 0
        for section in required_sections:
            section_score = sum(1 for alias in aliases[section] if alias in normalized_line)
            if section_score > best_score:
                best_section = section
                best_score = section_score
        return best_section if best_score > 0 else None

    def _section_aliases(self, template: TemplateDefinition) -> dict[str, list[str]]:
        aliases = {section: [self._normalize_heading(section)] for section in template.required_sections}
        if template.document_type is DocumentType.TECHNICAL_SPEC:
            aliases.update(
                {
                    "Contexte": ["contexte", "introduction", "presentation", "perimetre", "documentation"],
                    "Objectif": ["objectif", "but", "finalite", "objectif principal"],
                    "Architecture": ["architecture", "workflow", "module", "composant", "flux"],
                    "Contraintes techniques": [
                        "contrainte",
                        "prerequis",
                        "version",
                        "framework",
                        "configuration",
                        "xml",
                        "powershell",
                        "technique",
                    ],
                    "Critères d'acceptation": [
                        "critere",
                        "acceptation",
                        "validation",
                        "test",
                        "verifier",
                        "doit",
                        "exigence",
                    ],
                }
            )
        return aliases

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
            raw = line.strip()
            if not raw:
                continue
            if re.fullmatch(r"[-=]{3,}", raw):
                continue
            if raw.startswith("#"):
                raw = raw.lstrip("#").strip()
            if raw.startswith(">"):
                raw = raw.lstrip(">").strip()
            if not raw:
                continue
            ordered_match = re.match(r"^\d+[.)]\s+(.+)$", raw)
            if ordered_match:
                formatted.append(f"1. {ordered_match.group(1).strip()}")
                continue
            bullet_match = re.match(r"^[\-*•]\s+(.+)$", raw)
            if bullet_match:
                formatted.append(f"- {bullet_match.group(1).strip()}")
                continue
            formatted.append(raw)
        return formatted or ["Non précisé dans le texte source."]
