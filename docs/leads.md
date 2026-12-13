# Leads from Yuhan (not yet checked against data)

Each lead here comes from Yuhan's reading, not from a measurement. It says what she reported, what is unverified,
and what would check it. Recorded 2026-12-11.

## A screenshot dated 2012-12-05
A screenshot reposted recently (source and poster unknown) shows four comments of one thread, floors 2, 4, 6 and
10, all dated 2012-12-05 (floor 10 shows the location 重庆). An overlay on the image reads "粽吧当年讨论帖".
User names are blurred. The text (quoted as data):

| Floor | Text |
| --- | --- |
| 2 | 06集体杯具，都被舅舅党卖了。。。 |
| 4 | 丑恢真把大家卖了吗? |
| 6 | 只有0603没跟恢翻脸，连霉都跟恢拆伙了 |
| 10 | 把贱婢红乐死了，还有主动送人头的 |

Yuhan's reading of the names:
- 恢, 丑恢: attackers' names for 许飞.
- 霉: attackers' name for 厉娜 (霉 for 雪, as in 飞雪).
- 0603: 刘力扬, third in the 2006 contest.
- 贱婢红: attackers' name for 小红, a leader at 天娱. 龙丹妮 and 谢婷 are other 天娱 leaders who may be connected to
  the narrative (unverified).
- 卖了 ("sold out"): spoken slang for reporting colleagues to a leader.
- 粽吧: probably 不屈不挠粽子吧 (unverified; the forum name is a guess).

What it would mean, if genuine: talk of 许飞 having "sold out" the 2006 contestants existed on 2012-12-05, five
months after the broadcast. This matches the design-draft 2 timeline row "2012 Tieba rumor 许飞把06超女集体发卖".
It is an "after" item for H2, and it does not mention the broadcast. Provenance is unknown: an undated repost of a
screenshot is not evidence that the thread exists.

**Checked offline (2026-12-11, estimate of absence only):** lexicon 0.3.0's new terms in the 44,677 units already
held (survival sample with later pages and comments: 41,062; 飞雪吧: 3,603; 飞雪王道吧: 12). 卖了, 丑恢, 舅舅党,
贱婢, 贱婢红, 0603 and 谢婷 have 0 hits in any year. 恢 (8, 2007-2010) and 霉 (2, 2009-2010) are not yet read
(likely other senses). Names do occur: 刘力扬 94 units (mostly 2006-2007), 天娱 55, 龙丹妮 2. So the screenshot's
vocabulary is absent from the 许飞吧, 厉娜吧, 超级女声吧 and 飞雪 samples. That fits either deletion in those
forums or talk that lived in other forums.

**To check (planned in `docs/crawl-zongzi-plan.md`, 2026-12-13; live requests, Tieba app API):** does 不屈不挠粽子吧 exist and answer; its thread
count and list depth; Wayback list snapshots near 2012-12; a thread created about 2012-12-05 whose floors match
the text above. A matching thread would date the lead; none found would not refute it.

## Weibo, around 《王牌对王牌》 (2020) and the P图 event
Yuhan's account: much of the hostility toward 许飞 came on Weibo, around 《王牌对王牌》 (2020-04-03) and a P图 (photo
editing) dispute (dated below). Some comments then used 背刺 and words tied to 厉娜. Her reading: 许飞 was
first criticized for her own conduct in those events, and some attackers then dug up the 2012 rumor and the
《八零上线》 episode. On this reading the episode was not widely known in 2012.

This is a hypothesis about timing and venue, not a finding. It is written up as design-draft 14 Q12. Note that the
screenshot above, if genuine, shows a "sold out" narrative already in 2012-12, though without the episode.

**Weibo access (2026-12-11):** not possible now. Anonymous m.weibo.cn redirects to the Sina Visitor System (D2), and
getting past it would mean running its fingerprint script or reusing a login, which this project does not do. The
main session is also offline until the crawl ends. Routes and a recommendation: design-draft 14 Q4.

