"""The crawl-all have-index and work list (docs/crawl-all-plan.md), as pure functions.

File names in, sets out: nothing here reads a file or makes a request.
- pb_<tid>_pn<n>.bin is page n of thread tid (rn 30);
- floor_<tid>_<pid>_pn<n>.bin is page n of the comments inside floor pid of thread tid.
"""

from __future__ import annotations

import re
from collections.abc import Iterable, Iterator, Mapping
from collections.abc import Set as AbstractSet
from dataclasses import dataclass, field

PB_RE = re.compile(r"pb_(\d+)_pn(\d+)\.bin")
FLOOR_RE = re.compile(r"floor_(\d+)_(\d+)_pn(\d+)\.bin")
APPROVAL_RE = re.compile(r"#\s*approved\s+(\d{4}-\d{2}-\d{2})\s+cap\s+(\d+)\s*")

Page = tuple[int, int]  # (tid, pn)
FloorKey = tuple[int, int]  # (tid, pid)
FloorPageKey = tuple[int, int, int]  # (tid, pid, pn)


@dataclass
class Held:
    """What is already on disk: each held page mapped to the first place it was found."""

    pages: dict[Page, str] = field(default_factory=dict)
    floors: dict[FloorPageKey, str] = field(default_factory=dict)


def index_files(files: Iterable[tuple[str, str]]) -> Held:
    """The have-index of (file name, location) pairs, e.g. every manifest's `file` field
    with its run folder. Other names (frs lists, 404 entries) are ignored; when a page is
    held twice, the first location wins."""
    held = Held()
    for name, where in files:
        if m := PB_RE.fullmatch(name):
            held.pages.setdefault((int(m[1]), int(m[2])), where)
        elif m := FLOOR_RE.fullmatch(name):
            held.floors.setdefault((int(m[1]), int(m[2]), int(m[3])), where)
    return held


def index_usable(files: Iterable[tuple[str, str]], refused: AbstractSet[str]) -> Held:
    """The have-index without the locations in `refused`: stored bodies that are a refusal
    (an errorno other than "gone"), not a page. Such a page is not held, so it is fetched
    again, and a later good copy of it counts even though the refused one came first."""
    return index_files((name, where) for name, where in files if where not in refused)


def missing_pages(
    totals: Mapping[int, int | None], held: AbstractSet[Page], gone: AbstractSet[int]
) -> Iterator[Page]:
    """Pages 1..total of each thread that are not held, in (tid, pn) order. A total of
    None means page 1 is not held yet, so only page 1 is known to be needed. A gone thread
    (deleted since) needs nothing."""
    for tid in sorted(totals):
        if tid in gone:
            continue
        total = totals[tid]
        for pn in range(1, (1 if total is None else total) + 1):
            if (tid, pn) not in held:
                yield (tid, pn)


def next_comment_page(held: Mapping[int, bool | None]) -> int | None:
    """The first comment page of a floor still to fetch, or None when the floor is done.
    `held` maps each held page number to whether a page follows it: True, False, or None
    for a floor that answered "gone". Pages are walked from 1, so a page held after a gap
    does not count until the gap is filled."""
    pn = 1
    while pn in held:
        if not held[pn]:
            return None
        pn += 1
    return pn


def has_next_comment_page(pn: int, total_page: int, comments: int, page_size: int) -> bool:
    """Whether comment page pn is followed by another. total_page can read 0 on a floor
    that holds comments (docs/SOURCES.md), so a full page also means "ask for the next"."""
    return total_page > pn or comments >= page_size


def parse_approval(text: str) -> tuple[str, int, list[int]] | None:
    """A tier-1 queue file: its first line `# approved <YYYY-MM-DD> cap <K>`, then one
    thread id per line (blank lines and other # lines ignored). None without that first line."""
    lines = text.splitlines()
    if not lines or not (m := APPROVAL_RE.fullmatch(lines[0].strip())):
        return None
    tids: list[int] = []
    for line in lines[1:]:
        line = line.strip()
        if line and not line.startswith("#"):
            tids.append(int(line))
    return m[1], int(m[2]), sorted(set(tids))


# errorno 1989002 ("load failed") came back twice mid-thread, each time followed by hundreds
# of good pages of the same thread; Yuhan approved retrying it every time (2026-12-12).
RETRY_CODES = frozenset({1989002})
RETRY_WAITS = (300, 900, 2700)  # seconds before the 1st, 2nd and 3rd retry of one request


def retry_wait(code: int, failures: int) -> int | None:
    """Seconds to wait before asking again after `failures` (>= 1) answers of errorno `code`
    in a row for the same request; None means stop the crawl (not a retried code, or the
    retries for this request are used up)."""
    if code not in RETRY_CODES or not 1 <= failures <= len(RETRY_WAITS):
        return None
    return RETRY_WAITS[failures - 1]
