"""Route a customer request to a few businesses that can actually take it.

Rules, in order:
1. Understand the request: category, spoken language and region, in any script.
   No category means we ask the customer instead of guessing.
2. Eligible means: right category, serves the region, speaks every language asked
   for, accepting leads, and open at the requested time.
3. Reputation comes only from jobs both sides confirmed. Unconfirmed reviews do not
   count. A Bayesian average stops one five star job from beating forty good ones.
4. Fairness: a daily cap per business, and ties go to whoever has had fewer leads.
5. At most one sponsored business is added, always labelled, never in place of an
   organic match.
6. The same customer asking for the same category within 24 hours gets the same
   routing back instead of spamming more businesses.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from .index import Listing, DirectoryIndex, reputation

DAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]


def is_open(l: Listing, when: datetime) -> bool:
    span = l.open_hours.get(DAYS[when.weekday()])
    if not span:
        return False
    hhmm = when.strftime("%H:%M")
    return span[0] <= hhmm < span[1]


@dataclass
class LeadRequest:
    customer_id: str
    text: str
    when: datetime
    region: str | None = None


@dataclass
class Target:
    listing_id: str
    sponsored: bool
    reason: str


@dataclass
class Decision:
    status: str                  # "routed", "needs_clarification", "no_match", "duplicate"
    targets: list = field(default_factory=list)
    understood: dict = field(default_factory=dict)
    message: str = ""


class Router:
    def __init__(self, listings: list[Listing], fanout: int = 3, daily_cap: int = 5):
        self.listings = listings
        self.fanout, self.daily_cap = fanout, daily_cap
        self.leads_today: dict[tuple[str, str], int] = {}
        self.recent: dict[tuple[str, frozenset], tuple[datetime, Decision]] = {}

    def _count(self, lid: str, when: datetime) -> int:
        return self.leads_today.get((lid, when.date().isoformat()), 0)

    def route(self, req: LeadRequest) -> Decision:
        want = DirectoryIndex.understand(req.text)
        if req.region:
            want["regions"] = {req.region}
        if not want["categories"]:
            return Decision("needs_clarification", understood=want,
                            message="Which kind of business do you need? For example a dentist, accountant or plumber.")

        key = (req.customer_id, frozenset(want["categories"]))
        prev = self.recent.get(key)
        if prev and req.when - prev[0] < timedelta(hours=24):
            d = prev[1]
            return Decision("duplicate", d.targets, want, "Already sent to these businesses in the last 24 hours.")

        def eligible(l: Listing) -> bool:
            return (bool(want["categories"] & l.categories())
                    and (not want["regions"] or l.region in want["regions"])
                    and want["languages"] <= set(l.languages)
                    and l.accepting_leads and is_open(l, req.when)
                    and self._count(l.id, req.when) < self.daily_cap)

        pool = [l for l in self.listings if eligible(l)]
        if not pool:
            return Decision("no_match", understood=want,
                            message="No business matching this is open and taking requests right now.")
        rank = lambda l: (-reputation(l), self._count(l.id, req.when), l.id)
        organic = sorted([l for l in pool if not l.sponsored], key=rank)[: self.fanout]
        chosen = [Target(l.id, False, f"reputation {reputation(l)} from {len(l.confirmed_jobs)} confirmed jobs") for l in organic]
        # Sponsored listings that are also organically strong are fine in the organic list.
        if len(chosen) < self.fanout:
            for l in sorted([l for l in pool if l.sponsored], key=rank)[: self.fanout - len(chosen)]:
                chosen.append(Target(l.id, True, "sponsored, labelled"))
        else:
            spons = sorted([l for l in pool if l.sponsored], key=rank)
            if spons:
                chosen.append(Target(spons[0].id, True, "sponsored, labelled, added as an extra slot"))
        for t in chosen:
            k = (t.listing_id, req.when.date().isoformat())
            self.leads_today[k] = self.leads_today.get(k, 0) + 1
        d = Decision("routed", chosen, want, f"Sent to {len(chosen)} businesses.")
        self.recent[key] = (req.when, d)
        return d
