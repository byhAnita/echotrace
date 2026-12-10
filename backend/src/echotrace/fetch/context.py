"""CrawlContext: what an adapter's iter_raw() gets (design-draft 7.2, 10.1)."""

from __future__ import annotations

import hashlib
import logging
from collections.abc import Callable, Mapping
from dataclasses import replace
from datetime import UTC, datetime

from echotrace.fetch.http import Fetcher, NotFound, Response
from echotrace.fetch.store import RawRun
from echotrace.sources.base import RawItem

log = logging.getLogger(__name__)


def _utc_now() -> datetime:
    return datetime.now(UTC)


class CrawlContext:
    def __init__(
        self, run: RawRun, fetcher: Fetcher, *, now: Callable[[], datetime] = _utc_now
    ) -> None:
        self.run = run
        self.fetcher = fetcher
        self._now = now
        self.counts = {"fetched": 0, "replayed": 0, "not_found": 0}

    def get(
        self, url: str, *, kind: str, name: str, headers: Mapping[str, str] | None = None
    ) -> RawItem:
        """The response for url: from this run's folder if already fetched,
        else fetched (rate-limited, retried, with `headers` added) and saved
        first. Raises NotFound for 404/410, also when replaying one; FetchError
        means stop. A replay is looked up by url alone, so anything that changes
        the response belongs in the url, not only in a header."""
        return self._fetch(url, lambda: self.fetcher.get(url, headers=headers), kind, name)

    def post(
        self,
        url: str,
        *,
        content: bytes,
        kind: str,
        name: str,
        headers: Mapping[str, str] | None = None,
    ) -> RawItem:
        """As get(), for a read API that takes a POST body. One URL can answer
        many different bodies, so the replay key is the url plus a fragment with
        the body's SHA-256 (see post_key). The manifest stores that key as `url`;
        a fragment is never sent to the server."""
        key = post_key(url, content)
        return self._fetch(
            key, lambda: self.fetcher.post(url, content=content, headers=headers), kind, name
        )

    def _fetch(self, key: str, fetch: Callable[[], Response], kind: str, name: str) -> RawItem:
        try:
            stored = self.run.lookup(key)
        except NotFound:
            self.counts["not_found"] += 1
            raise
        if stored is not None:
            self.counts["replayed"] += 1
            return stored
        try:
            response = fetch()
        except NotFound as exc:
            self.run.save_not_found(NotFound(key, exc.status), kind=kind, fetched_at=self._now())
            self.counts["not_found"] += 1
            log.info("404 %s", key)
            raise
        item = self.run.save(
            replace(response, url=key), kind=kind, name=name, fetched_at=self._now()
        )
        self.counts["fetched"] += 1
        log.info("fetched %s -> %s (%d B)", key, name, len(response.body))
        return item


def post_key(url: str, content: bytes) -> str:
    """The replay key of a POST: url#post-sha256=<hex digest of the body>."""
    return f"{url}#post-sha256={hashlib.sha256(content).hexdigest()}"
