"""The crawl-all measures M1-M6 of docs/coverage.md (frozen 2026-12-11), as pure functions.

Lexical recall only: a cue says that a term occurs, not what a unit means, and no
share here is an L-level (docs/coverage.md, "How the result will be worded").
Every cue uses unflagged terms only: a context_dependent term is counted in M1 but
never makes a unit hostile, nor a cue.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import TYPE_CHECKING

from echotrace.lexicon import Lexicon
from echotrace.stats import wilson

if TYPE_CHECKING:
    from _typeshed import SupportsRichComparison

CHINA = timezone(timedelta(hours=8))
# The 2012 episode (Balingshangxian) aired 2012-07-01; P0 ends the day before, in China time.
BROADCAST = int(datetime(2012, 7, 1, tzinfo=CHINA).timestamp())
PERIODS = ("P0", "P1", "P2", "P3")
PROXY_SEED = 20261211  # "Check on the proxy before any reading"
UNKNOWN = "\u2014"  # an empty cell is unknown, never 0


def period(ts: int) -> str:
    """design-draft 4: P0 before 2012-07-01, P1 to 2019, P2 2020-2025, P3 2026 on
    (all in China time, UTC+8)."""
    if ts < BROADCAST:
        return "P0"
    y = datetime.fromtimestamp(ts, CHINA).year
    return "P1" if y <= 2019 else "P2" if y <= 2025 else "P3"


@dataclass(frozen=True)
class Cues:
    hostile: bool  # M2: in H (an unflagged hostility or identity_slur term)
    xufei: bool  # an unflagged xufei_alias term
    lina: bool  # cue-L1: a lina_alias term
    narrative: bool  # cue-L2: an unflagged narrative term or a source_2012 phrase
    events: bool  # M4: an unflagged events term


def cues(found: set[str], lx: Lexicon) -> Cues:
    """The cues of one unit, from the terms a Matcher found in it."""

    def has(*groups: str) -> bool:
        return any(
            t in found and t not in lx.context_dependent for g in groups for t in lx.groups[g]
        )

    return Cues(
        hostile=has("hostility", "identity_slur"),
        xufei=has("xufei_alias"),
        lina=has("lina_alias"),
        narrative=has("narrative", "source_2012"),
        events=has("events"),
    )


def thread_context(items: Sequence[tuple[int, bool, bool]]) -> list[tuple[bool, bool]]:
    """M3 with the thread as context. For each (time, lina, narrative) of one thread's
    units, in the given order: whether a lina / narrative cue appears anywhere in the
    thread up to and including that unit. Units of the same second see each other."""
    order = sorted(range(len(items)), key=lambda i: items[i][0])
    out: list[tuple[bool, bool]] = [(False, False)] * len(items)
    lina = narrative = False
    i = 0
    while i < len(order):
        j, t = i, items[order[i]][0]
        while j < len(order) and items[order[j]][0] == t:
            lina |= items[order[j]][1]
            narrative |= items[order[j]][2]
            j += 1
        for k in order[i:j]:
            out[k] = (lina, narrative)
        i = j
    return out


# Measure name -> its denominator: "all" units, or the units "in H".
MEASURES = {
    "M2 H": "all",
    "M2 H and xufei_alias": "all",
    "M3 cue-L1": "H",
    "M3 cue-L2": "H",
    "M3 cue-L3": "H",
    "M3 cue-L1, thread": "H",
    "M3 cue-L2, thread": "H",
    "M3 cue-L3, thread": "H",
    "M4 events": "H",
    "M4 neither": "H",
    "cue-L2": "all",
}


def unit_measures(c: Cues, ctx: tuple[bool, bool]) -> dict[str, bool | None]:
    """Each measure's hit for one unit; None where the unit is outside the measure's
    denominator (M3 and M4 are shares within H). `ctx` is the unit's thread_context."""

    def within(hit: bool) -> bool | None:
        return hit if c.hostile else None

    return {
        "M2 H": c.hostile,
        "M2 H and xufei_alias": c.hostile and c.xufei,
        "M3 cue-L1": within(c.lina),
        "M3 cue-L2": within(c.narrative),
        "M3 cue-L3": within(c.lina and c.narrative),
        "M3 cue-L1, thread": within(ctx[0]),
        "M3 cue-L2, thread": within(ctx[1]),
        "M3 cue-L3, thread": within(ctx[0] and ctx[1]),
        "M4 events": within(c.events),
        "M4 neither": within(not (c.events or c.lina or c.narrative)),
        "cue-L2": c.narrative,
    }


@dataclass
class Share:
    """k of n units, and k of n distinct authors (author 0, unknown, is left out of the
    author count). An author is in n with one unit in the denominator, and in k with
    one unit that hits."""

    k: int = 0
    n: int = 0
    k_authors: set[int] = field(default_factory=set)
    n_authors: set[int] = field(default_factory=set)

    def add(self, hit: bool, author: int) -> None:
        self.n += 1
        self.k += hit
        if author:
            self.n_authors.add(author)
            if hit:
                self.k_authors.add(author)


def fmt(k: int, n: int) -> str:
    """k/n = p [Wilson 95%]; the unknown mark when n is 0."""
    if n == 0:
        return UNKNOWN
    lo, hi = wilson(k, n)
    return f"{k}/{n} = {k / n:.2%} [{lo:.2%}, {hi:.2%}]"


def draw[K: "SupportsRichComparison"](keys: Sequence[K], k: int, seed: int = PROXY_SEED) -> list[K]:
    """A seeded random sample of k keys (all of them when there are fewer), the same
    whatever order the keys come in: they are sorted first. Returned sorted."""
    pool = sorted(set(keys))
    if len(pool) <= k:
        return pool
    return sorted(random.Random(seed).sample(pool, k))
