"""An in-memory directory index with BM25 ranking and concept filters.

The design mirrors the production plan in miniature: one listing record with a
permanent id, fields in every language the owner supplied, and search that
understands the category and spoken language a customer asks for in any script.
"""
from __future__ import annotations
import json, math
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from .script import normalize
from .text import tokens
from . import concepts as K


def reputation(l, prior: float = 3.5, weight: int = 5) -> float:
    """Bayesian average of ratings from confirmed jobs. Unconfirmed reviews never count."""
    ratings = [j["rating"] for j in l.confirmed_jobs]
    return round((prior * weight + sum(ratings)) / (weight + len(ratings)), 3)


@dataclass
class Listing:
    id: str
    names: dict                 # {"en": ..., "zh_hant": ..., "zh_hans": ...}; any subset
    category: str               # concept id from concepts.CATEGORIES
    languages: list             # concept ids from concepts.LANGUAGES
    region: str                 # concept id from concepts.REGIONS
    description: dict = field(default_factory=dict)
    accepting_leads: bool = True
    open_hours: dict = field(default_factory=dict)   # {"mon": ["09:00", "18:00"], ...}
    sponsored: bool = False
    confirmed_jobs: list = field(default_factory=list)  # [{"rating": 1..5}], only jobs both sides confirmed
    unconfirmed_reviews: list = field(default_factory=list)  # ignored for reputation, kept for moderation

    def categories(self) -> set[str]:
        cats = {self.category}
        if self.category in K.PARENT:
            cats.add(K.PARENT[self.category])
        return cats

    def text(self) -> str:
        parts = list(self.names.values()) + list(self.description.values())
        parts += K.CATEGORIES.get(self.category, [])
        return " ".join(parts)


def load_listings(path: str | Path) -> list[Listing]:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return [Listing(**row) for row in data]


@dataclass
class Hit:
    listing: Listing
    score: float
    matched: dict        # what the query was understood to ask for, for explanations
    sponsored_label: bool


class DirectoryIndex:
    def __init__(self, listings: list[Listing], k1: float = 1.4, b: float = 0.75):
        self.listings = {l.id: l for l in listings}
        self.k1, self.b = k1, b
        self.docs = {l.id: Counter(tokens(l.text())) for l in listings}
        self.lens = {i: sum(c.values()) for i, c in self.docs.items()}
        self.avg = sum(self.lens.values()) / max(len(self.lens), 1)
        df = Counter()
        for c in self.docs.values():
            df.update(c.keys())
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}

    def _bm25(self, q: list[str], lid: str) -> float:
        c, dl, s = self.docs[lid], self.lens[lid], 0.0
        for t in q:
            if t in c:
                f = c[t]
                s += self.idf[t] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avg))
        return s

    @staticmethod
    def understand(query: str) -> dict:
        nq = normalize(query)
        return {"categories": K.find_categories(nq), "languages": K.find(nq, K.LANG_TERMS), "regions": K.find(nq, K.REGION_TERMS)}

    def search(self, query: str, k: int = 5, region: str | None = None) -> list[Hit]:
        """Rank listings for a free text query in any of the three scripts.

        Named categories, languages and regions act as filters, because a customer who
        asks for a Cantonese speaking dentist does not want a Mandarin only one ranked
        lower; they want it left out. Free text ranks what remains. Sponsored listings
        are labelled but never moved above a better organic match.
        """
        want = self.understand(query)
        if region:
            want["regions"] = {region}
        q = tokens(query)
        hits = []
        for lid, l in self.listings.items():
            if want["categories"] and not (want["categories"] & l.categories()):
                continue
            if want["languages"] and not want["languages"] <= set(l.languages):
                continue
            if want["regions"] and l.region not in want["regions"]:
                continue
            score = self._bm25(q, lid)
            if want["categories"]:
                score += 2.0  # it passed the category filter; keeps concept-only queries ranked
            if score <= 0:
                continue
            # Quality nudge from confirmed jobs only. Sponsorship adds nothing here.
            score += 0.6 * (reputation(l) - 3.5)
            hits.append(Hit(l, round(score, 4), want, l.sponsored))
        hits.sort(key=lambda h: (-h.score, h.listing.id))
        return hits[:k]
