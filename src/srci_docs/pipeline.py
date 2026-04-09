from __future__ import annotations

from pathlib import Path

from srci_docs.anthropic_client import AnthropicMarkdownGenerator
from srci_docs.branding import get_branding
from srci_docs.config import load_settings
from srci_docs.detector import resolve_document_type
from srci_docs.markdown_service import MarkdownService
from srci_docs.models import GenerationRequest, GenerationResult, OutputMode
from srci_docs.renderers.docx_renderer import DocxRenderer
from srci_docs.renderers.pdf_renderer import PdfRenderer
from srci_docs.templates.registry import get_template


def run_pipeline(request: GenerationRequest) -> GenerationResult:
    settings = load_settings()
    branding = get_branding(settings)
    raw_text = request.input_path.read_text(encoding="utf-8")
    document_type = resolve_document_type(raw_text, request.requested_type.value if request.requested_type else None)
    template = get_template(document_type)
    generator = AnthropicMarkdownGenerator(settings)
    markdown_service = MarkdownService(generator)
    generated_document = markdown_service.generate_document(raw_text, template, document_type, request.llm_mode)
    slug = request.input_path.stem
    docx_path = request.output_dir / f"{slug}.docx"
    pdf_path: Path | None = None
    docx_renderer = DocxRenderer(branding, settings)
    docx_renderer.render(generated_document.markdown, generated_document.document_type, docx_path)
    if request.output_mode in {OutputMode.PDF, OutputMode.BOTH}:
        pdf_path = request.output_dir / f"{slug}.pdf"
        pdf_renderer = PdfRenderer(branding, settings)
        pdf_renderer.render(generated_document.markdown, pdf_path)
    return GenerationResult(
        document_type=generated_document.document_type,
        markdown=generated_document.markdown,
        docx_path=docx_path,
        pdf_path=pdf_path,
    )
