"""The sampling frame of Batch C step 2: thread ids seen in dated Wayback list pages.

A thread enters the frame once, at the earliest snapshot that lists it, and is
stratified by that snapshot's year. The list shows threads with recent replies, so a
snapshot year is when a thread was *active*, not when it was created; step 2 reads
the creation time of every thread that still opens.

Pinned threads are kept in the frame but never sampled: moderators chose them, they
stay listed for years, and they are not a sample of what the forum wrote.
"""

from __future__ import annotations

import random
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass

from echotrace.sources.tieba.list_html import ListRow


@dataclass(frozen=True)
class FrameRow:
    forum: str
    snapshot: str  # Wayback timestamp, YYYYMMDDhhmmss
    tid: int
    replies: int | None
    pinned: bool

    @property
    def year(self) -> int:
        return int(self.snapshot[:4])


def build_frame(pages: Iterable[tuple[str, str, list[ListRow]]]) -> list[FrameRow]:
    """(forum, snapshot, rows) -> each (forum, tid) once, at its earliest snapshot,
    ordered by forum, snapshot, then position on the page."""
    first: dict[tuple[str, int], FrameRow] = {}
    for forum, snapshot, rows in sorted(pages, key=lambda p: (p[0], p[1])):
        for r in rows:
            key = (forum, r.tid)
            if key not in first:
                first[key] = FrameRow(forum, snapshot, r.tid, r.replies, r.pinned)
    return list(first.values())


def sample(frame: Iterable[FrameRow], per_cell: int, seed: str) -> list[FrameRow]:
    """Up to per_cell unpinned rows from each (forum, year), drawn with a generator
    seeded by (seed, forum, year): the draw in one cell does not depend on any other
    cell, so adding a forum or a year leaves the existing draws unchanged."""
    cells: dict[tuple[str, int], list[FrameRow]] = defaultdict(list)
    for row in frame:
        if not row.pinned:
            cells[(row.forum, row.year)].append(row)
    out = []
    for (forum, year), rows in sorted(cells.items()):
        rows.sort(key=lambda r: r.tid)
        rng = random.Random(f"{seed}:{forum}:{year}")
        out += sorted(rng.sample(rows, min(per_cell, len(rows))), key=lambda r: r.tid)
    return out


def per_cell_for_cap(sizes: dict[int, int], cap: int) -> int:
    """The largest k such that taking min(k, size) from every cell stays within cap.
    Small cells are taken whole and their unused share goes to the large ones
    ("water-filling"). Returns the largest size when everything fits."""
    if cap < 0:
        raise ValueError("cap must be >= 0")
    largest = max(sizes.values(), default=0)
    k = 0
    while k < largest and sum(min(k + 1, n) for n in sizes.values()) <= cap:
        k += 1
    return k


def later_pages(total: int, full: int, spread: int) -> list[int]:
    """Pages to fetch after page 1 of a thread with `total` pages: 2..full, and for a
    longer thread its last page plus up to `spread` pages spaced evenly over
    full+1..total-1. Fixed positions: the same thread always gives the same pages."""
    out = list(range(2, min(total, full) + 1))
    if total > full:
        lo, hi = full + 1, total - 1
        if hi >= lo:
            n = min(spread, hi - lo + 1)
            step = (hi - lo) / max(n - 1, 1)
            out += sorted({lo + round(i * step) for i in range(n)})
        out.append(total)
    return out
