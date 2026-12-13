# Crawl-all: results, approvals, chunk log

Brief: `docs/crawl-all-plan.md`. Script: `scripts/phase0/crawl_all.py`; pure helpers:
`backend/src/echotrace/sources/tieba/crawl_index.py`.

## Pick up here — 2026-12-12 (crawl session)
- Written by Claude Code (crawl session), worktree `D:/EchoTrace-crawl`, branch `feat/crawl-all` (from `dev` at
  0d4610d). Nothing pushed; pushing and merging need Yuhan.
- **Crawl DONE (2026-12-13): tiers 1, 2 and 3 complete; `feat/crawl-all` is ready to merge (Yuhan merges).** The
  automatic retry of errorno 1989002 (Yuhan, 2026-12-12) is described in "Retry of errorno 1989002" below.
- Tier 1 DONE (471 of 600). Tier 2 DONE after C11: 39,509 of 70,000 used (11 runs, 2 refusals, 1 retried); `plan`:
  41,120 of 41,120 pages, 3,208 floors with comments, 0 pending, 0 manifest files absent. Tier 3 before C12: 32 of
  25,319 pages held, 25,287 missing (giants 159646669 with 12,890 pages and 720545719 with 12,429), cap 45,000. Tier 3 DONE after C18: 25,289 of 45,000 used (9 runs, 2 refusals retried once each); `plan`: 25,319 of
  25,319 pages, 0 missing, 0 manifest files absent, 0 floors with comments (checked 2026-12-13 with one `pb/floor` request: none, see C18).
- Fix (2026-12-12): `have_index` leaves out a held pb/floor file whose stored body is an errorno other than
  4/350008 (`is_refused` in `crawl_all.py`, `index_usable` in `crawl_index.py`), so the page is fetched again and
  a later good copy counts. Test `test_a_refused_body_is_not_held_and_a_later_good_copy_counts`, seen RED with the
  filter disabled. `plan` prints the count as "stored refusals". Cost: `plan` reads every pb/floor file twice
  (38.6 s for tier 2 on 2026-12-12).
- Next chunk: `uv run python -I ../scripts/phase0/crawl_all.py run --tier 3 --cap 4000` (from `backend/`), then
  `finish --tier 3` (closes the last run of the chunk; runs closed by a retry are already finished).
- If a background chunk died without a summary: run `plan --tier N` and start the next chunk; the have-index skips
  what is held. An unfinished `crawlall_tN` run is resumed by the next `run`.

## Approvals
- 2026-12-12, Yuhan: errorno 1989002 may be retried every time it appears; the crawler's wait/retry workflow, the
  script change and its tests are hers to approve and she approved them ("all approved").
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

## T1: tier 1 (2026-12-11)
471 requests (cap 600), 0 refusals, exit 0, "TIER DONE". 440 pages opened, 22 comment pages, 9 threads gone
(errorno 4 on page 1; allowed, not a refusal). `plan --tier 1` after: 113 threads, 9 gone, pages missing 0, floors
pending 0, 0 files absent. (`pages_held` 449 counts the 9 gone page-1 answers, so it exceeds `pages_total` 440.)
Spacing: median 3.003 s, min 2.318 s, max 3.379 s, 1,411 s for 471.

## C4: first 15,000 chunk (2026-12-11)
15,000 requests, 0 refusals, 0 not found, exit 0, 15,000 files on disk, no `refused.jsonl`. The 6 pending comment floors
were not reached in this chunk (still 6 after). Spacing of `fetched_at`: median 3.002 s,
mean 3.003 s (45,049 s for 14,999 gaps), min 0.783 s, max 14.332 s; 64 gaps under 2.5 s, 1 over 10 s. A slow
response followed by a fast one gives a short stamp gap, since starts, not stamps, are spaced; the mean shows the 3 s
floor held. `plan --tier 2` after: pages held 22,411 of 41,120, missing 18,709; floors pending 6; 0 files absent.

## C5: stopped on a refusal (2026-12-11)
1,792 requests, exit 3 (refusal), 1,792 files on disk, 1,792 manifest lines, `refused.jsonl` 1 line. The last request,
`pb/page` thread 305556560 page 12 at 21:51:50 UTC (about 1 h 30 min into the run), answered HTTP 200 with errorno
1989002 ("加载数据失败"). The 1,791 requests before it were pages with no error. Spacing of `fetched_at`: median 3.004 s,
mean 3.004 s, min 2.107 s, max 4.038 s; 4 gaps under 2.5 s, 0 over 10 s. `plan --tier 2` crashes on the stored
refused page (see Pick up here); `summary`: tier 2 has 4 runs, 20,992 requests, 1 refusal.

