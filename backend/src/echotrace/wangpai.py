"""Cue finding for the 2020 Wangpai analysis (docs/wangpai-cues.md): load the frozen cue pack and
report, for one comment, which cues of which channel occur and which phase it falls in.

Recall only: the result lists candidates for hand coding and codes nothing. The target rule and
the known collisions in the doc stay with the coder.
"""

from __future__ import annotations

import re
from bisect import bisect_right
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import yaml

from echotrace.lexicon import Lexicon, Matcher
from echotrace.lexicon import load as load_lexicon

PACK = Path(__file__).resolve().parents[3] / "packs" / "wangpai-cues-1.0.0.yaml"
_KEYS = {"version", "lexicon", "hostile", "r_atm", "channels", "phases", "boundary"}
_CHANNEL_KEYS = {"rules", "not_before", "unless_other_channel"}
_RULE_KEYS = {"cues", "with"}
# A Weibo hashtag: # (or its full-width form) + up to 64 characters without # or a line break + #.
HASHTAG = re.compile(r"[#\uff03]([^#\uff03\n]{1,64})[#\uff03]")


@dataclass(frozen=True)
class Rule:
    cues: tuple[str, ...]  # terms, with every @group already expanded
    with_terms: tuple[str, ...]  # any one must also occur (empty: no condition)
    with_channels: tuple[str, ...]  # or another cue of one of these channels


@dataclass(frozen=True)
class Channel:
    name: str
    rules: tuple[Rule, ...]
    not_before: datetime | None
    unless_other_channel: bool


@dataclass(frozen=True)
class Found:
    hashtags: tuple[str, ...]  # stripped before matching, in order
    hostile: frozenset[str]  # Step 1 terms: the lexicon's hostility group plus the pack's
    names_xufei: bool
    names_lina: bool
    channels: dict[str, frozenset[str]]  # channel -> the cues that made it; only channels found
    r_atm: frozenset[str]
    early: frozenset[str]  # channels found before their not_before: coding errors
    phase: str | None  # None before phase A
    boundary: bool  # in the hour before B's start


def strip_hashtags(text: str) -> tuple[str, tuple[str, ...]]:
    """The text with each #...# span replaced by a space, and the hashtags' inner text."""
    tags = tuple(m.group(1) for m in HASHTAG.finditer(text))
    return HASHTAG.sub(" ", text), tags


def _time(value: object, where: str) -> datetime:
    if not isinstance(value, str):
        raise ValueError(f"{where}: quote the time, got {value!r}")
    t = datetime.fromisoformat(value)
    if t.tzinfo is None:
        raise ValueError(f"{where}: {value} has no UTC offset")
    return t


def _strings(value: object, where: str) -> list[str]:
    if not isinstance(value, list) or not value:
        raise ValueError(f"{where}: expected a non-empty list")
    if odd := [v for v in value if not isinstance(v, str)]:
        raise ValueError(f"{where}: terms that are not strings (quote them): {odd}")
    return value


