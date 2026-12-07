from datetime import datetime
from dirsearch import Router, LeadRequest
from dirsearch.index import reputation

TUE_1030 = datetime(2026, 12, 8, 10, 30)   # a Tuesday
SUN_1030 = datetime(2026, 12, 13, 10, 30)  # a Sunday
TUE_2000 = datetime(2026, 12, 8, 20, 0)


def by_id(listings, i):
    return next(l for l in listings if l.id == i)


def test_unconfirmed_reviews_do_not_count(listings):
    l5 = by_id(listings, "L005")  # 2 confirmed jobs, 12 unconfirmed five star reviews
    assert len(l5.unconfirmed_reviews) == 12
    assert reputation(l5) < reputation(by_id(listings, "L001"))


def test_routes_to_open_matching_businesses(listings):
    d = Router(listings).route(LeadRequest("c1", "我需要一位講國語的牙醫", TUE_1030))
    assert d.status == "routed"
    organic = [t.listing_id for t in d.targets if not t.sponsored]
    assert organic[0] == "L001"
    assert set(organic) <= {"L001", "L005", "L025"}


def test_sponsored_is_extra_and_labelled(listings):
    d = Router(listings).route(LeadRequest("c1", "國語牙醫", TUE_1030))
    spons = [t for t in d.targets if t.sponsored]
    assert len(spons) == 1 and spons[0].listing_id == "L003"
    assert len([t for t in d.targets if not t.sponsored]) == 3


def test_closed_businesses_are_skipped(listings):
    d = Router(listings).route(LeadRequest("c2", "dentist", SUN_1030))
    assert d.status == "no_match"
    d = Router(listings).route(LeadRequest("c3", "dentist", TUE_2000))
    assert [t.listing_id for t in d.targets] == ["L004"]  # the only dentist open in the evening


def test_not_accepting_leads_is_respected(listings):
    d = Router(listings).route(LeadRequest("c4", "台語 報稅", TUE_1030))
    assert d.status == "no_match"  # L011 speaks Taiwanese but is not taking leads


def test_no_category_asks_instead_of_guessing(listings):
    d = Router(listings).route(LeadRequest("c5", "can you help me", TUE_1030))
    assert d.status == "needs_clarification"


def test_duplicate_request_within_24h(listings):
    r = Router(listings)
    first = r.route(LeadRequest("c6", "dim sum", datetime(2026, 12, 8, 12, 0)))
    assert first.status == "routed"
    again = r.route(LeadRequest("c6", "點心", datetime(2026, 12, 8, 15, 0)))
    assert again.status == "duplicate"
    assert [t.listing_id for t in again.targets] == [t.listing_id for t in first.targets]


def test_daily_cap_spreads_leads(listings):
    r = Router(listings, fanout=1, daily_cap=2)
    seen = [r.route(LeadRequest(f"c{i}", "Mandarin dentist", TUE_1030)).targets[0].listing_id for i in range(5)]
    assert seen.count("L001") == 2  # capped, then the next best business gets the lead
    assert len(set(seen)) >= 3
