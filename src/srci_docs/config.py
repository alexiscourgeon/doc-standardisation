from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class Settings:
    anthropic_api_key: str | None
    logo_path: Path | None
    heading_font_path: Path | None
    body_font_path: Path | None
    heading_font_name: str = "Plus Jakarta Sans"
    body_font_name: str = "Inter"


def _optional_path(env_name: str) -> Path | None:
    raw_value = os.getenv(env_name)
    if not raw_value:
        return None
    path = Path(raw_value).expanduser().resolve()
    return path if path.exists() else None


def load_settings() -> Settings:
    return Settings(
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        logo_path=_optional_path("SRCI_LOGO_PATH"),
        heading_font_path=_optional_path("SRCI_HEADING_FONT_PATH"),
        body_font_path=_optional_path("SRCI_BODY_FONT_PATH"),
    )
