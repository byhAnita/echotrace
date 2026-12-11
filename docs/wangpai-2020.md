# 《王牌对王牌》 2020: timeline, Weibo sample, analysis (draft for discussion)

Status: **draft, 2026-12-11.** The timeline and the counts below are recorded; the analysis in the last section is
a proposal under discussion with Yuhan, not pre-registered yet. It applies H4a (design-draft 3) to one event.

## Timeline
Times are Beijing time (UTC+8). "Source" says where each entry comes from; nothing here is inferred from comments.
Anchor excerpts and screenshot names: `docs/transcripts/wangpai-2020.md`.

| When | Event | Source | Status |
|---|---|---|---|
| 2020-03 | Recording. 尚雯婕 is the main guest; 厉娜, 许飞, 唐笑, 韩真真 come on stage as a surprise | 许飞's post ("3月录制"); episode | seen |
| 2020-04-03 | Episode airs. 许飞 asks 尚雯婕 why she never replies; **厉娜 speaks for 尚雯婕** ("我一定要替雯婕说一句话"); 沈腾 and 贾玲 step in. First wave, support split (Yuhan's reading) | Yuhan's transcript of the official clip | aired text seen; "split" **unverified** |
| 2020-04-05, before 17:59 | 许飞's long post (since deleted); point 5 describes a **cut** passage where 厉娜 said 尚雯婕 had replied to her | screenshot; earliest hashtag post 17:59 says "许飞刚发微博" | text seen; time **unverified** |
| 2020-04-05 23:23 | 艾梦萌 (not on stage) replies: "没有不合" | screenshot | seen |
| 2020-04-06 10:56 | 韩真真's post (public) | https://weibo.com/detail/4490666480990767 | seen |
| 2020-04-06 | **厉娜 likes 韩真真's post** (or 诸琴暨's repost of it, which attacks 许飞); 韩真真 likes 诸琴暨's hostile post (17:10) | Yuhan; screenshots; 营销号 reports | 厉娜's like **confirmed** (Yuhan, 2026-12-11; see the transcripts file). Which post she liked is open: the screenshot shows 诸琴暨's repost |
| 2020-04 (day unknown) | 孔潇一 (尚雯婕's producer) posts | screenshot ("今天 05:41") | day **unverified** |
| none found | Any statement by 尚雯婕 or her studio; any post by 韩真真's manager | Yuhan's search across platforms | absent as far as searched |
| 2020-05-06..09 | 腾讯娱乐 interviews: 韩真真 05-06, **厉娜 05-07**, 刘力扬 05-08, 唐笑 05-09 (唐笑 mentions "许飞和厉娜的矛盾"). Hashtag #厉娜回忆超女重聚细节# seen in a 05-07 post | article dates | seen |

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
  from different accounts; the one## Analysis (proposal, for discussion)
**Goal (Yuhan, 2026-12-11).** Of the hostility 许飞 received in this event, how much links to 厉娜, and through which
of three channels:

| Channel | What the comment ties 许飞 to | Can appear from | Anchor text (what the cues are checked against) |
|---|---|---|---|
| **S, stage 2020** | 厉娜's part on stage: speaking for 尚雯婕 after 许飞's question (aired), and the cut passage 许飞 describes | 04-03 (airing) | the episode transcript (being sought) |
| **K, like 2020** | 厉娜's like on 韩真真's post | 04-06 | the like itself (confirmed; original post or 诸琴暨's repost still open) |
| **I, interview 2020** | 厉娜's interview ("你不可以替代我们来发言", the 老CP remark); sub-code I-other for the other three, esp. 唐笑's "许飞和厉娜的矛盾" | 05-06 (05-07 for 厉娜's own) | the four articles |
| **N, 2012 narrative** | the old 背刺 / 告密 / 出卖 story, with or without 厉娜's name | any time | `docs/transcripts/balingshangxian-2012.md` and lexicon `source_2012` |

Plus **L0**: hostile to 许飞 with no link to 厉娜. A comment can carry several channels ("当年背刺厉娜，现在厉娜还替她
圆场" is N and S), so channels are multi-label and the shares do not sum to 100%.

Mapping onto design-draft 5.2: S and I are sub-codes of L1 (L1-S, L1-I); N is L2, and L3 when the narrative is
attributed to 厉娜's own statements (2012 episode, or the 2020 interview if it is cited for the narrative).
许飞's own post also names 厉娜 (point 5, about 厉娜's words on stage), so a comment echoing that passage codes S.

**Measures.** Per phase (A 04-03 airing to 许飞's post; B to 韩真真's post 04-06 10:56; C to the first interview 05-06; D
05-06..05-12, the interview week; E after), by comment time. 尚雯婕 never made a statement, so it is not a boundary.
The interviews come a month after the event, when comments under the April posts are few: the I channel is
measured mainly in posts about the interviews (hashtag #厉娜回忆超女重聚细节# and similar), not in the 40 posts.
1. hostile comments toward 许飞 (count, distinct authors, likes), and the share of each channel among them;
2. each channel's rate normalized by all comments in the same hours, so a burst of volume is not read as a shift;
3. the earliest S, I and N comment, and N before vs after the interview: whether the 2012 story was raised on
   its own or after 厉娜 spoke;
4. the same counts weighted by likes, since top comments are what readers saw.

**Validity checks built in.** An I-coded comment dated before the interview's publication is a coding error; the
rate of such errors measures the cue list. The lexicon finds candidates (recall); a seeded hand-coded sample of
hostile comments measures precision per channel; reported counts carry both.

**Order of work.**
1. Done 2026-12-11: episode transcript, interview dates, the statements that were never made. 厉娜's like
   confirmed (Yuhan, 2026-12-11). Still open (Yuhan is doing them): the first-wave sample (Yuhan agreed, 2026-12-11): s.weibo.com advanced search for
   许飞 尚雯婕 with a time range 04-03 00:00 to 04-05 18:00, split into ranges short enough to stay under 50 pages;
   the 综合 census of #厉娜回忆超女重聚细节# for the interview week.
2. Cue lists per channel, each checked against its anchor text; phases fixed with exact times; frozen before the
   40 HARs are read (Yuhan and Claude have already seen some comments; stated).
3. Yuhan exports the 40 HARs; `har` on each; lexicon pass; hand-coded sample; tables.

**Limits to state with any result.**
- A channel is counted only when the comment says it. A commenter moved by the 2012 story who does not mention it
  codes L0, so each channel's share is a lower bound.
- Co-occurrence in time is not cause: N after the interview may have been prompted by it or by the same news cycle.
- Survivorship: deleted comments (by authors, by 许飞 on her posts, by Weibo; "被吞评") are missing, and the missing
  share is unknown (11,502 shown vs 6,370 readable on IBW3rCxK5).
- The sample is comments under 营销号 posts in three hashtags, not Weibo. Phase A, where S should be strongest, is
  not in it: needs #王牌对王牌# or #尚雯婕# with a time range, or the show's own post.
- Near-identical posts and repeated comments inflate volume; count distinct authors as well as items.
