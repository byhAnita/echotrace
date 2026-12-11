# Sources: what anonymous access returns (Phase 0, Batch B)

Reconnaissance spike, 2026-12-10, from Yuhan's machine (Sweden). Script: `scripts/spike/tieba_recon.py`.
Run `data/raw/spike/recon/20261210T021257Z/` (gitignored): 13 saved responses, manifest SHA-256
`b39606bc5b7333d5b41563e2dc9b4860ef792dce402c5834ad7e49e453e9cf39`. Two refusals are logged in its
`refused.jsonl`, and one diagnostic curl request is in `data/raw/spike/diag/`. That makes **16 live
requests** in total, all at least 3 s apart, with no cookies, using our own user agent
`echotrace/0.1.0 (non-commercial research crawler)`.

Every number below is **measured** from that run (the app API probe from its own run), unless marked otherwise.

## Summary

| Source | Anonymous result | Usable for Phase 0? |
| --- | --- | --- |
| tieba.baidu.com web (`/f` list, `/p` thread) | **HTTP 403**, a 百度安全验证 JS-challenge page | No (D1 chose the app API instead) |
| tieba.baidu.com `/f/search` (in-forum search) | Not requested: robots.txt disallows it for every crawler it names | No (D3: count terms in thread text) |
| Wayback CDX + snapshots of forum list pages | Works; sparse, page 1 only | Partly: dated "front page" samples |
| Wayback snapshots of thread pages | 0 of 3 sampled 2012 threads archived | No (n = 3, so indicative only) |
| m.weibo.cn API | Redirect to the Sina Visitor System (JS fingerprint, sets cookies) | No: dropped from Phase 0 (D2) |
| tiebac.baidu.com app API (`frs/page`, `pb/page`) | Answers anonymously; threads and posts carry creation times; the list reaches back only to 2016-03 | Yes (D1): old threads open by id |

**Bottom line:** the Tieba web is walled and Weibo is out of Phase 0. The app API opens old threads
by id, including 2006 and 2012 ones, but its thread list does not reach before 2016. So the
early-years sample comes from thread ids in dated Wayback snapshots (D1, probe section below).

## tieba.baidu.com (web)

- **robots.txt** (saved as `tieba_robots.txt`): 20 named groups (Baiduspider, Googlebot, bingbot,
  Sogou, ...), each with `Disallow: /club/`, `/f/shipin`, `/f/search`. ToutiaoSpider gets `Disallow: /`.
  There is **no `User-agent: *` group**, so under RFC 9309 an unnamed crawler is not restricted. We
  still treat `/f/search` as off-limits, because the site disallows it for every crawler it names.
  We take that as the site's intent, and design-draft 10.1 says "honor robots.txt".
- **`/f?kw=许飞&ie=utf-8&pn=0`**: HTTP 403, `Server: bfe`, 2,428 B. The body is titled `百度安全验证`
  and consists only of script loaders, i.e. a JS challenge. Fetcher stops on it (`FetchError`, "may be a block").
- **`/p/1733474519`** (a 2012 thread): HTTP 403, same wall.
- **Not tested:** whether the wall is triggered by the user agent, the missing Accept headers, or the
  IP or country. A retry with only `Accept`/`Accept-Language` added was **blocked by the agent's safety
  classifier**: retrying a refused endpoint with changed headers reads as evading a block. It needs
  Yuhan's explicit approval (D1, option d). A browser user agent was never sent and will not be: the
  Fetcher forbids replacing the user agent (design-draft 10.1).

## Wayback Machine

CDX prefix query on `tieba.baidu.com/f?kw=<name>` (GBK form, which is how URLs looked before about 2013).
The prefix query also covers `&pn=` variants and double-encoded duplicates:

