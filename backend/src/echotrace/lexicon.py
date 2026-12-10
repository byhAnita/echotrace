"""The seed lexicon (design-draft 5.4): load packs/lexicon.yaml and find its terms in text.

Recall only: a match says a term occurs, never what a post means.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from echotrace.normalize.text import normalize

PACK = Path(__file__).resolve().parents[3] / "packs" / "lexicon.yaml"
_WORD = re.compile(r"[a-z0-9]+")


@dataclass(frozen=True)
class Lexicon:
    version: str
    groups: dict[str, tuple[str, ...]]  # group -> terms, as written in the pack
    context_dependent: frozenset[str]

    def terms(self) -> list[str]:
        """Every term once, in pack order (a term may sit in two groups)."""
        return list(dict.fromkeys(t for ts in self.groups.values() for t in ts))


def load(path: Path = PACK) -> Lexicon:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if set(data) != {"version", "groups", "context_dependent"}:
        raise ValueError(f"{path}: keys {sorted(data)}")
    groups = {g: tuple(str(t) for t in ts) for g, ts in data["groups"].items()}
    known = {t for ts in groups.values() for t in ts}
    flagged = frozenset(str(t) for t in data["context_dependent"])
    if not flagged <= known:
        raise ValueError(f"{path}: context_dependent terms not in any group: {flagged - known}")
    return Lexicon(str(data["version"]), groups, flagged)


class Matcher:
    """Which of the given terms occur in a text, after both are folded by normalize()."""

    def __init__(self, terms: list[str]) -> None:
        self._subs: list[tuple[str, str]] = []
        self._words: list[tuple[str, re.Pattern[str]]] = []
        for term in terms:
            folded = normalize(term)
            if _WORD.fullmatch(folded):
                # "xf" in "xf88" or in a URL is not the alias
                pattern = re.compile(rf"(?<![a-z0-9]){re.escape(folded)}(?![a-z0-9])")
                self._words.append((term, pattern))
            else:
                self._subs.append((term, folded))

    def find(self, text: str) -> set[str]:
        folded = normalize(text)
        found = {t for t, f in self._subs if f in folded}
        found |= {t for t, p in self._words if p.search(folded)}
        return found
