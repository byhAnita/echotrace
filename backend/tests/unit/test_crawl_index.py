"""crawl_index: the have-index and work list of the crawl-all (docs/crawl-all-plan.md)."""

from __future__ import annotations

from echotrace.sources.tieba.crawl_index import (
    has_next_comment_page,
    index_files,
    index_usable,
    missing_pages,
    next_comment_page,
    parse_approval,
    retry_wait,
)


def test_index_reads_pages_and_floors_and_ignores_the_rest() -> None:
    held = index_files(
        [
            ("pb_100_pn1.bin", "runA"),
            ("pb_100_pn12.bin", "runB"),
            ("floor_100_555_pn2.bin", "runC"),
            ("frs_xufei_all_s1_pn3.bin", "runD"),
            ("pb_100_pn1.bin.part", "runE"),
            ("xpb_7_pn1.bin", "runE"),
        ]
    )
    assert held.pages == {(100, 1): "runA", (100, 12): "runB"}
    assert held.floors == {(100, 555, 2): "runC"}


def test_index_keeps_the_first_location_of_a_page_held_twice() -> None:
    held = index_files([("pb_1_pn1.bin", "first"), ("pb_1_pn1.bin", "second")])
    assert held.pages == {(1, 1): "first"}


def test_missing_pages_are_every_page_up_to_total_minus_held() -> None:
    work = list(missing_pages({2: 4, 1: 2}, {(2, 1), (2, 3), (1, 1)}, set()))
    assert work == [(1, 2), (2, 2), (2, 4)]


def test_missing_pages_skip_gone_threads_and_ask_page_1_of_unknown_ones() -> None:
    assert list(missing_pages({1: 3, 2: None, 3: None}, {(3, 1)}, {1})) == [(2, 1)]


def test_a_complete_thread_needs_nothing() -> None:
    assert list(missing_pages({5: 3}, {(5, 1), (5, 2), (5, 3)}, set())) == []


def test_next_comment_page_walks_from_page_1() -> None:
    assert next_comment_page({}) == 1
    assert next_comment_page({1: True, 2: True}) == 3
    assert next_comment_page({1: True, 2: False}) is None
    assert next_comment_page({1: None}) is None
    assert next_comment_page({2: True}) == 1


def test_a_full_comment_page_asks_for_the_next_even_when_total_page_is_0() -> None:
    assert has_next_comment_page(1, 0, 30, 30)
    assert not has_next_comment_page(1, 0, 29, 30)
    assert has_next_comment_page(1, 2, 5, 30)
    assert not has_next_comment_page(2, 2, 5, 30)


def test_approval_needs_its_first_line() -> None:
    assert parse_approval("# approved 2026-12-12 cap 5000\n12\n\n# note\n7\n12\n") == (
        "2026-12-12",
        5000,
        [7, 12],
    )
    assert parse_approval("12\n# approved 2026-12-12 cap 5000\n") is None
    assert parse_approval("# tier 1, not approved yet\n12\n") is None
    assert parse_approval("") is None


def test_a_refused_body_is_not_held_and_a_later_good_copy_counts() -> None:
    # C5 (docs/crawl-all.md): errorno 1989002 was stored as pb_..._pn12.bin and counted as held.
    files = [
        ("pb_7_pn12.bin", "old/pb_7_pn12.bin"),
        ("pb_7_pn13.bin", "old/pb_7_pn13.bin"),
        ("pb_7_pn12.bin", "new/pb_7_pn12.bin"),
        ("floor_7_9_pn1.bin", "old/floor_7_9_pn1.bin"),
    ]
    held = index_usable(files, {"old/pb_7_pn12.bin", "old/floor_7_9_pn1.bin"})
    assert held.pages == {(7, 12): "new/pb_7_pn12.bin", (7, 13): "old/pb_7_pn13.bin"}
    assert held.floors == {}
    alone = index_usable(files[:2], {"old/pb_7_pn12.bin"})
    assert (7, 12) in set(missing_pages({7: 13}, set(alone.pages), set()))


def test_load_failed_is_retried_after_growing_waits_then_stops() -> None:
    assert [retry_wait(1989002, n) for n in (1, 2, 3)] == [300, 900, 2700]
    assert retry_wait(1989002, 4) is None
    assert retry_wait(1989002, 0) is None


def test_other_errornos_are_never_retried() -> None:
    for code in (4, 350008, 1, 110001, 1989001, 1989003):
        assert retry_wait(code, 1) is None
