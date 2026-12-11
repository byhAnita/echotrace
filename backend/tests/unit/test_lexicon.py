"""The seed lexicon: the pack as shipped, and matching after folding."""

from __future__ import annotations

from pathlib import Path

import pytest

from echotrace.lexicon import PACK_0_2_0, Matcher, load

XUFEI = "\u8bb8\u98de"  # the simplified spelling
XUFEI_TRAD = "\u8a31\u98db"
GAOMI = "\u544a\u5bc6"  # a narrative term
BEICI_TRAD = "\u80cc\u523a"  # same in both scripts


def test_the_shipped_pack_has_every_group_design_draft_5_4_names() -> None:
    lx = load()  # packs/lexicon.yaml, the file the analysis reads
    assert set(lx.groups) == {
        "xufei_alias", "lina_alias", "source_2012", "duo", "narrative", "shows",
        "hostility", "identity_slur", "events", "others_2006", "tianyu",
    }  # fmt: skip
    assert XUFEI in lx.groups["xufei_alias"]
    assert lx.context_dependent and lx.context_dependent <= set(lx.terms())
    assert len(lx.terms()) == len(set(lx.terms()))


def test_a_pack_with_an_unknown_key_or_a_stray_flag_is_refused(tmp_path: Path) -> None:
    bad = tmp_path / "lexicon.yaml"
    bad.write_text("version: x\ngroups: {a: [t]}\ncontext_dependent: []\nlabels: []\n")
    with pytest.raises(ValueError, match="keys"):
        load(bad)
    bad.write_text("version: x\ngroups: {a: [t]}\ncontext_dependent: [u]\n")
    with pytest.raises(ValueError, match="context_dependent"):
        load(bad)


def test_traditional_text_matches_a_simplified_term() -> None:
    m = Matcher([XUFEI, GAOMI])
    assert m.find(f"{XUFEI_TRAD}{GAOMI}") == {XUFEI, GAOMI}
    assert m.find(f"{XUFEI_TRAD}") == {XUFEI}


@pytest.mark.parametrize(
    ("text", "hit"),
    [
        ("XF is back", True),
        ("\uff38\uff26 is back", True),  # full width XF
        ("go xf!", True),
        ("xf88 forever", False),
        ("see maxfield.com", False),
        ("ln2", False),
        ("a kiln fire", False),
    ],
)
def test_a_latin_alias_matches_only_as_a_whole_word(text: str, hit: bool) -> None:
    m = Matcher(["xf", "ln"])
    assert bool(m.find(text)) is hit


def test_a_cjk_term_matches_inside_a_longer_run() -> None:
    assert Matcher([BEICI_TRAD]).find(f"\u4e0d\u8981{BEICI_TRAD}\u4e86") == {BEICI_TRAD}


def test_a_term_written_in_traditional_or_capitals_is_folded_too() -> None:
    m = Matcher([XUFEI_TRAD, "XF"])
    assert m.find(f"{XUFEI} xf") == {XUFEI_TRAD, "XF"}


# Exclusions (lexicon 0.3.0): a word that contains a term but is not it.
MEI = "\u9709"  # attackers' name for one singer; also "mould"
DAOMEI = "\u5012\u9709"  # "bad luck": contains MEI, is not the name
HUI = "\u6062"
HUIFU = "\u6062\u590d"  # "recover"


def test_an_occurrence_inside_an_excluded_word_is_not_a_match() -> None:
    m = Matcher([MEI], exclude={MEI: [DAOMEI]})
    assert m.find(f"\u771f{DAOMEI}") == set()
    assert m.find(f"\u8fde{MEI}\u90fd\u8d70\u4e86") == {MEI}
    # one excluded occurrence does not hide a real one in the same text
    assert m.find(f"{DAOMEI}\u7684\u662f{MEI}") == {MEI}


def test_an_exclusion_applies_only_to_its_own_term() -> None:
    # the excluded word may itself be a term: it still matches
    m = Matcher([MEI, DAOMEI, HUI], exclude={MEI: [DAOMEI]})
    assert m.find(f"{DAOMEI}{HUIFU}") == {DAOMEI, HUI}


