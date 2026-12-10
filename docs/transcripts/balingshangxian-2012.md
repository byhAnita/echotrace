# 《八零上线》 — 厉娜 episode (2012): transcript extraction

> **Status:** internal working copy. Before any public release, trim it to short excerpts
> (at most 60 characters each, per design draft §10.3) and check each line against the video.

## Source

| Field | Value |
|---|---|
| File | `data/raw/80s-online-ai-subtitle.json` (not committed) |
| SHA-256 | `efa78f7e61dc7b8159c69db7c4b2720d38260545b844422ab0c3afe7c9dedb1b` |
| Format | Bilibili-style AI subtitle (`type: AIsubtitle`, `version: sync-v1.5.0.4`), 747 segments, 0:09 to 29:59 |
| Video URL / uploader / upload date | **unknown, still to record** |
| Air date | 2012-07-01 (confirmed by maintainer, 2026-12-10) |

Clues inside the episode that agree with the date: she says it is the 7th year since her 2006 debut (02:36,
03:05); 微博 has been common "in the last two years" (18:29); last year's "虎妈…" drama
had not yet aired (12:01). All of these fit 2012 but do not pin a day.

## Limits of the ASR text

- **No speaker labels.** Lines below are given as **HOST** or **厉娜** by context only (maintainer will check them against the video). If a
  line's speaker matters to an argument, it is marked `(?)` and must be checked against the
  video.
- Known mis-recognitions: 丽娜 → 厉娜; 巴黎上线 → 八零上线; 新年之痒 → 七年之痒;
  `1月1`, `雷建涛` (host names, unverified); `小雪啊` (18:44, unverified).
- Song lyrics are flagged `music > 0.5` in the source and are excluded here.

## Finding 1: what the 2012 episode does and does not contain

A whole-file search (all 747 segments) finds **none** of these words:
许飞, 飞飞, 告密, 背刺, 插刀, 出卖, 打小报告, 律师函, 私活.

What the episode **does** contain:

1. **No name is given.** The person is described only as "a very good friend from when we
   were competing" (以前就是比赛的时候 / 很好的一个朋友).
2. **The act described:** the friend "went to the boss and said things about you"
   (他跑到老板面前去说了你什么什么).
3. **Source of her knowledge:** "you learn from the company" (你从公司知道说). She heard it
   second-hand from the company, not from the friend or from her own observation.
4. **Generalised, possibly more than once:** "这样的事情还不止一次" (27:25). This weakens a
   reading that points at exactly one person.
5. **"Fabricated" is said about 是非 (gossip) in general:** "有些是无中生有" (26:51).
6. **The word 背叛 is said once (27:01), probably by the HOST `(?)`,** as a summary
   ("对这种朋友间的背叛"), and 厉娜 answers "对啊". Whose word this is matters for
   neutral wording; check it against the video.
7. **The host prompted the topic.** The host asked whether her contract or career problems
   came from not getting along with someone (是因为你跟其中的某一个人不和吗, 25:30).
   The friend story is her answer to that question.
