"""The wire decoder and the app-API parsers, tested against protobuf itself.

Every message here is built and serialized by the protobuf library from a
descriptor declared in this file (field numbers and types copied from
aiotieba 4.9.0's descriptors). Our code must read back what protobuf wrote,
and write what protobuf would write. protobuf is a dev dependency only.
"""

from __future__ import annotations

from typing import Any

import pytest
from google.protobuf import descriptor_pb2, descriptor_pool, message_factory
from google.protobuf.message import DecodeError
from hypothesis import given, settings
from hypothesis import strategies as st

from echotrace.sources.tieba import app_api, wire
from echotrace.sources.tieba.app_api import ApiError, CommentRow, PageInfo, PostRow, ThreadRow

F = descriptor_pb2.FieldDescriptorProto
SCALAR = {
    "int32": F.TYPE_INT32,
    "int64": F.TYPE_INT64,
    "uint32": F.TYPE_UINT32,
    "fixed32": F.TYPE_FIXED32,
    "fixed64": F.TYPE_FIXED64,
    "string": F.TYPE_STRING,
    "bytes": F.TYPE_BYTES,
}

# message name -> [(number, name, type, repeated)]; a type not in SCALAR is a message
SCHEMA: dict[str, list[tuple[int, str, str, bool]]] = {
    "Leaf": [
        (1, "i64", "int64", False),
        (2, "i32", "int32", False),
        (3, "u32", "uint32", False),
        (4, "f64", "fixed64", False),
        (5, "f32", "fixed32", False),
        (6, "s", "string", False),
        (7, "b", "bytes", False),
    ],
    "Sample": [
        (1, "i64", "int64", False),
        (2, "i32", "int32", False),
        (3, "u32", "uint32", False),
        (4, "f64", "fixed64", False),
        (5, "f32", "fixed32", False),
        (6, "s", "string", False),
        (8, "child", "Leaf", False),
        (9, "kids", "Leaf", True),
    ],
    "Error": [(1, "errorno", "int32", False), (2, "errmsg", "string", False)],
    "Page": [
        (1, "page_size", "int32", False),
        (3, "current_page", "int32", False),
        (4, "total_count", "int32", False),
        (5, "total_page", "int32", False),
        (6, "has_more", "int32", False),
    ],
    "PbContent": [
        (1, "type", "uint32", False),
        (2, "text", "string", False),
        (15, "uid", "int64", False),
    ],
    "ThreadInfo": [
        (1, "id", "int64", False),
        (3, "title", "string", False),
        (4, "reply_num", "int32", False),
        (7, "last_time_int", "int32", False),
        (9, "is_top", "int32", False),
        (10, "is_good", "int32", False),
        (45, "create_time", "int32", False),
        (56, "author_id", "int64", False),
    ],
    "Post": [
        (1, "id", "int64", False),
        (3, "floor", "uint32", False),
        (4, "time", "uint32", False),
        (5, "content", "PbContent", True),
        (13, "sub_post_number", "uint32", False),
        (19, "author_id", "int64", False),
    ],
    "ForumInfo": [(1, "id", "int64", False), (2, "name", "string", False)],
    "FrsData": [
        (2, "forum", "ForumInfo", False),
        (4, "page", "Page", False),
        (7, "thread_list", "ThreadInfo", True),
    ],
    "FrsRes": [(1, "error", "Error", False), (2, "data", "FrsData", False)],
    "PbData": [
        (3, "page", "Page", False),
        (6, "post_list", "Post", True),
        (8, "thread", "ThreadInfo", False),
    ],
    "PbRes": [(1, "error", "Error", False), (2, "data", "PbData", False)],
    "CommonReq": [(1, "_client_type", "int32", False), (2, "_client_version", "string", False)],
    "FrsReqData": [
        (1, "kw", "string", False),
        (2, "rn", "int32", False),
        (3, "rn_need", "int32", False),
        (4, "is_good", "int32", False),
        (15, "pn", "int32", False),
        (39, "common", "CommonReq", False),
        (47, "sort_type", "int32", False),
    ],
    "FrsReq": [(1, "data", "FrsReqData", False)],
    "PbReqData": [
        (4, "kz", "int64", False),
        (13, "rn", "int32", False),
        (18, "pn", "int32", False),
        (25, "common", "CommonReq", False),
    ],
    "PbReq": [(1, "data", "PbReqData", False)],
    "FloorReqData": [
        (1, "kz", "int64", False),
        (2, "pid", "int64", False),
        (3, "spid", "int64", False),
        (4, "pn", "int32", False),
        (9, "common", "CommonReq", False),
    ],
    "FloorReq": [(1, "data", "FloorReqData", False)],
    "User": [(2, "id", "int64", False), (3, "name", "string", False)],
    "SubPostList": [
        (1, "id", "int64", False),
        (2, "content", "PbContent", True),
        (3, "time", "uint32", False),
        (4, "author_id", "int64", False),
        (7, "author", "User", False),
    ],
    "FloorData": [
        (1, "page", "Page", False),
        (3, "post", "Post", False),
        (4, "subpost_list", "SubPostList", True),
    ],
    "FloorRes": [(1, "error", "Error", False), (2, "data", "FloorData", False)],
}