| Forum | Snapshots | Per year | Deeper pages (`pn=`) |
| --- | --- | --- | --- |
| 许飞吧 (GBK) | 46 | 2008: 6, 2009: 4, 2010: 4, 2011: 11, 2012: 3, 2016–2024: 18 | 5 |
| 许飞吧 (UTF-8 form) | 5 | 2012, 2017, 2022, 2023, 2025 | 0 |
| 厉娜吧 | 21 | 2007: 1, 2008: 2, 2009: 2, 2010: 2, 2011: 3, 2012: 1, 2016–2024: 10 | 0 |
| 超级女声吧 | 27 | 2007: 3, 2008: 4, 2009: 2, 2010: 1, 2011: 3, 2012: 1, 2016–2024: 13 | 0 |
| 飞雪王道吧 | 0 | none | |
| 06超女吧 | 0 | none (this may not be the forum's real name: **unverified**) | |

None of the three forums has a snapshot between 2013 and 2015.

**Snapshot of 许飞吧 on 2012-07-18** (17 days after the episode aired; `wb_xufei_f_20120718.html`, GBK):
- The counter displayed then read `共有主题数605944个，贴子数20450181篇`, i.e. 605,944 threads and
  20,450,181 posts. These are measured values of the site's own counter, not our count.
- The page lists 50 threads. Each has thread id, title, reply count, author name, a first-post
  abstract, and last-reply time (time of day only). It shows **no creation date**.
- Thread ids range from 203301580 to 1733474519. Ids grow with time, so dated snapshots can bound an
  id's creation date (a calibration source, if no API gives `create_time`).

**Thread pages:** the CDX query for three of those threads (ids 203301580, 1731418674, 1733474519)
returned 0 captures for each.

## m.weibo.cn

`/api/container/getIndex?containerid=100103type=1&q=许飞` was redirected to
`visitor.passport.weibo.cn/visitor/visitor?...` ("Sina Visitor System", 10 KB). That page runs a JS
device fingerprint and issues visitor cookies. Our Fetcher stores no cookies and runs no JS, so
anonymous API access is blocked at the first step. This matches why Fanchive used a Baidu mirror for
厉娜's Weibo.

## weibo.com buildComments (logged in, D4, 2026-12-11)

`https://weibo.com/ajax/statuses/buildComments` is what the post page calls (seen in Yuhan's DevTools on
weibo.com/1232114604/J6IL75duU, whose numeric id 4516020251243528 is the base62 decode of `J6IL75duU`).
- Top-level: `flow` (0 by heat, 1 by time), `id` = post id, `uid`, `fetch_level=0`, `count=20`, `max_id`
  from the previous page; `max_id` 0 means the end.
- Replies: `id` = top-level comment id, `fetch_level=1`, `is_mix=1`, same cursor.
- Each comment: `created_at` ("Mon Jun 15 10:26:24 +0800 2020"), `id`, `rootid`, `text_raw`, `user.id`,
  `like_counts`, `total_number` (its replies), `max_id` (non-zero: more replies than shown inline),
  `comments` (inline replies), `source` (IP region, absent on the 2020 sample). Page: `ok`, `data`,
  `max_id`, `total_number` (230 on the sample post).
- Per-post caps reported by dataabc/weibo-crawler (about 255 by heat, 500 by time) are **unverified**;
  the pilot compares both flows on one post against `total_number`.
- Headers (measured 2026-12-11): with the cookie and our user agent alone, the first request got HTTP 403.
  One diagnostic request that added what the page's script sends (`X-Requested-With: XMLHttpRequest`,
  `Referer` = the post page, `X-XSRF-TOKEN` = the cookie's `XSRF-TOKEN`) got 200 and JSON, still with our user
  agent. Which of the three is needed was not tested. The newest comment on the sample post was from that day.
- Pilot (measured 2026-12-11, post J6IL75duU = 4516020251243528, dated 2020-06-15): flow 1 run
  `20261211T113711Z` and flow 0 run `20261211T113930Z`, 14 requests each, both complete (cursor reached 0).
  Each read 192 top-level comments and 16 replies, 208 in all, the same 208 ids in both orders, against
  `total_number` 230 (90%). The 22 missing are probably deleted or hidden comments that the count still
  includes (**unverified**). So the order does not matter for a post of this size, and the dataabc caps
  were not reached. 188 comments are from 2020 and 20 from 2026 (the newest that day); 19 carry an IP region.
- **robots.txt (checked 2026-12-11, after the pilot; a miss, it should have come first):**
  `https://weibo.com/robots.txt` has a `User-Agent: *` group with `Disallow: /` (only `/ads.txt` allowed),
  and named AI agents also get `Disallow: /`. Named search engines get `Disallow:` (nothing), `Crawl-delay: 1`.
  So our crawler, as an unnamed agent, is disallowed on all of weibo.com, `/ajax/` included. This conflicts
  with design-draft 10.1 ("honor robots.txt where present") and with how `/f/search` was treated (D3).
  `s.weibo.com/robots.txt` redirects (302) to `weibo.com/sorry?pagenotfound`. Requests already sent: the two
  pilot runs (28) plus 3 pages of post IBW3rCxK5 (run `post_4490413019186173_f1`, stopped by hand).
  **Weibo crawling is paused** until Yuhan decides (D4 open again).

- **Other Weibo hosts (checked 2026-12-11, Yuhan asked whether an app API works the way the Tieba one did).**
  Saved in `data/raw/spike/weibo-app/20261211T204904Z/`. Six requests in all, from our user agent with no cookie:
  - robots.txt: `m.weibo.cn` and `weibo.cn` both have `User-agent: *` / `Disallow: /`. `open.weibo.com` redirects to
    weibo.com. `api.weibo.com` answered 502. `api.weibo.cn` (the Android client's API) answered 404, so it has no
    robots.txt and robots.txt does not restrict it.
  - One request to `api.weibo.cn/2/comments/build_comments` for 韩真真's post 4490666480990767, with `c=android` and
    no login: HTTP 200 `{"errno":-200,"errmsg":"校验参数不存在"}` ("the check parameter is missing").
  - So the app API answers only signed requests. From public write-ups, **unverified**: the signature `s` is made
    with a secret built into the app, and the session token `gsid` comes from a login. Tieba's app API needed neither
    (see the Tieba section).
  - Not pursued: getting past the check would mean taking the secret out of the app and posing as the official
    client, or logging in. That conflicts with design-draft 10.1 (our own user agent, no login or check bypass).
    The official open API (`api.weibo.com/2/comments/...`) needs an approved developer app and an OAuth token. Its
    reach over other people's posts has been cut back since about 2015 (**unverified**, from memory). Not
    requested. **D5 (Yuhan's browser HARs) stands.**

- **Option A, Yuhan's browser (decided 2026-12-11 after the robots.txt finding):** she scrolls a post's
  comments with DevTools open and exports "Export HAR (sanitized)" into `data/raw/weibo/`; `scripts/weibo/comments.py
  har <file>` reads the buildComments responses out of it (`echotrace.sources.weibo.har_items`), refusing any HAR
  that still holds a cookie. Nothing is sent. Measured on `weibo1642591402-IBW3rCxK5.har` (post IBW3rCxK5 =
  4490413019186173, a 营销号 post of 2020-04, `total_number` 11,502): no cookie in the file; the 热度 (flow 0)
  list gave 17 pages, the last one empty with `trendsText` 已加载全部评论 ("all loaded"), so **the hot list stops
  at 278 top-level comments, 2.4% of the count**: a server cap, not the page or the scrolling (the "load more"
  button does nothing after it). 79 inline replies came with them; the 278 hold 2,005 replies by the server's
  count, 33 of them with more behind 共xxx条回复. Dates: 260 top-level from 2020-04, 1 from 2026-12.
- **The 按时间 list reaches the end (measured, same post, `...-time.har`, 2026-12-11):** 232 pages (flow 1, 20 per
  page), the last with next `max_id` 0; 4,172 rows, **4,160 distinct top-level comments** (one cursor was
  requested twice), 268 inline replies, 2,210 replies by the server's count (45 with more behind 共xxx条回复).
  Dates 2020-04-05 to 2026-12-10, 4,068 of them in 2020-04-05..07. **All 278 hot comments are in it** (hot-only 0),
  and the time list holds 99.2% of all likes (68,396 vs 67,827 in hot). So the hot list is a strict subset: one
  按时间 HAR scrolled to the end is the export per post; the hot HAR adds nothing. (The dataabc "about 500" cap
  was wrong here.) 4,160 + 2,210 = 6,370 of `total_number` 11,502; what the other ~5,100 are (folded, deleted,
  or counted differently) is **unverified**. The time-sorted HAR is 267 MB, mostly images.
- **Filtered export is enough (measured, same post, `...-buildComments.har`, 2026-12-11):** exported with
  `buildComments` in the Network filter box, the HAR is 22 MB and holds only the 232 buildComments entries; the
  comments parsed from it (id, likes, text) are identical to the full 267 MB export, ending on the same page
  (9 comments, next `max_id` 0). Export filtered from now on.
- **Hashtag search pages (s.weibo.com, read from Yuhan's HARs of #许飞回应超女重聚尴尬#, 2026-12-11):** the list is
  server-rendered HTML, one full page load per page (`/weibo?q=...&nodup=1&page=N` for 综合, `/hot?q=...&xsort=hot
  &page=N` for 热门), so a HAR keeps only the last page unless Preserve log is on. Each post is a
  `div.card-wrap[mid]`; author in `a.name`, time in `div.from a`, and repost / comment / like counts in
  `div.card-act li`. The first exports held only 综合 page 44 (3 posts, the oldest, including IBW3rCxK5 with
  11,502 comments; the other two have 70 and 50) and 热门 page 6 (1 post). So 综合 has 44 pages and 热门 6
  (measured as the last page reached; whether 44 is the whole hashtag or a search cap is **unverified**).
- **Hashtag 1 census (measured, `wangpai-hashtag1-comprehensive.har` re-exported with Preserve log, 2026-12-11):**
  all 44 综合 pages, 216 distinct posts, 14,461 comments by the cards' counts. Heavily concentrated: IBW3rCxK5 holds
  79.5%, the top 2 88.3%, top 7 (>= 100 comments) 96.1%, top 10 (>= 50) 97.3%, top 15 (>= 20) 98.4%; 143 posts
  have 0 comments. 144 of the 216 posts are from 2020-04-05..06; the newest is 2021-08. The posts' own text is in
  the search HTML, so the 216 posts are already captured; only their comments need per-post HARs. Two posts say
  their author's comments under 许飞's post were being swallowed ("一直被吞评"), a lead on the ~5,100 missing
  comments of IBW3rCxK5 (**unverified**). Selection rule: pending Yuhan's decision.

## How GitHub Tieba crawlers do it (read, not run)

- **Generic tutorials** answer the 403 with browser headers or UA spoofing, proxies, TLS-fingerprint
  tricks or Selenium. Those are captcha or block evasion and stay out of scope.
- **aiotieba** ([lumina37/aiotieba](https://github.com/lumina37/aiotieba), Unlicense) is the
  maintained library. It does **not** use the web pages. It calls the Android app API on
  `tiebac.baidu.com`, from its docs and source as read by a fetch subagent:
  - `get_threads`: `/c/f/frs/page?cmd=301001`. `get_posts`: `/c/f/pb/page?cmd=302001`. Both use a
    protobuf body.
  - The examples run with no login (`BDUSS` defaults to empty). BDUSS is needed for posting,
    messages, and the history of the logged-in account.
  - Its user agent is its own (`aiotieba/<version>`). The request declares `_client_type = 2` and
    `_client_version = "12.64.1.1"`, so it **declares itself the Android client**. Per the code read,
    the protobuf requests carry no sign or device id; the sign helper file returned 404, so that is
    **unverified**.
  - Each thread has `create_time` (Unix seconds). `get_threads` paginates (`rn` up to 100) and can
    sort by creation time. No page cap is documented.
  - Whether 2008–2012 threads are reachable this way: **unverified**.
  - Its docs mention no 安全验证 or captcha.

## Tieba app API probe (D1, 2026-12-10)

Approved by Yuhan as D1 (a). Script: `scripts/spike/tieba_app_probe.py`. It POSTs a protobuf body
(multipart part `data`, header `x_bd_data_type: protobuf`) through the same Fetcher, so the 3 s floor
applies, no cookies are kept, the user agent is our own and it stops at the first refusal. The body declares
`_client_type = 2` (Android) and `_client_version = "12.64.1.1"`. No login, sign, device id or
cookie is sent. Before the first request, the hand-encoded bodies were parsed with aiotieba's
descriptors and are byte-identical to protobuf's own serializer.

- **robots.txt** of `tiebac.baidu.com` (run `data/raw/spike/recon/20261210T023300Z/`, 1 request,
  manifest SHA-256 `88be77463ccaaad37cc1c173782bac98e2e675d49d34438a82beb791aa7b6709`): the same
  file as the web host. No `*` group, and no group disallows `/c/f/frs/page` or `/c/f/pb/page`.
- **Probe run** `data/raw/spike/app_probe/20261210T023635Z/`: **5 requests, 0 refusals**, manifest
  SHA-256 `c41d34fabdcd1fed95804cae4020ee3f197d2f94d7cde2536314c3c9323ddb59`.

All measured, from that run:

| # | Request | Result |
| --- | --- | --- |
| 1 | `frs/page` 许飞, page 1, 30 a page, newest created first | 30 threads, each with `create_time`; `total_count` 1,614, `total_page` 54 |
| 2 | `frs/page` 许飞, page 54 | 22 threads, created 2016-03-08 to 2016-03-30, then one from 2006-11-09; `has_more` 0 |
| 3 | `pb/page` tid 1733474519 (newest in the 2012-07-18 Wayback list) | error 4, 贴子可能已被删除 ("the thread may have been deleted") |
| 4 | `pb/page` tid 146410934 (the 2006 thread from request 2) | thread created 2006-11-09, 12 posts, each with its own time |
| 5 | `pb/page` tid 1731433752 (median tid of the 2012-07-18 list) | thread created 2012-07-17, 7 posts, each with its own time; floor 2 has 2 replies inside the floor (楼中楼) |

What it means:
- **The thread list does not reach 2008–2015.** Sorted by creation, 许飞吧 lists 1,614 threads, back to
  2016-03 only (plus one 2006 straggler). Whether that is a listing cap or the result of deletions is
  **unverified**. Either way, the list cannot be the sampling frame for the early years.
- **Old threads still open by id, with dated posts.** 1 of the 2 sampled 2012 threads is readable
  (n = 2: no rate can be read from it).
- **A sampling frame exists:** the Wayback snapshots of the forum's front page list thread ids at
  known dates (46 snapshots of 许飞吧, 2008–2012 and 2016–2024). Opening those ids by `pb/page` gives
  survival per snapshot year and the thread text. That is the redesigned Batch C probe 1.
- The forum header's fields 10 and 11 read 20,700,508 and 20,698,562. The 2012 web counter read
  605,944 threads and 20,450,181 posts, so field 10 is probably not a thread count. The mapping is
  **unverified**; it is not used.
- **Not tested:** replies inside a floor (楼中楼; aiotieba sends a login for those), `is_good`
  (精品) lists, other forums, and rate behaviour beyond 5 requests.

## Batch C runs (2026-12-10)

### Step 1: Wayback list snapshots (measured)
- Run `data/raw/wayback/list_pages/20261210T025227Z/`: **85 requests, 85 answered, 0 refused**, manifest
  SHA-256 `b4969e7dcc500a23be82f9171744380dbfc7fcb53da3ea0c6e665ec7e6f5ca39`. Input: the CDX answers saved in
  Batch B (status 200 only, one per timestamp): 许飞吧 41 (GBK and UTF-8 URL forms), 厉娜吧 18, 超级女声吧 26.
- **Every capture parses** (`echotrace/sources/tieba/list_html.py`): 33 to 51 rows a page. The page layout changed
  over time:
  - 2007–2011: a table, with links to `/f?kz=<tid>`, later `/p/<tid>`;
  - 2012 on: `li[data-field]` with the tid in JSON;
  - from 2018 the list sits inside an HTML comment, which lxml drops, so comments are parsed on their own.
- **The thread lists leave out two kinds of row:**
  - links outside the list (sidebars, recommendations);
  - a site-wide notice row (2011-10) that sits in the table with an absolute URL.
- **Frame:** 3,342 threads, each counted once at its earliest snapshot. Pinned threads are kept but not sampled.
- **Sample:** 35 unpinned threads per (forum, snapshot year), seeded `echotrace-phase0-step2`. 1,187 threads in
  36 cells. At the planned 40 a cell the sample is 1,343, over the 1,200 cap, so the cap per cell was lowered
  evenly to keep every cell.

### Step 2: survival by id (measured)
- `pb/page` answers a deleted thread with one of two codes, both measured:
  - errorno 4, 贴子可能已被删除 ("the thread may have been deleted");
  - errorno 350008, 该贴已被删除，请浏览其他贴子 ("this thread has been deleted, browse other threads").
- The run stopped at the first 350008, as designed for an unknown answer, after 20 requests. Both codes now count as
  *gone* (`app_api.GONE_CODES`), and the code is kept per thread so the two can be told apart later.

- Run `data/raw/tieba_app/survival/20261210T025946Z/`: **1,187 requests** (20 before the stop, 1,167 after),
  **0 refusals**, manifest SHA-256 `8d8fe55e922a62b037701d24af6e39446092c6abfbe799003f7fba7730ff143a`.
  Outcomes:
  - 775 opened;
  - 341 gone with errorno 4;
  - 71 gone with errorno 350008.
- **Id-time premise:** among the 775 opened threads sorted by id, 3 neighbouring pairs have a later id
  but an earlier creation time.
- **Gone threads by creation year:** each is bounded by the ids of its opened neighbours. 36 of 412 fall in
  `uncertain`, because their bounds span two years.
- **Survival by creation year:** 2005–2011 cells with at least 15 threads read 53–93% (see the table below).
  Cells that stand out:
  - 2012: 超级女声吧 14% (5 of 35) and 厉娜吧 21% (5 of 24); 许飞吧 is 83% (30 of 36);
  - 许飞吧 2016: 32% (12 of 37);
  - 许飞吧 2022: 12% (2 of 16);
  - 厉娜吧 2023: 7% (1 of 14).

  Each of the low 2012 cells comes entirely from one snapshot (超级女声吧 2012-04-19: 35 of 35; 厉娜吧 2012-06-05: 24 of 24). So
  they may record one deletion event, not a yearly rate: **unverified**.
  Full table: `data/phase0/survival.csv` and `survival.py summary`.

  | Creation year | 许飞吧 | 厉娜吧 | 超级女声吧 |
  | --- | --- | --- | --- |
  | 2005 | – | – | 21/25 |
  | 2006 | 9/11 | 14/15 | 27/37 |
  | 2007 | 9/11 | 43/56 | 25/36 |
  | 2008 | 20/37 | 25/32 | 20/36 |
  | 2009 | 29/36 | 35/41 | 19/24 |
  | 2010 | 27/35 | 30/33 | 17/32 |
  | 2011 | 28/34 | 28/35 | 11/16 |
  | 2012 | 30/36 | 5/24 | 5/35 |
  | 2013–2015 | 5/5 | 1/2 | 2/2 |
  | 2016 | 12/37 | 25/33 | 25/48 |

  Each cell is opened/sampled, and the sampled total includes the gone threads.
- **Text (offline, `thread_text.py`, lexicon 0.1.0-seed):**
  - 9,010 posts (floors 1–30) in the 775 opened threads, 2004–2026;
  - 2,441 authors, plus 1,396 posts with author id 0;
  - 1,540 authors wrote one post, and 8 wrote more than 50;
  - the top 10 authors wrote 10.3% of the posts.
- **Narrative terms are almost absent** in these posts:
  - 告密 1 (2017);
  - 雪藏 4 (2016–2018);
  - 对号入座 1 (2020);
  - 好朋友 11 (2006–2014, an everyday phrase);
  - 背刺, 插刀 and 出卖: 0.

  Of the 2012 phrases, only 80上线 appears (1 post, 2012). So a sample of list-page threads cannot measure term
  drift: hostile threads are a small share of the threads that make a forum's front page.

### Step 3: list depth (measured)
- Run `data/raw/tieba_app/list_depth/20261210T040044Z/`: **67 requests** (cap 80), **0 refusals**, manifest SHA-256
  `ad92f162659e56a42ab417054f8318b4eef9bca98c3cf489aceb0aeba1147e01`.
  - 许飞吧 and 厉娜吧: creation-sorted list walked in full.
  - 超级女声吧: page 1 and the last page only; the full walk needed 98 requests, 13 were left, so it was skipped as designed.
- **The 2016 floor is a listing cutoff, not deletions.** Threads created before 2016 that still open by id:
  - 许飞吧: 157, of which 0 are in its creation-sorted list;
  - 厉娜吧: 181, of which 0 are in the list.

  For threads created from 2016, the list is nearly complete: 124 of 125 such survivors in 许飞吧 are listed, and
  113 of 115 in 厉娜吧. List ends:
  - 许飞吧: 958 threads served, back to 2016-03-23, plus one 2006 thread;
  - 厉娜吧: 1,373 threads; the last page spans 2006-10-24 to 2016-08-07, so the main run reaches 2016-08 plus
    some older threads (not counted separately);
  - 超级女声吧: page 100 of 100 comes back empty (`total_count` 0).
- **`total_count` is not what the list serves.** 许飞吧 reports 1,614, but its pages hold 958; pages carry 1 to 87
  threads, not 100. So the list is a fixed window with hidden threads left out.
- **Deep pages of the reply-sorted list are not served.** For all three forums, the last page (许飞吧 pn 5,593, 厉娜吧
  6,647, 超级女声吧 8,384) returns exactly page 1's threads. Its huge `total_count` (559,285 for 许飞吧) shows nothing
  about reach. The 2006 threads on it are old threads with recent replies.
- **Featured (`is_good`) lists, page 1 only:** 许飞吧 83 threads from 2013–2019, 厉娜吧 79 from 2014–2017, 超级女声吧
  31 from 2007–2026. The 精品 list reaches before 2016, but it was not walked (it is a curated subset).

### Step 7: the duo's CP forums (measured)
Added by Yuhan on 2026-12-10. `scripts/phase0/feixue.py`; days and years in China time.
- **飞雪王道吧 (forum id 944940) is abandoned.**
  - Runs: list `20261210T052554Z` (3 requests, SHA-256
    `e46844735b14bd56737de0ad9848475446c2447363a18103a75943dd6453226b`) and threads `20261210T052610Z` (2 requests,
    `6bf9adcfc62acc980f1c5359e1b8b8933fedb8aeb4e953afa159331dc09e1004`); 0 refusals.
  - The API serves 2 threads. Its pinned thread (2006-06-28) says the moderator is leaving and asks readers to go to
    飞雪吧. The other (2011-07-31) is titled "都5年了。帖子都不见了。人去楼空" and has replies from 2026-10 and 2026-11.
- **飞雪吧 (forum id 256471) is the active CP forum.**
  - List run `20261210T052723Z`: 34 requests (cap 40), 0 refusals, SHA-256
    `c1c6d57c47cde12e63104d20a03bdd53f649e9c99210f593c930a50f02b65ede`. The creation-sorted list (846 by
    `total_count`, 9 pages) and the featured list (2,313 by `total_count`, 24 pages) were walked in full.
  - 2,823 distinct threads listed. By list creation year: 2006 74, 2007 1,198, 2008 540, 2009 169, 2010 22,
    2011 7, 2012 3, 2013–2024 27 in all, 2025 23, 2026 760 (nearly all from 2026-11 on).
  - Threads run `20261210T052940Z`: 357 requests (cap 360), 0 refusals, all 357 opened, SHA-256
    `405a4d9df17ee1ac3956f6101e27793044a93ea3e04defbd179c3f48efe707f5`. Sample: seeded, per list creation year,
    with the largest per-year size that fits the cap.
  - Text (floors 1–30 of page 1 only): 3,603 posts, 932 authors, 301 with author id 0. The top 10 authors wrote
    32.1% of the posts (step 2's forums: 10.3%). Posts per year: 2006–2009 549–1,045, 2010 71, **2011 and 2012
    none**, 2013–2024 3–26 a year, 2025 119, 2026 227.
  - Narrative and 2012-source terms: 0 in every year up to 2025, except 出卖, 对号入座 and 不止一次 once each in
    2007 and 好朋友 7 times. **2026: 告密 3, 出卖 1, 雪藏 1, 八零上线 1** (227 posts). Replies in 2026 say the two
    appeared on a show; that is **unverified**.
- **List `created` is not the creation time for old threads.** In the reply-sorted and featured lists it can be
  years later than the thread page's own time: 飞雪王道吧 tid 110019573 lists 2011-11-22 but was created
  2006-06-28; three 厉娜吧 threads from 2006–2010 list 2012–2014. Creation time is read from `pb/page`. This does
  not change step 3: no pre-2016 survivor is in any creation-sorted list. `list_depth.py` now prints China days
  like the other scripts (it printed UTC days before; no count changed).

### Step 8: later pages and floor comments (measured)
Approved by Yuhan on 2026-12-10; the full crawl is P2 in `docs/PROPOSALS.md`. `scripts/phase0/deep.py`, over the
opened threads of step 2 (775) and of step 7's 飞雪吧 sample (357). All runs: 0 refusals, no deleted thread or floor.
- **Probe** `20261210T055408Z`: 10 `pb/floor` requests (cmd 302002), no login, SHA-256
  `4e167d38d1ccfdfaa90dc9fe5fa07df062b86db739761214e54654755977bcd4`. **Floor comments (楼中楼) open
  anonymously.** Every comment has text and a time; `page_size` is 30. Seven of the ten floors report `total_page`
  0 while holding comments, so the crawler also asks for the next page whenever a page is full. One floor reporting
  27 comments returned 21.
- **Pages** `20261210T055451Z`: 2,111 `pb/page` requests (cap 2,200; 1,563 for step 2, 548 for 飞雪吧), all opened,
  SHA-256 `1047bc7ac6d1491f1b6826130cf0f7fa8a32e6f3da5dc1b243bcd2a2829151a1`. Pages 2-10 of every thread; for a
  longer thread its last page and 5 pages spread evenly over 11..last-1 (`frame.later_pages`).
- **Comments** `20261210T074047Z`: 1,612 `pb/floor` requests (cap 3,000) for the 1,611 fetched floors that have
  comments; 3,169 comments, SHA-256 `33d0099ac032cdb48e480641ca0cd4e7714c877c47dd0e79cb228ea0fbb5bf5e`.
  **No comment in either forum is dated before 2012.**
- **Text now** (`thread_text.py --deep`, CSVs with suffix `_deep`):
  - step 2's threads: 38,180 floors and 2,882 comments (page 1 alone: 9,010 floors), 6,040 authors;
  - 飞雪吧: 13,273 floors and 287 comments (page 1 alone: 3,603), 1,953 authors.
- **Narrative and 2012-source terms stay near absent.** Units (floors or comments) containing each term, all years:
  - step 2's threads: 好朋友 23 (an everyday phrase; 1 in a comment), 雪藏 5, 无中生有 3, 对号入座 2, 告密 1 (2017),
    出卖 1 (2006), 不止一次 1, 80上线 1 (2012); 背刺, 插刀, 打小报告, 卖队友, 白眼狼, 律师函, 私活 0;
  - 飞雪吧: 好朋友 27, 出卖 6 (5 of them 2006-2008), 告密 3 (all 2026), 不止一次 3, 雪藏 1 (2026), 八零上线 1
    (2026), 对号入座 1.
  In 2012-2013, the year of the episode and the year after, the 2,841 units of step 2's threads (2012: 1,539 floors
  and 99 comments; 2013: 788 and 415) contain one 2012 phrase (80上线) and no narrative term but 好朋友 (twice). So reading more of the same threads does not find the hostility: the
  sample of list-page threads is the limit, not the depth of reading.
- **P2's measurement cannot be made yet:** there are too few narrative hits to compare the rate per post in the
  spread pages of long threads with the fully read threads.

## Decisions (Yuhan, 2026-12-10)

- **D1: Tieba access route = (a), the app API**, as aiotieba uses it: anonymous, with our own user
  agent, declaring the Android client type, with no login, sign, device id or cookie. That declaration is recorded in
  design-draft 10.1. The Wayback snapshots stay as the dated cross-check and as the early-years
  sampling frame. (b) browser exports and (d) the Accept-header web retry were not chosen.
- **D2: Weibo = (c).** Weibo comment depth is dropped from Phase 0 and recorded as blocked (visitor
  wall); revisit in Phase 2.
- **D3: term per year from thread text.** Terms are counted in the text of the sampled threads, not
  in search hits. `/f/search` stays off-limits.
- **D4 (2026-12-11): Weibo comments by a logged-in crawl** with a cookie from an account Yuhan lends
  (ban accepted), our own code and user agent, 5 s, budget per run; supersedes D2 for comments. Design-draft 10.1.
  **Paused 2026-12-11:** weibo.com robots.txt disallows all paths for `*` (see the weibo.com section).
- **D5 (2026-12-11): Weibo comments from HAR files Yuhan exports from her browser** (option A), parsed
  offline; the crawler stays in the repo but is not run. A logged-in crawl that overrides robots.txt (option B)
  is the fallback if A proves too slow, and needs Yuhan's decision again.
