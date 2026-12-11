# 《王牌对王牌》 2020: timeline, Weibo sample, analysis (draft for discussion)

Status: **draft, 2026-12-11.** The timeline and the counts below are recorded; the analysis in the last section is
a proposal under discussion with Yuhan, not pre-registered yet. It applies H4a (design-draft 3) to one event.

## Timeline
Times are Beijing time (UTC+8). "Source" says where each entry comes from; nothing here is inferred from comments.

| When | Event | Source | Status |
|---|---|---|---|
| 2020-04-03 | Episode airs. 许飞 questions 尚雯婕 on stage; first wave of dispute, with support split between the two (Yuhan's account) | design-draft 2; Yuhan | air date known; the "split" reading is Yuhan's, **unverified** |
| 2020-04-05, before 17:59 | 许飞 posts a long statement on her Weibo (since deleted). It names 尚雯婕 and also **厉娜** (point 5: "厉娜台上说，尚雯婕微博私信回复过她...") | screenshot `data/raw/weibo/wangpai/2020-04-05-Xufei-weibo.jpg` (a 新浪娱乐 repost image showing "5分钟前"); the earliest hashtag post, 17:59, says "许飞刚发微博" | text seen; exact time **unverified** (before 17:59) |
| 2020-04-05 evening | 尚雯婕's studio posts a statement | Yuhan | time **unverified**, no copy yet |
| 2020-04-06 10:56 | 韩真真 posts; at the time of the screenshot it shows 750 reposts, 2,480 comments, 4.8万 likes | screenshots `.../2020-04-06-Hanzhenzhen-weibo-1.jpg`, `.../2020-040-6-Hanzhenzhen-weibo-2.jpg` and `-3.jpg` | seen |
| 2020-04-06 | 韩真真's manager posts a reply | Yuhan | time **unverified** |
| after 2020-04-06 | Press interviews with 唐笑, 厉娜 and 韩真真 (WeChat articles below); a hashtag #厉娜回忆超女重聚细节# exists | Yuhan's links; the hashtag appears in a 2020-05-07 post's text | interview dates **unverified** |

Interview links (not fetched): 唐笑 https://mp.weixin.qq.com/s/cwWKgVQGiJ8ydvTUWUA1uw, 厉娜
https://mp.weixin.qq.com/s/LaFkpj_F-nCo2U8MTk6x8w, 韩真真 https://mp.weixin.qq.com/s/_9hn9fcVnNwwxhseENShPA.

厉娜's interview, as transcribed by Yuhan from the video (2026-12-11): backstage the four were chatting; just before
the screen opened, "she" (unnamed in the transcript) said something about what she would do on stage, which 厉娜 took
as a joke; 厉娜 then says "你不可以代替我们来发言 ... 你个人的想法不代表我们". The transcript does not name 许飞;
who "she" is comes from context. Full transcript: Yuhan's message of 2026-12-11, to be copied into
`docs/transcripts/` with the video's source once found.

## The Weibo sample (measured 2026-12-11)
Three hashtags, 综合 tab, every page exported by Yuhan with Preserve log (`data/raw/weibo/wangpai-hashtag{1,2,3}/`):

| # | Hashtag | Pages | Posts | Comments (card counts) | Oldest post |
|---|---|---|---|---|---|
| 1 | #许飞回应超女重聚尴尬# | 44 | 216 | 14,461 | 04-05 18:09 |
| 2 | #许飞喊话尚雯婕# | 29 | 202 | 16,690 | 04-05 17:59 |
| 3 | #许飞回应超女重聚# | 50 | 264 | 1,654 | 04-06 10:10 |

- Union: 596 distinct posts, 19,264 comments. Posts with >= 20 comments in any hashtag (rule decided by Yuhan,
  2026-12-11): **40 posts, 18,670 comments (96.9%)**. Checklist with links and folders:
  `data/raw/weibo/wangpai-posts.md`.
- **Hashtag 3 is probably truncated**: it ends at exactly 50 pages, and its last page is still at 04-06 10:10,
  while the other two reach back to 04-05 18:00. s.weibo.com is believed to stop at 50 pages (**unverified**). The
  missing part is 04-05 evening to 04-06 morning; Weibo's advanced search with a time range could recover it.
- **No post in any of the three hashtags is older than 04-05 17:59**: the hashtags start with 许飞's post. The
  first wave (04-03 to 04-05 afternoon) is not in this sample; it needs other sources (e.g. #王牌对王牌# or
  #尚雯婕# with a time range, or the show's own post).
- Posting is concentrated: of the 596 posts, 65 fall in 04-05 18:00-18:59 and 183 on 04-05 overall.
- **Near-identical posts**: within 04-05 18:43-19:21, 14 posts contain "碰瓷尚雯婕" and 6 contain "大型迷惑行为",
  from different accounts; the ones with reposts each show 82-105. Measured on the first 80 characters of each post.
  What this is (coordinated posting or copying) is **not established**; recorded because it affects any
  volume count and the L4 author analysis.
- Two posts say their authors' comments under 许飞's post were being swallowed ("一直被吞评").

## Analysis (proposal, for discussion)
Yuhan's question: within this event, how much of the hostility toward 许飞 links to 厉娜, and how much of that uses
the 2012 narrative, dug out again. This is H4a on one event, using the existing coding (design-draft 5.2):

- **L0**: hostile to 许飞, no 厉娜 and no betrayal narrative (情商, 碰瓷, 劳务费, the stage moment).
- **L1**: names 厉娜 without the narrative. In this event, 厉娜 is a **participant**: 许飞's own post names her,
  and 厉娜 later gave an interview. So L1 here mostly reflects 2020, not 2012. Proposed sub-code:
  L1a (厉娜 in her 2020 role: stage, interview) vs L1b (厉娜 as the 2012 relation, without the narrative words).
- **L2/L3**: the betrayal narrative (告密, 背刺, 出卖 ...), and L3 when it is attributed to 厉娜's own statements
  (the 2012 episode or a later one; the 2020 interview counts as "later" only if it is cited for the narrative).

Per phase, split at the timeline's events (phase A: airing to 许飞's post; B: to 尚雯婕's studio statement; C: to
韩真真's post; D: to the interviews; E: after), report the hostile share and the L1a / L1b / L2 / L3 shares,
with counts, by comment time. Plus: the earliest L2 and earliest L3 comment, and whether they come before or after
厉娜's interview, because that orders "dug out spontaneously" against "prompted by the interview".

Limits to state with any result:
- Survivorship: deleted comments (by authors, by 许飞 on her posts, by Weibo; "被吞评") are missing, and the missing
  share is unknown (11,502 shown vs 6,370 readable on IBW3rCxK5).
- The sample is the comments under 营销号 posts in three hashtags, not Weibo; phase A is missing from it.
- A comment's phase is its posting time, but the post it answers fixes what it is reacting to; report both.
- Near-identical posts and repeated comments inflate volume; count distinct authors as well as items.
