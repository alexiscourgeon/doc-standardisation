from __future__ import annotations

from importlib import import_module
from typing import Any, Protocol

from srci_docs.config import Settings

class MarkdownGenerator(Protocol):
    def generate(self, prompt: str) -> str:
        ...


class AnthropicMarkdownGenerator:
    def __init__(self, settings: Settings, model: str = "claude-3-5-sonnet-latest") -> None:
        self._settings = settings
        self._model = model

    @property
    def available(self) -> bool:
        return self._load_client_class() is not None and bool(self._settings.anthropic_api_key)

    def generate(self, prompt: str) -> str:
        client_class = self._load_client_class()
        if client_class is None:
            raise RuntimeError("Le package 'anthropic' n'est pas installé.")
        if not self._settings.anthropic_api_key:
            raise RuntimeError("La variable ANTHROPIC_API_KEY est absente.")
        client = client_class(api_key=self._settings.anthropic_api_key)
        response = client.messages.create(
            model=self._model,
            max_tokens=1800,
            temperature=0.2,
            system=(
                "Tu produis uniquement du Markdown professionnel en français, structuré, sans préambule, "
                "sans bloc de code, avec titres hiérarchiques cohérents."
            ),
            messages=[{"role": "user", "content": prompt}],
        )
        parts: list[str] = []
        for block in response.content:
            text = getattr(block, "text", None)
            if text:
                parts.append(text)
        return "\n".join(parts).strip()

    def _load_client_class(self) -> Any:
        try:
            module = import_module("anthropic")
        except ImportError:  # pragma: no cover - dépend de l'environnement
            return None
        return getattr(module, "Anthropic", None)
