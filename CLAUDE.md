# EchoTrace (回声溯源)

## Pick up here — 2026-12-13 (proxy codes accepted; tier 5 read approved; tier 6 brief written; Weibo HARs by hand)
- Written by Claude Code, on branch `dev`. Remote: `origin` = github.com/byhAnita/echotrace (public). `dev` is pushed
  up to `9dfff76`; later commits unpushed. `main` is not on the remote.
- **Two sessions at once (Yuhan's exception, 2026-12-11):** a crawl session works in the worktree
  `D:/EchoTrace-crawl` on `feat/crawl-all` and is the only process that sends requests to Baidu. This session (on
  `dev`) never edits the crawl session's files. Rules: `docs/crawl-all-plan.md`. Tiers 1-3 finished and merged into `dev` (61cd775, 2026-12-13). Next for that session: tier 5, 不屈不挠粽子吧 (`docs/crawl-zongzi-plan.md`; Z0 (cap 10) approved by its paste-in instruction; Z1/Z2 only by approval lines in `data/crawl_queue/zongzi_list.txt` and `tier5.txt`, which this session writes when Yuhan approves). **Weibo is allowed in parallel**
  (Yuhan, 2026-12-11; a different host).
- **Weibo (D4 in `docs/SOURCES.md`, design-draft 10.1, decided 2026-12-11):** our own crawler,
  `echotrace.sources.weibo` + `scripts/weibo/comments.py`, logged in with a cookie from an account Yuhan lends
  (ban accepted). She put it in `.env` as `WEIBO_COOKIE` herself; never print it. Our UA, 5 s, budget per run.
  buildComments needs the page's XHR headers (403 without). Pilot on weibo.com/1232114604/J6IL75duU: 208 of 230
  comments, same in both orders. Results: `docs/SOURCES.md` (weibo.com section).
- **Weibo is collected by hand now (D5, 2026-12-11):** weibo.com robots.txt has `User-Agent: *` / `Disallow: /`,
  so the crawler is not run. Yuhan exports sanitized HARs into `data/raw/weibo/`; read them with
  `uv run python -I ../scripts/weibo/comments.py har <file>` (from `backend/`). The 热度 list caps at ~17 pages
  (278 of 11,502 on IBW3rCxK5), but the 按时间 list runs to the end (4,160 top-level, a superset of hot): one time-sorted HAR per post. DevTools must be open and recording before the list loads (first export was empty). Export with `buildComments` in the filter box: 22 MB instead of 267, same comments.
- **Weibo targets (`docs/leads.md`):** 许飞's posts are follower-only and her 《王牌对王牌》 posts are deleted, so
  the main targets are 营销号 posts about the 2020 events; Yuhan is collecting their links. Then her surviving
  posts, and her posts from when 《后会友期》 started airing.
- Earlier today: Batch D steps 1-4 (lexicon 0.2.0 frozen, `docs/coverage.md`), lexicon 0.3.0, H2 threshold and
  L4 N adopted, Q12 = H4a; leads in `docs/leads.md`.
- Verified: `uv run pytest` (225 passed after the merge, 2026-12-13), ruff, ruff format, mypy in `backend/`; the new Weibo guards seen RED
  under mutation (ok check, host, cursor repeat, budget, replay-free budget, padding, cookie not stored, headers; HAR import: cookie refusal x3, host, status,
  kind, base64, raw_path).
- Not verified: speaker attribution (Yuhan); the video URL; Baidu's and Weibo's terms on automated access; what
  the 22 uncounted comments of the pilot post are; which of the three XHR headers Weibo needs; what the ~5,100 comments missing from both lists of IBW3rCxK5 are.
- **王牌 2020 (`docs/wangpai-2020.md`):** Yuhan's timeline (`data/raw/weibo/wangpai/wangpai-timeline.json`) adds the manager, fan-group, 04-16 and podcast events; collection plan W1-W5 (W2 accounts and W5 decided 2026-12-12) and channels S-a/S-c/K/M/G/P/I/N there; the anonymous "repo" screenshots are circulation evidence only (`docs/transcripts/wangpai-2020.md`); sub-code L0-o (hostility at 许飞's own conduct), source-position rules and the Yuhan/Claude work split are in the doc; W6 (喜马拉雅, 腾讯 articles, 豆瓣 comments) proposed; cue lists and phases in `docs/wangpai-cues.md`, signed off 2026-12-13 (R-atm added: reunion atmosphere, not hostility; B/C boundary 10:56:24, read from the post id with `weibo.id_time`); frozen 2026-12-13 as `packs/wangpai-cues-1.0.0.yaml` (SHA-256 pinned), applied per comment by `echotrace.wangpai.Cues.find` (hashtags stripped, channels, R-atm, phase, early flags; codes nothing); Yuhan's worklist: `data/raw/weibo/WORKLIST.md` (local, gitignored). 3 hashtag censuses (596 posts); rule >= 20 comments gives 40 posts, folders
  and checklist in `data/raw/weibo/` (`wangpai-posts.md`). Timeline and an analysis proposal (L1a/L1b split, phases)
  are under discussion with Yuhan, not pre-registered. Hashtag 3 likely hit a 50-page cap.
- Weibo app API (`api.weibo.cn`) checked 2026-12-11: it needs a signed request ("校验参数不存在"), not pursued; D5 stands (`docs/SOURCES.md`).
- **Crawl-all coverage (2026-12-13):** `scripts/phase0/crawl_corpus.py build|tables|sample` (offline; definitions in
  `echotrace.measures`, tests seen RED x11) built 1,308,414 units of tiers 1-3 and wrote the corpus, M1, M5 and the
  cue-L2 part of M6 into `docs/coverage.md`. The two giants are both 厉娜吧 threads. **Proxy hand check done**
  (Claude, one coder; Yuhan accepted the codes as they are, 2026-12-13; codes in `data/phase0/proxy_check.csv`, local): hostile 28/100, toward
  许飞 0/100, so M3/M4 are term counts only (frozen rule); cue-L2 refers to the 2012 story 7/148, 0 of 130 before
  the broadcast. M2-M6 and the final go/no-go are in `docs/coverage.md`; two 《八零上线》 leads (a 2012-04-29
  mention, a Youku link) in `docs/leads.md`.
- **Tier 5 (粽子吧) read approved** (Yuhan delegated the workflow, 2026-12-13): approval line `cap 150` written into
  `data/crawl_queue/tier5.txt`; dry plan 54 pages missing, 44 floors with comments. Two hand-lead 粽子吧 threads
  (2011 Weibo unfollow) and one 厉娜吧 thread (2012-06-28 broadcast notice) need tids from Yuhan's share links
  (screenshots in `data/raw/tieba_app/2011/`).
- **Tier 6 brief** `docs/crawl-tier6-plan.md`: every held but unread pre-2013 id of 许飞吧/厉娜吧/飞雪吧 (3,112;
  6a = 3,032 threads <= 100 est. pages, ~13,500 requests), 914 linked ids (6L), 80 big threads (6b, not
  approved). Ids we hold are a small frame, not the whole forums. Waits for Yuhan's paste-in.
- Next action: Yuhan pastes the tier-6 instruction into the crawl session and sends the three share links;
  run `har` on each Weibo HAR as she exports it. After tiers 5-6 finish: merge `feat/crawl-all`, add them to
  `crawl_corpus.py build`.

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