Resolved 2026-12-12. Yuhan: 1989002 may be retried, and the have-index fix is approved. The fix and its test are
in the Pick up block. After the fix, `plan --tier 2` ran (1 stored refusal, 16,918 pages missing) and
`finish --tier 2` closed run `20261211T202209Z` (manifest sha256 in the chunk log). Chunks drop back to 4,000.

## C6: stopped on a refusal again (2026-12-12)
753 requests (run `20261212T013016Z`, 01:30:17 to 02:07:55 UTC, about 38 min), exit 3, 753 manifest lines,
`refused.jsonl` 1 line. All 753 were `pb/page` of thread 305556560: page 12 (the C5 refusal, now a good page),
pages 13 to 765 good, then page 766 answered errorno 1989002 ("加载数据失败"). Spacing of `fetched_at`: median
3.001 s, mean 3.003 s, min 2.289 s, max 3.750 s; 6 gaps under 2.5 s, 0 over 10 s. `summary`: tier 2 has 5 runs,
21,745 requests, 2 refusals. `finish --tier 2` closed the run (sha in the chunk log). Stopped for Yuhan.

## Retry of errorno 1989002 (2026-12-12)
- What: `RETRY_CODES = {1989002}` and `retry_wait(code, failures)` in `crawl_index.py`; `cmd_run` in
  `crawl_all.py` is now a loop around `run_once`. When a request answers 1989002, the run writes the request's file
  name to `retried.jsonl` (not `refused.jsonl`), closes itself (`finished run ...` with its sha in the log) and
  returns; `cmd_run` waits 300 s, 900 s or 2,700 s (1st, 2nd, 3rd failure in a row of the same request) and opens
  a new run with what is left of the chunk cap. The refused body stays on disk; the have-index leaves it out, so the
  next run asks for that page first. A 4th failure in a row of one request stops the crawl (exit 3), as does any
  other errorno. A failure of a different request starts the waits again from 300 s.
- Why a new run and not an in-run retry: a run cannot hold two files of one name, and only `pb_<tid>_pn<n>.bin`
  names are indexed, so a second copy under another name would never count.
- `summary` now prints "N retried" next to the refusals. One chunk may span several runs: each gets a chunk-log row.
- Tests: `test_load_failed_is_retried_after_growing_waits_then_stops`, `test_other_errornos_are_never_retried`
  (`test_crawl_index.py`) and four tests of the loop in `test_crawl_all_retry.py` (script loaded by path,
  `run_once` and `time.sleep` faked). Seen RED under 7 mutations: flat waits, no retry bound, any errorno retried,
  no reset for another request, chunk cap not carried over, cap check removed, never stopping. Not covered by a
  test: the `except app_api.ApiError` branch of `run_once` itself (it needs the network); checked by reading.
- Full suite 142 passed; ruff, ruff format, mypy (package) clean. `mypy` on the script alone shows the same 8
  import-untyped errors as at HEAD.

## C7: first chunk with the retry (2026-12-12)
4,000 requests in two runs, exit 0. Run `20261212T024108Z`: 257 requests, 256 good pages, then pb 305556560 pn1023
answered errorno 1989002; the run wrote `retried.jsonl` and closed itself. After the 300 s wait, run
`20261212T025940Z`: 3,743 requests, 3,743 good pages (pn1023 among them), 0 not found. `summary`: tier 2 has
7 runs, 25,745 requests, 2 refusals, 1 retried. Left: 12,167 pages, 8 floors with comments pending.

## C8 (2026-12-12)
4,000 requests in one run (`20261212T060935Z`), exit 0: 4,000 good pages, 0 not found, no retry. `summary`:
tier 2 has 8 runs, 29,745 requests, 2 refusals, 1 retried. Left: 8,167 pages, 22 floors with comments pending.

## C9 (2026-12-12)
4,000 requests in one run (`20261212T093129Z`), exit 0: 4,000 good pages, 0 not found, no retry. `summary`:
tier 2 has 9 runs, 33,745 requests, 2 refusals, 1 retried. Left: 4,167 pages, 73 floors with comments pending.

