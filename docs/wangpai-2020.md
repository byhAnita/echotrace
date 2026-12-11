# 《王牌对王牌》 2020: timeline, Weibo sample, analysis (draft for discussion)

Status: **draft, 2026-12-11.** The timeline and the counts below are recorded; the analysis in the last section is
a proposal under discussion with Yuhan, not pre-registered yet. It applies H4a (design-draft 3) to one event.

## Timeline
Times are Beijing time (UTC+8). "Source" says where each entry comes from; nothing here is inferred from comments.

| When | Event | Source | Status |
|---|---|---|---|
| 2020-03 | Recording. 尚雯婕 is the main guest; 厉娜, 许飞, 唐笑 and 韩真真 are brought on stage as a surprise for her. On stage 许飞 says the words that start the dispute; 厉娜 tries to ease the moment (Yuhan's account; a transcript of the episode is being sought) | 许飞's post ("3月录制"); Yuhan | **unverified** until the transcript |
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
  from different accounts; the one## Analysis (proposal, for discussion)
**Goal (Yuhan, 2026-12-11).** Of the hostility 许飞 received in this event, how much links to 厉娜, and through which
of three channels:

| Channel | What the comment ties 许飞 to | Can appear from | Anchor text (what the cues are checked against) |
|---|---|---|---|
| **S, stage 2020** | 厉娜's part on stage: easing the moment after 许飞's words | 04-03 (airing) | the episode transcript (being sought) |
| **I, interview 2020** | 厉娜's press interview ("你个人的想法不代表我们") | the interview's publication | the interview text (Yuhan's transcription; the WeChat article) |
| **N, 2012 narrative** | the old 背刺 / 告密 / 出卖 story, with or without 厉娜's name | any time | `docs/transcripts/balingshangxian-2012.md` and lexicon `source_2012` |

Plus **L0**: hostile to 许飞 with no link to 厉娜. A comment can carry several channels ("当年背刺厉娜，现在厉娜还替她
圆场" is N and S), so channels are multi-label and the shares do not sum to 100%.

Mapping onto design-draft 5.2: S and I are sub-codes of L1 (L1-S, L1-I); N is L2, and L3 when the narrative is
attributed to 厉娜's own statements (2012 episode, or the 2020 interview if it is cited for the narrative).
许飞's own post also names 厉娜 (point 5, about 厉娜's words on stage), so a comment echoing that passage codes S.

**Measures.** Per phase (A airing to 许飞's post; B to 尚雯婕's studio statement; C to 韩真真's post; D to the
interviews; E after), by comment time:
1. hostile comments toward 许飞 (count, distinct authors, likes), and the share of each channel among them;
2. each channel's rate normalized by all comments in the same hours, so a burst of volume is not read as a shift;
3. the earliest S, I and N comment, and N before vs after the interview: whether the 2012 story was raised on
   its own or after 厉娜 spoke;
4. the same counts weighted by likes, since top comments are what readers saw.

**Validity checks built in.** An I-coded comment dated before the interview's publication is a coding error; the
rate of such errors measures the cue list. The lexicon finds candidates (recall); a seeded hand-coded sample of
hostile comments measures precision per channel; reported counts carry both.

**Order of work.**
1. Yuhan: the episode transcript; times of 尚雯婕's studio statement and 韩真真's manager's post; interview dates.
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