def _classes() -> dict[str, Any]:
    fd = descriptor_pb2.FileDescriptorProto(name="echotrace_test.proto", syntax="proto3")
    for name, fields in SCHEMA.items():
        m = fd.message_type.add(name=name)
        for number, fname, ftype, repeated in fields:
            f = m.field.add(name=fname, number=number)
            f.label = F.LABEL_REPEATED if repeated else F.LABEL_OPTIONAL
            if ftype in SCALAR:
                f.type = SCALAR[ftype]
            else:
                f.type, f.type_name = F.TYPE_MESSAGE, f".{ftype}"
    pool = descriptor_pool.DescriptorPool()
    pool.Add(fd)
    return {n: message_factory.GetMessageClass(pool.FindMessageTypeByName(n)) for n in SCHEMA}


PB = _classes()

i32 = st.integers(-(2**31), 2**31 - 1)
i64 = st.integers(-(2**63), 2**63 - 1)
u32 = st.integers(0, 2**32 - 1)
u64 = st.integers(0, 2**64 - 1)
text = st.text(max_size=20)
flag = st.sampled_from([0, 1, 2, -1])  # few values, so two flags often differ


@st.composite
def leaves(draw: st.DrawFn) -> Any:
    return PB["Leaf"](
        i64=draw(i64), i32=draw(i32), u32=draw(u32), f64=draw(u64), f32=draw(u32),
        s=draw(text), b=draw(st.binary(max_size=20)),
    )  # fmt: skip


@st.composite
def samples(draw: st.DrawFn) -> Any:
    m = PB["Sample"](
        i64=draw(i64), i32=draw(i32), u32=draw(u32), f64=draw(u64), f32=draw(u32), s=draw(text)
    )
    if draw(st.booleans()):
        m.child.CopyFrom(draw(leaves()))
    m.kids.extend(draw(st.lists(leaves(), max_size=3)))
    return m


def _last_raw(msg: wire.Fields, field: int) -> int | bytes | None:
    vals = msg.get(field, [])
    return vals[-1][1] if vals else None


def read_leaf(m: wire.Fields) -> dict[str, Any]:
    return {
        "i64": wire.int64(m, 1),
        "i32": wire.int32(m, 2),
        "u32": wire.uint32(m, 3),
        "f64": _last_raw(m, 4) or 0,
        "f32": _last_raw(m, 5) or 0,
        "s": wire.string(m, 6),
        "b": _last_raw(m, 7) or b"",
    }


def pb_leaf(m: Any) -> dict[str, Any]:
    return {k: getattr(m, k) for k in ("i64", "i32", "u32", "f64", "f32", "s", "b")}


def read_sample(buf: bytes) -> dict[str, Any]:
    m = wire.decode(buf)
    return {
        "i64": wire.int64(m, 1),
        "i32": wire.int32(m, 2),
        "u32": wire.uint32(m, 3),
        "f64": _last_raw(m, 4) or 0,
        "f32": _last_raw(m, 5) or 0,
        "s": wire.string(m, 6),
        "child": read_leaf(wire.message(m, 8)),
        "kids": [read_leaf(k) for k in wire.messages(m, 9)],
    }


def pb_sample(m: Any) -> dict[str, Any]:
    return {
        "i64": m.i64, "i32": m.i32, "u32": m.u32, "f64": m.f64, "f32": m.f32, "s": m.s,
        "child": pb_leaf(m.child), "kids": [pb_leaf(k) for k in m.kids],
    }  # fmt: skip


# --- the decoder ---


@given(samples())
def test_decoder_reads_what_protobuf_wrote(m: Any) -> None:
    assert read_sample(m.SerializeToString()) == pb_sample(m)


@given(samples(), samples())
def test_a_message_written_twice_merges_as_protobuf_merges(a: Any, b: Any) -> None:
    # Two serialized messages back to back are one message to protobuf: scalars
    # take the last value written, nested messages merge, repeated fields concatenate.
    buf = a.SerializeToString() + b.SerializeToString()
    merged = PB["Sample"]()
    merged.ParseFromString(buf)
    assert read_sample(buf) == pb_sample(merged)


