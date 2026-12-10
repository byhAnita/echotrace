"""Bounding a gone thread's creation time by the opened threads around its id."""

from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from echotrace.sources.tieba.tid_dates import bounds, calibration_breaks

KNOWN = [(100, 1000), (200, 2000), (300, 3000)]


def test_a_gone_thread_is_bounded_by_its_neighbours() -> None:
    assert bounds(250, KNOWN) == (2000, 3000)
    assert bounds(50, KNOWN) == (None, 1000)
    assert bounds(350, KNOWN) == (3000, None)
    assert bounds(200, KNOWN) == (2000, 2000)
    assert bounds(7, []) == (None, None)


@given(st.lists(st.integers(1, 10**6), min_size=1, unique=True), st.integers(1, 10**6))
def test_with_increasing_ids_the_true_time_is_always_inside_the_bounds(
    tids: list[int], probe: int
) -> None:
    # Model the premise: time grows with id. Then the bounds must contain the truth.
    def time(t: int) -> int:
        return 10 * t

    known = sorted((t, time(t)) for t in tids)
    lo, hi = bounds(probe, known)
    assert lo is None or lo <= time(probe)
    assert hi is None or time(probe) <= hi


def test_breaks_count_where_a_later_id_was_created_earlier() -> None:
    assert calibration_breaks(KNOWN) == 0
    assert calibration_breaks([(1, 10), (2, 5), (3, 20), (4, 15)]) == 2
