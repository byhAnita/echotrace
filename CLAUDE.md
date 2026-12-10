# EchoTrace (回声溯源)

## Pick up here — 2026-12-10 (after the D1 app-API probe; Batch C plan waits for Yuhan)
- Written by Claude Code, on branch `dev`. Nothing has been pushed, and there is no remote. Batch A is 3fa0375 and Batch B is 308b9d3.
  The D1 probe, `Fetcher.post`/`CrawlContext.post` and the finalised Batch C plan are the next commit; there is no uncommitted work.
- Yuhan decided D1 = Tieba app API, D2 = no Weibo in Phase 0, D3 = term counts from thread text (design-draft 10.1, 16;
  `docs/SOURCES.md`). Use only the route D1 chose; the web retry with Accept headers stays unapproved.
- D1 probe: 1 robots.txt request + 5 app-API requests, 0 refusals. The list reaches back only to 2016-03, and old threads
  (2006, 2012) open by id with dated posts. Details and manifest SHAs: `docs/SOURCES.md`.
- Verified: `uv run pytest` (55 passed), ruff check and format, and mypy, all green in `backend/`. Each new POST test was
  seen RED under a mutation. The hand-encoded request bodies equal protobuf's serializer output.
- Not verified: speaker attribution (Yuhan); the video URL; whether the 2016 list floor is a cap or deletions;
  楼中楼 without login; Baidu's ToS on automated access.
- Next action: **wait for Yuhan's OK** on Batch C as finalised in `docs/phase0-plan.md`. Its budgets are about 100 Wayback
  requests, at most 1,200 `pb/page` and at most 80 `frs/page`. Then build step 0 (the wire decoder with differential tests).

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

## Facts found (keep)
- The 2012 episode names no one and contains none of 许飞/告密/背刺/插刀/出卖/律师函/私活.
  She heard about the friend going "to the boss" from the company. Details:
  `docs/transcripts/balingshangxian-2012.md`.
- Anonymous access (2026-12-10, from Sweden): `tieba.baidu.com` /f and /p return 403 (百度安全验证);
  robots.txt disallows `/f/search` for every named crawler; m.weibo.cn redirects to the visitor check. Details: `docs/SOURCES.md`.
- The Wayback snapshot of 许飞吧 on 2012-07-18 shows a counter of 605,944 threads and 20,450,181 posts; no Wayback snapshots for 2013–2015.
- Tieba app API (`tiebac.baidu.com`, 2026-12-10): it answers anonymously. 许飞吧's creation-sorted list holds 1,614 threads, back to
  2016-03 only. Threads from 2006 and 2012 still open by id (`pb/page`), and every post has a time.
- The Baidu mirror of 厉娜's Weibo starts on 2018-12-07, and her Sina blog covers 2007 to 2010
  (both per Fanchive's docs). So for H5 there is no own-post data for 2010 to 2018.
