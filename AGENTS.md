# PROJECT KNOWLEDGE BASE

**Generated:** 2026-04-09
**Commit:** N/A (not a git repository)
**Branch:** N/A (not a git repository)

## OVERVIEW
Ce projet Python genere des documents professionnels SRCI a partir de texte brut. Le flux principal est : detection du type de document, generation Markdown (mode Anthropic ou fallback local), puis rendu DOCX et PDF optionnel.

## STRUCTURE
```text
doc-standardisation/
|- generate.py
|- README.md
|- pyproject.toml
|- pyrightconfig.json
|- AGENTS.md
|- docs/
|  \- superpowers/
|     \- plans/
|- src/
|  \- srci_docs/
|     |- cli.py
|     |- pipeline.py
|     |- detector.py
|     |- markdown_service.py
|     |- anthropic_client.py
|     |- markdown_parser.py
|     |- branding.py
|     |- config.py
|     |- models.py
|     |- templates/
|     \- renderers/
|- tests/
|  |- fixtures/
|  |- test_cli.py
|  |- test_detector.py
|  |- test_markdown_service.py
|  |- test_pipeline.py
|  \- test_templates.py
\- generated/
```

## WHERE TO LOOK
| Task | Location | Notes |
|------|----------|-------|
| Point d'entree CLI | `generate.py`, `src/srci_docs/cli.py` | Parsing des options et appel pipeline |
| Orchestration generation | `src/srci_docs/pipeline.py` | Enchaine detection, markdown, renderers |
| Detection type de doc | `src/srci_docs/detector.py` | Heuristiques mots-cles/sections |
| Generation markdown | `src/srci_docs/markdown_service.py` | Prompt Anthropic + fallback + validation sections |
| Rendu DOCX/PDF | `src/srci_docs/renderers/` | Application de la charte sur les sorties |
| Definition templates | `src/srci_docs/templates/` | Sections obligatoires, aliases, guidance |
| Verification | `tests/` | Suite pytest complete |

## CONVENTIONS
- Python 3.11+ (execute ici avec 3.12).
- Packaging via `pyproject.toml` (setuptools).
- Tests via pytest avec `pythonpath = ["src"]`.
- Langue metier et rendu : francais.

## COMMANDS
```bash
python3 -m pip install -e .[dev]
python3 -m pytest -v
python3 generate.py --input tests/fixtures/cr_brut.txt --type cr --output docx --llm-mode fallback
python3 generate.py --input tests/fixtures/spec_brut.txt --type spec-tech --output pdf --llm-mode fallback
```

## NOTES
- Le mode `anthropic` requiert la variable `ANTHROPIC_API_KEY`.
- Le mode `fallback` permet la generation locale sans API.
- Le repertoire n'est pas initialise en git dans cet environnement.
- Une charte SRCI v2.0 est disponible dans `/home/alcou/Downloads/SRCI_BRAND_GUIDELINES.md` pour aligner le rendu.
