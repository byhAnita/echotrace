# Crawl-all plan (P2, approved 2026-12-11)

Read every page and every floor comment (楼中楼) of the threads Phase 0 already sampled, so that coverage can say
"read in full", not "sampled". This file is the brief for a **second Claude Code session** that runs the crawl
while the main session writes Batch D. The paste-in instruction for that session is at the end.

## Why
Step 8 left 74 of step 2's 775 threads partly unread, and the hostile terms stay near absent in what was read
(`docs/SOURCES.md`, step 8). A sample cannot show absence. A complete read of a defined set of threads can.
Batch D searches thread titles for the terms (0 requests). This crawl is the second, complete track.

## Decisions (Yuhan, 2026-12-11)
- Scope: tiers 1 to 3 below. Tier 4 (listed threads never sampled) is out.
- Approval: once per tier, each with a request cap. Tiers 2 and 3 are approved by the paste-in instruction.
  Tier 1 is approved later in the main session, when its thread list exists.
- The crawl runs unattended in a Claude Code session, as long-running background chunks. The PC stays on.
  Yuhan may be asleep or away, so the session does not wait for her between chunks.
- Two sessions run at the same time. This is a deliberate exception to "one agent at a time"
  (global `CLAUDE.md`), made safe by the rules under "Running two sessions".

## Tiers
Each tier is a complete set, so finishing one gives a clean claim ("100% of X read") even if the next never runs.

| Tier | Threads | Estimate (calculated, not measured) | Cap (requests) |
| --- | --- | --- | --- |
| 2 | step 2's 775 threads (`survival`) and step 7's 357 飞雪吧 threads (`feixueba_threads`), all pages and all floor comments, except the two giant threads | ~39,000 pages + ~20,000 comment pages, ~49 h | 70,000 |
| 3 | the two giant threads in step 2 (12,890 and 12,429 pages), all pages and comments | ~25,300 pages + ~13,000 comment pages, ~32 h | 45,000 |
| 1 | threads whose title matches a narrative term, found offline by Batch D | unknown until Batch D | set at approval |

Sources of the estimates: page counts from the `total_page` the API reported (P2 in `docs/PROPOSALS.md`); comment
pages from step 8's ratio, 1,612 comment requests for about 3,200 pages read (about 0.5 per page). The C1 dry run
replaces both with exact page counts; comment pages stay unknown until the pages are read.

Order: tier 2, then tier 3. When a tier-1 queue file with an approval line appears (see "Tier 1 handoff"), it
goes next, ahead of whatever remains.

## Running two sessions
1. **One process talks to Baidu.** The 3 s floor is per process: two crawlers would double the rate. The crawl
   session is the only one that makes requests until the crawl ends. The main session stays offline.
2. **Separate checkouts.** The crawl session works in a git worktree `D:/EchoTrace-crawl` on branch
   `feat/crawl-all`, made from `dev`. It edits only:
   - `scripts/phase0/crawl_all.py` and its tests in `backend/tests/unit/`;
   - any new pure helper in `backend/src/echotrace/sources/tieba/` (new functions only, no change to existing ones);
   - `docs/crawl-all.md` (results, approvals, chunk log) and its own handoff block at the top of that file.
   It never edits `CLAUDE.md`, `docs/SOURCES.md`, `docs/coverage.md` or `docs/phase0-plan.md`. The main session
   owns those, and merges `feat/crawl-all` into `dev` locally when the crawl ends.
3. **One data folder.** The worktree's own `data/` is empty, so `crawl_all.py` takes `--data` (default
   `D:/EchoTrace/data`) and writes its runs there, under new run keys `crawlall_t1`, `crawlall_t2`, `crawlall_t3`.
   It never writes into an existing run.
4. **No push.** The crawl session commits on `feat/crawl-all` only. Pushing and merging need Yuhan.

## Not fetching anything twice
- **Have-index.** Before every chunk, build the set of what is already held, from the `file` field of every
  `manifest.jsonl` under `data/raw/tieba_app/`, finished runs and unfinished ones alike:
  `pb_<tid>_pn<n>.bin` gives (tid, page), and `floor_<tid>_<pid>_pn<n>.bin` gives (tid, floor, page). All `pb/page`
  requests so far used rn 30 (`deep.py`, `feixue.py`), so a held page n is the same page the crawl would fetch.
- **Work list** = all pages 1..`total_page` of each tier thread, minus held pages; then, for every floor with
  comments, comment pages 1.. until a page holds fewer than 30, minus held ones. `total_page` comes from the
  thread's held page 1. Floor comments can only be listed once the floor's page is read, so each chunk does
  pages first and then the comments of the floors it has read.
- **Resume.** A chunk killed half-way loses at most the request in flight: its manifest lines are already written,
  so the next chunk's have-index skips them. There is no separate resume logic to get wrong.
