# EchoTrace (回声溯源)

## Pick up here — 2026-12-10 (Batch C steps 0-8 done; Batch D, the coverage.md write-up, is next)
- Written by Claude Code, on branch `dev`. Remote: `origin` = github.com/byhAnita/echotrace (public, created
  with Yuhan's OK on 2026-12-10). Pushed up to f077866 (step 7). The step-8 commit after it is not pushed
  (each push needs her OK). `main` is not on the remote. Nothing is uncommitted.
- Batch C live runs, all within budget, 0 refusals (`docs/SOURCES.md`, "Batch C runs"): Wayback 85; `pb/page`
  survival 1,187; `frs/page` list depth 67; step 7 (CP forums, `feixue.py`): 飞雪王道吧 3 + 2, 飞雪吧 34 + 357;
  step 8 (`deep.py`): floor-comment probe 10, later pages 2,111, floor comments 1,612. Derived CSVs are in
  `data/phase0/` (gitignored), regenerated offline by the scripts' `summary` commands and
  `thread_text.py --source <run key> [--deep]`.
- Headline results:
  - pre-2016 threads survive at 50-90% per creation year; the 2016 list floor is a listing cutoff;
  - 飞雪王道吧 is abandoned since 2006; 飞雪吧 is the CP forum (2,823 listed threads, mostly 2006-2009 and 2026-11 on);
  - floor comments (楼中楼) open with no login; none is dated before 2012;
  - with later pages and comments (41,062 units in step 2's threads, 13,560 in 飞雪吧) the narrative terms stay
    near absent: sampling list-page threads, not reading depth, is what misses the hostility.
- Verified: `uv run pytest` (127 passed), ruff check and format, mypy, all green in `backend/`. New tests
  (`floor_body`, `parse_floor`, `later_pages`, `per_cell_for_cap`) were each seen RED under mutation.
- Not verified: speaker attribution (Yuhan); the video URL; Baidu's ToS on automated access; whether the low
  2012 cells are one deletion event; the 2026 show the 飞雪吧 replies mention.
- Next action: Batch D in `docs/phase0-plan.md` (`docs/coverage.md`). It needs Yuhan's decision on how to find
  hostile threads, since sampled list-page threads hold almost none of the terms even read in depth. "Crawl all"
  is P2 in `docs/PROPOSALS.md`.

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
