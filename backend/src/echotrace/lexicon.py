"""The seed lexicon (design-draft 5.4): load packs/lexicon.yaml and find its terms in text.

Recall only: a match says a term occurs, never what a post means.
"""

from __future__ import annotations

import re
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from echotrace.normalize.text import normalize

PACK = Path(__file__).resolve().parents[3] / "packs" / "lexicon.yaml"
# The version the crawl-all comparison (M1-M6) was pre-registered on: never edited.
PACK_0_2_0 = PACK.with_name("lexicon-0.2.0.yaml")
_WORD = re.compile(r"[a-z0-9]+")
_KEYS = {"version", "groups", "context_dependent"}
_MASK = "\x00"  # stands in for an excluded word; no term contains it


@dataclass(frozen=True)
class Lexicon:
    version: str
    groups: dict[str, tuple[str, ...]]  # group -> terms, as written in the pack
    context_dependent: frozenset[str]
    # term -> words that contain it but are not it
    exclude: dict[str, tuple[str, ...]] = field(default_factory=dict)

    def terms(self) -> list[str]:
        """Every term once, in pack order (a term may sit in two groups)."""
        return list(dict.fromkeys(t for ts in self.groups.values() for t in ts))

    def matcher(self, terms: list[str] | None = None) -> Matcher:
        """A Matcher for these terms (default: all) that applies the pack's exclusions."""
        return Matcher(self.terms() if terms is None else terms, self.exclude)


def load(path: Path = PACK) -> Lexicon:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not _KEYS <= set(data) <= _KEYS | {"exclude"}:
        raise ValueError(f"{path}: keys {sorted(data)}")
    terms = [t for ts in data["groups"].values() for t in ts] + list(data["context_dependent"])
    terms += [w for t, ws in (data.get("exclude") or {}).items() for w in [t, *ws]]
    if odd := [t for t in terms if not isinstance(t, str)]:
        # YAML reads 0603 as 387 and yes as True: quote such terms in the pack
        raise ValueError(f"{path}: terms that are not strings (quote them): {odd}")
    groups = {g: tuple(ts) for g, ts in data["groups"].items()}
    known = {t for ts in groups.values() for t in ts}
    flagged = frozenset(str(t) for t in data["context_dependent"])
    if not flagged <= known:
        raise ValueError(f"{path}: context_dependent terms not in any group: {flagged - known}")
    exclude = {str(t): tuple(str(w) for w in ws) for t, ws in (data.get("exclude") or {}).items()}
    if not set(exclude) <= known:
        raise ValueError(f"{path}: exclude terms not in any group: {set(exclude) - known}")
    for term, words in exclude.items():
        for w in words:
            if normalize(term) not in normalize(w):
                raise ValueError(f"{path}: exclude word {w!r} does not contain {term!r}")
    return Lexicon(str(data["version"]), groups, flagged, exclude)


class Matcher:
    """Which of the given terms occur in a text, after both are folded by normalize().

    An occurrence inside one of the term's `exclude` words does not count.
    """

    def __init__(
        self, terms: list[str], exclude: Mapping[str, Sequence[str]] | None = None
    ) -> None:
        exclude = exclude or {}
        self._subs: list[tuple[str, str, tuple[str, ...]]] = []
        self._words: list[tuple[str, re.Pattern[str], tuple[str, ...]]] = []
        for term in terms:
            folded = normalize(term)
            masks = tuple(normalize(w) for w in exclude.get(term, ()))
            if _WORD.fullmatch(folded):
                # "xf" in "xf88" or in a URL is not the alias
                pattern = re.compile(rf"(?<![a-z0-9]){re.escape(folded)}(?![a-z0-9])")
                self._words.append((term, pattern, masks))
            else:
                self._subs.append((term, folded, masks))

    def find(self, text: str) -> set[str]:
        folded = normalize(text)
        found = {t for t, f, m in self._subs if f in _masked(folded, m)}
        found |= {t for t, p, m in self._words if p.search(_masked(folded, m))}
        return found


def _masked(text: str, words: tuple[str, ...]) -> str:
    for w in words:
        text = text.replace(w, _MASK)
    return text