- Write the index and the work list as pure functions (file names in, sets out), with unit tests, mutation-verified.

## Batches and stops
A "stop" means: commit, write the handoff block in `docs/crawl-all.md`, then go on, or wait if the step says so.

- **C1: build (0 requests).** `crawl_all.py` with commands:
  - `plan --tier N`: prints per-tier counts (threads, held pages, missing pages, held comment pages) and makes 0 requests;
  - `run --tier N --cap K`: fetches at most K requests;
  - `finish`;
  - `summary`: at most 30 lines.

  It reuses `deep.py`'s fetch and stop logic: errorno 4 and 350008 count as gone, and anything else stops the
  run, written to `refused.jsonl`. Add tests and ruff/mypy, and run the dry `plan` for tiers 2 and 3. Record the
  exact page counts in `docs/crawl-all.md`. If the dry run puts a tier over its cap, stop and wait for Yuhan.
  Otherwise commit and go on.
- **C2: pilot, 200 requests in tier 2.** Check for 0 refusals, about 3 s per request, files written, and that a
  second `plan` shows the 200 as held. Commit, then go on.
- **C3: first real chunk, 4,000 requests (about 3.5 h).** Run it as a background command. Check it the same way, then commit.
- **C4 onward: chunks of 15,000 requests (about 12.5 h)**, until the tier is done or its cap is used up.
  Then go to the next tier.
- **End.** Run `summary` and the final `plan` (0 missing, or the reason for anything left). Finish `docs/crawl-all.md`, commit, and
  tell Yuhan the crawl is done and `feat/crawl-all` is ready for the main session to merge.

### Keeping the session small, so it can run for days
- Start each chunk with the Bash tool's `run_in_background: true`. The harness wakes the session when the
  process exits. Don't poll, and don't sleep in loops.
- Between chunks, read only the `summary` output (at most 30 lines). Never print a log, a manifest or a raw file
  into the conversation. With 5 to 8 chunks, the conversation stays small.
- **Order at each chunk end:** first update `docs/crawl-all.md` and commit, then start the next chunk, then say
  "good point to compact". Compacting (by Yuhan, or automatic) never loses anything, because the file was
  written first, and the next chunk keeps running in the background.
- If the background process dies without a summary (the session was closed, or the PC restarted), run `plan`
  to see what is held and start the next chunk. The have-index makes this safe.
- Unverified: whether a background command survives 12 h or more in this harness. C3 is short for this reason.
  If a 15,000-request chunk is killed early, go back to 4,000-request chunks and note it in `docs/crawl-all.md`.

### Stop and wait for Yuhan (do not retry)
- Any refusal: a captcha, an HTTP 403, an errorno other than 4 or 350008, or a run that stops itself.
- A tier's cap is reached with pages still missing.
- Tests fail, or the have-index disagrees with the files on disk.
- Anything that needs a login, a new endpoint, a new User-Agent, or `/f/search` (all off-limits).

## Tier 1 handoff
The main session writes `D:/EchoTrace/data/crawl_queue/tier1.txt`: one thread id per line, plus a first line
`# approved <date> cap <K>`. Between chunks, the crawl session checks for that file. If it is present and has an
approval line, tier 1 runs next under its own cap. If there is no approval line, the session ignores the file.

## Results
Live numbers, approvals and the chunk log go in `docs/crawl-all.md` (run id, requests, manifest SHA-256 for each
chunk). After the merge, the main session moves the headline numbers into `docs/SOURCES.md` and `docs/coverage.md`.

## Paste-in instruction for the crawl session
Start a new Claude Code session in `D:/EchoTrace` and paste:

```text
You are the crawl session for EchoTrace. Read, in order: ~/.claude/CLAUDE.md, D:/EchoTrace/CLAUDE.md,
D:/EchoTrace/docs/crawl-all-plan.md. The plan file is your brief; follow it exactly.

Approval (Yuhan, 2026-12-11): I approve live crawling of tier 2 with a cap of 70,000 requests and tier 3 with
a cap of 45,000 requests, as defined in docs/crawl-all-plan.md. Tier 1 is NOT approved here; it is approved
only by an approval line in data/crawl_queue/tier1.txt. I also approve creating the git worktree
D:/EchoTrace-crawl on a new branch feat/crawl-all from dev. Pushing, merging and any other red line still
need me.

Another Claude session works in D:/EchoTrace on dev at the same time. Do not edit files in D:/EchoTrace
(except writing new runs under D:/EchoTrace/data/raw via --data), and do not touch its git state beyond
the one `git worktree add`. Work inside D:/EchoTrace-crawl; run `uv sync` in its backend/ first.

I may be asleep or away. Keep the crawl running between chunks without waiting for me, write
docs/crawl-all.md and commit before every chunk, and stop only for the conditions in the plan's
"Stop and wait for Yuhan" list. Start with C1.
```
