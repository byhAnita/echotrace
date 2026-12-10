"""Tieba's app API (decision D1, design-draft 10.1): request bodies and typed parsers.

Three calls, all POST with a protobuf body in a one-part multipart form:
- frs/page: one page of a forum's thread list;
- pb/page: one page of a thread's floors;
- pb/floor: one page of the comments inside a floor (lou zhong lou).

Field numbers come from aiotieba 4.9.0's generated descriptors (Unlicense),
read as data, never imported. The request declares the Android client type
(_client_type=2) as aiotieba does; design-draft 10.1 records that. No login,
sign, device id or cookie is sent.
"""

from __future__ import annotations

from dataclasses import dataclass

from echotrace.sources.base import ParseError
from echotrace.sources.tieba.wire import (
    Fields,
    decode,
    field_bytes,
    field_varint,
    int32,
    int64,
    message,
    messages,
    string,
    uint32,
)

HOST = "tiebac.baidu.com"
FRS_URL = f"http://{HOST}/c/f/frs/page?cmd=301001"
PB_URL = f"http://{HOST}/c/f/pb/page?cmd=302001"
FLOOR_URL = f"http://{HOST}/c/f/pb/floor?cmd=302002"
CLIENT_TYPE, CLIENT_VERSION = 2, "12.64.1.1"  # aiotieba's LEGACY_VERSION, used for all three calls
BOUNDARY = "-*endfield-"
HEADERS = {
    "Content-Type": f"multipart/form-data; boundary={BOUNDARY}",
    "x_bd_data_type": "protobuf",
}

# frs/page sort_type (aiotieba ThreadSortType). For a forum with a hot tab, 0 and 3
# are hot and 6 or more is by last reply; 1 is newest created first in both cases.
SORT_CREATE, SORT_REPLY = 1, 6

# errorno values of pb/page for a thread that no longer opens, as measured (docs/SOURCES.md):
# 4 "the thread may have been deleted", 350008 "this thread has been deleted".
GONE_CODES = frozenset({4, 350008})

# PbContent.type values whose `text` (field 2) is words someone wrote, from aiotieba's
# get_posts: 0 plain text, 9 phone number, 18 topic, 27 encyclopedia entry, 40 meme
# entry; 1 is a link, whose text is its title. Left out: 4 (@ a user: the text is that
# user's name), emoticons, images, voice, video.
_TEXT_TYPES = frozenset({0, 1, 9, 18, 27, 40})


# --- requests ---


def _common() -> bytes:
    return field_varint(1, CLIENT_TYPE) + field_bytes(2, CLIENT_VERSION.encode())


def frs_body(forum: str, pn: int, rn: int, *, sort: int = SORT_CREATE, good: bool = False) -> bytes:
    """FrsPageReqIdl for page pn (from 1) of rn threads. The app sends page 1 as pn 0.
    Fields: data{1 kw, 2 rn, 3 rn_need, 4 is_good, 15 pn, 39 common, 47 sort_type}."""
    data = (
        field_bytes(1, forum.encode("utf-8"))
        + field_varint(2, rn)
        + field_varint(3, rn + 5)
        + field_varint(4, int(good))
        + field_varint(15, 0 if pn == 1 else pn)
        + field_bytes(39, _common())
        + field_varint(47, sort)
    )
    return field_bytes(1, data)


def pb_body(tid: int, pn: int, rn: int) -> bytes:
    """PbPageReqIdl for page pn (from 1) of rn floors, oldest first, all authors.
    Fields: data{4 kz, 13 rn, 18 pn, 25 common}."""
    data = (
        field_varint(4, tid)
        + field_varint(13, rn)
        + field_varint(18, pn)
        + field_bytes(25, _common())
    )
    return field_bytes(1, data)


def floor_body(tid: int, pid: int, pn: int) -> bytes:
    """PbFloorReqIdl for page pn (from 1) of the comments inside floor pid of thread tid,
    as aiotieba's get_comments sends it for a floor. Fields: data{1 kz, 2 pid, 4 pn, 9 common}."""
    data = (
        field_varint(1, tid)
        + field_varint(2, pid)
        + field_varint(4, pn)
        + field_bytes(9, _common())
    )
    return field_bytes(1, data)


def multipart(proto: bytes) -> bytes:
    """The app's form: one part named "data", filename "file", no part content type."""
    head = f'--{BOUNDARY}\r\nContent-Disposition: form-data; name="data"; filename="file"\r\n\r\n'
    return head.encode() + proto + f"\r\n--{BOUNDARY}--\r\n".encode()


