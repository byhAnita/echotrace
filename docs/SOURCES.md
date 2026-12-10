# Sources: what anonymous access returns (Phase 0, Batch B)

Reconnaissance spike, 2026-12-10, from Yuhan's machine (Sweden). Script: `scripts/spike/tieba_recon.py`.
Run `data/raw/spike/recon/20261210T021257Z/` (gitignored): 13 saved responses, manifest SHA-256
`b39606bc5b7333d5b41563e2dc9b4860ef792dce402c5834ad7e49e453e9cf39`. Two refusals are logged in its
`refused.jsonl`, and one diagnostic curl request is in `data/raw/spike/diag/`. That makes **16 live
requests** in total, all at least 3 s apart, with no cookies, using our own user agent
`echotrace/0.1.0 (non-commercial research crawler)`.

Every number below is **measured** from that run, unless marked otherwise.

## Summary

| Source | Anonymous result | Usable for Phase 0? |
| --- | --- | --- |
| tieba.baidu.com web (`/f` list, `/p` thread) | **HTTP 403**, a 百度安全验证 JS-challenge page | No, not without a decision (D1) |
| tieba.baidu.com `/f/search` (in-forum search) | Not requested: robots.txt disallows it for every crawler it names | No (D3) |
| Wayback CDX + snapshots of forum list pages | Works; sparse, page 1 only | Partly: dated "front page" samples |
| Wayback snapshots of thread pages | 0 of 3 sampled 2012 threads archived | No (n = 3, so indicative only) |
| m.weibo.cn API | Redirect to the Sina Visitor System (JS fingerprint, sets cookies) | No, not without a decision (D2) |

**Bottom line:** none of the plan's live Tieba probes (Batch C 1, 2, 4) can run as designed under the
current rules (public web pages, no cookies, no captcha bypass). Batch C needs D1 to D3 decided first.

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
- The robots.txt of `tiebac.baidu.com` was not requested.

## Decisions needed (Yuhan) before Batch C

- **D1: Tieba access route.**
  - (a) The app API as aiotieba uses it. Anonymous, with our own UA, but it declares the Android
    client type. It is not a public web page, and Baidu's terms of service on automated access are
    **unverified**. If chosen: read `tiebac.baidu.com/robots.txt`, then a probe of at most 5 requests
    that stops at the first refusal.
  - (b) Collection from Yuhan's own browser (she exports or saves pages; the crawler parses them).
    Human-paced and small samples only.
  - (c) Wayback only: about 1–11 dated front pages a year to 2012, nothing for 2013–2015, no threads.
  - (d) One web retry with honest Accept headers (the request the classifier refused).
  - **Recommendation:** (a) under the probe limits above. It needs no login and no captcha bypass,
    and it is what the research and tooling community uses. Record the client-type declaration
    openly in design-draft 10.1. Use (c) as a dated cross-check either way.
- **D2: Weibo.** (a) Accept the anonymous visitor cookie. That needs the visitor JS flow, so
  effectively a browser. (b) Yuhan's logged-in session; design-draft 10.1 defaults to no. (c) Drop
  Weibo comment depth from Phase 0 and record it as blocked. **Recommendation:** (c) for Phase 0;
  revisit in Phase 2.
- **D3: term-per-year without `/f/search`.** Count terms in the text of the sampled threads instead
  of in a search engine's hits. This also removes the search ranking and cap bias. **Recommendation:**
  adopt it; it depends on D1.
