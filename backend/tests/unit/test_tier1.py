"""The tier-1 title rule, as docs/coverage.md fixes it."""

from __future__ import annotations

from echotrace.lexicon import PACK_0_2_0, Lexicon, load
from echotrace.tier1 import match_title

LX = Lexicon(
    "test",
    {
        "xufei_alias": ("xa",),
        "lina_alias": ("la",),
        "source_2012": ("src",),
        "duo": ("duo",),
        "narrative": ("nar", "nflag"),
        "shows": ("show",),
        "hostility": ("hos", "hflag"),
        "identity_slur": ("slur",),
        "events": ("ev",),
    },
    frozenset({"nflag", "hflag"}),
)


def test_each_cue_group_qualifies_and_is_not_hostile_only() -> None:
    for term in ("nar", "src", "ev"):
        m = match_title({term}, LX)
        assert m is not None and m.terms == (term,) and not m.hostile_only


def test_hostile_terms_alone_qualify_but_are_marked() -> None:
    for term in ("hos", "slur"):
        m = match_title({term}, LX)
        assert m is not None and m.hostile_only
    both = match_title({"hos", "nar"}, LX)
    assert both is not None and not both.hostile_only


def test_flagged_terms_never_qualify_a_title() -> None:
    assert match_title({"nflag", "hflag"}, LX) is None


def test_the_two_aliases_qualify_only_together() -> None:
    assert match_title({"xa"}, LX) is None
    assert match_title({"la"}, LX) is None
    pair = match_title({"xa", "la"}, LX)
    assert pair is not None and pair.terms == ("la", "xa") and not pair.hostile_only


def test_duo_and_shows_alone_do_not_qualify() -> None:
    assert match_title({"duo", "show"}, LX) is None


def test_the_shipped_pack_through_a_matcher() -> None:
    lx = load(PACK_0_2_0)  # the rule was frozen and run with 0.2.0
    matcher = lx.matcher()
    gaomi = "\u544a\u5bc6"  # narrative, unflagged
    hao_pengyou = "\u597d\u670b\u53cb"  # narrative, flagged
    m = match_title(matcher.find(f"xx{gaomi}xx"), lx)
    assert m is not None and gaomi in m.terms
    assert match_title(matcher.find(f"xx{hao_pengyou}xx"), lx) is None