def test_exclusions_are_folded_like_terms() -> None:
    trad_huifu = "\u6062\u5fa9"  # Traditional spelling of HUIFU
    assert Matcher([HUI], exclude={HUI: [HUIFU]}).find(trad_huifu) == set()
    assert Matcher([HUI], exclude={HUI: [trad_huifu]}).find(HUIFU) == set()


def test_a_latin_word_term_honours_its_exclusions_too() -> None:
    m = Matcher(["sb"], exclude={"sb": ["sb.com"]})
    assert m.find("see sb.com") == set()
    assert m.find("sb.com, you sb") == {"sb"}


def test_a_pack_exclusion_must_name_a_term_and_contain_it(tmp_path: Path) -> None:
    bad = tmp_path / "lexicon.yaml"
    head = "version: x\ngroups: {a: [ab]}\ncontext_dependent: []\n"
    bad.write_text(head + "exclude: {zz: [zzz]}\n")
    with pytest.raises(ValueError, match="not in any group"):
        load(bad)
    bad.write_text(head + "exclude: {ab: [cd]}\n")
    with pytest.raises(ValueError, match="does not contain"):
        load(bad)


def test_the_lexicon_matcher_carries_the_pack_exclusions() -> None:
    lx = load()
    assert MEI in lx.exclude and DAOMEI in lx.exclude[MEI]
    assert lx.matcher().find(DAOMEI) == set()
    assert MEI in lx.matcher().find(f"\u8fde{MEI}\u90fd\u8d70\u4e86")


# The screenshot of 2012-12-05 (docs/leads.md): each line must reach the term Yuhan named in it.
SCREENSHOT = [
    (
        "06\u96c6\u4f53\u676f\u5177\uff0c\u90fd\u88ab\u8205\u8205\u515a\u5356\u4e86",
        {"\u5356\u4e86"},
    ),
    ("\u4e11\u6062\u771f\u628a\u5927\u5bb6\u5356\u4e86\u5417?", {"\u4e11\u6062", "\u5356\u4e86"}),
    (
        "\u53ea\u67090603\u6ca1\u8ddf\u6062\u7ffb\u8138\uff0c\u8fde\u9709\u90fd\u8ddf\u6062\u62c6"
        "\u4f19\u4e86",
        {"0603", HUI, MEI},
    ),
    ("\u628a\u8d31\u5a62\u7ea2\u4e50\u6b7b\u4e86", {"\u8d31\u5a62\u7ea2"}),
]


@pytest.mark.parametrize(("text", "named"), SCREENSHOT)
def test_the_shipped_pack_reaches_the_terms_in_the_screenshot(text: str, named: set[str]) -> None:
    assert named <= load().matcher().find(text)


def test_the_frozen_0_2_0_pack_is_byte_identical_to_the_committed_one() -> None:
    # M1-M6 were pre-registered on 0.2.0 (docs/coverage.md); the copy must never change.
    import hashlib

    digest = hashlib.sha256(PACK_0_2_0.read_bytes()).hexdigest()
    assert digest == "b8864ff127fb7d608d17d6c07f6158a228935598641e589e777115d24d0ee8b8"
    lx = load(PACK_0_2_0)
    assert lx.version == "0.2.0" and lx.exclude == {}


def test_a_term_yaml_reads_as_a_number_is_refused(tmp_path: Path) -> None:
    # a bare 0603 loads as the integer 387, which would silently match "387"
    bad = tmp_path / "lexicon.yaml"
    bad.write_text("version: x\ngroups: {a: [ab, 0603]}\ncontext_dependent: []\n")
    with pytest.raises(ValueError, match="not strings"):
        load(bad)
    bad.write_text("version: x\ngroups: {a: [ab, '0603']}\ncontext_dependent: []\n")
    assert load(bad).groups["a"] == ("ab", "0603")
