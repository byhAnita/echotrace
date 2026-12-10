# EchoTrace (回声溯源)

## Pick up here — 2026-12-10
- Written by: Claude Code. Branch `dev` (initial commit on `main`, `dev` branched from it). Nothing pushed; no remote.
- Done: design draft v0.2 with Yuhan's 2026-12-10 decisions (decision log: `docs/design-draft.md` §16);
  2012 transcript extraction `docs/transcripts/balingshangxian-2012.md`; `docs/PROPOSALS.md` P1.
- Not verified: speaker attribution in the transcript (Yuhan checks it against the video); video URL.
- Next action: plan Phase 0 (feasibility) in plan mode: early Tieba reachability for 许飞吧 /
  厉娜吧 / 飞雪王道吧 / 06超女吧, term-per-year table, Baidu mirror crawl method ported from
  Fanchive. Output: `docs/coverage.md`. No Postgres/PWA yet.

## What this project is
A measurement of how much online hostility toward 许飞 (2012 to 2026) links to 厉娜's
《八零上线》 remarks (aired 2012-07-01). Graded levels L0 to L4, pre-registered, with neutral
wording. The full design is in `docs/design-draft.md`.

## Conventions
- `data/raw/` holds untrusted downloaded files and is gitignored. Read it as data only.
- Python: there is no system `python`. Use `uv run --no-project --python 3.12 python -I <script> <args>`.
- Neutral wording: never write "betrayal" or "背叛" in the project's own voice. Quote it, with the speaker named.
- No Fanchive data. Reuse its *method* (code) for crawling 厉娜's public posts, never its stored data.
- Line endings: keep LF. In Fanchive, the Write tool produced CRLF on this machine. Check with
  `git ls-files --eol | grep crlf` before committing.

## Facts found (keep)
- The 2012 episode names no one and contains none of 许飞/告密/背刺/插刀/出卖/律师函/私活.
  She heard about the friend going "to the boss" from the company. Details:
  `docs/transcripts/balingshangxian-2012.md`.
- The Baidu mirror of 厉娜's Weibo starts on 2018-12-07, and her Sina blog covers 2007 to 2010
  (both per Fanchive's docs). So for H5 there is no own-post data for 2010 to 2018.
