"""Wayback Machine snapshots of Tieba list pages: the dated sampling frame (Batch C step 1).

The CDX index (https://github.com/internetarchive/wayback/tree/master/wayback-cdx-server)
lists every capture of a URL as (timestamp, status, original URL). A capture is
fetched raw, without the Wayback toolbar or rewritten links, by adding `id_`
after the timestamp.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from urllib.parse import quote

ARCHIVE = "https://web.archive.org"


@dataclass(frozen=True, order=True)
class Snapshot:
    timestamp: str  # YYYYMMDDhhmmss, UTC
    original: str

    @property
    def year(self) -> int:
        return int(self.timestamp[:4])

    @property
    def raw_url(self) -> str:
        return f"{ARCHIVE}/web/{self.timestamp}id_/{self.original}"


def snapshots(cdx_json: bytes) -> list[Snapshot]:
    """The fetchable captures in a CDX answer (output=json, fl=timestamp,statuscode,original):
    status 200 only (a '-' is a revisit record and a 3xx a redirect, neither a page),
    one per timestamp, oldest first."""
    rows = json.loads(cdx_json)
    if not rows:
        return []
    head = rows[0]
    ts_i, status_i, orig_i = (head.index(k) for k in ("timestamp", "statuscode", "original"))
    seen: dict[str, Snapshot] = {}
    for row in rows[1:]:
        if row[status_i] == "200" and row[ts_i] not in seen:
            seen[row[ts_i]] = Snapshot(row[ts_i], _as_ascii_url(row[orig_i]))
    return sorted(seen.values())


def _as_ascii_url(original: str) -> str:
    """Some captures were indexed with GBK bytes left unescaped and read as Latin-1
    (`kw=\\xd0\\xed...` for kw=%D0%ED...). Put the bytes back and escape them, so the
    request asks for the URL that was captured, not its UTF-8 mojibake."""
    if original.isascii():
        return original
    return quote(original.encode("latin-1"), safe=":/?&=%+.,;~-_")
