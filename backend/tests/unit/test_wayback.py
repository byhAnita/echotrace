"""Choosing Wayback captures to fetch from a CDX answer."""

from __future__ import annotations

import json

from echotrace.sources.wayback import Snapshot, snapshots

GBK_KW = "http://tieba.baidu.com/f?kw=%D0%ED%B7%C9"


def cdx(*rows: list[str]) -> bytes:
    return json.dumps([["timestamp", "statuscode", "original"], *rows]).encode()


def test_only_captured_pages_are_fetched_once_each_oldest_first() -> None:
    got = snapshots(
        cdx(
            ["20120718093335", "200", GBK_KW],
            ["20081102051522", "200", GBK_KW],
            ["20081102051522", "200", GBK_KW.replace("http:", "https:")],  # same capture
            ["20230210072636", "-", GBK_KW],  # a revisit record, not a page
            ["20120511125614", "302", GBK_KW],  # a redirect, not a page
        )
    )
    assert got == [Snapshot("20081102051522", GBK_KW), Snapshot("20120718093335", GBK_KW)]


def test_a_capture_indexed_with_raw_gbk_bytes_is_asked_for_by_its_escaped_url() -> None:
    # The CDX JSON shows the GBK bytes D0 ED B7 C9 as the characters U+00D0 U+00ED ...
    mojibake = "https://tieba.baidu.com/f?kw=\u00d0\u00ed\u00b7\u00c9"
    (got,) = snapshots(cdx(["20230217015634", "200", mojibake]))
    assert got.original == "https://tieba.baidu.com/f?kw=%D0%ED%B7%C9"


def test_the_raw_capture_url_has_no_wayback_rewriting() -> None:
    s = Snapshot("20120718093335", GBK_KW)
    assert s.raw_url == f"https://web.archive.org/web/20120718093335id_/{GBK_KW}"
    assert s.year == 2012


def test_an_empty_cdx_answer_has_no_snapshots() -> None:
    assert snapshots(b"[]") == []
