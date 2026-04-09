# Stabilisation Pipeline Docs Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Rendre la génération documentaire plus robuste (validation Markdown, détection, CLI), fiabiliser les tests, et aligner la documentation projet avec l'état réel du dépôt.

**Architecture:** On renforce les points d'entrée les plus sensibles sans refonte globale: validation tolérante côté `MarkdownService`, scoring mieux normalisé côté `detector`, contrat CLI clarifié, puis documentation de référence mise à jour. Chaque tâche reste indépendante, testable et livrable séparément.

**Tech Stack:** Python 3.11+, pytest, argparse, python-docx, reportlab.

---

### Task 1: Rendre la validation Markdown tolérante mais sûre

**Files:**
- Modify: `src/srci_docs/markdown_service.py`
- Test: `tests/test_markdown_service.py`

- [x] **Step 1: Write the failing tests**

```python
from src.srci_docs.anthropic_client import AnthropicMarkdownGenerator
from src.srci_docs.config import Settings
from src.srci_docs.markdown_service import MarkdownService
from src.srci_docs.models import DocumentType, LlmMode
from src.srci_docs.templates.registry import get_template


def _service() -> MarkdownService:
    settings = Settings(
        anthropic_api_key=None,
        logo_path=None,
        heading_font_path=None,
        body_font_path=None,
    )
    return MarkdownService(AnthropicMarkdownGenerator(settings))


def test_validate_sections_accepts_heading_level_one() -> None:
    service = _service()
    template = get_template(DocumentType.CR)
    markdown = """# Compte-rendu SRCI

# Contexte
- Point de contexte

# Présents
- Alice

# Ordre du jour
- Suivi

# Décisions
- Validé

# Actions
- Faire X
"""
    result = service.generate_document("brut", template, DocumentType.CR, LlmMode.FALLBACK)
    # garde-fou de non-régression fallback
    assert "## Contexte" in result.markdown
    # vérification de la validation directe
    service._validate_sections(markdown, template)  # noqa: SLF001


def test_validate_sections_accepts_extra_spaces_and_case() -> None:
    service = _service()
    template = get_template(DocumentType.CR)
    markdown = """# Compte-rendu SRCI

##   CONTEXTE
Texte

##  Présents
Texte

## ORDRE DU JOUR
Texte

## Décisions
Texte

## Actions
Texte
"""
    service._validate_sections(markdown, template)  # noqa: SLF001
```

- [x] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_markdown_service.py -v`
Expected: FAIL sur validation stricte des sections (`## {section.lower()}` exact).

- [x] **Step 3: Write minimal implementation**

```python
# src/srci_docs/markdown_service.py
import re
import unicodedata


def _normalize_heading(self, text: str) -> str:
    lowered = text.strip().lower()
    no_accents = "".join(ch for ch in unicodedata.normalize("NFD", lowered) if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", no_accents)


def _extract_headings(self, markdown: str) -> set[str]:
    headings: set[str] = set()
    for raw_line in markdown.splitlines():
        line = raw_line.strip()
        if not line.startswith("#"):
            continue
        text = line.lstrip("#").strip()
        if text:
            headings.add(self._normalize_heading(text))
    return headings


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
```

- [x] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_markdown_service.py -v`
Expected: PASS sur les 3 tests de `test_markdown_service.py`.

- [ ] **Step 5: Commit (non applicable ici: répertoire non initialisé en git)**

```bash
git add tests/test_markdown_service.py src/srci_docs/markdown_service.py
git commit -m "fix: assouplir la validation des sections markdown"
```

### Task 2: Clarifier la sémantique `--output` dans la CLI

**Files:**
- Modify: `src/srci_docs/cli.py`
- Modify: `README.md`
- Test: `tests/test_cli.py`

- [x] **Step 1: Write the failing tests**

```python
import pytest

from src.srci_docs.cli import build_parser


def test_cli_parser_accepts_both_output() -> None:
    parser = build_parser()
    args = parser.parse_args(["--input", "demo.txt", "--output", "both"])
    assert args.output == "both"


def test_cli_help_mentions_pdf_and_both_equivalence(capsys: pytest.CaptureFixture[str]) -> None:
    parser = build_parser()
    with pytest.raises(SystemExit):
        parser.parse_args(["--help"])
    captured = capsys.readouterr()
    assert "pdf = DOCX + PDF" in captured.out
    assert "both = alias" in captured.out
```

- [x] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_cli.py -v`
Expected: FAIL sur mention explicite `both = alias` absente de l'aide.

- [x] **Step 3: Write minimal implementation**

```python
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Génération documentaire SRCI à partir d'un fichier texte brut.")
    parser.add_argument("--input", required=True, help="Chemin du fichier texte source.")
    parser.add_argument("--type", required=False, help="Type cible : cr, spec-tech, note-fonctionnelle, audit.")
    parser.add_argument(
        "--output",
        choices=[mode.value for mode in OutputMode],
        default=OutputMode.DOCX.value,
        help="docx = DOCX seul ; pdf = DOCX + PDF ; both = alias de pdf (conservé pour compatibilité).",
    )
    parser.add_argument(
        "--llm-mode",
        choices=[mode.value for mode in LlmMode],
        default=LlmMode.ANTHROPIC.value,
        help="anthropic = mode conforme par défaut ; fallback = démonstration locale sans API.",
    )
    parser.add_argument("--output-dir", default="generated", help="Répertoire de sortie.")
    return parser
```

