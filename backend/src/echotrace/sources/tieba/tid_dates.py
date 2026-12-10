"""Bounding the creation time of a thread that no longer opens, from its id.

Tieba thread ids are handed out in increasing order, so a thread created between
two others has an id between theirs. A thread that is gone has no creation time,
but the opened threads around its id bound it: no earlier than the nearest opened
thread below, no later than the nearest opened thread above. calibration_breaks()
counts where that premise fails in the measured data.
"""

from __future__ import annotations

from bisect import bisect_left
from collections.abc import Sequence


def bounds(tid: int, known: Sequence[tuple[int, int]]) -> tuple[int | None, int | None]:
    """(earliest, latest) creation time for tid, from (tid, created) pairs sorted by tid.
    None where no known thread lies on that side. A known tid gives its own time twice."""
    i = bisect_left(known, (tid, -(1 << 62)))
    if i < len(known) and known[i][0] == tid:
        return known[i][1], known[i][1]
    lo = known[i - 1][1] if i > 0 else None
    hi = known[i][1] if i < len(known) else None
    return lo, hi


def calibration_breaks(known: Sequence[tuple[int, int]]) -> int:
    """How many neighbouring pairs, sorted by tid, have a later id but an earlier time."""
    return sum(1 for a, b in zip(known, known[1:], strict=False) if b[1] < a[1])
