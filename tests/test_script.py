from dirsearch.script import normalize, to_simplified, detect_script
from dirsearch.text import tokens


def test_traditional_and_simplified_fold_together():
    assert normalize("國語牙醫") == normalize("国语牙医") == "国语牙医"
    assert to_simplified("會計師報稅") == "会计师报税"


def test_full_width_and_case_fold():
    assert normalize("ＳＡＴ Tutor") == "sat tutor"


def test_cjk_tokens_include_bigrams():
    t = tokens("牙醫")
    assert "牙" in t and "医" in t and "牙医" in t


def test_english_plural_and_stopwords():
    assert tokens("the dentists near me") == ["dentist"]


def test_detect_script():
    assert detect_script("國語牙醫") == "hant"
    assert detect_script("国语牙医") == "hans"
    assert detect_script("dentist") == "en"
