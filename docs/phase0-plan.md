# Phase 0 (feasibility) plan — EchoTrace

## Context
Design draft v0.2 (§12) gates everything on Phase 0: before the codebook is frozen (`prereg-v1`) we must know
how much 2006–2016 content is still reachable. Postgres/PWA are deferred until these numbers exist (§7.1).
Output: `docs/coverage.md` with measured numbers and a go/no-go per H1–H5, the H2 answerability threshold
proposal, and the term-per-year table (§5.4).

Main unknown: what anonymous Tieba access returns today (thread-list depth, old-thread pages, in-forum search,
captcha/refusal behaviour). So the plan has a **reconnaissance stop** (Batch B) before the probes are designed in
detail. Each batch = code + tests + docs + one commit on `dev`, then "good point to compact".

## Assumptions (stated, not asked)
- Fanchive *code* is reused (MIT, same author); no Fanchive *data or pack values* (e.g. 厉娜's Baidu `uk`) are copied.
- Package lives at `backend/src/echotrace/` (Fanchive's src layout; §7.2 updated to match). uv project-local venv, no global installs.
- Anonymous public pages only (Q4 default), ≥ 3 s between requests, no captcha/login bypass. A refusal stops the run (Fanchive `Refused`/`FetchError` semantics).
- 超级女声吧 is measured in Phase 0 (list pages only) so Q3 can be decided from numbers.
- Raw responses stay in gitignored `data/raw/`; committed test fixtures are trimmed and have user names/ids replaced with placeholders (§10.2).
- Every number in `coverage.md` is labelled **measured** (run id + manifest SHA-256) or **estimate** (method named).

## Batch A — scaffold + port Fanchive's fetch layer
Port, renaming `fanchive`→`echotrace`, with their tests:
- `D:/fanchive/backend/src/fanchive/fetch/limiter.py` (3 s floor)
- `.../fetch/http.py` (retry/backoff, NotFound, FetchError, no cookies, fixed UA). UA becomes `echotrace/<ver> (non-commercial research crawler)` — no public repo URL exists yet.
- `.../fetch/store.py` + `.../fetch/context.py` (raw store, `manifest.jsonl`, record-and-replay resume)
- `.../sources/base.py` (RawItem, ParseError, Refused, registry) — only what the above need.
- `backend/pyproject.toml`: httpx, bs4, lxml, pydantic, pyyaml, opencc; dev: pytest, hypothesis, ruff, mypy. No SQLAlchemy/Alembic/FastAPI.
- Tests from `D:/fanchive/backend/tests/unit/test_fetch.py`, `test_raw_store.py` (MockTransport, no network). Mutation-verify each ported guard (break → RED → restore).
- Docs: `docs/TECH_NOTES.md` (new: record-and-replay raw store; rate-limit floor), design §7.1/§7.2 updated, CLAUDE.md conventions (how to run tests).

## Batch B — reconnaissance spike (≈ 30 requests total), then STOP for review
`scripts/spike/tieba_recon.py` (pattern: Fanchive `scripts/spike/`), through the ported Fetcher + RawRun:
- per forum (许飞吧, 厉娜吧, 飞雪王道吧, 06超女吧, 超级女声吧): list page 1, last reachable list page, displayed thread/post totals, `tab=good` page 1;
- 2–3 thread pages by tid (one recent, one old from the list tail): is the first-floor date present, are 楼中楼 inline or a separate call;
- in-forum search for one term, time-sorted: anonymous? dates shown? page cap?
- Wayback CDX: snapshot counts per year for each forum's list URL;
- one anonymous m.weibo.cn request for a 许飞 post's comments: login wall or not.
Findings → `docs/SOURCES.md` (endpoint, what it returns, date field, limits, refusal signal), committed.
**Stop here** and review with Yuhan; Batch C's details depend on it.

**Outcome (2026-12-10).** It used 16 live requests, ended early, and the findings are in `docs/SOURCES.md`.
- The Tieba web (`/f`, `/p`) returns HTTP 403 with a 百度安全验证 JS challenge.
- robots.txt disallows `/f/search` for every crawler it names, so it was not requested.
- m.weibo.cn redirects to the Sina Visitor System.
- The Wayback Machine has only sparse page-1 snapshots and no thread pages.

So nothing on the per-forum list was measured beyond what the Wayback snapshots show. Batch C waits on
decisions D1–D3 in `docs/SOURCES.md`.

## Batch C — probes (outline; finalised after B)
Each probe = `iter_raw()` adapter + pure parser tested on trimmed fixtures + a summary script writing a table.
1. **Tieba reachability**: full thread-list walk per forum → tids; stratified sample of threads by tid range → creation year; reachable-per-year vs displayed totals → coverage per (forum, year). Sets the H2 threshold proposal.
2. **Term per year** (§5.4): in-forum time-sorted search per (forum, narrative/`source_2012` term), page-capped; histogram by year; capped cells marked "≥ n".
3. **Wayback**: CDX per year for list URLs; availability check for the sampled early tids.
4. **Weibo depth**: comment pages reachable per sampled 许飞 post (only if B shows anonymous access; else recorded as blocked).
5. **L4 input**: posts-per-author distribution in the sampled threads (author ids HMAC-hashed with a local salt from env, never stored raw in outputs).

## Batch D — write-up
`docs/coverage.md` (venue × year table, term-per-year table, Wayback, Weibo, author distribution, go/no-go per H1–H5,
proposed H2 threshold); design-draft §3/§5.4/§6.2/§12/§14 updated; decision-log rows for anything Yuhan decides;
CLAUDE.md handoff block. Baidu-mirror port for 厉娜 (H5) is **not** in Phase 0: its feasibility is already known
(2018-12-07 onward); it moves to Phase 2 and needs a fresh `browser_tab_url` from Yuhan's phone browser.

## Verification
- `uv run pytest`, `uv run ruff check`, `uv run mypy --strict` in `backend/`, all green, after each batch; every new test seen RED once.
- No test touches the network (MockTransport); live runs are separate, deliberate commands.
- `git ls-files --eol | grep crlf` empty; `git status` shows nothing under `data/`.
- Live crawls (B, C) are run only after this plan is approved; each run's manifest SHA-256 goes next to its numbers.
