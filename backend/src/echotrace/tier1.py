"""The tier-1 title rule (docs/coverage.md, "Tier 1: the title search"), frozen 2026-12-11.

A title qualifies if it contains an unflagged term from narrative, source_2012,
hostility, identity_slur or events, or both a xufei_alias and a lina_alias term.
A match that comes only from hostility or identity_slur is marked hostile_only, so
the narrower queue can be approved alone.
"""

from __future__ import annotations

from dataclasses import dataclass

from echotrace.lexicon import Lexicon

CUE_GROUPS = ("narrative", "source_2012", "events")
HOSTILE_GROUPS = ("hostility", "identity_slur")


@dataclass(frozen=True)
class TitleMatch:
    terms: tuple[str, ...]  # the terms that qualified the title, sorted
    hostile_only: bool


def match_title(found: set[str], lx: Lexicon) -> TitleMatch | None:
    """Apply the rule to the terms a Matcher found in a title; None if it does not qualify."""

    def unflagged(groups: tuple[str, ...]) -> set[str]:
        return {t for g in groups for t in lx.groups[g] if t in found} - lx.context_dependent

    cues = unflagged(CUE_GROUPS)
    hostile = unflagged(HOSTILE_GROUPS)
    xufei = found & set(lx.groups["xufei_alias"])
    lina = found & set(lx.groups["lina_alias"])
    pair = xufei | lina if xufei and lina else set()
    terms = cues | hostile | pair
    if not terms:
        return None
    return TitleMatch(tuple(sorted(terms)), hostile_only=not cues and not pair)