**Decided 2026-12-11:** Yuhan adopted Q4 route (b), saved pages, and Q12 as an H4 sub-question.

### The P图 dispute: two posts, dated
From a reposted screenshot Yuhan sent (2026-12-11), checked against press reports found by web search the same day:
- **2015-10-08, 11:01** (the screenshot's caption: the day of 黄晓明 and Angelababy's wedding): a 许飞 post with an
  edited photo of the wedding, her face on the bride. Source: the reposted screenshot only; no original found.
- **2020-07-31, 19:10:** a post promoting 《中餐厅》's premiere that night (22:00), again with the wedding photo edited.
  Within about three hours she replaced the image with a drawing reading "图不重要 看字" and posted an apology that
  names 黄晓明 but not Angelababy, which press reports picked up as the point of criticism. Reported by
  [163.com](https://www.163.com/dy/article/FJ223OI7054885U5.html),
  [163.com](https://www.163.com/dy/article/FJ3VFQCL0517LQL7.html) and
  [seehua](https://news.seehua.com/post/586820/) (the dates are consistent; the original posts are not checked).
- Yuhan remembered the second post as coming during 黄/杨 divorce rumours; the reports date it to the 《中餐厅》
  premiere. The divorce announcement itself was later (2022, from memory, **unverified**).
- Sina pages from 2026-11 re-tell both P图 posts during the 《后会友期》 discussion (e.g.
  [k.sina.com.cn](https://k.sina.com.cn/article_7879923375_1d5ae16af068021gsc.html?from=ent)), so the episode was
  itself "dug up" again in 2026.

So 2020 holds three candidate burst anchors for H4: 《王牌对王牌》 (2020-04-03), 《乘风破浪的姐姐》 season 1 (2020,
dates to check, design-draft 14 Q8) and the P图 post (2020-07-31). For Q12, the posts to save first are the
2020-07-31 post and its apology, then the posts around 2020-04-03.

### Weibo crawler tools (web search, 2026-12-11)
Open-source Weibo comment crawlers exist (for example
[UyeYwb/WeiboCrawler](https://github.com/UyeYwb/WeiboCrawler),
[ww-rm/weibo-rmdt](https://www.github.com/ww-rm/weibo-rmdt/blob/main/wbcmt.py),
[co1al/weibo-crawler](https://github.com/co1al/weibo-crawler)). From their descriptions, all of them take a
logged-in cookie (`SUB`) from the user's browser, so they are route (a): a crawler acting with Yuhan's account.
Their code was read later the same day (next section). Paid scraping services (Apify actors) exist too; they run on someone else's accounts
and are not considered. Route (b) stays the plan.

### Weibo crawler tools: code read (2026-12-11)
Yuhan asked whether a crawler could replace saving pages by hand. Code read from GitHub (cloned into scratch, never
run; no request went to Weibo).

| Repo | Last push | Comment endpoint | Cookie | Defaults that break our rules |
| --- | --- | --- | --- | --- |
| [dataabc/weibo-crawler](https://github.com/dataabc/weibo-crawler) | 2026-11-06 | `m.weibo.cn/comments/hotflow` (+ `hotFlowChild` for replies, `api/comments/show` as fallback) | optional | spoofed Chrome/Edge UA and `sec-ch-ua` headers; `verify=False` |
| [nghuyong/WeiboSpider](https://github.com/nghuyong/WeiboSpider) (MIT) | 2026-06-30 | `weibo.com/ajax/statuses/buildComments`, `max_id` paging, `fetch_level=1` for replies | required (whole browser cookie) | spoofed Firefox UA; `ROBOTSTXT_OBEY = False`; 16 concurrent at 1 s; proxy hook |
| [UyeYwb/WeiboCrawler](https://github.com/UyeYwb/WeiboCrawler) | 2019-09-24 | `m.weibo.cn/api/comments/show` | asked for on 404 | spoofed UA; scraped proxy pool to dodge blocks; SQL built by string formatting |
| [co1al/weibo-crawler](https://github.com/co1al/weibo-crawler) | 2012-02-29 | - | - | dead (2012 API) |
| [ww-rm/weibo-rmdt](https://github.com/ww-rm/weibo-rmdt) | 2021-05-18 | - | - | a rumour-detection dataset project, not a crawler to reuse |

Findings:
- **Per-post caps** (dataabc's own note, `util/comment/comment_fetch.py`; **unverified** by us): the hot stream
  stops at about 16 pages / 255 top-level comments, the latest stream at about 50 pages / 500; without a cookie
  about 50 comments. A crawler, with or without Yuhan's cookie, does not get every comment of a big post.
- **Anonymous access does not work from here:** our 2026-12-10 recon saw m.weibo.cn redirect to the Sina Visitor
  System. Scripting that check is a bot-check bypass (off-limits).
- **With Yuhan's cookie** every tool acts as her logged-in account: a global red line (acting on her behalf, logging
  in), a ban risk to her own account, and a likely breach of Weibo's user agreement (**unverified**; not read).
- **What is reusable:** the endpoints and field names (`created_at`, `text_raw`, `user`, `like_counts`, `source` =
  IP region since 2022, `max_id` paging). Route (b) pages load the same JSON, so the offline parser can follow them.
- None of the tools can be used as is: each sends a spoofed browser UA, which our rules forbid.

### 许飞's own Weibo account, as Yuhan saw it (2026-12-11)
- Crawled 2026-12-11 (`docs/SOURCES.md`, weibo.com section): her post of 2020-06-15 has 20 comments from 2026,
  the newest from 2026-12-11, during the 《后会友期》 discussion. Their content is not yet read.
- Her posts are visible to followers only; Yuhan's account now follows her.
- The posts around 《王牌对王牌》 (2020) are deleted. The nearest surviving post after them is dated 2020-06-15.
- Only a few 《乘风破浪的姐姐》 posts remain. At a rough glance, Yuhan saw no hostile comments under them or the 2020 posts.
- Bias to keep in mind: an account owner can delete posts and comments, so few hostile comments under her own posts is not
  evidence of few hostile comments overall.
- Where the hostility was, per fans' screenshots: under 营销号 (marketing and media accounts) posts that reported the
  2020 《王牌对王牌》 events. The screenshots claim that commenters then dug up the 2012 《八零上线》 "betray" remark
  (fans' wording, not checked). Yuhan will look for links to those posts. They are the main Weibo crawl targets,
  with 许飞's surviving posts as a second set, and her posts from the time 《后会友期》 started airing as a third.

### Hashtags of the 2020 《王牌对王牌》 events (Yuhan, 2026-12-11)
- #许飞回应超女重聚#: https://s.weibo.com/weibo?q=%23%E8%AE%B8%E9%A3%9E%E5%9B%9E%E5%BA%94%E8%B6%85%E5%A5%B3%E9%87%8D%E8%81%9A%23
- #许飞喊话尚雯婕#: https://s.weibo.com/weibo?q=%23%E8%AE%B8%E9%A3%9E%E5%96%8A%E8%AF%9D%E5%B0%9A%E9%9B%AF%E5%A9%95%23
- #许飞回应超女重聚尴尬# (Yuhan's hashtag 1). Censuses of these three, the timeline and the analysis draft:
  `docs/wangpai-2020.md`. Further hashtags seen in post texts: #韩真真发文力挺尚雯婕#, #厉娜回忆超女重聚细节#, #厉娜谈许飞回应超女重聚# (04-06), #厉娜否认炒作#, #许飞又搞事情# (05-07).
- A very hot 营销号 post within them: https://weibo.com/1642591402/IBW3rCxK5 (id 4490413019186173).
  Crawl started and stopped after 3 pages on 2026-12-11, when weibo.com robots.txt was found to disallow all
  crawling (`docs/SOURCES.md`, weibo.com section).

## Fan posts on Douban
Yuhan gave two Douban group topics (ids 506954302 and 507048750), written by 许飞's fans, which tie hostile events
to 厉娜. Partisan by her own description; useful for dates and venues, not as evidence. Not read yet: the main
session makes no requests until the crawl ends.

## Where did the "高层 / 雪藏" version come from? (Claude, 2026-12-12)
The 2012 episode says a friend went "to the boss" (老板面前), heard "from the company". By 2020-04-06 a comment under
韩真真's post tells it as "2008年公司高层换了一批……许飞去跟高层说厉娜想解约……被雪藏", and the 2020-05-07 腾讯娱乐 article
says 厉娜 "早年……曾在采访中谈及自己因'被姐妹跑到高层面前搬弄是非'而遭公司雪藏". So either another, earlier interview of
厉娜 used 高层 and 雪藏, or the retelling drifted. Lead: search for a 厉娜 interview (2010-2019) with 高层 / 雪藏 / 解约.

**Yuhan's account (2026-12-13), to be sourced.** In every source we know (2012 《八零上线》, the 2020-04-22 podcast,
the 2020-05-07 interview) 厉娜 names no one, and the passage is a few lines long. Her other public act: she
unfollowed 许飞 on Weibo, and 许飞 unfollowed her the same day, in 2011 or 2012 (date to be found, Yuhan). So the
attribution to 许飞 is most likely made by others, from (a) the mutual unfollow, (b) less interaction between two
who were close during the 2006 contest; and "雪藏" from 厉娜's drop in work after her 2007 album 《Lina》, which
Yuhan reports sold well (a sales figure of about 6 million CNY; **source not yet given**). Unofficial web posts may
have spread this version. Test: the earliest dated text that names 许飞 as the friend, and the earliest with
高层 / 雪藏; compare with the unfollow date. Tieba (2011-2013) is where to look.
Details: `docs/transcripts/wangpai-2020.md`.

Partial answer from the proxy check (2026-12-13, `docs/coverage.md`): among the 148 narrative-cue units of sets A
and B, the earliest that names 许飞 as the friend is a 厉娜吧 floor of 2017-01-24 (it also has 雪藏, attributing the
drop to the company). None of the 130 pre-broadcast cue units refers to the story. This covers only units with a
lexicon cue in the surviving threads of tiers 2-3; 2012-2016 text without a cue term is not searched.

## 《八零上线》: an earlier appearance? (proxy check, 2026-12-13, not verified)
- A 厉娜吧 floor dated **2012-04-29** (thread about her drama 《唱支山歌给党听》) says: fans remember "80上线", where
  厉娜 said her next drama role is a big villain. The broadcast date used everywhere is 2012-07-01 (confirmed by
  Yuhan, 2026-12-10). Either she appeared on 《八零上线》 (or a similarly named show) before that, or the date is
  of a different programme. Check: the show's episode list for 2012-03 to 2012-04.
- A 厉娜吧 floor of 2012-07-25 says "准备看80上线" and links a Youku video (unit 205 in
  `data/phase0/proxy_check.csv`). Yuhan (2026-12-13): most likely a fan copy of the 2012-07-01 episode, which we
  already have; not pursued. The link itself was not opened.
- The 2012-04-29 floor: thread 1560318682, floor (post id) 19259283793; Yuhan checks it by hand (2026-12-13).
- A 厉娜吧 thread of 2012-06-28 (screenshot `data/raw/tieba_app/2011/80discussion.jpg`, from Yuhan) announces the
  broadcast: 《80上线》, 7月1日 22:30, 山东教育卫视, later on Youku; 51 replies. It agrees with the 2012-07-01 date.
  It is not in the corpus (tiers 1-3 hold 305 厉娜吧 threads); no tid yet, Yuhan's share link would give it.