8. **The production team featured the line in the cold open** (00:39 to 00:46: "我们现在不是
   当年在舞台上比赛 / 我上你就下 / 你明白吗"). The show's own editing gave the passage prominence.

Points 2 and 3 match the 2026 account summarised in the design draft §1.3 (her attribution
"rests on what the company told her"). The details that appear only in later accounts
(paused second album, leak of private-gig information, three 律师函) are **absent from this
2012 episode**.

## Finding 2: a second, separate unnamed-peer anecdote (do not merge with Finding 1)

At 23:03 to 23:22, asked whether favoured artists inside the company looked down on her, she
says she experienced it but "不能说是谁" (cannot say who): someone who called her 娜姐 when
she was at her peak and later stopped speaking to her. This is a **different** story from the
friend who went to the boss. Codebook examples must not merge the two.

## Key passage (verbatim ASR, with corrections in [brackets])

Timestamps are mm:ss.ss from the start of the file. Speakers are inferred from context.

```
25:18 厉娜  其实就是这个合约吧
25:21 厉娜  我觉得就是就是艺人的这个合约的部分
25:24 HOST  这个艺人的话签合约哈 / 这究竟是出现什么样的问题 / 才会导致现在的这个状况
25:30 HOST  是因为你跟其中的某一个人不和吗
25:33 厉娜  你其实就是我就觉得这个行业是非很多
25:38 厉娜  就说这个是非是你没办法去去控制的
25:44 厉娜  就是别人要说你什么 / 或者是别人对你的喜好 / 就是这个是你没办法去控制的
25:51 厉娜  那我我也是一个 / 不喜欢去解释什么的人多
25:59 厉娜  那就就像我以前就是比赛的时候
26:03 厉娜  很好的一个朋友 / 一个朋友 / 那就是这么多年都是朋友嘛 / 这样子
26:09 厉娜  可是忽然间有一天你会发现说诶
26:14 厉娜  你从公司知道说他跑到老板面前去说了 / 你什么什么 / 你明白吗
26:20 厉娜  就是这样的是非是你没办法去控制的
26:23 厉娜  那我就会想说 / 为什么我们现在不是当年在舞台上比赛 / 我上你就下 / 你明白吗
26:33 厉娜  大家都是就是有各自的一个领域 / 我觉得就是谁也不干涉谁 / 谁也不会去伤害谁
26:40 厉娜  就是你为什么要有这样的一个行为呢 / 为什么要有这样的一个行为
26:46 厉娜  就是我是我真的很讨厌是非 / 而且是有些是无中生有
26:53 厉娜  就是令到你就觉得就是特别的无奈
26:57 (?)   可能陌生人说都算了 / 你还是一个曾经跟我关系这么好
27:01 HOST(?) 对这种朋友间的背叛
27:03 厉娜  对啊
27:05 HOST(?) 就让你想远离是非 / 你真的你真的就放下 / 我不管你
27:09 厉娜  我觉得是非不是你想远离就能远离的
27:12 厉娜  但是我觉得这样的人你可以远离这样的朋友 / 你可以远离
27:16 厉娜  那你可以选择说我不再继续了 / 就是我看透了
27:21 厉娜  就是就这么多年来就见这样 / 可能这样的事情还不止一次 / 那就算了
27:28 厉娜  我就远离朋友这样子
27:31 HOST  其实我觉得经过这一番谈论 ...
```

## Surrounding context (summarised, not quoted)

- 07:21 to 09:21: she cannot release music because it is not her decision; "在国内的某些公司来说会比较难";
  胳膊拧不过大腿.
- 20:35 to 22:43: after a 2008 change of company leadership she stopped being favoured; her
  monthly 通告 schedule is "always blank"; she will wait for the contract to end.
- 23:40 to 24:07: outside offers were told by the company that she had no time, though she
  did; "我不知道是不是故意的".

In this episode the main grievance is **with the company**. The friend story sits inside it as
one example of 是非 she cannot control.

## Consequences for the design (decided 2026-12-10, folded into design-draft §5.2, §5.4)

- **Lexicon (§5.4):** add the 2012 source phrases as L3 recall cues: 跑到老板面前, 老板面前,
  朋友间的背叛, 我上你就下, 无中生有, 远离这样的朋友, 八零上线 (and the ASR/typo variant
  八零後上线). The current narrative terms (告密, 背刺, 插刀) do not occur in the source.
- **L2/L3 definitions (§5.2):** L3 should require a reference to *this* episode or to a later
  厉娜 statement. Commenters who name 许飞 are performing the identification (对号入座)
  themselves; the source does not do it for them.
- **Timeline row (§1.3):** rewrite it neutrally as: "unnamed friend from the competition period
  reportedly spoke to the boss about her; she learned this from the company". Do not say
  "betrayal" in our own voice.