# --- responses ---


class ApiError(ParseError):
    """The API answered with a non-zero errorno."""

    def __init__(self, code: int, text: str) -> None:
        super().__init__(f"errorno {code}: {text}")
        self.code = code
        self.text = text


@dataclass(frozen=True)
class PageInfo:
    size: int
    current: int
    total_count: int
    total_page: int
    has_more: bool


@dataclass(frozen=True)
class ThreadRow:
    tid: int
    title: str
    created: int  # unix seconds
    last_reply: int  # unix seconds
    replies: int
    is_top: bool
    is_good: bool
    author_id: int


@dataclass(frozen=True)
class FrsPage:
    forum_id: int
    forum_name: str
    page: PageInfo
    threads: tuple[ThreadRow, ...]


@dataclass(frozen=True)
class PostRow:
    pid: int
    floor: int
    time: int  # unix seconds
    author_id: int
    text: str
    sub_posts: int  # comments inside the floor (lou zhong lou): parse_floor reads them


@dataclass(frozen=True)
class PbPage:
    tid: int
    title: str
    created: int  # unix seconds
    page: PageInfo
    posts: tuple[PostRow, ...]


@dataclass(frozen=True)
class CommentRow:
    cid: int
    time: int  # unix seconds
    author_id: int
    text: str


@dataclass(frozen=True)
class FloorPage:
    page: PageInfo
    comments: tuple[CommentRow, ...]


def _data(body: bytes) -> Fields:
    """The data part of a response, after its error part (1 error{1 errorno, 2 errmsg}, 2 data)."""
    res = decode(body)
    err = message(res, 1)
    code = int32(err, 1)
    if code:
        raise ApiError(code, string(err, 2))
    return message(res, 2)


def _page(p: Fields) -> PageInfo:
    # Page: 1 page_size, 3 current_page, 4 total_count, 5 total_page, 6 has_more
    return PageInfo(int32(p, 1), int32(p, 3), int32(p, 4), int32(p, 5), bool(int32(p, 6)))


def _thread(t: Fields) -> ThreadRow:
    # ThreadInfo: 1 id, 3 title, 4 reply_num, 7 last_time_int, 9 is_top, 10 is_good,
    # 45 create_time, 56 author_id
    return ThreadRow(
        tid=int64(t, 1),
        title=string(t, 3),
        created=int32(t, 45),
        last_reply=int32(t, 7),
        replies=int32(t, 4),
        is_top=bool(int32(t, 9)),
        is_good=bool(int32(t, 10)),
        author_id=int64(t, 56),
    )


def post_text(content: list[Fields]) -> str:
    """The written words of a floor: the text of its text and link fragments, joined."""
    return "".join(string(c, 2) for c in content if uint32(c, 1) in _TEXT_TYPES)


def parse_frs(body: bytes) -> FrsPage:
    """FrsPageResIdl: data{2 forum{1 id, 2 name}, 4 page, 7 thread_list}."""
    data = _data(body)
    forum = message(data, 2)
    return FrsPage(
        forum_id=int64(forum, 1),
        forum_name=string(forum, 2),
        page=_page(message(data, 4)),
        threads=tuple(_thread(t) for t in messages(data, 7)),
    )


def parse_pb(body: bytes) -> PbPage:
    """PbPageResIdl: data{3 page, 6 post_list, 8 thread}. Raises ApiError with code
    one of GONE_CODES for a deleted thread. Post: 1 id, 3 floor, 4 time, 5 content,
    13 sub_post_number, 19 author_id."""
    data = _data(body)
    thread = _thread(message(data, 8))
    posts = tuple(
        PostRow(
            pid=int64(p, 1),
            floor=uint32(p, 3),
            time=uint32(p, 4),
            author_id=int64(p, 19),
            text=post_text(messages(p, 5)),
            sub_posts=uint32(p, 13),
        )
        for p in messages(data, 6)
    )
    return PbPage(thread.tid, thread.title, thread.created, _page(message(data, 3)), posts)


def parse_floor(body: bytes) -> FloorPage:
    """PbFloorResIdl: data{1 page, 4 subpost_list}. SubPostList: 1 id, 2 content, 3 time,
    7 author{2 id}; the author is read from the User message, as aiotieba does."""
    data = _data(body)
    comments = tuple(
        CommentRow(
            cid=int64(c, 1),
            time=uint32(c, 3),
            author_id=int64(message(c, 7), 2),
            text=post_text(messages(c, 2)),
        )
        for c in messages(data, 4)
    )
    return FloorPage(_page(message(data, 1)), comments)