## C10 (2026-12-12)
4,000 requests in one run (`20261212T125343Z`), exit 0: 4,000 good pages, 0 not found, no retry. `summary`:
tier 2 has 10 runs, 37,745 requests, 2 refusals, 1 retried. Left: 167 pages, 1,054 floors with comments pending
(the pages fetched in C10 revealed the floors).

## C11: tier 2 done (2026-12-12)
1,764 requests in one run (`20261212T162036Z`), exit 0, TIER DONE: 167 pages and 1,597 comment pages, 0 not found,
no retry. `plan --tier 2` agrees with the files on disk: 41,120 pages held, 0 missing, 3,208 floors with comments,
0 pending, 0 manifest files absent, 3 stored refusals (fetched again; good copies held). Tier 2 total: 39,509 of
70,000.

## C12: tier 3 starts (2026-12-12)
4,000 requests in one run (`20261212T175202Z`), exit 0: 4,000 good pages, 0 not found, no retry. Left: 21,287
pages, 0 floors with comments pending (no floor in these 4,000 pages reported comments).

## C13 (2026-12-12)
4,000 requests in one run (`20261212T211337Z`), exit 0: 4,000 good pages, 0 not found, no retry. Left: 17,287
pages. `plan --tier 3`: 8,032 of 25,319 held, 0 manifest files absent, 0 floors with comments.
Open question, not a stop condition: an aggregate count (counts only, no content printed) over the held tier-3
pages parsed 158,090 posts in 8,016 pages of 159646669 and 319 in 16 pages of 720545719; none has a nonzero
`sub_post_number` (field 13), against about 8% of tier-2 pages holding a floor with comments. Either these two
threads have no floor comments, or `pb/page` leaves the field out for them. Not settled; the raw pages are
kept, so comments can be fetched later if a check (e.g. one `pb/floor` call on a tier-3 floor, with Yuhan's
approval) shows they exist.

## C14 (2026-12-13)
4,000 requests in three runs, exit 0. Two errorno 1989002 refusals (pb 159646669 pn 8642 and pn 10768), each
passed on the first retry after 300 s. Left: 13,289 pages; `plan --tier 3`: 12,030 of 25,319 held, 0 manifest
files absent, 5 stored refusals (not held, fetched again), still 0 floors with comments.

## C15 (2026-12-13)
4,000 requests in one run, exit 0, no refusals. Left: 9,289 pages; `plan --tier 3`: 16,030 of
25,319 held, 0 manifest files absent, 5 stored refusals, still 0 floors with comments.

## C16 (2026-12-13)
4,000 requests in one run, exit 0, no refusals. Left: 5,289 pages; `plan --tier 3`: 20,030 of
25,319 held, 0 manifest files absent, 5 stored refusals, still 0 floors with comments.

## C17 (2026-12-13)
4,000 requests in one run, exit 0, no refusals. Left: 1,289 pages; `plan --tier 3`: 24,030 of
25,319 held, 0 manifest files absent, 5 stored refusals, still 0 floors with comments.

## C18 (2026-12-13)
1,289 requests in one run, exit 0, no refusals, TIER DONE. Final `plan --tier 3`: 25,319 of 25,319 pages held,
0 missing, page1_missing 0, 0 manifest files absent, 5 stored refusals (superseded by later fetches), 0 floors
with comments. `summary`: tier 1 471 requests; tier 2 11 runs, 39,509 requests; tier 3 9 runs, 25,289 requests.
Floor-comment check (Yuhan approved, 2026-12-13): the two giants span 2007-01-01 to 2007-12-05 (159646669) and
2010-02-26 to 2010-07-13 (720545719), read from the stored pages. One `pb/floor` request on the latest floor
(720545719, pid 8916823836, page 1), run `floorcheck_t3/20261213T171615Z`: no errorno, an empty comment list,
total_page 0. So the 0 is real for that floor, not a missing field 13; with every floor of both threads posted by
mid-2010, no floor comments are expected. Unverified: when Tieba introduced floor comments.

