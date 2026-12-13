"""The crawl-all measures, as docs/coverage.md froze them on 2026-12-11."""

from __future__ import annotations

from datetime import datetime

from echotrace.lexicon import PACK_0_2_0, Lexicon, load
from echotrace.measures import (
    CHINA,
    Cues,
    Share,
    cues,
    draw,
    fmt,
    period,
    thread_context,
    unit_measures,
)

LX = Lexicon(
    "test",
    {
        "xufei_alias": ("xa", "xflag"),
        "lina_alias": ("la",),
        "source_2012": ("src",),
        "narrative": ("nar", "nflag"),
        "hostility": ("hos", "hflag"),
        "identity_slur": ("slur",),
        "events": ("ev",),
    },
    frozenset({"nflag", "hflag", "xflag"}),
)
NONE = Cues(False, False, False, False, False)


def china(*args: int) -> int:
    return int(datetime(*args, tzinfo=CHINA).timestamp())  # type: ignore[misc]


def test_periods_follow_design_draft_4_in_china_time() -> None:
    assert period(china(2012, 6, 30, 23, 59, 59)) == "P0"
    assert period(china(2012, 7, 1, 0, 0, 0)) == "P1"
    assert period(china(2019, 12, 31, 23, 59, 59)) == "P1"
    assert period(china(2020, 1, 1)) == "P2"
    assert period(china(2025, 12, 31, 23, 59, 59)) == "P2"
    assert period(china(2026, 1, 1)) == "P3"


def test_hostility_and_slur_terms_put_a_unit_in_h_but_flagged_ones_do_not() -> None:
    assert cues({"hos"}, LX).hostile
    assert cues({"slur"}, LX).hostile
    assert not cues({"hflag"}, LX).hostile
    assert not cues({"la", "nar", "ev", "xa"}, LX).hostile


def test_cue_l2_is_an_unflagged_narrative_term_or_a_2012_phrase() -> None:
    assert cues({"nar"}, LX).narrative
    assert cues({"src"}, LX).narrative
    assert not cues({"nflag"}, LX).narrative
    assert not cues({"la"}, LX).narrative


def test_aliases_and_events() -> None:
    c = cues({"xa", "la", "ev"}, LX)
    assert c.xufei and c.lina and c.events
    assert not cues({"xflag"}, LX).xufei


def test_the_frozen_pack_never_makes_a_flagged_hostility_term_hostile() -> None:
    lx = load(PACK_0_2_0)
    flagged = [t for t in lx.groups["hostility"] if t in lx.context_dependent]
    plain = [t for t in lx.groups["hostility"] if t not in lx.context_dependent]
    assert flagged and plain
    assert not cues(set(flagged), lx).hostile
    assert all(cues({t}, lx).hostile for t in plain)
    assert all(cues({t}, lx).narrative for t in lx.groups["source_2012"])


def test_thread_context_sees_earlier_and_same_second_cues_never_later_ones() -> None:
    items = [(30, False, False), (10, True, False), (20, False, False), (20, False, True)]
    assert thread_context(items) == [(True, True), (True, False), (True, True), (True, True)]
    assert thread_context([(5, False, False), (9, True, True)]) == [
        (False, False),
        (True, True),
    ]


def test_m3_and_m4_count_only_units_in_h() -> None:
    m = unit_measures(Cues(False, True, True, True, True), (True, True))
    assert m["M2 H"] is False and m["cue-L2"] is True
    assert all(m[k] is None for k in m if k.startswith(("M3", "M4")))


def test_shares_within_h() -> None:
    m = unit_measures(Cues(True, True, True, False, False), (True, True))
    assert m["M2 H and xufei_alias"] is True
    assert (m["M3 cue-L1"], m["M3 cue-L2"], m["M3 cue-L3"]) == (True, False, False)
    assert m["M3 cue-L3, thread"] is True
    assert (m["M4 events"], m["M4 neither"]) == (False, False)
    alone = unit_measures(Cues(True, False, False, False, False), (False, False))
    assert alone["M4 neither"] is True
    ev = unit_measures(Cues(True, False, False, False, True), (False, False))
    assert ev["M4 neither"] is False


def test_share_counts_units_and_known_authors() -> None:
    s = Share()
    for hit, author in [(True, 1), (False, 1), (False, 2), (True, 0)]:
        s.add(hit, author)
    assert (s.k, s.n) == (2, 4)
    assert (s.k_authors, s.n_authors) == ({1}, {1, 2})


def test_fmt_shows_unknown_for_an_empty_denominator() -> None:
    assert fmt(0, 0) == "\u2014"
    assert fmt(1, 4).startswith("1/4 = 25.00% [")


def test_draw_is_seeded_and_independent_of_input_order() -> None:
    keys = list(range(500))
    a = draw(keys, 100)
    assert len(a) == 100 and a == sorted(a)
    assert draw(list(reversed(keys)), 100) == a
    assert draw(keys, 100, seed=1) != a
    assert draw(keys[:40], 100) == keys[:40]
