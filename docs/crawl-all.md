# Crawl-all: results, approvals, chunk log

Brief: `docs/crawl-all-plan.md`. Script: `scripts/phase0/crawl_all.py`; pure helpers:
`backend/src/echotrace/sources/tieba/crawl_index.py`.

## Pick up here — 2026-12-11 (crawl session)
- Written by Claude Code (crawl session), worktree `D:/EchoTrace-crawl`, branch `feat/crawl-all` (from `dev` at
  0d4610d). Nothing pushed; pushing and merging need Yuhan.
- State: C1, C2, C3 done (tier 2: 4,200 requests used, 0 refusals). Tier 1 was approved in its file (cap 600), so it
  runs next as chunk T1 (background, log `D:/EchoTrace-crawl/data/logs/t1.log`, gitignored).
- Next command when T1 ends (from `D:/EchoTrace-crawl/backend`): `finish --tier 1`, `plan --tier 1`, `summary`, log it
  here, commit. If T1 exits 4 (cap 600 reached with pages left), stop and wait for Yuhan. Otherwise C4:
  `uv run python -I ../scripts/phase0/crawl_all.py run --tier 2 --cap 15000`.
- If a background chunk died without a summary: run `plan --tier N` and start the next chunk; the have-index skips
  what is held. An unfinished `crawlall_tN` run is resumed by the next `run`.

## Approvals
- 2026-12-11, Yuhan (paste-in instruction): tier 2, cap 70,000 requests; tier 3, cap 45,000 requests; the worktree.
- Tier 1: approved only by the first line of `D:/EchoTrace/data/crawl_queue/tier1.txt`. Seen after C3: the line
  `# approved 2026-12-11 cap 600`, 113 thread ids (written on `dev`, commit 77bfda5 "tier 1 approved, full queue,
  cap 600"). Dry plan: 113 threads, page 1 missing for all 113, so the page total is unknown until page 1 is read.

## C1: dry plan (0 requests, 2026-12-11)
Measured from the held files (`plan --tier 2`, `plan --tier 3`):

| | Tier 2 | Tier 3 |
| --- | --- | --- |
| Threads | 1,130 (775 + 357 - 2 giants) | 2: 159646669 (12,890 pages), 720545719 (12,429 pages) |
| Gone (held page answered errorno 4/350008) | 0 | 0 |
| Pages in total (page 1's `total_page`) | 41,120 | 25,319 |
| Pages held | 3,211 | 32 |
| **Pages missing** | **37,909** | **25,287** |
| Floors with comments, in held pages | 1,611 | 0 |
| Comment pages held | 1,612 | 0 |
| Floors with comment pages pending | 0 | 0 |
| Cap | 70,000 | 45,000 |

Comment pages beyond these are unknown until the pages are read. At step 8's ratio (about 0.5 comment page per page,
an estimate, not a measurement) tier 2 needs about 37,909 + 19,000 = 57,000 requests and tier 3 about 25,287 + 12,700
= 38,000. Both are under their caps, so the plan goes on.

Definitions used by the script:
- Tier 2 and 3 threads are the opened threads of the finished `survival` and `feixueba_threads` runs (page 1 parsed;
  gone ones dropped). The giants are the two largest `total_page` in `survival`, derived, not hard-coded.
- A thread's page count is frozen at page 1's `total_page` as held (fetched 2026-12-10). Floors posted later, beyond
  that page, are out of scope.
- A floor's comment pages are walked from page 1; a page follows when `total_page > pn` or the page is full (30).
- The have-index reads every manifest under `data/raw/tieba_app/` and checks that each listed file is on disk
  (0 absent at C1). A held page that answers "gone" marks the thread gone.
- `run` stops at the chunk cap, or at the tier cap (exit 4), or on any refusal (exit 3, `refused.jsonl`).

Verified at C1: `uv run pytest` 135 passed; ruff check and format; `mypy` (package) and `mypy --strict` on the script;
the 8 new tests in `tests/unit/test_crawl_index.py` mutation-verified (10 mutants, all red). `plan --tier 2` takes
about 30 s (it parses every held page).
Not verified: the `run` loop against the live API (C2 does that); whether a background command survives 12 h.

## C2: pilot (2026-12-11)
200 requests, 0 refusals, 200 pages opened, 0 gone. Spacing of `fetched_at` (taken after each response): median
3.007 s, min 2.395 s, max 3.242 s, 597 s for 200. The minimum under 3 s is not a breach: `RateLimiter` spaces request
*starts* (`_last_start`), and a slow response followed by a fast one brings the next stamp closer. A second
`plan --tier 2` shows the 200 as held (pages held 3,211 -> 3,411, missing 37,909 -> 37,709), 0 files absent.

## C3: first real chunk (2026-12-11)
4,000 requests, 0 refusals, 0 not found, exit 0, 4,000 files on disk, no `refused.jsonl`. Spacing of `fetched_at`:
median 3.003 s, mean 3.003 s (12,009 s for 3,999 gaps), min 2.002 s, max 3.994 s; 14 gaps under 2.5 s, none over 10 s.
The short gaps have the same cause as in C2 (stamps are taken after the response; the limiter spaces starts), and the
mean shows the 3 s floor held over the run. `plan --tier 2` after: pages held 7,411, missing 33,709; floors with
comments 1,617, of which 6 have comment pages pending; 0 files absent.

## Chunk log
| Chunk | Tier | Run id | Requests | Refusals | Manifest SHA-256 | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| C2 | 2 | 20261211T035225Z | 200 | 0 | 84431b01360017ee6c8e385fbe442a62bd594b107efd5ef71be011fe299c196a | 200 pages |
| C3 | 2 | 20261211T040259Z | 4,000 | 0 | 5980b4d46fb03d58dd85913fcc290cdfe492bcb378a29f9d9671ee82607d7ac7 | 4,000 pages |
