# 《王牌对王牌》 2020: cue lists and phases (v1: signed off by Yuhan 2026-12-13)

Channels and codes are defined in `docs/wangpai-2020.md` (Analysis). Anchor excerpts: `docs/transcripts/wangpai-2020.md`.
Cues find candidates (recall); hand coding decides. A match never codes a comment by itself.

**What we had seen before drafting (stated).** Claude and Yuhan have read: comments in the one exported HAR
(IBW3rCxK5), the comments in the screenshots picked by 许飞's fans, and the anchors. Cues taken from those
comments rather than from an anchor are marked "seen in comments". The list is frozen before W1 rows 2-48 are read.

Matching follows `packs/lexicon.yaml`: both sides folded with `echotrace.normalize`; ASCII-only terms match as whole
words; other terms as substrings. `X + Y` means both in the same comment. "Lina" means any `lina_alias` term
(厉娜, 娜娜, ln, 霉); "Xufei" any `xufei_alias` term.

## Step 1: is the comment hostile to 许飞?
Candidates: the lexicon's `hostility` group, plus these event terms (seen in comments, or in the anchors as noted):
碰瓷, 搞事, 咄咄逼人 (repo2), 声讨 (episode), 情商, 一意孤行, 胡说八道, 任性, 不合群, 众人唾弃, 做人, 不择手段,
洗脚婢, 两面, 台上台下, 憨批, 演戏 (韩真真 interview), 搅合 (same).