class Cues:
    def __init__(self, path: Path = PACK, lexicon: Lexicon | None = None) -> None:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict) or set(data) != _KEYS:
            raise ValueError(f"{path}: keys {sorted(data) if isinstance(data, dict) else data}")
        lx = lexicon or load_lexicon()
        if lx.version != str(data["lexicon"]):
            raise ValueError(f"{path}: written for lexicon {data['lexicon']}, loaded {lx.version}")
        self.version = str(data["version"])
        self.lexicon = lx
        extra = _strings(data["hostile"], "hostile")
        self.hostile_terms = tuple(dict.fromkeys([*lx.groups["hostility"], *extra]))
        self.r_atm_terms = tuple(_strings(data["r_atm"], "r_atm"))
        self.channels = self._channels(data["channels"], lx)
        phases = data["phases"]
        if not isinstance(phases, dict) or not phases:
            raise ValueError(f"{path}: phases must map names to start times")
        self.phase_names = tuple(str(p) for p in phases)
        self.phase_starts = tuple(_time(t, f"phases.{p}") for p, t in phases.items())
        if list(self.phase_starts) != sorted(self.phase_starts):
            raise ValueError(f"{path}: phases are not in time order")
        lo, hi = (_time(t, "boundary") for t in data["boundary"])
        if not lo < hi:
            raise ValueError(f"{path}: boundary starts after it ends")
        self.boundary = (lo, hi)
        every = {*self.hostile_terms, *self.r_atm_terms, *lx.groups["xufei_alias"]}
        every |= set(lx.groups["lina_alias"])
        for ch in self.channels:
            for rule in ch.rules:
                every |= {*rule.cues, *rule.with_terms}
        self._matcher = Matcher(sorted(every), lx.exclude)

    @staticmethod
    def _channels(raw: object, lx: Lexicon) -> tuple[Channel, ...]:
        if not isinstance(raw, dict) or not raw:
            raise ValueError("channels: expected a mapping")
        out: list[Channel] = []
        for name, spec in raw.items():
            if name in lx.groups:
                raise ValueError(f"channel {name}: also a lexicon group name, @{name} is ambiguous")
            if not isinstance(spec, dict) or not set(spec) <= _CHANNEL_KEYS or "rules" not in spec:
                raise ValueError(f"channel {name}: keys {spec}")
            earlier = {c.name for c in out}
            rules = []
            for i, r in enumerate(spec["rules"]):
                where = f"channel {name} rule {i + 1}"
                if not isinstance(r, dict) or not set(r) <= _RULE_KEYS or "cues" not in r:
                    raise ValueError(f"{where}: keys {r}")
                cues: list[str] = []
                for c in _strings(r["cues"], f"{where} cues"):
                    if c.startswith("@"):
                        if c[1:] not in lx.groups:
                            raise ValueError(f"{where}: cues may name lexicon groups only: {c}")
                        cues += lx.groups[c[1:]]
                    else:
                        cues.append(c)
                terms: list[str] = []
                chans: list[str] = []
                for w in _strings(r["with"], f"{where} with") if "with" in r else []:
                    if not w.startswith("@"):
                        terms.append(w)
                    elif w[1:] in lx.groups:
                        terms += lx.groups[w[1:]]
                    elif w[1:] in earlier or w[1:] == name:
                        chans.append(w[1:])
                    else:
                        raise ValueError(f"{where}: {w} is no lexicon group nor an earlier channel")
                rules.append(Rule(tuple(dict.fromkeys(cues)), tuple(terms), tuple(chans)))
            nb = spec.get("not_before")
            out.append(
                Channel(
                    str(name),
                    tuple(rules),
                    None if nb is None else _time(nb, f"channel {name} not_before"),
                    bool(spec.get("unless_other_channel", False)),
                )
            )
        return tuple(out)

    def phase(self, at: datetime) -> str | None:
        if at.tzinfo is None:
            raise ValueError(f"{at} has no UTC offset")
        i = bisect_right(self.phase_starts, at)
        return self.phase_names[i - 1] if i else None

    def _condition_met(self, rule: Rule, others: set[str]) -> bool:
        """Whether a rule's `with` holds on the terms found other than the cue being tested.

        Leaving the cue out keeps a term in two lists (the 2012 show's name is both an N cue and an
        attribution cue) from meeting its own condition.
        """
        if not (rule.with_terms or rule.with_channels):
            return True
        if others.intersection(rule.with_terms):
            return True
        # @P: another cue of that channel (the cue tested is not in others)
        for name in rule.with_channels:
            channel = next(c for c in self.channels if c.name == name)
            if any(others.intersection(r.cues) for r in channel.rules):
                return True
        return False

    def find(self, text: str, at: datetime) -> Found:
        body, tags = strip_hashtags(text)
        hit = self._matcher.find(body)
        found: dict[str, frozenset[str]] = {}
        for ch in self.channels:
            cues: set[str] = set()
            for rule in ch.rules:
                for cue in hit.intersection(rule.cues):
                    if self._condition_met(rule, hit - {cue}):
                        cues.add(cue)
            if cues:
                found[ch.name] = frozenset(cues)
        for ch in self.channels:
            if ch.unless_other_channel and ch.name in found and len(found) > 1:
                del found[ch.name]
        early = frozenset(
            ch.name
            for ch in self.channels
            if ch.name in found and ch.not_before is not None and at < ch.not_before
        )
        lo, hi = self.boundary
        return Found(
            hashtags=tags,
            hostile=frozenset(hit.intersection(self.hostile_terms)),
            names_xufei=bool(hit.intersection(self.lexicon.groups["xufei_alias"])),
            names_lina=bool(hit.intersection(self.lexicon.groups["lina_alias"])),
            channels=found,
            r_atm=frozenset(hit.intersection(self.r_atm_terms)),
            early=early,
            phase=self.phase(at),
            boundary=lo <= at < hi,
        )
