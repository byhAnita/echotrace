"""The step-2 sampling frame: one entry per thread, a seeded sample per (forum, year)."""

from __future__ import annotations

from hypothesis import given
from hypothesis import strategies as st

from echotrace.sources.tieba.frame import (
    FrameRow,
    build_frame,
    later_pages,
    per_cell_for_cap,
    sample,
)
from echotrace.sources.tieba.list_html import ListRow


def row(tid: int, pinned: bool = False) -> ListRow:
    return ListRow(tid, "t", 1, pinned)


def test_a_thread_enters_once_at_its_earliest_snapshot_whatever_the_input_order() -> None:
    pages = [
        ("xufei", "20120718093335", [row(5), row(7)]),
        ("xufei", "20080115124908", [row(5)]),
        ("lina", "20120605091803", [row(5)]),  # same tid, other forum: its own entry
    ]
    frame = build_frame(pages)
    assert [(f.forum, f.snapshot, f.tid) for f in frame] == [
        ("lina", "20120605091803", 5),
        ("xufei", "20080115124908", 5),
        ("xufei", "20120718093335", 7),
    ]


def frame_rows(forum: str, year: int, tids: range, pinned: bool = False) -> list[FrameRow]:
    return [FrameRow(forum, f"{year}0101000000", t, 1, pinned) for t in tids]


def test_pinned_threads_are_never_sampled() -> None:
    frame = frame_rows("xufei", 2008, range(1, 4), pinned=True) + frame_rows(
        "xufei", 2008, range(10, 12)
    )
    assert [r.tid for r in sample(frame, 40, "s")] == [10, 11]


def test_each_cell_is_capped_and_a_small_cell_is_taken_whole() -> None:
    frame = frame_rows("xufei", 2008, range(100)) + frame_rows("xufei", 2009, range(200, 205))
    got = sample(frame, 40, "s")
    assert sum(r.year == 2008 for r in got) == 40
    assert [r.tid for r in got if r.year == 2009] == list(range(200, 205))
    assert len({r.tid for r in got}) == len(got)


@given(seed=st.text(max_size=8), n=st.integers(1, 30))
def test_a_cell_draw_is_fixed_by_the_seed_and_blind_to_other_cells(seed: str, n: int) -> None:
    a = frame_rows("xufei", 2008, range(60))
    b = frame_rows("lina", 2011, range(1000, 1050))
    alone = sample(a, n, seed)
    together = sample(list(reversed(b + a)), n, seed)
    assert [r for r in together if r.forum == "xufei"] == alone
    assert sample(a, n, seed) == alone


@given(
    st.dictionaries(st.integers(2000, 2030), st.integers(0, 200), max_size=12),
    st.integers(0, 2000),
)
def test_the_per_cell_size_is_the_largest_that_fits_the_cap(
    sizes: dict[int, int], cap: int
) -> None:
    k = per_cell_for_cap(sizes, cap)
    assert sum(min(k, n) for n in sizes.values()) <= cap
    largest = max(sizes.values(), default=0)
    assert k == largest or sum(min(k + 1, n) for n in sizes.values()) > cap


def test_small_cells_are_taken_whole_and_leave_their_share_to_large_ones() -> None:
    assert per_cell_for_cap({2012: 3, 2016: 100, 2020: 100}, 103) == 50
    assert per_cell_for_cap({2012: 3, 2016: 10}, 1000) == 10


@given(st.integers(0, 20_000), st.integers(1, 20), st.integers(0, 8))
def test_later_pages_read_the_head_whole_then_spread_and_last(
    total: int, full: int, spread: int
) -> None:
    got = later_pages(total, full, spread)
    assert got == sorted(set(got)), "each page once, in order"
    assert all(2 <= pn <= total for pn in got)
    assert [pn for pn in got if pn <= full] == list(range(2, min(total, full) + 1))
    tail = [pn for pn in got if pn > full]
    if total > full:
        assert tail[-1] == total
        middle = tail[:-1]
        assert len(middle) == min(spread, max(0, total - 1 - full))
        if len(middle) >= 2:
            assert middle[0] == full + 1 and middle[-1] == total - 1, "spread covers the range"
    else:
        assert tail == []


def test_later_pages_of_a_long_thread() -> None:
    assert later_pages(12_890, 10, 5) == [*range(2, 11), 11, 3231, 6450, 9669, 12889, 12890]
    assert later_pages(13, 10, 5) == [*range(2, 11), 11, 12, 13]
    assert later_pages(12, 10, 5) == [*range(2, 11), 11, 12]  # one page between head and last
