from pathlib import Path

from srci_docs.branding import SRCI_NAVY, SRCI_ORANGE
from srci_docs.models import GenerationRequest, LlmMode, OutputMode
from srci_docs.pipeline import run_pipeline


def test_branding_colors_match_charter_v2() -> None:
    assert SRCI_NAVY == "0F1729"
    assert SRCI_ORANGE == "FF7200"


def test_pipeline_generates_docx(tmp_path: Path) -> None:
    fixture = Path("tests/fixtures/cr_brut.txt").resolve()
    request = GenerationRequest(
        input_path=fixture,
        output_dir=tmp_path,
        requested_type=None,
        output_mode=OutputMode.DOCX,
        llm_mode=LlmMode.FALLBACK,
    )
    result = run_pipeline(request)
    assert result.docx_path.exists()
    assert result.pdf_path is None


def test_pipeline_generates_pdf_in_fallback_mode(tmp_path: Path) -> None:
    fixture = Path("tests/fixtures/spec_brut.txt").resolve()
    request = GenerationRequest(
        input_path=fixture,
        output_dir=tmp_path,
        requested_type=None,
        output_mode=OutputMode.PDF,
        llm_mode=LlmMode.FALLBACK,
    )
    result = run_pipeline(request)
    assert result.docx_path.exists()
    assert result.pdf_path is not None
    assert result.pdf_path.exists()