```text
# README.md (section Utilisation)
### DOCX + PDF

python3 generate.py --input tests/fixtures/cr_brut.txt --type cr --output pdf --llm-mode fallback

`--output both` est conservé comme alias historique de `--output pdf`.
```

- [x] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_cli.py -v`
Expected: PASS sur tous les tests CLI.

- [ ] **Step 5: Commit (non applicable ici: répertoire non initialisé en git)**

```bash
git add tests/test_cli.py src/srci_docs/cli.py README.md
git commit -m "docs: clarifier la signification des modes de sortie CLI"
```

### Task 3: Renforcer la détection de type documentaire

**Files:**
- Modify: `src/srci_docs/detector.py`
- Test: `tests/test_detector.py`

- [x] **Step 1: Write the failing tests**

```python
from src.srci_docs.detector import detect_document_type
from src.srci_docs.models import DocumentType


def test_detect_document_type_handles_accents_variants() -> None:
    raw_text = "Spec technique: architecture cible, contraintes techniques, criteres d'acceptation"
    assert detect_document_type(raw_text) == DocumentType.TECHNICAL_SPEC


def test_detect_document_type_defaults_to_cr_when_no_signal() -> None:
    assert detect_document_type("lorem ipsum") == DocumentType.CR
```

- [x] **Step 2: Run test to verify it fails**

Run: `python3 -m pytest tests/test_detector.py -v`
Expected: FAIL sur variantes sans accents (`technique`/`criteres`).

- [x] **Step 3: Write minimal implementation**

```python
from __future__ import annotations

from collections import Counter
import re
import unicodedata

from srci_docs.models import DocumentType
from srci_docs.templates.registry import get_template, list_templates, parse_document_type


def _normalize(text: str) -> str:
    lowered = text.lower().strip()
    no_accents = "".join(ch for ch in unicodedata.normalize("NFD", lowered) if unicodedata.category(ch) != "Mn")
    return re.sub(r"\s+", " ", no_accents)


def detect_document_type(raw_text: str) -> DocumentType:
    normalized_text = _normalize(raw_text)
    scores: Counter[DocumentType] = Counter()
    for template in list_templates():
        for keyword in template.detection_keywords:
            if _normalize(keyword) in normalized_text:
                scores[template.document_type] += 2
        for section in template.required_sections:
            if _normalize(section) in normalized_text:
                scores[template.document_type] += 3
    if not scores:
        return DocumentType.CR
    return scores.most_common(1)[0][0]
```

- [x] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest tests/test_detector.py -v`
Expected: PASS sur les tests de détection existants + nouveaux.

- [ ] **Step 5: Commit (non applicable ici: répertoire non initialisé en git)**

```bash
git add tests/test_detector.py src/srci_docs/detector.py
git commit -m "fix: améliorer la robustesse de détection des types de document"
```

### Task 4: Harmoniser les imports de tests avec le package installé

**Files:**
- Modify: `tests/test_cli.py`
- Modify: `tests/test_detector.py`
- Modify: `tests/test_markdown_service.py`
- Modify: `tests/test_pipeline.py`
- Modify: `tests/test_templates.py`

- [x] **Step 1: Write the compatibility test**

```python
def test_import_from_installed_namespace() -> None:
    import srci_docs

    assert srci_docs.__name__ == "srci_docs"
```

- [x] **Step 2: Run test to verify it passes**

Run: `python3 -m pytest -v`
Expected: PASS global (baseline) avant migration des imports.

- [x] **Step 3: Write minimal implementation**

```python
# tests/test_cli.py
from srci_docs.cli import build_parser, main

# tests/test_detector.py
from srci_docs.detector import detect_document_type, resolve_document_type
from srci_docs.models import DocumentType

# tests/test_markdown_service.py
from srci_docs.anthropic_client import AnthropicMarkdownGenerator
from srci_docs.config import Settings
from srci_docs.markdown_service import MarkdownService
from srci_docs.models import DocumentType, LlmMode
from srci_docs.templates.registry import get_template

# tests/test_pipeline.py
from srci_docs.models import GenerationRequest, LlmMode, OutputMode
from srci_docs.pipeline import run_pipeline

# tests/test_templates.py
from srci_docs.models import DocumentType
from srci_docs.templates.registry import get_template, list_templates
```

- [x] **Step 4: Run test to verify it passes**

Run: `python3 -m pytest -v`
Expected: PASS sans dépendance au préfixe `src.` dans les tests.

- [ ] **Step 5: Commit (non applicable ici: répertoire non initialisé en git)**

```bash
git add tests/test_cli.py tests/test_detector.py tests/test_markdown_service.py tests/test_pipeline.py tests/test_templates.py
git commit -m "test: aligner les imports avec le namespace du package"
```

