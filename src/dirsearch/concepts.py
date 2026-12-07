"""Shared vocabulary: categories, spoken languages and regions in all three scripts.

Each concept has one id and the ways people actually write it. Terms are folded
with `normalize`, so writing a Traditional or a Simplified form here is the same.
"""
from __future__ import annotations
from .script import normalize

CATEGORIES = {
    "dentist": ["dentist", "dentists", "dental", "teeth", "牙醫", "牙科", "牙齒", "洗牙"],
    "lawyer": ["lawyer", "lawyers", "attorney", "legal", "律師", "法律"],
    "immigration_lawyer": ["immigration", "visa", "green card", "移民", "簽證", "綠卡"],
    "accountant": ["accountant", "accounting", "cpa", "tax", "bookkeeping", "會計", "報稅", "稅務", "記帳"],
    "realtor": ["realtor", "real estate", "house", "home buying", "地產", "房地產", "買房", "經紀"],
    "restaurant": ["restaurant", "food", "dim sum", "eat", "餐廳", "飯館", "點心", "茶樓"],
    "home_repair": ["home repair", "plumber", "plumbing", "renovation", "handyman", "leak", "裝修", "維修", "水管", "漏水"],
    "auto": ["auto", "car", "mechanic", "car repair", "汽車", "修車", "車行"],
    "acupuncture": ["acupuncture", "tcm", "chinese medicine", "針灸", "中醫", "推拿"],
    "tutoring": ["tutor", "tutoring", "sat", "math tutor", "補習", "家教", "輔導"],
}
# Categories that imply a broader one: an immigration lawyer is also a lawyer.
PARENT = {"immigration_lawyer": "lawyer"}

LANGUAGES = {
    "mandarin": ["mandarin", "國語", "普通話", "華語"],
    "cantonese": ["cantonese", "粵語", "廣東話", "白話"],
    "fuzhounese": ["fuzhounese", "fuzhou", "福州話"],
    "taiwanese": ["taiwanese", "hokkien", "台語", "閩南語"],
    "english": ["english", "英語", "英文"],
}

REGIONS = {  # fictional neighbourhoods, sample data only
    "northgate": ["northgate", "北門"],
    "harbor_east": ["harbor east", "harbour east", "東港"],
    "riverside": ["riverside", "河濱"],
    "west_hill": ["west hill", "西山"],
}


def _fold(table: dict[str, list[str]]) -> dict[str, list[str]]:
    return {k: sorted({normalize(t) for t in v}, key=len, reverse=True) for k, v in table.items()}

CAT_TERMS = _fold(CATEGORIES)
LANG_TERMS = _fold(LANGUAGES)
REGION_TERMS = _fold(REGIONS)


def _contains(text: str, term: str) -> bool:
    """CJK terms match as substrings; Latin terms match on word boundaries."""
    if term.isascii():
        padded = f" {text} "
        return f" {term} " in padded
    return term in text


def find(text: str, table: dict[str, list[str]]) -> set[str]:
    """Concept ids whose terms appear in already-normalized text."""
    clean = "".join(c if (c.isalnum() or c == " ") else " " for c in text)
    clean = " ".join(clean.split())
    return {cid for cid, terms in table.items() if any(_contains(clean, t) for t in terms)}


def find_categories(text: str) -> set[str]:
    """Categories named in normalized text. When a specific category and its parent
    both match ("immigration lawyer"), the specific one wins."""
    found = find(text, CAT_TERMS)
    for child, parent in PARENT.items():
        if child in found:
            found.discard(parent)
    return found
