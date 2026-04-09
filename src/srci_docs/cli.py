from __future__ import annotations

import argparse
from pathlib import Path

from srci_docs.models import DocumentType, GenerationRequest, LlmMode, OutputMode
from srci_docs.pipeline import run_pipeline
from srci_docs.templates.registry import parse_document_type


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Génération documentaire SRCI à partir d'un fichier texte brut.")
    parser.add_argument("--input", required=True, help="Chemin du fichier texte source.")
    parser.add_argument("--type", required=False, help="Type cible : cr, spec-tech, note-fonctionnelle, audit.")
    parser.add_argument(
        "--output",
        choices=[mode.value for mode in OutputMode],
        default=OutputMode.DOCX.value,
        help="docx = DOCX seul ; pdf = DOCX + PDF ; both = alias de pdf (compatibilité).",
    )
    parser.add_argument(
        "--llm-mode",
        choices=[mode.value for mode in LlmMode],
        default=LlmMode.ANTHROPIC.value,
        help="anthropic = mode conforme par défaut ; fallback = démonstration locale sans API.",
    )
    parser.add_argument("--output-dir", default="generated", help="Répertoire de sortie.")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    input_path = Path(args.input).expanduser().resolve()
    if not input_path.exists() or not input_path.is_file():
        parser.error(f"Fichier introuvable : {input_path}")
    requested_type: DocumentType | None = None
    if args.type:
        try:
            requested_type = parse_document_type(args.type)
        except ValueError as exc:
            parser.error(str(exc))
    request = GenerationRequest(
        input_path=input_path,
        output_dir=Path(args.output_dir).expanduser().resolve(),
        requested_type=requested_type,
        output_mode=OutputMode(args.output),
        llm_mode=LlmMode(args.llm_mode),
    )
    try:
        result = run_pipeline(request)
    except RuntimeError as exc:
        parser.error(str(exc))
    print(f"Type détecté : {result.document_type.value}")
    print(f"DOCX généré : {result.docx_path}")
    if result.pdf_path:
        print(f"PDF généré : {result.pdf_path}")
    return 0
