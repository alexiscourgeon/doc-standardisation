import pytest

from srci_docs.cli import build_parser, main


def test_cli_parser_accepts_pdf_output() -> None:
    parser = build_parser()
    args = parser.parse_args(["--input", "demo.txt", "--output", "pdf"])
    assert args.output == "pdf"


def test_cli_parser_accepts_both_output() -> None:
    parser = build_parser()
    args = parser.parse_args(["--input", "demo.txt", "--output", "both"])
    assert args.output == "both"


def test_cli_help_mentions_both_alias(capsys: pytest.CaptureFixture[str]) -> None:
    parser = build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args(["--help"])
    captured = capsys.readouterr()
    assert "pdf = DOCX + PDF" in captured.out
    assert "both = alias" in captured.out


def test_cli_rejects_invalid_type(tmp_path) -> None:
    input_file = tmp_path / "demo.txt"
    input_file.write_text("contenu", encoding="utf-8")
    with pytest.raises(SystemExit):
        main(["--input", str(input_file), "--type", "invalide", "--llm-mode", "fallback"])


def test_cli_requires_api_key_in_anthropic_mode(tmp_path) -> None:
    input_file = tmp_path / "demo.txt"
    input_file.write_text("Compte-rendu réunion\nPrésents : Alice", encoding="utf-8")
    with pytest.raises(SystemExit):
        main(["--input", str(input_file), "--type", "cr", "--llm-mode", "anthropic"])
