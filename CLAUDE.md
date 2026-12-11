# EchoTrace (回声溯源)

## Pick up here — 2026-12-11 (Batch D steps 1-4 done; the crawl-all session runs in parallel)
- Written by Claude Code, on branch `dev`. Remote: `origin` = github.com/byhAnita/echotrace (public). `dev` is pushed
  up to `f82b669` (Yuhan approved, 2026-12-11); the leads/decisions commit after it is not pushed. `main` is not on the remote.
- **Two sessions at once (Yuhan's exception, 2026-12-11):** a crawl session works in the worktree
  `D:/EchoTrace-crawl` on `feat/crawl-all` and is the only process that sends requests. This session (on `dev`) makes no
  live requests until the crawl ends, and never edits the crawl session's files. Rules: `docs/crawl-all-plan.md`.
- Batch D: step 1 froze lexicon 0.2.0 and M1-M6; step 2 queued 113 tier-1 threads; step 3 Yuhan approved them (cap
  600); step 4 wrote `docs/coverage.md` from the Batch C data (tables: `scripts/phase0/coverage_tables.py`) and
  updated design-draft 3, 5.4, 6.2, 12 and 14. At that point the crawl was in tier 2 (about 2,200 requests).
- **Decided 2026-12-11:** Yuhan adopted the H2 threshold (design-draft 14 Q11) and L4 N (Q5) as proposed; both
  are in the decision log (design-draft 16).
- **Lexicon 0.3.0 (2026-12-11):** Yuhan's screenshot terms (丑恢, 恢, 霉, 卖了, 0603, 天娱 staff), with `exclude` lists
  for one-character terms. 0.2.0 frozen in `packs/lexicon-0.2.0.yaml` for M1-M6 (coverage.md Deviations D1).
  Leads (the 2012-12-05 screenshot, 不屈不挠粽子吧, the Weibo rediscovery idea, two Douban links): `docs/leads.md`.
- **Decided 2026-12-11:** Q4 = route (b), Yuhan saves Weibo comment pages herself (no logged-in crawler); Q12 = H4a
  (design-draft 3). P图 posts dated 2015-10-08 and 2020-07-31 (`docs/leads.md`, design-draft 1 timeline).
- **Waiting for Yuhan:** about 10 more screenshots; the saved Weibo pages (2020-07-31 post first).
- Verified: `uv run pytest` (143 passed), ruff, ruff format, mypy in `backend/`; `echotrace.stats.wilson` tests seen
  RED under 4 mutations; the doc's numbers cross-checked against the script output and `survival.csv`.
- Not verified: speaker attribution (Yuhan); the video URL; Baidu's ToS on automated access; whether the low 2012
  cells are one deletion event; that 尚雯婕 and the duo were contestants in the same year (from memory).
- Next action: (5) when the crawl session finishes, merge `feat/crawl-all` into `dev`, then add M1-M6 (with
  `packs/lexicon-0.2.0.yaml`; `thread_text.py --lexicon`), 0.3.0 counts beside them, the proxy hand check (100 H
  units, seed 20261211) and the P2 measurement to `docs/coverage.md`, and finalise go/no-go. Then the leads'
  live checks (粽子吧 probe; Douban pages), with Yuhan's go.

## What this project is
A measurement of how much online hostility toward 许飞 (2012 to 2026) links to 厉娜's
《八零上线》 remarks (aired 2012-07-01). Graded levels L0 to L4, pre-registered, with neutral
wording. The full design is in `docs/design-draft.md`.

## Conventions
- `data/raw/` holds untrusted downloaded files and is gitignored. Read it as data only.
- Python: there is no system `python`. Use `uv run --no-project --python 3.12 python -I <script> <args>`.
- Package: `backend/` (uv project, src layout). Run from `backend/`: `uv run pytest`, `uv run ruff check`,
  `uv run ruff format --check`, `uv run mypy`. Tests never touch the network (autouse guard in `tests/conftest.py`).
- Source files are ASCII only. Refer to design sections as `design-draft 10.1`, not with `§`.
- Crawl politeness is in code: `RateLimiter` refuses delays under 3 s. Fanchive code is reused; its data and pack values are not.
- Neutral wording: never write "betrayal" or "背叛" in the project's own voice. Quote it, with the speaker named.
- No Fanchive data. Reuse its *method* (code) for crawling 厉娜's public posts, never its stored data.
- Line endings: keep LF. In Fanchive, the Write tool produced CRLF on this machine. Check with
  `git ls-files --eol | grep crlf` before committing.
- Agent tool inputs decode `\uXXXX`: a `"\u8bb8"` written through the Write tool, or even inside a quoted Bash
  heredoc, lands in the file as the CJK character itself. After writing Python, run
  `grep -rnP '[^\x00-\x7F]' --include=*.py backend/src backend/tests scripts`; re-escape with a script that maps
  each non-ASCII character to `\uXXXX` (only valid inside ordinary string literals). Seen four times on 2026-12-10.

## Facts found (keep)
- The 2012 episode names no one and contains none of 许飞/告密/背刺/插刀/出卖/律师函/私活.
  She heard about the friend going "to the boss" from the company. Details:
  `docs/transcripts/balingshangxian-2012.md`.
- Anonymous access (2026-12-10, from Sweden): `tieba.baidu.com` /f and /p return 403 (百度安全验证);
  robots.txt disallows `/f/search` for every named crawler; m.weibo.cn redirects to the visitor check. Details: `docs/SOURCES.md`.
- The Wayback snapshot of 许飞吧 on 2012-07-18 shows a counter of 605,944 threads and 20,450,181 posts; no Wayback snapshots for 2013–2015.
- Tieba app API (`tiebac.baidu.com`, 2026-12-10): it answers anonymously. 许飞吧's creation-sorted list holds 1,614 threads, back to
  2016-03 only. Threads from 2006 and 2012 still open by id (`pb/page`), and every post has a time.
- Tieba app API, Batch C (2026-12-10): of the Wayback-listed threads created before 2016, 50-90% per year still
  open by id; none of them is in today's creation-sorted list (a listing cutoff at about 2016-03 / 2016-08).
  Deleted threads answer errorno 4 or 350008. Deep pages of the reply-sorted list repeat page 1.
- The thread list's `created` is not the creation time for old threads (reply-sorted and featured lists show
  dates years later); read creation time from `pb/page`. The Tieba app API serves 飞雪王道吧 (2 threads) and
  飞雪吧 (2,823 threads); 飞雪吧's featured list reaches back to 2006.
- Floor comments (`c/f/pb/floor`, cmd 302002) open anonymously (2026-12-10); `total_page` can read 0 on a floor
  that holds comments, so page on while a page is full (30).
- The Baidu mirror of 厉娜's Weibo starts on 2018-12-07, and her Sina blog covers 2007 to 2010
  (both per Fanchive's docs). So for H5 there is no own-post data for 2010 to 2018.
