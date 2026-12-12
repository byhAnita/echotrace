# 《王牌对王牌》 2020: cue lists and phases (draft v0, 2026-12-12, for Yuhan's sign-off)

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
碰瓷, 搞事, 咄咄逼人 (repo2), 声讨 (episode), 尴尬, 情商, 一意孤行, 胡说八道, 任性, 不合群, 众人唾弃, 做人, 不择手段,
洗脚婢, 两面, 台上台下, 憨批, 演戏 (韩真真 interview), 搅合 (same).

**Target.** A comment counts as hostile to 许飞 only if it names her (Xufei) or answers a post or comment that does,
or is under her own post. Under a post about 厉娜 that names no one (the podcast, 厉娜's posts), a hostile comment
that names no one ("离那种小人远一点") is coded **unnamed target** and reported apart, never added to 许飞's count.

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
| L0-o | 碰瓷, 搞事, 咄咄逼人, 声讨, 一意孤行, 胡说八道, 任性, 炒作, 蹭热度, 尴尬 | hostile, no other channel | episode, repo2; seen in comments |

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
- **I before its date**: an I or I-other cue before 05-06 is a coding error and is counted as one.

## Phases (draft; Yuhan signs off)
| Phase | From | To | How exact |
|---|---|---|---|
| A | 2020-04-03 airing (hour **unverified**; until checked, 04-03 00:00) | 04-05 17:59, the first post saying "许飞刚发微博" | day-level start; end is the first evidence, the post itself may be some minutes earlier |
| B | 04-05 17:59 | 04-06 10:56, 韩真真's post | exact (post time) |
| C | 04-06 10:56 | 04-16 11:07 (海虾视频's post showing 许飞's) | upper bound; her post time is not known |
| D | 04-16 11:07 | 04-22 00:00 (podcast release day) | day-level |
| E | 04-22 00:00 | 05-06 00:00 (韩真真's interview day) | day-level |
| F | 05-06 00:00 | 05-13 00:00 | interview week, by design |
| G | 05-13 00:00 | | after |

Inside B, K cannot appear before 10:56 and is seen at 11:55 ("厉娜也点赞了"); the like is between the two. Comments
04-05 17:00-17:59 are flagged "boundary hour" and reported with both A and B in a sensitivity check.

## Not decided yet
- The airing hour (Yuhan: the official schedule, or the earliest Weibo post from the 04-03 broadcast).
- Whether 尴尬 is too broad for L0-o (it is also used of the whole scene, not of 许飞).