**Target.** A comment counts as hostile to 许飞 only if it names her (Xufei) or answers a post or comment that does,
or is under her own post. Under a post about 厉娜 that names no one (the podcast, 厉娜's posts), a hostile comment
that names no one ("离那种小人远一点") is coded **unnamed target** and reported apart, never added to 许飞's count.

**Reunion atmosphere (R-atm, Yuhan 2026-12-13): not hostility.** 尴尬 and its kin are mostly said of the reunion as
a whole ("they are not that familiar, this reunion feels awkward"), aimed at everyone or at the scene, not at 许飞.
Such a comment is coded **R-atm** and counted as its own category, beside hostility, never inside it. The report
gives, per phase, how many comments are about the reunion's atmosphere and how many attack 许飞: two different
kinds of reception. A comment that blames the awkwardness on 许飞 ("许飞……让所有人尴尬") is L0-o (it may carry
R-atm too). Cues: 尴尬, 冷场, 不熟, 塑料, 生疏, 场面, 重聚 (尴尬: episode, repos, seen in comments; the rest
seen in comments or proposed, to be checked in the first hand-coding sample).
**Hashtag text is removed before matching.** Every post in #许飞回应超女重聚尴尬# carries 尴尬 in its hashtag, and
#许飞又搞事情# carries 搞事; cues are matched on the text with `#...#` spans stripped, the hashtag recorded apart.

## Step 2: channels (multi-label)
| Channel | Cues | Rule | From the anchor? |
|---|---|---|---|
| S-a | 替雯婕, 替尚雯婕, 说一句话, 内向, 解围, 圆场 | + Lina | 替雯婕说一句话, 内向: episode; 解围: repo1; 圆场: episode (stage direction) |
| S-c | 人品 | + (Lina or 回复 or 回了 or 私信) | repo1/repo2, 许飞's point 5 (shared core) |
| S-c | 心里没数 | + Lina | repo1 |
| K | 点赞, 赞了, 赞过, 点了赞, 赞了韩真真 | + Lina | the like is an act, not text: reporting words, seen in comments |
| M | 经纪人, 吴立琪, 老吴, 千吉 | none | the screenshots |
| G | 粉丝群, 私下问我, 使劲说, 狠狠地说, 不说别人, 说别人坏话, 一对一, 生存方式 | 粉丝群 + Lina; the rest alone | the fan-group crops |
| P | 两面人, 搬弄是非, 嚼舌根, 不背叛, 艺德, 内外兼修, 播客, 喜马拉雅, 电台 | alone | subtitles |
| P | 相由心生 | + (Lina or another P cue) | subtitles; 许飞 used it 04-16, so alone it is not P |
| I | 老cp, 站在一起, 搞点什么事情, 替代我们, 代替我们, 没吱声, 采访 | + Lina for 站在一起, 采访 | 厉娜's interview |
| I-other | 演戏, 搅合, 走得太近 | + (韩真真 or 唐笑 or 采访) | the three other interviews |
| N | lexicon `narrative`, `source_2012`; plus 捅刀, 高层, 解约, 好姐妹, 超女的瓜, 当年 | alone; L2, or L3 with an attribution cue | `balingshangxian-2012.md`; 捅刀..当年 seen in comments |
| N attribution (L3) | 访谈, 节目里说, 上节目, 八零上线, 采访中 | + an N cue | the 18:26 comment under row 47; the 05-07 article |
| L0-o | 碰瓷, 搞事, 咄咄逼人, 声讨, 一意孤行, 胡说八道, 任性, 炒作, 蹭热度 | hostile, no other channel | episode, repo2; seen in comments |
| R-atm (not hostility) | 尴尬, 冷场, 不熟, 塑料, 生疏, 场面, 重聚 | about the reunion or scene, no single target | see Step 1 |

## Known collisions (each one is a hand-coding rule)
- **搞事 / 搞事情**: L0-o before 05-07; from 05-07 also I (the interview's "搞点什么事情", hashtag #许飞又搞事情#). Code I
  only with Lina or another I cue.
- **说坏话**: G ("说别人坏话", the member's quote) or N ("xf去ln的高层说她坏话"). N when 高层/老板/公司 is present.
- **人品**: S-c with the rule above; "人品差" alone is the lexicon's general insult (L0).
- **好姐妹 / 当年**: N only with a betrayal word or an event; "当年关系最好" alone is not hostile.
- **炒作**: L0-o, but it is also a charge made against 厉娜's side ("为了热搜炒作吧"); check the target.
- **相由心生**: see the P rule.
- **搬弄是非**: P, but the 05-07 腾讯娱乐 article also uses it (journalists retelling the old story, "跑到高层面前搬弄是非").
  From 05-07, 搬弄是非 + 高层/雪藏 is N attributed to an interview (L3 by the design's rule), not P.
- **人品**: 唐笑 (05-09) says "这不是人品的问题"; a comment citing her is I-other, not S-c.
- **I before its date**: an I-other cue before 05-06 10:58, or an I cue before 05-07 11:05, is a coding error and is
  counted as one.
- **S before the airing**: an S cue before 04-03 21:10 is a coding error unless it answers a preview clip.

## Phases (Beijing time, UTC+8; signed off by Yuhan 2026-12-13)
| Phase | From | To | How exact |
|---|---|---|---|
| A | 2020-04-03 21:10, airing on 浙江卫视 (season 5 aired Fridays 21:10, per its 百度百科 entry) | 04-05 17:59, the first post saying "许飞刚发微博" | start from the schedule; end is the first evidence, the post itself may be some minutes earlier |
| B | 04-05 17:59 | 04-06 10:56:24, 韩真真's post | from the post id (see below), 2026-12-13 |
| C | 04-06 10:56 | 04-16 11:07 (海虾视频's post showing 许飞's; time seen in its screenshot) | upper bound; her post time is not known |
| D | 04-16 11:07 | 04-22 00:00 (podcast release day) | day-level; the 喜马拉雅 app shows only the day, and day level is enough: comments on the podcast all fall in E |
| E | 04-22 00:00 | 05-06 10:58 (韩真真's interview) | exact (article time) |
| F | 05-06 10:58 | 05-13 00:00 | interview week, by design. Article times: 韩真真 05-06 10:58, 厉娜 05-07 11:05, 刘力扬 05-08 11:11, 唐笑 05-09 11:13 (official pages, Yuhan) |
| G | 05-13 00:00 | | after |

Inside B, K cannot appear before 韩真真's post and is seen at 11:55 ("厉娜也点赞了"); the like is between the two.
Comments 04-05 17:00-17:59 are flagged "boundary hour" and reported with both A and B in a sensitivity check.

**The 10:56 / 11:56 conflict (settled 2026-12-13: 10:56).** The repost screenshot showed 韩真真's post at 10:56;
Yuhan saw 11:56 on the live post. A Weibo id carries its own creation time: (id >> 22) + 515483463 is the unix
time. On the 4,533 posts and comments in our HARs that formula is always within 2 s of `created_at` (+0800).
Post 4490666480990767 gives **2020-04-06 10:56:24 Beijing**, which also fits the comments at 11:38 and 11:55.
Why the live page showed 11:56 is not known (**unverified**; it is not her Stockholm time zone, which differs by 7
hours, not 1). `echotrace.sources.weibo.id_time`; `docs/TECH_NOTES.md`. Row 47's HAR is still needed for its
comments, and its `created_at` is checked against this when it lands.

## Frozen as (2026-12-13, before any of rows 2-48 was read)
`packs/wangpai-cues-1.0.0.yaml`, read by `echotrace.wangpai`. A test pins the file's SHA-256: a change is a new
version file, never an edit, and goes in the deviations list. The pack holds exactly the tables above:
- `hostile`: the Step 1 event terms (the lexicon's `hostility` group is added by the code).
- `r_atm`: the R-atm cues.
- `channels`, in the order of the table. Each rule has `cues` and an optional `with` (any one of them must also
  occur). `@name` means a lexicon group (`@lina_alias`, `@narrative`) or a channel found earlier in the file
  (`@N`, `@P`: another cue of that channel). N's attribution row is the channel `N-attr`.
- `unless_other_channel` (L0-o): found only when no other channel is.
- `not_before`: an S, K or I cue before its date (K: before 韩真真's post, per the Phases note) is reported as `early`, a coding error (Known collisions).
- `phases` and the `boundary` hour.

For each comment the code returns the hashtags (stripped before matching), the Step 1 terms, whether it names
许飞 or 厉娜, the cues per channel, the R-atm cues, `early`, the phase and the boundary flag. It codes nothing: the
target rule and every collision above stay with hand coding.

## Not decided yet
- R-atm's cues other than 尴尬, checked in the first hand-coding sample.
