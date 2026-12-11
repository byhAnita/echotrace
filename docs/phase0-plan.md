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

So nothing on the per-forum list was measured beyond what the Wayback snapshots show. Batch C waited on
decisions D1–D3 in `docs/SOURCES.md`.

**Decisions and D1 probe (2026-12-10).** Yuhan chose D1 (a) the Tieba app API, D2 (c) no Weibo in Phase 0,
and D3 term counts from thread text (design-draft 10.1, 16). The app-API probe (1 robots.txt request + 5
requests, 0 refusals; `docs/SOURCES.md`) found:
- The thread list answers anonymously with `create_time`, but sorted by creation it reaches back only to
  2016-03 (1,614 threads in 许飞吧).
- Old threads open by id with dated posts (a 2006 thread, and 1 of 2 sampled 2012 threads; the other
  returned "may have been deleted").
For it, `Fetcher.post` and `CrawlContext.post` were added; the replay key of a POST is the url plus the body's SHA-256.

## Batch C — probes (finalised 2026-12-10; budgets approved by Yuhan the same day; all steps run)
Each probe = adapter + pure parser tested on trimmed fixtures + a summary script writing a table. All Tieba
requests go to the app API (`frs/page`, `pb/page`) through `CrawlContext.post`; raw responses are saved
before parsing. A refusal or an unexpected error code stops the run.

0. **Wire decoder as package code.** The spike's protobuf decoder (`decode`, field numbers from aiotieba
   4.9.0's descriptors) moves to `echotrace/sources/tieba/`. Tests are differential: the same bytes are
   parsed by our decoder and by the `protobuf` library (dev dependency only) from a descriptor built in
   the test, and must agree. Hypothesis generates the messages.
   **Done 2026-12-10:** `sources/tieba/wire.py` and `app_api.py`, 14 tests in `test_tieba_wire.py`;
   19 mutations all RED; the 5 saved probe responses parse (docs/TECH_NOTES.md).
1. **Sampling frame from Wayback (H2 threshold).** Fetch every archived snapshot of each forum's list page
   (CDX counts from Batch B: 许飞吧 46 + 5, 厉娜吧 21, 超级女声吧 27, so about 100 requests to
   web.archive.org at 3 s or more apart). Parse (snapshot date, tid, title, reply count). The frame is the set of tids,
   grouped by snapshot year.
   **Done 2026-12-10:** 85 snapshots fetched (0 refused), all parse; frame of 3,342 threads
   (`wayback_frame.py`, `list_html.py`, `frame.py`; numbers in `docs/SOURCES.md`).
2. **Survival by id.** Per (forum, snapshot year), open up to **40 tids** (all if fewer, else a seeded
   random sample) with `pb/page` page 1 (up to 30 floors). Record: opened (with `create_time`), "may
   have been deleted" (error 4), or other (stop). Survival per (forum, year) is the measured reachability
   that proposes the H2 threshold. Survival is also reported by creation year: an opened thread has
   its own; a gone thread's is bounded by the opened threads with the nearest ids (`tid_dates.py`,
   docs/TECH_NOTES.md), and goes to `uncertain` when the bounds span two years. **Cap: 1,200 `pb/page` requests** (about 60 minutes at 3 s).
   **As run:** 35 a cell, not 40, because 40 gives 1,343 > 1,200 (1,187 threads in 36 cells). Gone =
   errorno 4 or 350008 (the second was found by the run, which stopped on it as designed; `scripts/phase0/survival.py`).
3. **List depth, 2016 onward.** Walk the creation-sorted list of each forum to the end (`rn` 100, so about 17
   pages for 许飞吧), plus page 1 of the `is_good` (精品) list and the last page of the reply-sorted list,
   to see whether either reaches before 2016. **Cap: 80 `frs/page` requests.** Comparing the list with
   step 2's 2016–2024 survivors answers whether the 2016 floor is a cap or deletions.
   **Done 2026-12-10 (67 requests):** a cap. 157 + 181 pre-2016 survivors open by id, 0 of them listed; 124/125
   and 113/115 of the 2016+ survivors listed. Deep reply-sorted pages repeat page 1 (`docs/SOURCES.md`).
4. **Term per year (D3).** Count each 5.4 term per year in the text of the floors fetched in step 2 (post
   time, not thread time), with posts per year as the denominator. Caveat in the table: first page of
   each thread only (floors 1–30), so late replies are under-counted.
   **Built:** seed lexicon in `packs/lexicon.yaml` (design-draft 5.4); matching folds both sides with the
   normaliser ported from Fanchive (Traditional to Simplified, width, case); Latin aliases (`xf`, `ln`) match
   only as whole words. A post's year is its own time in China time (UTC+8). `scripts/phase0/thread_text.py`.
5. **L4 input.** Posts-per-author distribution over step 2's floors. Author ids are HMAC-hashed with a
   salt from the environment, and raw ids never appear in outputs.
   **As built:** only the distribution is written (authors per posts-by-one-author bucket, top-10 and top-1%
   shares), so no id, hashed or raw, leaves memory and no salt is needed in Phase 0.
