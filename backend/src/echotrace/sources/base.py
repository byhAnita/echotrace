"""What every adapter shares: the saved response (RawItem) and the two parse errors.

Ported from Fanchive's sources/base.py. The Source protocol and registry are
added when the first adapter exists (docs/phase0-plan.md, Batch C), not before.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class RawItem:
    """One response as fetched and saved under data/raw/: the input of a parser."""

    url: str
    kind: str  # set by the adapter when fetching, e.g. "list" or "thread"
    body: bytes
    content_type: str | None  # the HTTP header as received, charset or not
    fetched_at: datetime
    raw_path: str  # relative to data/raw/


class ParseError(ValueError):
    """A page lacks something the parser needs; the message names the URL."""


class Refused(ParseError):
    """The server answered but refused the request (a bot check, an expired token).
    The refusal is saved in the run, so resuming replays it: only a new run can go on."""