## Chunk log
| Chunk | Tier | Run id | Requests | Refusals | Manifest SHA-256 | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| C2 | 2 | 20261211T035225Z | 200 | 0 | 84431b01360017ee6c8e385fbe442a62bd594b107efd5ef71be011fe299c196a | 200 pages |
| C3 | 2 | 20261211T040259Z | 4,000 | 0 | 5980b4d46fb03d58dd85913fcc290cdfe492bcb378a29f9d9671ee82607d7ac7 | 4,000 pages |
| T1 | 1 | 20261211T072409Z | 471 | 0 | 1c07c92038e28f9ed0960b00152a769f94b45913c403d336e507f4aec79f9068 | 440 pages, 22 comment pages, 9 gone; tier done |
| C4 | 2 | 20261211T074821Z | 15,000 | 0 | 0426d6af4f842f26d3631a93fdf7223e674934141edbf5a235f5cac9c0336a7f | 15,000 pages |
| C5 | 2 | 20261211T202209Z | 1,792 | 1 | 6fd6556a9e88902d5c7e7d29f1555107b7bdcaa21b71a12e7c53c642513b1430 | stopped: errorno 1989002 on pb 305556560 pn12 |
| C6 | 2 | 20261212T013016Z | 753 | 1 | 4f60c4fee7d8f48595eea53ae5c165bcea13089bcd7c5dc0dc333f2274b45a69 | stopped: errorno 1989002 on pb 305556560 pn766 |
| C7 | 2 | 20261212T024108Z | 257 | 0 | ecb8d29ca140dd2195482b3c06fef6de057e7fb6182e0b554029fdce3b4198b1 | 256 pages; 1989002 on pb 305556560 pn1023, retried after 300 s |
| C7 | 2 | 20261212T025940Z | 3,743 | 0 | 6c8af4fc52a27d5e1f05bc2b42f4b921e30b09ec59ca560eed5f8f44681fb025 | 3,743 pages (pn1023 good) |
| C8 | 2 | 20261212T060935Z | 4,000 | 0 | bd3f2558773252fa6fe09fb94725830796ed9dd7d583f23597aeba943a271acf | 4,000 pages |
| C9 | 2 | 20261212T093129Z | 4,000 | 0 | c6b8cd6af5edbe7e2ccc3270c9d2b708eb260dcbdffc766196ecbfd3a0fc2528 | 4,000 pages |
| C10 | 2 | 20261212T125343Z | 4,000 | 0 | 94d50e77d7c08bac359118e2c64ecde21a036b6b5d215d4704626e9f00118060 | 4,000 pages |
| C11 | 2 | 20261212T162036Z | 1,764 | 0 | 5346ee689c23497a06937755e22f7f17762c5bbe0d666145af12a6c4742a592f | 167 pages, 1,597 comment pages; tier done |
| C12 | 3 | 20261212T175202Z | 4,000 | 0 | 13b472618602b975edb4860d486994cb70568db19ff88b05cc811471cd65726d | 4,000 pages |
| C13 | 3 | 20261212T211337Z | 4,000 | 0 | 10383fd15df2394769c173263d7094fdf6de79ccd734026882f8a5ed6efcb249 | 4,000 pages |
| C14 | 3 | 20261213T003733Z | 629 | 0 | 682f8903216c1c8516b33a00cfc5473868434591418b6aa73f4efaad6e1f61a2 | refusal 1989002, retried |
| C14 | 3 | 20261213T011453Z | 2,126 | 0 | ae6ff00381f31645f97fa15f18d3dedc7d7d9a38ff1aad2863022b58179d8c78 | refusal 1989002, retried |
| C14 | 3 | 20261213T031252Z | 1,245 | 0 | 8834f416c23120c52ff9096eed07028171c56295b36f6effbb7a5fbaac5bbeed | 1,245 pages |
| C15 | 3 | 20261213T041724Z | 4,000 | 0 | 343b6d616f435c3b8059dadc7e804653cc8e2d853e2d10d4a8f6f835b548754d | 4,000 pages |
| C16 | 3 | 20261213T074130Z | 4,000 | 0 | d746fcacaa6a5f4931612ca641a20745af3ddf5930f7982c5648fccc104dbbfb | 4,000 pages |
| C17 | 3 | 20261213T110529Z | 4,000 | 0 | e65a47075073eba1257f8f30a967996b5f9dcc9c8607bc8bee3280a60beea544 | 4,000 pages |
| C18 | 3 | 20261213T143008Z | 1,289 | 0 | fe37be874bb4d1be68cea7ce8fc14933b2f22721e4d3ad8973f822fd386a7db4 | 1,289 pages, TIER DONE |