@given(samples(), st.data())
def test_a_cut_message_is_rejected_exactly_when_protobuf_rejects_it(m: Any, data: Any) -> None:
    buf = m.SerializeToString()
    cut = buf[: data.draw(st.integers(0, len(buf)))]
    try:
        PB["Sample"]().ParseFromString(cut)
        protobuf_ok = True
    except DecodeError:
        protobuf_ok = False
    try:
        read_sample(cut)
        ours_ok = True
    except wire.WireError:
        ours_ok = False
    assert ours_ok == protobuf_ok


@given(field=st.sampled_from([1, 2, 3]), value=u64)
def test_a_wide_varint_is_narrowed_as_protobuf_narrows_it(field: int, value: int) -> None:
    # protobuf never writes an int32 or uint32 wider than its type (a negative int32 is
    # sign-extended to 64 bits), but it reads one; so must we, with the same result.
    buf = wire.encode_varint(field << 3) + wire.encode_varint(value)
    want = PB["Sample"]()
    want.ParseFromString(buf)
    assert read_sample(buf) == pb_sample(want)


@pytest.mark.parametrize(
    "buf",
    [
        bytes([1 << 3 | 2, 1, 0x41]),  # field 1 (int64 in Sample) sent as a string
        wire.encode_varint(20 << 3 | 3),  # group start, on a field nobody reads
        bytes([1 << 3 | 0]) + b"\xff" * 10 + b"\x01",  # an 11-byte varint
        bytes([0 << 3 | 0, 1]),  # field number 0
    ],
    ids=["wrong-wire-type", "group", "long-varint", "field-zero"],
)
def test_malformed_or_unexpected_input_is_refused_loudly(buf: bytes) -> None:
    with pytest.raises(wire.WireError):
        read_sample(buf)


# --- requests: byte for byte what protobuf serializes ---


def _common(msg: Any) -> None:
    msg.common._client_type = app_api.CLIENT_TYPE
    msg.common._client_version = app_api.CLIENT_VERSION


@given(
    forum=st.text(min_size=1, max_size=10),
    pn=st.integers(1, 10_000),
    rn=st.integers(1, 100),
    sort=st.sampled_from([app_api.SORT_CREATE, app_api.SORT_REPLY]),
    good=st.booleans(),
)
def test_frs_request_equals_protobuf_serialization(
    forum: str, pn: int, rn: int, sort: int, good: bool
) -> None:
    want = PB["FrsReq"]()
    d = want.data
    d.kw, d.rn, d.rn_need, d.is_good, d.sort_type = forum, rn, rn + 5, int(good), sort
    d.pn = 0 if pn == 1 else pn  # the app asks for page 1 as pn 0
    _common(d)
    assert app_api.frs_body(forum, pn, rn, sort=sort, good=good) == want.SerializeToString()


@given(tid=st.integers(1, 2**63 - 1), pn=st.integers(1, 10_000), rn=st.integers(1, 100))
def test_pb_request_equals_protobuf_serialization(tid: int, pn: int, rn: int) -> None:
    want = PB["PbReq"]()
    want.data.kz, want.data.rn, want.data.pn = tid, rn, pn
    _common(want.data)
    assert app_api.pb_body(tid, pn, rn) == want.SerializeToString()


@given(tid=st.integers(1, 2**63 - 1), pid=st.integers(1, 2**63 - 1), pn=st.integers(1, 10_000))
def test_floor_request_equals_protobuf_serialization(tid: int, pid: int, pn: int) -> None:
    want = PB["FloorReq"]()
    want.data.kz, want.data.pid, want.data.pn = tid, pid, pn  # a floor: pid, not spid
    _common(want.data)
    assert app_api.floor_body(tid, pid, pn) == want.SerializeToString()


def test_multipart_carries_the_body_in_the_declared_boundary() -> None:
    body = app_api.multipart(b"\x00proto\xff")
    boundary = app_api.HEADERS["Content-Type"].split("boundary=")[1]
    head, rest = body.split(b"\r\n\r\n", 1)
    assert (
        head
        == f'--{boundary}\r\nContent-Disposition: form-data; name="data"; filename="file"'.encode()
    )
    assert rest == b"\x00proto\xff" + f"\r\n--{boundary}--\r\n".encode()


# --- responses ---

# Requirement (design-draft 5.4, D3): count words people wrote. Plain text (0), links by
# title (1), phone numbers (9), topics (18), encyclopedia and meme entries (27, 40) count;
# @-mentions (4, the text is a user's name), emoticons (2, 11) and images (3) do not.
WRITTEN = {0, 1, 9, 18, 27, 40}
FRAG_TYPES = sorted(WRITTEN | {2, 3, 4, 11})