### Task 5: Mettre à jour AGENTS.md avec l'état réel du projet

**Files:**
- Modify: `AGENTS.md`

- [x] **Step 1: Write the documentation check**

```bash
python3 -c "from pathlib import Path; text = Path('AGENTS.md').read_text(encoding='utf-8'); assert 'workspace is currently empty' not in text.lower()"
```

- [x] **Step 2: Run check to verify it fails**

Run: `python3 -c "from pathlib import Path; text = Path('AGENTS.md').read_text(encoding='utf-8'); assert 'workspace is currently empty' not in text.lower()"`
Expected: FAIL car le contenu décrit à tort un dépôt vide.

- [x] **Step 3: Write minimal implementation**

```text
# PROJECT KNOWLEDGE BASE

## OVERVIEW
Python project for SRCI document generation from raw text with templating, LLM-assisted markdown generation, DOCX rendering, and PDF rendering.

## STRUCTURE
- `generate.py`: CLI bootstrap
- `src/srci_docs/`: core package (cli, pipeline, detector, markdown_service, renderers, templates)
- `tests/`: pytest suite for core behavior
- `generated/`: output artifacts

## COMMANDS

python3 -m pip install -e .[dev]
python3 -m pytest
python3 generate.py --input tests/fixtures/cr_brut.txt --type cr --output docx --llm-mode fallback
```

- [x] **Step 4: Run check to verify it passes**

Run: `python3 -m pytest -v`
Expected: PASS global + AGENTS.md aligné avec le dépôt réel.

- [ ] **Step 5: Commit (non applicable ici: répertoire non initialisé en git)**

```bash
git add AGENTS.md
git commit -m "docs: synchroniser AGENTS.md avec la structure actuelle"
```

### Task 6: Vérification finale de stabilisation

**Files:**
- Modify: `README.md`

- [x] **Step 1: Run complete tests**

Run: `python3 -m pytest -v`
Expected: PASS de toute la suite.

- [x] **Step 2: Run end-to-end generation (docx)**

Run: `python3 generate.py --input tests/fixtures/cr_brut.txt --type cr --output docx --llm-mode fallback --output-dir generated/final-check`
Expected: fichier `generated/final-check/cr_brut.docx` créé.

- [x] **Step 3: Run end-to-end generation (pdf)**

Run: `python3 generate.py --input tests/fixtures/spec_brut.txt --type spec-tech --output pdf --llm-mode fallback --output-dir generated/final-check`
Expected: fichiers `generated/final-check/spec_brut.docx` et `generated/final-check/spec_brut.pdf` créés.

- [x] **Step 4: Record verification results in README**

```markdown
## Vérification récente

- `python3 -m pytest -v` : PASS
- génération DOCX/PDF en mode fallback : PASS
```

- [ ] **Step 5: Commit (non applicable ici: répertoire non initialisé en git)**

```bash
git add README.md generated/final-check
git commit -m "chore: valider le pipeline de génération après stabilisation"
```

### Task 7: Implémenter la charte graphique SRCI v2.0 fournie

**Files:**
- Source de référence: `/home/alcou/Downloads/SRCI_BRAND_GUIDELINES.md`
- Modify: `src/srci_docs/branding.py`
- Modify: `src/srci_docs/renderers/docx_renderer.py`
- Modify: `src/srci_docs/renderers/pdf_renderer.py`
- Modify: `README.md`
- Test: `tests/test_pipeline.py`

- [x] **Step 1: Write failing branding tests**

```python
from srci_docs.branding import SRCI_NAVY, SRCI_ORANGE


def test_branding_colors_match_charter_v2() -> None:
    assert SRCI_NAVY == "0F1729"
    assert SRCI_ORANGE == "FF7200"
```

- [x] **Step 2: Run tests to verify failures**

Run: `python3 -m pytest tests/test_pipeline.py -v`
Expected: FAIL tant que les anciennes couleurs sont en place.

- [x] **Step 3: Implement charter alignment in renderers**

```python
# branding.py
SRCI_NAVY = "0F1729"
SRCI_ORANGE = "FF7200"
```

```python
# docx_renderer.py / pdf_renderer.py
# appliquer marges A4, header/footer et accents selon la charte v2.0
# (barre orange, header Ink Blue, footer gris/orange)
```

- [x] **Step 4: Update docs with charter source**

```markdown
La charte appliquée par défaut est SRCI v2.0, source: `/home/alcou/Downloads/SRCI_BRAND_GUIDELINES.md`.
```

- [x] **Step 5: Run full verification**

Run: `python3 -m pytest -v`
Expected: PASS global.

- [ ] **Step 6: Commit (non applicable ici: répertoire non initialisé en git)**

```bash
git add src/srci_docs/branding.py src/srci_docs/renderers/docx_renderer.py src/srci_docs/renderers/pdf_renderer.py tests/test_pipeline.py README.md
git commit -m "feat: aligner le rendu documentaire sur la charte SRCI v2.0"
```
