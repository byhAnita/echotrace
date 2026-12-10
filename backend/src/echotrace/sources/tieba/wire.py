"""The Protocol Buffers wire format, read and written without a schema.

Why not the protobuf library: the schema we have is a third party's
(aiotieba's generated descriptors), and generated code from it would be code
we did not write running on every response. The wire format is small: a
message is a run of (key, value) pairs, the key is a varint of
`field << 3 | wire_type`, and the wire type says how long the value is
(https://protobuf.dev/programming-guides/encoding/). So a response is split
into fields here, and app_api names the few fields it needs.

Differences from protobuf, all deliberate and all stricter:
- a field read with the wrong wire type raises WireError (protobuf keeps it as
  an unknown field and returns the default), so a schema change is loud;
- group wire types (3, 4) raise WireError; Tieba's messages have none.
tests/unit/test_tieba_wire.py checks every other case against protobuf itself.
"""

from __future__ import annotations

from collections import defaultdict

from echotrace.sources.base import ParseError

VARINT, I64, LEN, I32 = 0, 1, 2, 5
MAX_VARINT_BYTES = 10
_U32, _U64 = (1 << 32) - 1, (1 << 64) - 1

Value = int | bytes
Fields = dict[int, list[tuple[int, Value]]]  # field -> [(wire type, value)], in wire order


class WireError(ParseError):
    """The bytes are not a well-formed message, or a field has an unexpected wire type."""


# --- writing (canonical proto3: fields in number order, defaults left out) ---


def encode_varint(n: int) -> bytes:
    """A varint; negative numbers as their 64-bit two's complement (10 bytes), as protobuf does."""
    if n < 0:
        n += 1 << 64
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            out.append(b | 0x80)
        else:
            out.append(b)
            return bytes(out)


def field_varint(field: int, value: int) -> bytes:
    """An int field; empty for 0, since proto3 does not write a field at its default."""
    return encode_varint(field << 3 | VARINT) + encode_varint(value) if value else b""


def field_bytes(field: int, value: bytes) -> bytes:
    """A string, bytes or message field; empty for b"" (only right for a message whose
    presence does not matter, which holds for every request this project sends)."""
    return encode_varint(field << 3 | LEN) + encode_varint(len(value)) + value if value else b""


# --- reading ---


def decode(buf: bytes) -> Fields:
    """One message level. Nested messages stay bytes until read with message()."""
    out: Fields = defaultdict(list)
    i = 0
    while i < len(buf):
        key, i = _varint_at(buf, i)
        field, wire = key >> 3, key & 7
        if field == 0:
            raise WireError("field number 0")
        value: Value
        if wire == VARINT:
            value, i = _varint_at(buf, i)
        elif wire in (I64, I32):
            n = 8 if wire == I64 else 4
            if i + n > len(buf):
                raise WireError("fixed-width value past the end")
            value, i = int.from_bytes(buf[i : i + n], "little"), i + n
        elif wire == LEN:
            n, i = _varint_at(buf, i)
            if i + n > len(buf):
                raise WireError("length past the end")
            value, i = buf[i : i + n], i + n
        else:
            raise WireError(f"wire type {wire}")
        out[field].append((wire, value))
    return out


def _varint_at(buf: bytes, i: int) -> tuple[int, int]:
    n = shift = 0
    for j in range(i, min(i + MAX_VARINT_BYTES, len(buf))):
        b = buf[j]
        n |= (b & 0x7F) << shift
        if not b & 0x80:
            return n & _U64, j + 1
        shift += 7
    raise WireError("varint past the end or longer than 10 bytes")


def _values(msg: Fields, field: int, wire: int) -> list[Value]:
    found = msg.get(field, [])
    for w, _ in found:
        if w != wire:
            raise WireError(f"field {field}: wire type {w}, expected {wire}")
    return [v for _, v in found]


def _last_varint(msg: Fields, field: int) -> int:
    vals = _values(msg, field, VARINT)
    v = vals[-1] if vals else 0  # a scalar written twice: the last one wins, as in protobuf
    assert isinstance(v, int)
    return v


def int64(msg: Fields, field: int) -> int:
    v = _last_varint(msg, field)
    return v - (1 << 64) if v >> 63 else v


def int32(msg: Fields, field: int) -> int:
    v = _last_varint(msg, field) & _U32  # protobuf truncates a wider varint to 32 bits
    return v - (1 << 32) if v >> 31 else v


def uint32(msg: Fields, field: int) -> int:
    return _last_varint(msg, field) & _U32


def string(msg: Fields, field: int) -> str:
    vals = _values(msg, field, LEN)
    if not vals:
        return ""
    v = vals[-1]
    assert isinstance(v, bytes)
    try:
        return v.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise WireError(f"field {field}: not UTF-8") from exc


def message(msg: Fields, field: int) -> Fields:
    """A nested message. Written more than once, the parts merge; protobuf defines
    that merge as parsing the concatenated bytes, which is what this does."""
    parts = _values(msg, field, LEN)
    return decode(b"".join(p for p in parts if isinstance(p, bytes)))


def messages(msg: Fields, field: int) -> list[Fields]:
    """A repeated message field, in wire order."""
    return [decode(p) for p in _values(msg, field, LEN) if isinstance(p, bytes)]
