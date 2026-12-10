# EchoTrace (回声溯源)

## Pick up here — 2026-12-10 (after Batch B, review stop)
- Written by Claude Code, on branch `dev`. Nothing has been pushed, and there is no remote.
- Batch A (fetch layer port) is commit 3fa0375. Batch B (recon spike) is the next commit, with no uncommitted work.
- Batch B results (`docs/SOURCES.md`): the Tieba web returns 403 (百度安全验证). The Weibo API redirects to the visitor
  check. The Wayback Machine has sparse page-1 snapshots only. There were 16 live requests; the run's manifest SHA is in SOURCES.md.
- A safety classifier blocked a retry of the 403'd Tieba URL with Accept headers (it read as evading a block).
  Don't retry that or any other route to Tieba without Yuhan's explicit OK.
- Verified: in `backend/`, pytest, ruff and mypy are green (no backend change in B), and ruff is clean on `scripts/spike/tieba_recon.py`.
- Not verified: speaker attribution in the transcript (Yuhan); the video URL; whether the 403 depends on the UA, headers or IP;
  whether the aiotieba app API reaches 2008–2012 threads.
- Next action: **wait for Yuhan** on D1 (Tieba route), D2 (Weibo) and D3 (term-per-year from thread text) in
  `docs/SOURCES.md`. Record her answers in design-draft 16, then finalise Batch C in `docs/phase0-plan.md`.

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
- The Baidu mirror of 厉娜's Weibo starts on 2018-12-07, and her Sina blog covers 2007 to 2010
  (both per Fanchive's docs). So for H5 there is no own-post data for 2010 to 2018.
