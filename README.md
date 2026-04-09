# Générateur documentaire SRCI

Ce projet transforme un fichier texte brut en document professionnel SRCI structuré, reformulé et exporté en `.docx`, avec un export `.pdf` optionnel.

## Fonctionnalités

- détection heuristique du type de document, ou forçage via `--type`
- gabarits extensibles pour : `cr`, `spec-tech`, `note-fonctionnelle`, `audit`
- structuration intermédiaire en Markdown
- reformulation via API Anthropic en mode conforme par défaut
- mode `fallback` disponible uniquement pour démonstration locale sans API
- export Word via `python-docx`
- export PDF optionnel via `reportlab`
- charte SRCI : couleurs, header/footer, pagination, typographies configurables
- alignement cible sur la charte officielle `SRCI_BRAND_GUIDELINES.md` (v2.0)

## Prérequis

- Python 3.11+
- dépendances Python installées
- variable d'environnement `ANTHROPIC_API_KEY` requise pour le mode par défaut
- optionnel : actifs graphiques dans `assets/logo.png`, `assets/fonts/PlusJakartaSans-Bold.ttf`, `assets/fonts/Inter-Regular.ttf`

## Installation

```bash
python3 -m pip install -e .[dev]
```

## Utilisation

### DOCX seul

```bash
python3 generate.py --input tests/fixtures/cr_brut.txt --type cr --output docx --llm-mode fallback
```

### DOCX + PDF

```bash
python3 generate.py --input tests/fixtures/cr_brut.txt --type cr --output pdf --llm-mode fallback
```

`--output both` est conservé comme alias historique de `--output pdf`.

La valeur `--output pdf` signifie : générer le `.docx` obligatoire et ajouter un `.pdf`.

### Détection automatique du type

```bash
python3 generate.py --input tests/fixtures/spec_brut.txt --output both --llm-mode fallback
```

## Types de document supportés

- `cr`
- `spec-tech`
- `note-fonctionnelle`
- `audit`

## Variables d'environnement

- `ANTHROPIC_API_KEY` : active la génération/reformulation via Claude
- `SRCI_LOGO_PATH` : chemin du logo à insérer si disponible
- `SRCI_HEADING_FONT_PATH` : chemin de la police Plus Jakarta Sans pour le PDF
- `SRCI_BODY_FONT_PATH` : chemin de la police Inter pour le PDF

## Charte graphique de référence

La source de vérité pour le branding est `/home/alcou/Downloads/SRCI_BRAND_GUIDELINES.md` (v2.0). Les constantes de couleur et la mise en page des renderers DOCX/PDF doivent rester alignées avec ce document.

## Structure du projet

```text
src/srci_docs/
├── cli.py
├── pipeline.py
├── detector.py
├── markdown_service.py
├── anthropic_client.py
├── branding.py
├── models.py
├── templates/
└── renderers/
```

## Comportement LLM

Le mode par défaut est `anthropic` : le service envoie le texte brut et les contraintes de template à Claude pour produire un Markdown structuré et conforme au cahier des charges. Le mode `fallback` est conservé uniquement pour une démonstration locale ou des tests reproductibles sans clé API.

## Vérification

```bash
python3 -m pytest
python3 generate.py --input tests/fixtures/cr_brut.txt --type cr --output docx --llm-mode fallback
```

## Vérification récente

- `python3 -m pytest -v` : PASS (18 tests)
- génération DOCX fallback : `generated/final-check/cr_brut.docx`
- génération DOCX+PDF fallback : `generated/final-check/spec_brut.docx`, `generated/final-check/spec_brut.pdf`

## Correction fallback (perte de contenu)

Le mode `fallback` ne tronque plus le document aux 3 premières lignes quand les sections cibles ne sont pas détectées textuellement.

- cas réel validé : `/home/alcou/Downloads/DocCon.txt` (`spec-tech`, sortie PDF)
- avant correctif : couverture des tokens source dans le DOCX ~23%
- après correctif : couverture des tokens source dans le DOCX ~94%
- test de non-régression : `tests/test_markdown_service.py::test_fallback_preserves_source_lines_when_sections_are_sparse`

## Limites actuelles

- le logo image additionnel n'est inséré que si un fichier image est fourni, mais un marquage SRCI textuel est toujours rendu
- le PDF applique la charte SRCI avec fallback de polices si Plus Jakarta Sans et Inter ne sont pas installées sur la machine
- le mode `fallback` reste un mode de démonstration ; le mode conforme est `anthropic`
