"""The seed lexicon: the pack as shipped, and matching after folding."""

from __future__ import annotations

from pathlib import Path

import pytest

from echotrace.lexicon import Matcher, load

XUFEI = "\u8bb8\u98de"  # the simplified spelling
XUFEI_TRAD = "\u8a31\u98db"
GAOMI = "\u544a\u5bc6"  # a narrative term
BEICI_TRAD = "\u80cc\u523a"  # same in both scripts


def test_the_shipped_pack_has_every_group_design_draft_5_4_names() -> None:
    lx = load()  # packs/lexicon.yaml, the file the analysis reads
    assert set(lx.groups) == {
        "xufei_alias", "lina_alias", "source_2012", "duo", "narrative", "shows",
        "hostility", "identity_slur", "events",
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
