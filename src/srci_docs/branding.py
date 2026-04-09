from __future__ import annotations

from dataclasses import dataclass

from srci_docs.config import Settings


SRCI_NAVY = "0F1729"
SRCI_ORANGE = "FF7200"


@dataclass(frozen=True, slots=True)
class BrandingProfile:
    organization_name: str
    navy_hex: str
    orange_hex: str
    heading_font_name: str
    body_font_name: str


def get_branding(settings: Settings) -> BrandingProfile:
    return BrandingProfile(
        organization_name="SRCI",
        navy_hex=SRCI_NAVY,
        orange_hex=SRCI_ORANGE,
        heading_font_name=settings.heading_font_name,
        body_font_name=settings.body_font_name,
    )
