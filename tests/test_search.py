from dirsearch import DirectoryIndex


def ids(hits):
    return [h.listing.id for h in hits]


def test_same_results_in_all_three_scripts(listings):
    idx = DirectoryIndex(listings)
    a = set(ids(idx.search("Mandarin speaking dentist", 10)))
    b = set(ids(idx.search("國語牙醫", 10)))
    c = set(ids(idx.search("国语牙医", 10)))
    assert a == b == c == {"L001", "L003", "L005", "L025"}


def test_language_is_a_filter_not_a_hint(listings):
    got = ids(DirectoryIndex(listings).search("Cantonese dentist", 10))
    assert set(got) == {"L002", "L025"}


def test_specific_category_beats_parent(listings):
    got = ids(DirectoryIndex(listings).search("immigration lawyer", 10))
    assert "L006" not in got and set(got) == {"L007", "L008"}


def test_region_filter(listings):
    got = ids(DirectoryIndex(listings).search("dentist in Harbor East", 10))
    assert set(got) == {"L003", "L004", "L025"}


def test_sponsorship_never_changes_score(listings):
    idx = DirectoryIndex(listings)
    before = {h.listing.id: h.score for h in idx.search("dentist", 10)}
    for l in listings:
        l.sponsored = not l.sponsored
    after = {h.listing.id: h.score for h in DirectoryIndex(listings).search("dentist", 10)}
    assert before == after


def test_sponsored_results_are_labelled(listings):
    hits = DirectoryIndex(listings).search("國語牙醫", 10)
    assert any(h.sponsored_label for h in hits if h.listing.id == "L003")


def test_unrelated_query_returns_nothing(listings):
    assert DirectoryIndex(listings).search("zzzz qqqq") == []
