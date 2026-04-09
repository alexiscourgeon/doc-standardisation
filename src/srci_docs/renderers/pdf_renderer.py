from __future__ import annotations

from datetime import date
from importlib import import_module
from pathlib import Path
from typing import Any

from srci_docs.branding import BrandingProfile
from srci_docs.config import Settings
from srci_docs.markdown_parser import BulletListBlock, HeadingBlock, OrderedListBlock, ParagraphBlock, parse_markdown


class PdfRenderer:
    def __init__(self, branding: BrandingProfile, settings: Settings) -> None:
        self._branding = branding
        self._settings = settings
        self._heading_font_name, self._body_font_name = self._resolve_fonts()

    def render(self, markdown: str, output_path: Path) -> Path:
        colors = import_module("reportlab.lib.colors")
        pagesizes = import_module("reportlab.lib.pagesizes")
        units = import_module("reportlab.lib.units")
        styles_module = import_module("reportlab.lib.styles")
        platypus = import_module("reportlab.platypus")
        simple_doc_template = getattr(platypus, "SimpleDocTemplate")
        paragraph = getattr(platypus, "Paragraph")
        spacer = getattr(platypus, "Spacer")
        list_flowable = getattr(platypus, "ListFlowable")
        mm = getattr(units, "mm")
        a4 = getattr(pagesizes, "A4")
        output_path.parent.mkdir(parents=True, exist_ok=True)
        document = simple_doc_template(
            str(output_path),
            pagesize=a4,
            leftMargin=18 * mm,
            rightMargin=18 * mm,
            topMargin=18 * mm,
            bottomMargin=16 * mm,
        )
        styles = self._build_styles(styles_module, colors)
        story = []
        for block in parse_markdown(markdown):
            if isinstance(block, HeadingBlock):
                if block.level <= 1:
                    style = styles["title"]
                else:
                    style = styles["heading1"] if block.level == 2 else styles["heading2"]
                story.append(paragraph(block.text, style))
                story.append(spacer(1, 6))
            elif isinstance(block, ParagraphBlock):
                story.append(paragraph(block.text, styles["body"]))
                story.append(spacer(1, 6))
            elif isinstance(block, BulletListBlock):
                items = [paragraph(item, styles["body"]) for item in block.items]
                story.append(list_flowable(items, bulletType="bullet", leftIndent=12))
                story.append(spacer(1, 6))
            elif isinstance(block, OrderedListBlock):
                items = [paragraph(item, styles["body"]) for item in block.items]
                story.append(list_flowable(items, bulletType="1", leftIndent=14))
                story.append(spacer(1, 6))
        document.build(story, onFirstPage=self._decorate_page, onLaterPages=self._decorate_page)
        return output_path

    def _resolve_fonts(self) -> tuple[str, str]:
        pdfmetrics = import_module("reportlab.pdfbase.pdfmetrics")
        ttfonts = import_module("reportlab.pdfbase.ttfonts")
        tt_font = getattr(ttfonts, "TTFont")
        heading_font_name = "Helvetica-Bold"
        body_font_name = "Helvetica"
        if self._settings.heading_font_path:
            pdfmetrics.registerFont(tt_font(self._branding.heading_font_name, str(self._settings.heading_font_path)))
            heading_font_name = self._branding.heading_font_name
        if self._settings.body_font_path:
            pdfmetrics.registerFont(tt_font(self._branding.body_font_name, str(self._settings.body_font_path)))
            body_font_name = self._branding.body_font_name
        return heading_font_name, body_font_name

    def _build_styles(self, styles_module: Any, colors: Any) -> dict[str, Any]:
        paragraph_style = getattr(styles_module, "ParagraphStyle")
        get_sample_stylesheet = getattr(styles_module, "getSampleStyleSheet")
        enums = import_module("reportlab.lib.enums")
        ta_justify = getattr(enums, "TA_JUSTIFY")
        sample = get_sample_stylesheet()
        return {
            "title": paragraph_style(
                "SrciTitle",
                parent=sample["Title"],
                fontName=self._heading_font_name,
                fontSize=18,
                leading=24,
                textColor=colors.HexColor(f"#{self._branding.navy_hex}"),
                spaceAfter=14,
            ),
            "heading1": paragraph_style(
                "SrciHeading1",
                parent=sample["Heading1"],
                fontName=self._heading_font_name,
                fontSize=14,
                leading=19,
                textColor=colors.HexColor(f"#{self._branding.navy_hex}"),
                spaceBefore=10,
                spaceAfter=6,
            ),
            "heading2": paragraph_style(
                "SrciHeading2",
                parent=sample["Heading2"],
                fontName=self._heading_font_name,
                fontSize=11.5,
                leading=15,
                textColor=colors.HexColor(f"#{self._branding.navy_hex}"),
                spaceBefore=8,
                spaceAfter=4,
            ),
            "body": paragraph_style(
                "SrciBody",
                parent=sample["BodyText"],
                fontName=self._body_font_name,
                fontSize=9.5,
                leading=14,
                alignment=ta_justify,
                textColor=colors.black,
                spaceAfter=4,
            ),
        }

    def _decorate_page(self, canvas: Any, document: Any) -> None:
        colors = import_module("reportlab.lib.colors")
        pagesizes = import_module("reportlab.lib.pagesizes")
        units = import_module("reportlab.lib.units")
        a4 = getattr(pagesizes, "A4")
        mm = getattr(units, "mm")
        canvas.saveState()
        width, height = a4

        header_height = 13 * mm
        canvas.setFillColor(colors.HexColor(f"#{self._branding.navy_hex}"))
        canvas.rect(0, height - header_height, width, header_height, fill=1, stroke=0)
        canvas.setStrokeColor(colors.HexColor(f"#{self._branding.orange_hex}"))
        canvas.setLineWidth(0.7)
        canvas.line(0, height - header_height, width, height - header_height)

        canvas.setFillColor(colors.white)
        canvas.setFont(self._heading_font_name, 9)
        canvas.drawString(18 * mm, height - 8.8 * mm, "SRCI")

        canvas.setFillColor(colors.HexColor(f"#{self._branding.navy_hex}"))
        canvas.setFillColor(colors.HexColor("#8899BB"))
        canvas.setFont(self._body_font_name, 6.5)
        canvas.drawRightString(width - 18 * mm, height - 8.8 * mm, "Document professionnel SRCI")

        footer_line_y = 12 * mm
        canvas.setStrokeColor(colors.HexColor("#DEE2E6"))
        canvas.setLineWidth(0.4)
        canvas.line(18 * mm, footer_line_y, width - 18 * mm, footer_line_y)

        canvas.setFillColor(colors.HexColor(f"#{self._branding.orange_hex}"))
        canvas.circle(width / 2, 9.6 * mm, 1.2 * mm, stroke=0, fill=1)

        canvas.setFillColor(colors.HexColor("#ADB5BD"))
        canvas.setFont(self._body_font_name, 6.5)
        canvas.drawString(18 * mm, 6.5 * mm, f"SRCI - {date.today():%m/%Y}")
        canvas.drawRightString(width - 18 * mm, 6.5 * mm, f"Page {document.page}")
        canvas.restoreState()