@st.composite
def threads(draw: st.DrawFn) -> Any:
    return PB["ThreadInfo"](
        id=draw(i64), title=draw(text), reply_num=draw(i32), last_time_int=draw(i32),
        is_top=draw(flag), is_good=draw(flag), create_time=draw(i32), author_id=draw(i64),
    )  # fmt: skip


@st.composite
def pages(draw: st.DrawFn) -> Any:
    return PB["Page"](
        page_size=draw(i32), current_page=draw(i32), total_count=draw(i32),
        total_page=draw(i32), has_more=draw(i32),
    )  # fmt: skip


@st.composite
def posts(draw: st.DrawFn) -> Any:
    p = PB["Post"](
        id=draw(i64), floor=draw(u32), time=draw(u32), sub_post_number=draw(u32),
        author_id=draw(i64),
    )  # fmt: skip
    for _ in range(draw(st.integers(0, 4))):
        p.content.add(type=draw(st.sampled_from(FRAG_TYPES)), text=draw(text), uid=draw(i64))
    return p


def want_thread(t: Any) -> ThreadRow:
    return ThreadRow(
        t.id, t.title, t.create_time, t.last_time_int, t.reply_num,
        t.is_top != 0, t.is_good != 0, t.author_id,
    )  # fmt: skip


def want_page(p: Any) -> PageInfo:
    return PageInfo(p.page_size, p.current_page, p.total_count, p.total_page, p.has_more != 0)


@given(fid=i64, name=text, page=pages(), rows=st.lists(threads(), max_size=4))
def test_frs_page_reads_what_protobuf_wrote(
    fid: int, name: str, page: Any, rows: list[Any]
) -> None:
    res = PB["FrsRes"]()
    res.data.forum.id, res.data.forum.name = fid, name
    res.data.page.CopyFrom(page)
    res.data.thread_list.extend(rows)
    got = app_api.parse_frs(res.SerializeToString())
    assert (got.forum_id, got.forum_name, got.page) == (fid, name, want_page(page))
    assert list(got.threads) == [want_thread(t) for t in rows]


@given(page=pages(), thread=threads(), floors=st.lists(posts(), max_size=4))
@settings(max_examples=200)
def test_pb_page_reads_what_protobuf_wrote(page: Any, thread: Any, floors: list[Any]) -> None:
    res = PB["PbRes"]()
    res.data.page.CopyFrom(page)
    res.data.thread.CopyFrom(thread)
    res.data.post_list.extend(floors)
    got = app_api.parse_pb(res.SerializeToString())
    assert (got.tid, got.title, got.created, got.page) == (
        thread.id, thread.title, thread.create_time, want_page(page),
    )  # fmt: skip
    assert list(got.posts) == [
        PostRow(
            p.id,
            p.floor,
            p.time,
            p.author_id,
            "".join(c.text for c in p.content if c.type in WRITTEN),
            p.sub_post_number,
        )  # fmt: skip
        for p in floors
    ]


@st.composite
def comments(draw: st.DrawFn) -> Any:
    c = PB["SubPostList"](id=draw(i64), time=draw(u32), author_id=draw(i64))
    c.author.id, c.author.name = draw(i64), draw(text)
    for _ in range(draw(st.integers(0, 4))):
        c.content.add(type=draw(st.sampled_from(FRAG_TYPES)), text=draw(text), uid=draw(i64))
    return c


@given(page=pages(), floor=posts(), rows=st.lists(comments(), max_size=4))
@settings(max_examples=200)
def test_floor_page_reads_what_protobuf_wrote(page: Any, floor: Any, rows: list[Any]) -> None:
    res = PB["FloorRes"]()
    res.data.page.CopyFrom(page)
    res.data.post.CopyFrom(floor)  # the floor itself comes along; it is not a comment
    res.data.subpost_list.extend(rows)
    got = app_api.parse_floor(res.SerializeToString())
    assert got.page == want_page(page)
    assert list(got.comments) == [
        CommentRow(
            c.id, c.time, c.author.id, "".join(f.text for f in c.content if f.type in WRITTEN)
        )
        for c in rows
    ]


@given(code=st.integers(1, 2**31 - 1), msg=text)
def test_a_nonzero_errorno_raises_with_its_code(code: int, msg: str) -> None:
    res = PB["PbRes"]()
    res.error.errorno, res.error.errmsg = code, msg
    res.data.thread.id = 1  # data present too: the error must still win
    for parse in (app_api.parse_pb, app_api.parse_frs, app_api.parse_floor):
        with pytest.raises(ApiError) as caught:
            parse(res.SerializeToString())
        assert (caught.value.code, caught.value.text) == (code, msg)
