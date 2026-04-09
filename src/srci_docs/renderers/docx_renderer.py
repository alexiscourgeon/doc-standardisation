from __future__ import annotations

from importlib import import_module
from pathlib import Path
from typing import Any

from srci_docs.branding import BrandingProfile
from srci_docs.config import Settings
from srci_docs.markdown_parser import BulletListBlock, HeadingBlock, ParagraphBlock, parse_markdown
from srci_docs.models import DocumentType


class DocxRenderer:
    def __init__(self, branding: BrandingProfile, settings: Settings) -> None:
        self._branding = branding
        self._settings = settings

    def render(self, markdown: str, document_type: DocumentType, output_path: Path) -> Path:
        docx = import_module("docx")
        shared = import_module("docx.shared")
        document = docx.Document()
        self._configure_document(document, document_type, shared)
        rgb_color = getattr(shared, "RGBColor")
        for block in parse_markdown(markdown):
            if isinstance(block, HeadingBlock):
                level = min(max(block.level - 1, 0), 2)
                paragraph = document.add_heading(block.text, level=level)
                paragraph.style.font.color.rgb = rgb_color.from_string(self._branding.navy_hex)
            elif isinstance(block, ParagraphBlock):
                document.add_paragraph(block.text, style="Normal")
            elif isinstance(block, BulletListBlock):
                for item in block.items:
                    document.add_paragraph(item, style="List Bullet")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        document.save(output_path)
        return output_path

    def _configure_document(self, document: Any, document_type: DocumentType, shared: Any) -> None:
        inches = getattr(shared, "Inches")
        pt = getattr(shared, "Pt")
        rgb_color = getattr(shared, "RGBColor")
        section = document.sections[0]
        section.top_margin = inches(self._mm_to_inches(18.0))
        section.bottom_margin = inches(self._mm_to_inches(16.0))
        section.left_margin = inches(self._mm_to_inches(18.0))
        section.right_margin = inches(self._mm_to_inches(18.0))
        section.header_distance = inches(self._mm_to_inches(6.0))
        section.footer_distance = inches(self._mm_to_inches(6.0))
        document.settings.odd_and_even_pages_header_footer = True
        document.styles["Normal"].font.name = self._branding.body_font_name
        document.styles["Normal"].font.size = pt(10.5)
        for style_name in ["Title", "Heading 1", "Heading 2", "Heading 3"]:
            style = document.styles[style_name]
            style.font.name = self._branding.heading_font_name
            style.font.color.rgb = rgb_color.from_string(self._branding.navy_hex)
        self._configure_header(section, document_type, shared)
        self._configure_footer(section, shared)

    def _configure_header(self, section: Any, document_type: DocumentType, shared: Any) -> None:
        pt = getattr(shared, "Pt")
        rgb_color = getattr(shared, "RGBColor")
        inches = getattr(shared, "Inches")
        enum_text = import_module("docx.enum.text")
        wd_align = getattr(enum_text, "WD_ALIGN_PARAGRAPH")
        header = section.header
        paragraph = header.paragraphs[0]
        paragraph.text = ""
        paragraph.alignment = wd_align.LEFT
        logo_run = paragraph.add_run("SRCI")
        logo_run.bold = True
        logo_run.font.size = pt(11)
        logo_run.font.color.rgb = rgb_color.from_string("FFFFFF")
        label_run = paragraph.add_run(f" — {document_type.value}")
        label_run.font.size = pt(6.5)
        label_run.font.color.rgb = rgb_color.from_string("8899BB")
        if self._settings.logo_path:
            header.add_paragraph().add_run().add_picture(
                str(self._settings.logo_path),
                width=inches(self._mm_to_inches(20.0)),
            )

    def _configure_footer(self, section: Any, shared: Any) -> None:
        pt = getattr(shared, "Pt")
        rgb_color = getattr(shared, "RGBColor")
        footer = section.footer
        paragraph = footer.paragraphs[0]
        paragraph.text = "SRCI"
        paragraph.add_run(" — Page ")
        self._append_page_number(paragraph)
        for run in paragraph.runs:
            run.font.size = pt(6.5)
            run.font.color.rgb = rgb_color.from_string("ADB5BD")

    def _mm_to_inches(self, value_mm: float) -> float:
        return value_mm / 25.4

    def _append_page_number(self, paragraph: Any) -> None:
        oxml = import_module("docx.oxml")
        ns = import_module("docx.oxml.ns")
        oxml_element = getattr(oxml, "OxmlElement")
        qn = getattr(ns, "qn")
        page_run = paragraph.add_run()
        fld_char_begin = oxml_element("w:fldChar")
        fld_char_begin.set(qn("w:fldCharType"), "begin")
        instr_text = oxml_element("w:instrText")
        instr_text.set(qn("xml:space"), "preserve")
        instr_text.text = "PAGE"
        fld_char_end = oxml_element("w:fldChar")
        fld_char_end.set(qn("w:fldCharType"), "end")
        page_run._r.append(fld_char_begin)
        page_run._r.append(instr_text)
        page_run._r.append(fld_char_end)