6. **Weibo.** No requests (D2); recorded as blocked in `coverage.md`.
7. **飞雪王道吧, the CP forum of 许飞 and 厉娜** (added by Yuhan, 2026-12-10, together with the request to
   continue). Wayback has no snapshot of it (Batch B), so there is no frame and no survival rate; what the
   app API serves today is measured instead. `scripts/phase0/feixue.py`:
   - `list`: page 1 of the featured list, page 1 of the reply-sorted list, the whole creation-sorted list, and then
     the whole featured list if it still fits (the only list that reaches before 2016, step 3)
     (`rn` 100). Cap: 40 `frs/page` requests.
   - `threads`: page 1 (floors 1-30) of every thread the list run found, or, if there are more than the cap, a
     seeded sample per creation year. Cap: 360 `pb/page` requests.
   - `summary`, offline: threads per creation year, and the step 4/5 term and author tables over this forum's
     text (`thread_text.py --source feixue_threads` or `feixueba_threads`), written to separate CSVs.
   A CP forum is where the duo is discussed, so it is the first test of whether the narrative terms occur at all
   outside list-page threads of the singers' own forums.
   **As run:** 飞雪王道吧 is abandoned (2 threads served; its pinned thread sends readers to 飞雪吧), so 飞雪吧 was
   added with the same caps (`--forum feixueba`). 飞雪王道吧: 3 + 2 requests; 飞雪吧: 34 + 357; 0 refusals. Results:
   `docs/SOURCES.md`, "Step 7". Open: floors after page 1 and 楼中楼 are not fetched (same section).
8. **Later pages and floor comments** (approved by Yuhan, 2026-12-10, "approve with your current plan"; the full
   crawl is P2 in `docs/PROPOSALS.md`). `scripts/phase0/deep.py`, over the opened threads of step 2 (`survival`)
   and of step 7 (`feixueba_threads`):
   - `probe`: page 1 of the comments of the 10 step-2 floors with the most comments, through
     `c/f/pb/floor` (cmd 302002, aiotieba's `get_comments`), with no login, like the other calls. If any answer is
     a login demand or a refusal, the run stops and no comment is fetched; a login is a red line.
   - `pages`: pages 2 to 10 of every thread; for a thread with more than 10 pages, also its last page and 5 pages
     spread evenly between 11 and the last (seeded positions are not needed: even spacing is fixed). Cap: 2,200
     `pb/page` requests (1,602 for step 2, 579 for 飞雪吧, calculated from the reported `total_page`).
   - `comments`: every comment page of every fetched floor whose `sub_post_number` is not 0, in thread order.
     Cap: 3,000 `pb/floor` requests; the page-1 floors alone need about 564 at 10 comments a page (an estimate:
     the page size is read from the probe). Over the cap, the run stops and the rest is reported, not fetched.
   - Text: `thread_text.py` counts floors and comments together, and reports them separately.
   **As run:** probe 10, pages 2,111, comments 1,612 requests; 0 refusals; floor comments open with no login.
   Results: `docs/SOURCES.md`, "Step 8". The narrative terms stay near absent with 4.6 times the text.

Gaps that stay open: 2013–2015 has no Wayback snapshots, so no frame (unless step 3 finds older list
pages); 06超女吧 and 飞雪王道吧 have no snapshots (names unverified); 楼中楼 (replies inside a floor) are
not fetched (aiotieba sends a login for them).

## Batch D — write-up
Since 2026-12-11 a second session runs the full crawl of the sampled threads (`docs/crawl-all-plan.md`). While it runs, this session makes no requests: Batch D searches titles already held, writes the tier-1 queue, and freezes the term list and the comparison before the crawl results arrive.
**Step 1 done 2026-12-11:** lexicon 0.2.0 (adds `hostility`, `identity_slur`, `events`) and the measures M1-M6 are frozen in `docs/coverage.md`, "Pre-registered before the crawl-all results".
**Step 2 done 2026-12-11:** title search, 0 requests: 113 threads queued in `data/crawl_queue/tier1.txt` (98 without hostile-only matches); counts in `docs/coverage.md`. **Approved by Yuhan 2026-12-11: the full queue, cap 600 requests** (approval line written into `tier1.txt`).
**Step 4 done 2026-12-11:** `docs/coverage.md` written from the Batch C data (`scripts/phase0/coverage_tables.py`, 0 requests): survival and text per forum and period, term per year, Wayback, Weibo, authors, the H2 threshold and L4 N proposals, and a provisional go/no-go per H1–H5. M1–M6 are added when the crawl ends.

`docs/coverage.md` (venue × year table, term-per-year table, Wayback, Weibo, author distribution, go/no-go per H1–H5,
proposed H2 threshold); design-draft §3/§5.4/§6.2/§12/§14 updated; decision-log rows for anything Yuhan decides;
CLAUDE.md handoff block. Baidu-mirror port for 厉娜 (H5) is **not** in Phase 0: its feasibility is already known
(2018-12-07 onward); it moves to Phase 2 and needs a fresh `browser_tab_url` from Yuhan's phone browser.

## Verification
- `uv run pytest`, `uv run ruff check`, `uv run mypy --strict` in `backend/`, all green, after each batch; every new test seen RED once.
- No test touches the network (MockTransport); live runs are separate, deliberate commands.
- `git ls-files --eol | grep crlf` empty; `git status` shows nothing under `data/`.
- Live crawls (B, C) are run only after this plan is approved; each run's manifest SHA-256 goes next to its numbers.
