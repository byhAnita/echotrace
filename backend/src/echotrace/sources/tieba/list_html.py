"""Thread rows from an archived Tieba list page (Batch C step 1, the sampling frame).

The web list changed layout over the years; each layout puts the thread id somewhere
else. Seen in the Wayback captures:
- 2007-2011: a table, one row per thread, the title cell linking to `/f?kz=<tid>`
  (later `/p/<tid>`); a pinned thread carries a red tag reading "pinned" in that cell.
- 2011 onwards: `<li data-field='{"id": <tid>, "reply_num": ...}'>`; pinned threads sit
  in a `ul.th_top` list or carry `thread_top` in their class.
Anything else on the page (sidebars, recommendations, links to other forums) is
not a row of this forum's list and is left out.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass

from bs4 import BeautifulSoup, Tag

from echotrace.sources.base import ParseError

_COMMENT = re.compile(r"<!--(.*?)-->", re.S)
_CHARSET = re.compile(rb"""charset\s*=\s*["']?([A-Za-z0-9_-]+)""", re.I)
_THREAD_HREF = re.compile(r"^/(?:f\?kz=(\d+)|p/(\d+))")  # relative: this forum's list
PINNED_TAG = "\u7f6e\u9876"  # the word "pinned" as the old list prints it


@dataclass(frozen=True)
class ListRow:
    tid: int
    title: str
    replies: int | None
    pinned: bool


def decode_html(body: bytes) -> str:
    """The page as text, in the charset its own meta tag declares. GB2312 and GBK are
    read as GB18030, their superset, since pages declared GB2312 use GBK characters."""
    m = _CHARSET.search(body[:4096])
    charset = m.group(1).decode("ascii").lower() if m else "utf-8"
    if charset in ("gb2312", "gbk", "gb18030"):
        charset = "gb18030"
    return body.decode(charset, errors="replace")


def parse_list(body: bytes) -> list[ListRow]:
    """The thread rows of a list page, in page order, each tid once.
    Raises ParseError if the page has none in any known layout."""
    text = decode_html(body)
    soup = BeautifulSoup(text, "lxml")
    rows = _table_rows(soup) or _data_field_rows(soup, text)
    if not rows:
        raise ParseError("no thread rows in any known list layout")
    seen: set[int] = set()
    out = []
    for r in rows:
        if r.tid not in seen:
            seen.add(r.tid)
            out.append(r)
    return out


def _table_rows(soup: BeautifulSoup) -> list[ListRow]:
    # The title cell links to the thread by a relative URL; the cell before it holds
    # the reply count. Sidebar links and site-wide notices use absolute URLs.
    out = []
    for link in soup.find_all("a", href=_THREAD_HREF):
        td = link.find_parent("td")
        if not isinstance(td, Tag):
            continue
        m = _THREAD_HREF.match(str(link["href"]))
        assert m is not None
        before = td.find_previous_sibling("td")
        replies = before.get_text(strip=True) if isinstance(before, Tag) else ""
        out.append(
            ListRow(
                tid=int(m.group(1) or m.group(2)),
                title=link.get_text(strip=True),
                replies=int(replies) if replies.isdigit() else None,
                pinned=PINNED_TAG in td.get_text(),
            )
        )
    return out


def _data_field_rows(soup: BeautifulSoup, text: str) -> list[ListRow]:
    # From 2018 the list ships inside an HTML comment that a script unpacks. lxml drops
    # that part of those pages (2018-10 and 2025-08 captures), so the comments are cut
    # out of the raw text and parsed on their own.
    parts = [soup] + [BeautifulSoup(c, "lxml") for c in _COMMENT.findall(text) if "data-field" in c]
    out = []
    for part in parts:
        for li in part.find_all("li", attrs={"data-field": True}):
            try:
                field = json.loads(str(li["data-field"]))
            except json.JSONDecodeError:
                continue
            if not isinstance(field, dict) or not isinstance(field.get("id"), int):
                continue  # a data-field that is not a thread row
            title = li.find("a", class_=re.compile(r"\bj_th_tit\b|\bth_tit\b"))
            replies = field.get("reply_num")
            out.append(
                ListRow(
                    tid=field["id"],
                    title=title.get_text(strip=True) if isinstance(title, Tag) else "",
                    replies=replies if isinstance(replies, int) else None,
                    pinned=_pinned(li),
                )
            )
    return out


def _pinned(li: Tag) -> bool:
    if "thread_top" in (li.get("class") or []):
        return True
    ul = li.find_parent("ul")
    return isinstance(ul, Tag) and "th_top" in (ul.get("class") or [])
