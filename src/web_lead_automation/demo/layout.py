"""Stable layout identifiers, separate from classic color themes."""
from enum import Enum


class DemoLayout(str, Enum):
    CLASSIC = "classic"
    HAIR_EDITORIAL = "hair_editorial"
    HAIR_STUDIO = "hair_studio"


LAYOUT_LABELS = {
    DemoLayout.CLASSIC: "Klasik (V1)",
    DemoLayout.HAIR_EDITORIAL: "V2 — Editorial / koyu",
    DemoLayout.HAIR_STUDIO: "V2 — Studio / açık",
}


class HairVisualSet(str, Enum):
    WARM = "warm"
    ATELIER = "atelier"


VISUAL_SET_LABELS = {
    HairVisualSet.WARM: "Sıcak — saç kesimi",
    HairVisualSet.ATELIER: "Atölye — aydınlık stüdyo",
}
