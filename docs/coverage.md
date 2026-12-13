# Phase 0 coverage (EchoTrace)

Status (2026-12-13): Batch D step 4 was written from the Batch C data. Tiers 1-3 are merged; the crawl-all
corpus, M1-M6 and the hand check of the proxy are added below (M3/M4 as term counts: the proxy's precision is
under half). The first section was
committed before any crawl-all result was read, and must not be edited after that; changes go under
"Deviations" with a date and a reason.

**In short:**
- Old Tieba threads still open by id: 53-93% per creation year for 2006-2011, in all three forums. Before 2016
  they are no longer in any thread list, and 2013-2015 has no sampling frame at all.
- In the year before the 2012 broadcast, 厉娜吧 and 超级女声吧 lost most sampled threads (21% and 14% open);
  许飞吧 did not (83%).
- Narrative terms and the 2012 phrases are near absent, also in all 1,308,414 units of tiers 1-3.
- The hostile-term proxy is weak: 28 of 100 sampled hostile-term units are hostile, 0 toward 许飞. Of 148
  narrative-cue units, 7 refer to the 2012 story (2017 and 2026), none of the 130 before the broadcast.
- Weibo is blocked to anonymous access. 厉娜's own posts cover 2007-2010 and 2018-12 on, not 2012.
- Go/no-go: H1 go for Tieba only; H2 answerable for 许飞吧 only, under the adopted threshold; H3 no-go for now;
  H4 go for Tieba 2016-2026 only; H5 go from 2018-12 only.

## Pre-registered before the crawl-all results (frozen 2026-12-11)

Written by the main session on 2026-12-11, while the crawl session (`docs/crawl-all-plan.md`) was at C1 and no
tier-2 or tier-3 page had been read. The git commit that adds this section is the timestamp.

### What is known already (Batch C, measured)
With pages 1-10 and spread later pages plus floor comments, step 2's threads give 41,062 units and 飞雪吧's
13,560. The narrative terms and the 2012 phrases are near absent: in 2012-2013, 2,841 units of step 2's threads
contain one 2012 phrase and no narrative term except 好朋友 (`docs/SOURCES.md`, step 8). Yuhan's expectation
(2026-12-11) is that hostility linked to 厉娜 is rare. The crawl-all comparison below is meant to test that
expectation, not to confirm it.

### Term list
`packs/lexicon.yaml` version **0.2.0**, as committed with this section. It adds three groups to the 0.1.0 seed:
- `hostility`: general insults and contempt (恶心, 不要脸, 去死, 脑残, 白莲花 …);
- `identity_slur`: slurs about gender expression or sexuality. Counted, never quoted (design-draft 5.3);
- `events`: cues for the disputed events of design-draft 5.3 other than 2012 (耍大牌, 刷票, 尚雯婕 …).

`context_dependent` now flags 13 terms, among them 好朋友, 炒作, 丑, 讨厌 and 心机. A flagged term is counted
and shown, but it never enters the hostile-term proxy below.

**Frozen:** after crawl-all results are read, a term is added or removed only as a new lexicon version, with
counts shown under both versions, under "Deviations".

### Units, periods and sets
- **Unit:** one floor, one floor comment, or one thread title, each counted once by id. A unit's time is its own
  time in China time (UTC+8). A title takes the thread's creation time.
- **Periods** (design-draft 4): P0 up to 2012-06-30; P1 2012-07-01 to 2019-12-31; P2 2020-01-01 to 2025-12-31;
  P3 2026 onward. The 《后会友期》 broadcast date is not verified, so the whole of 2026 is P3 and is reported
  separately (design-draft 3, post-《后会友期》 caveat).
- **Sets.** The rate sets are A and B; C never enters a rate.
  - **A:** step 2's threads, all pages and floor comments (tiers 2 and 3).
  - **B:** 飞雪吧's sampled threads, all pages and floor comments (tier 2).
  - **C:** tier 1, the threads found by title. It is chosen by its terms, so it never enters a rate. It answers
    existence and earliest date only.
- **Forum:** a step-2 thread belongs to the forum of the snapshot that listed it: 许飞吧, 厉娜吧 or 超级女声吧.

### Measures
For each measure, every count is given with its denominator and a Wilson 95% interval, per period and per set A
or B. Each is given per unit and per distinct author.
- **M1 Terms per year.** For each term, the number of units that contain it, per year, out of all units that
  year. This is the 5.4 term-drift table on the full text.
- **M2 Hostile-term units (H).** A unit is in H when it contains a `hostility` or `identity_slur` term that is
  not flagged context-dependent. Given per year and per forum, together with H ∩ `xufei_alias`.
- **M3 Link cues within H (the lexical stand-in for H1).** These shares are measured within H:
  - **cue-L1:** the unit contains a `lina_alias` term;
  - **cue-L2:** it contains a `narrative` term (unflagged) or a `source_2012` phrase;
  - **cue-L3:** it contains both.

  The same shares are also given with the unit's whole thread as context. That is, a cue counts when it appears
  anywhere in the same thread up to and including the unit, as an upper bound.
- **M4 Other reasons within H.** The share of H with an `events` term, and the share with neither an `events`
  term nor a link cue.
- **M5 Precedence (stand-in for H2).** For each forum, the earliest dated unit with a cue-L2 term, and the
  counts of cue-L2 units before and after 2012-07-01. This is reported with the survival rate of the creation
  year of each such unit (step 2).
- **M6 The P2 settling measurement.** The rate per unit of cue-L2 and of H in the two giant threads (tier 3),
  against the rest of set A (`docs/PROPOSALS.md` P2).

### Check on the proxy before any reading
Before any M2-M4 number is written up, the main session reads a seeded random sample of 100 H units (seed
20261211; set A and set B pooled, P0-P2). Each unit is coded by hand:
- whether it is hostile, and whether toward 许飞;
- for every cue-L2 unit, up to 200, whether the cue refers to the 2012 story.

The precision found is reported next to M2-M4. If fewer than half of the sampled H units are hostile toward
anyone, M3 and M4 are reported only as counts of terms, not as shares of hostility. Units with an
`identity_slur` term are coded but never quoted.

### How the result will be worded
- This is lexical recall over the threads that survive. It measures cues, not L-levels: no M3 share is an H1
  answer.
- What it can show: whether 厉娜 cues and narrative cues are common or rare in hostile-term units, in the
  threads that survive.
- What it cannot show: hostility in deleted threads, on Weibo, or in words outside the lexicon. Nor can it
  show that hostility is unrelated to 厉娜.
- Every share is printed with its interval and its n. No threshold turns a share into a verdict.

### Tier 1: the title search
Fixed before the search is run:
- **Titles searched:** only titles that are already held, from:
  - the Wayback list pages (step 1);
  - the creation-sorted, featured and reply-sorted lists of step 3;
  - the 飞雪吧 lists of step 7.
- **Match:** the title contains an unflagged term from `narrative`, `source_2012`, `hostility`,
  `identity_slur` or `events`, or both a `xufei_alias` and a `lina_alias` term.
- **Queue:** matching threads that are not in tier 2 or 3, sorted by thread id. A match that comes only from
  `hostility` or `identity_slur` is marked as such, so that Yuhan can approve the narrower queue alone.

## Tier 1: the title search, result (step 2, 2026-12-11)
Measured, 0 requests: `scripts/phase0/title_search.py`, lexicon 0.2.0, rule `echotrace.tier1.match_title`.
Titles from the runs named above; every page parsed. A tid seen in several lists counts once, under the first
forum it was seen in.

| Forum | Titles held | Match | Already tier 2/3 | Queued | of which hostile-only |
| --- | --- | --- | --- | --- | --- |
| 许飞吧 | 2,308 | 4 | 0 | 4 | 0 |
| 厉娜吧 | 2,027 | 11 | 2 | 9 | 7 |
| 超级女声吧 | 1,220 | 49 | 14 | 35 | 8 |
| 飞雪吧 | 2,823 | 70 | 5 | 65 | 0 |
| 飞雪王道吧 | 2 | 0 | 0 | 0 | 0 |
| **All** | 8,380 | 134 | 21 | **113** | 15 |

- Queue: `data/crawl_queue/tier1.txt` (113 tids; Yuhan's approval line added 2026-12-11, cap 600); without hostile-only matches:
  `tier1_narrow.txt` (98). Per-tid terms: `data/phase0/tier1_titles.csv` (gitignored, no titles copied).
- What matched (queued threads; a thread can carry several terms):
  - 许飞吧: 踢馆 2, p图 1, and one title naming both 许飞 and 厉娜. No narrative or `source_2012` term.
  - 厉娜吧: 白莲花 4, 滚吧 3, 雪藏 1, and one alias pair.
  - 超级女声吧: 尚雯婕 21, 厉娜 5 and 许飞 5 (pairs), 耍大牌 1, 黄晓明 1, p图 2, and 8 threads with a hostile or slur term.
  - 飞雪吧: almost all are alias pairs (厉娜 51, 许飞 50, 飞飞 10, 娜娜 9), as expected in the duo's own
    forum; narrative terms 发卖 1, 雪藏 1, 对号入座 1.
- Narrative or `source_2012` terms in queued titles: 4 threads (3 in 飞雪吧, 1 in 厉娜吧), none in 许飞吧.
- Size: about 196 pages for the whole queue (**estimate**: largest reply count any list showed, 30 floors a
  page; old Wayback counts can be stale), plus about 0.5 comment pages per page (step 8's ratio), so roughly
  300 requests, about 15 minutes at 3 s.

## Coverage per venue and year (Batch C, measured)
Tables printed by `scripts/phase0/coverage_tables.py` (0 requests) from the derived CSVs of `survival.py summary`
and `thread_text.py --deep` (both sources). Runs and manifest SHA-256 values: `docs/SOURCES.md`, steps 2, 7 and 8.
Intervals are Wilson 95% (`echotrace.stats.wilson`).

### Survival by creation year (step 2)
Sampling frame: threads listed on dated Wayback snapshots of each forum's front page (3,342 threads; 35 sampled per
forum and snapshot year). Each cell is opened/sampled. A gone thread's year is bounded by the ids of its opened
neighbours; when the bounds span two years, it is counted under "uncertain".

| Creation year | 许飞吧 | 厉娜吧 | 超级女声吧 |
| --- | --- | --- | --- |
| 2004 | – | – | 1/1 = 100% [21%, 100%] |
| 2005 | – | – | 21/25 = 84% [65%, 94%] |
| 2006 | 9/11 = 82% [52%, 95%] | 14/15 = 93% [70%, 99%] | 27/37 = 73% [57%, 85%] |
| 2007 | 9/11 = 82% [52%, 95%] | 43/56 = 77% [64%, 86%] | 25/36 = 69% [53%, 82%] |
| 2008 | 20/37 = 54% [38%, 69%] | 25/32 = 78% [61%, 89%] | 20/36 = 56% [40%, 70%] |
| 2009 | 29/36 = 81% [65%, 90%] | 35/41 = 85% [72%, 93%] | 19/24 = 79% [60%, 91%] |
| 2010 | 27/35 = 77% [61%, 88%] | 30/33 = 91% [76%, 97%] | 17/32 = 53% [36%, 69%] |
| 2011 | 28/34 = 82% [66%, 92%] | 28/35 = 80% [64%, 90%] | 11/16 = 69% [44%, 86%] |
| 2012 | 30/36 = 83% [68%, 92%] | 5/24 = 21% [9%, 40%] | 5/35 = 14% [6%, 29%] |
| 2013-2015 | 5/5 = 100% [57%, 100%] | 1/2 = 50% [9%, 91%] | 2/2 = 100% [34%, 100%] |
| 2016 | 12/37 = 32% [20%, 49%] | 25/33 = 76% [59%, 87%] | 25/48 = 52% [38%, 66%] |
| 2017 | 18/27 = 67% [48%, 81%] | 21/26 = 81% [62%, 91%] | 1/1 = 100% [21%, 100%] |
| 2018 | 21/27 = 78% [59%, 89%] | 7/7 = 100% [65%, 100%] | 1/2 = 50% [9%, 91%] |
| 2019 | 24/32 = 75% [58%, 87%] | 22/24 = 92% [74%, 98%] | 2/3 = 67% [21%, 94%] |
| 2020 | 23/31 = 74% [57%, 86%] | 13/13 = 100% [77%, 100%] | 3/3 = 100% [44%, 100%] |
| 2021 | 7/12 = 58% [32%, 81%] | 4/4 = 100% [51%, 100%] | 5/11 = 45% [21%, 72%] |
| 2022 | 2/16 = 12% [3%, 36%] | 2/2 = 100% [34%, 100%] | 3/5 = 60% [23%, 88%] |
| 2023 | 7/21 = 33% [17%, 55%] | 1/14 = 7% [1%, 31%] | 4/10 = 40% [17%, 69%] |
| 2024 | 9/10 = 90% [60%, 98%] | 20/35 = 57% [41%, 72%] | 5/8 = 62% [31%, 86%] |
| 2025 | 2/2 = 100% [34%, 100%] | – | – |
| uncertain | 0/17 | 0/4 | 0/15 |

How to read it:
- Survival is measured against threads that once reached a forum's front page, not against all threads. It is
  an upper bound for threads that never got replies (**assumption**, not measured).
- **The year before the broadcast.** The 2012 cells of 厉娜吧 and 超级女声吧 are threads created before the
  2012-07-01 broadcast: they come from the snapshots of 2012-06-05 and 2012-04-19. 许飞吧's 2012 cell draws on
  the snapshots of 2012-01-20, 2012-05-05 and 2012-07-18, and 23 of its 30 opened threads were created before
  2012-07-01.
  - 2011 and 2012 together: 许飞吧 58/70 = 83% [72%, 90%]; 厉娜吧 33/59 = 56% [43%, 68%]; 超级女声吧
    16/51 = 31% [20%, 45%].
  - Each low 2012 cell is one snapshot, so it may be one deletion event rather than a yearly rate
    (**unverified**).
- **2013-2015 has no frame.** No Wayback snapshot exists for those years, and the creation-sorted list stops at
  2016-03 (许飞吧) or 2016-08 (厉娜吧). The 9 threads in that row were found by chance, not sampled.
- 飞雪吧 is not in this table. Its sample came from today's lists, which hold only surviving threads, so its
  survival cannot be measured. Its lists hold 10 threads dated 2011-2012 (by list date, which can be later than
  the real creation date).

### Text read per venue and period (step 8)
Units (floors and floor comments) by the unit's own year in China time; in brackets, the threads with a unit in
that period. Pages 1-10 of every opened thread plus spread later pages, and all comments of those floors.

| Period | 许飞吧 | 厉娜吧 | 超级女声吧 | 飞雪吧 |
| --- | --- | --- | --- | --- |
| 2004-2011 | 6,647 (156) | 13,439 (216) | 7,294 (204) | 12,578 (351) |
| 2012 | 1,267 (41) | 308 (16) | 63 (10) | 39 (4) |
| 2013-2019 | 7,443 (144) | 1,382 (122) | 1,637 (45) | 99 (21) |
| 2020-2025 | 1,172 (95) | 98 (61) | 249 (84) | 320 (49) |
| 2026 | 41 (17) | 20 (7) | 2 (1) | 524 (81) |

Totals: step 2's threads 41,062 units (6,040 authors), 飞雪吧 13,560 (1,953 authors). In 2012, the year of the
broadcast, 厉娜吧 and 超级女声吧 together give 371 units.

## Term per year (design-draft 5.4, measured)
Units containing each term, lexicon 0.2.0, same text as above. Only terms with at least one hit are shown.
2012 is its own column because it holds both pre- and post-broadcast days. Per-year values:
`data/phase0/terms_by_year_deep.csv` and `terms_by_year_feixueba_threads_deep.csv` (gitignored).

These are term counts (M1), not hostility: the hand check of the hostile-term proxy ("Check on the proxy",
above) has not been made. `identity_slur` terms are shown only as a group total.

**Step 2's threads (set A so far):**

| Term (group) | 2004-2011 | 2012 | 2013-2019 | 2020-2025 | 2026 | all |
| --- | --- | --- | --- | --- | --- | --- |
| (units) | 27,380 | 1,638 | 10,462 | 1,519 | 63 | 41,062 |
| 无中生有 (source_2012) | 1 | 0 | 2 | 0 | 0 | 3 |
| 不止一次 (source_2012) | 1 | 0 | 0 | 0 | 0 | 1 |
| 80上线 (source_2012) | 0 | 1 | 0 | 0 | 0 | 1 |
| 告密 (narrative) | 0 | 0 | 1 | 0 | 0 | 1 |
| 出卖 (narrative) | 1 | 0 | 0 | 0 | 0 | 1 |
| 雪藏 (narrative) | 1 | 0 | 4 | 0 | 0 | 5 |
| 对号入座 (narrative) | 1 | 0 | 0 | 1 | 0 | 2 |
| 好朋友 (narrative, flagged) | 16 | 1 | 5 | 0 | 0 | 22 |
| 恶心 (hostility) | 45 | 0 | 2 | 0 | 0 | 47 |
| 不要脸 (hostility) | 27 | 0 | 3 | 0 | 0 | 30 |
| 去死 (hostility) | 21 | 0 | 0 | 0 | 0 | 21 |
| 脑残 (hostility) | 7 | 0 | 18 | 0 | 0 | 25 |
| sb (hostility) | 18 | 0 | 4 | 0 | 0 | 22 |
| 白莲花 (hostility) | 0 | 0 | 21 | 0 | 0 | 21 |
| 虚伪 (hostility) | 15 | 0 | 1 | 0 | 0 | 16 |
| other unflagged `hostility` terms (13) | 25 | 0 | 15 | 1 | 0 | 41 |
| 讨厌 (hostility, flagged) | 135 | 2 | 16 | 0 | 0 | 153 |
| 丑 (hostility, flagged) | 59 | 3 | 4 | 4 | 0 | 70 |
| 尚雯婕 (events) | 95 | 0 | 7 | 2 | 0 | 104 |
| 踢馆 (events) | 0 | 0 | 5 | 0 | 0 | 5 |
| **narrative, unflagged, sum** | 3 | 0 | 5 | 1 | 0 | 9 |
| **source_2012, sum** | 2 | 1 | 2 | 0 | 0 | 5 |
| **events, sum** | 97 | 0 | 12 | 3 | 0 | 112 |
| **hostility, unflagged, sum** | 158 | 0 | 64 | 1 | 0 | 223 |
| **identity_slur, sum** | 28 | 0 | 3 | 8 | 0 | 39 |

**飞雪吧 (set B so far):**

| Term (group) | 2004-2011 | 2012 | 2013-2019 | 2020-2025 | 2026 | all |
| --- | --- | --- | --- | --- | --- | --- |
| (units) | 12,578 | 39 | 99 | 320 | 524 | 13,560 |
| 不止一次 (source_2012) | 3 | 0 | 0 | 0 | 0 | 3 |
| 八零上线 (source_2012) | 0 | 0 | 0 | 0 | 1 | 1 |
| 告密 (narrative) | 0 | 0 | 0 | 0 | 3 | 3 |
| 出卖 (narrative) | 5 | 0 | 0 | 0 | 1 | 6 |
| 雪藏 (narrative) | 0 | 0 | 0 | 0 | 1 | 1 |
| 对号入座 (narrative) | 1 | 0 | 0 | 0 | 0 | 1 |
| **narrative, unflagged, sum** | 6 | 0 | 0 | 0 | 5 | 11 |
| **source_2012, sum** | 3 | 0 | 0 | 0 | 1 | 4 |
| **events, sum** | 20 | 0 | 0 | 0 | 0 | 20 |
| **hostility, unflagged, sum** | 40 | 0 | 0 | 1 | 1 | 42 |
| **identity_slur, sum** | 0 | 0 | 0 | 0 | 0 | 0 |

A group sum adds term hits, so a unit with two terms of one group counts twice. The full rows, including every
flagged term, are printed by the script.

What the table says about term drift:
- **Drift cannot be estimated from this text.** Every narrative and `source_2012` term has 0 to 5 hits in any
  period. 背刺, 插刀, 打小报告, 卖队友, 白眼狼, 律师函 and 私活 have none at all. A term-per-year curve needs
  more hits than that.
- So the 5.4 worry (a term that is rare before 2016 being the only recall path for early items) cannot be checked
  on Tieba front-page threads. It stays open, and the tier-1 title search (set C) is the place it can still
  show up.
- The general hostile terms do appear, mostly in 2004-2011, when the most text was read. 尚雯婕 (an `events`
  cue) is the most frequent cue of all; that is expected, since she was a fellow 2006 contestant (from memory, **unverified**) and is
  discussed for many reasons.
- Before 2012, set A has 5 cue-L2 term hits in 27,380 units (出卖, 雪藏, 对号入座, 无中生有, 不止一次, once
  each), and 飞雪吧 has 9 (出卖 5, 对号入座 1, 不止一次 3). All are everyday words. Whether any of them refers to
  许飞 and 厉娜 is read by hand under M5 and the proxy check; until then they count as term hits, not as early
  narrative.

## Wayback (measured, Batch B and step 1)
- **List pages:** 85 dated snapshots of the three forums' front pages, 2007-2012 and 2016-2024, all parsed; none in
  2013-2015. They are the sampling frame for 2006-2012 (3,342 threads).
- **Thread pages:** 0 of 3 sampled 2012 threads have a capture (n = 3, indicative only). Wayback is not a source
  of thread text, only of dated thread ids.
- 飞雪王道吧 and 06超女吧 have no capture (the second name is **unverified**).

## Weibo (blocked)
Anonymous access to m.weibo.cn redirects to the Sina Visitor System, which needs JavaScript and cookies; the
Fetcher runs neither (D2, 2026-12-10). Weibo comment depth was not measured. Any Weibo route needs a decision in
Phase 2 (design-draft 14, Q4). For H5, the Baidu mirror of 厉娜's Weibo starts on 2018-12-07, and her Sina blog
covers 2007-2010 (per Fanchive's docs, not measured here).

2026-12-11: Yuhan asked for the comments on 许飞's own Weibo, where she reports hostility around 《王牌对王牌》 (2020)
and the P图 dispute (`docs/leads.md`). Still blocked anonymously; the routes are in design-draft 14 Q4.

## Authors (L4 input, measured)
Units per author, in the text read (author id 0, anonymous or deleted, left out):

| Units by one author | step 2's threads | 飞雪吧 |
| --- | --- | --- |
| 1 | 3,706 | 1,007 |
| 2 | 848 | 286 |
| 3-5 | 678 | 288 |
| 6-10 | 347 | 148 |
| 11-50 | 347 | 190 |
| 51 or more | 114 | 34 |
| **authors** | 6,040 | 1,953 |

- The top 10 authors wrote 15.3% of step 2's units and 20.7% of 飞雪吧's; the top 1% of authors wrote 38.7% and
  26.9%. Every headline number must be given per author as well as per unit (design-draft 4).
- **For the L4 rule (design-draft 5.2), 厉娜吧 per (author, calendar year):** 2,602 author-years. Of these, 1,502 wrote 1 unit,
  366 wrote 2, 354 wrote 3-5, 154 wrote 6-10, 177 wrote 11-50 and 49 wrote 51 or more. So 226 (8.7%) wrote at
  least 11 units in a year, and 380 (14.6%) at least 6. A calendar year stands in for the rule's 12-month
  window.
- These counts come from sampled threads only, so each author's real activity is higher. N must be set on the
  full crawl of 厉娜吧 (Phase 2), not on this sample.
- **Adopted (Yuhan, 2026-12-11):** N is the value that puts an author in the top 10% of 厉娜吧's author-years in
  that crawl; the sensitivity runs use the top 5% and the top 20%. On this sample, the top-10% value is about 11
  (**estimate**).

## H2 threshold (adopted by Yuhan, 2026-12-11)
H2 asks whether the narrative appeared before 2012-07-01. For each forum, H2 is reported as answerable only if
both hold:
1. **Survival:** for threads created 2011-01-01 to 2012-06-30, the lower Wilson 95% bound of the share still
   opening by id is at least 50%;
2. **Depth:** at least 1,000 units dated in that window have been read (in set A).

Otherwise H2 is reported as "not answerable" for that forum. When it is answerable and nothing is found, the result
is worded as an upper bound on the rate in the surviving text (3/n), with the survival next to it, never as
"absent".

Against today's numbers (2011 and 2012 creation years, as the closest cells):
- 许飞吧: survival 83% [72%, 90%], passes; depth is checked on set A after the crawl.
- 厉娜吧: 56% [43%, 68%], fails;
- 超级女声吧: 31% [20%, 45%], fails.
- 飞雪吧: survival cannot be measured, so it is not answerable under this rule.

So H2 can only be answered for 许飞吧, the forum least likely to keep hostility toward 许飞 (design-draft 6.2,
asymmetric deletion). That limit goes into the H2 wording.

## Go/no-go per research question (final for Phase 0, 2026-12-13; M2-M6 and the proxy check below)
| Question | Decision | Why |
| --- | --- | --- |
| H1 Share | **Go on Tieba as counts, not shares; Weibo by hand (D5) is the main source for 2020** | Text with dated posts opens for 2006-2012 and 2016-2026; 2013-2015 has no frame. On Tieba the hostile-term proxy has precision 28% [20%, 37%] and 0 of 100 sampled units are hostile toward 许飞, so by the frozen rule M3/M4 are term counts, and an L-level share needs hand coding, not the lexicon. Story references are 7 units in 1.3 million. |
| H2 Precedence | **Go for 许飞吧 only** (under the adopted threshold) | 厉娜吧 and 超级女声吧 lost most threads created in the half-year before the broadcast. Result so far: 0 of 130 pre-broadcast cue-L2 units in sets A and B refer to the story (upper bound 2.87%); earliest story reference found: a 厉娜吧 floor of 2017-01-24. |
| H3 Origin & spread | **No-go for now** | It needs more than one venue. Only Tieba is reachable, and L2+ items are too few to trace a first appearance. Revisit if Phase 2 opens Weibo or Douban. |
| H4 Continuity | **Go for Tieba 2016-2026; no-go for 2012-2015** | The creation-sorted list is nearly complete from 2016 (124 of 125 survivors listed in 许飞吧), so it can serve as a full frame. 2013-2015 has none, and the 2020-2025 bursts named in design-draft 3 likely happened on Weibo (**assumption**). |
| H5 厉娜's later conduct | **Go from 2018-12-07 only** | Her own posts are reachable through the Baidu mirror from 2018-12-07 and the blog for 2007-2010. 2012-2018 has no own-post data. Port in Phase 2. |

## Crawl-all measures (M1-M6) and the proxy check (2026-12-13)
Tiers 1-3 are merged (61cd775). Built offline by `scripts/phase0/crawl_corpus.py` (`build`, `tables`, `sample`)
with the measure definitions in `backend/src/echotrace/measures.py` (tested; each guard seen RED under mutation).
Tier membership comes from `crawl_all.py` itself (imported), so it cannot drift from what was crawled. Lexicon
**0.2.0** throughout, as frozen; 0.3.0 counts are in `data/phase0/crawl_terms_by_year_lexicon_0.3.0.csv`
(exploratory, not written up yet).

The proxy check was made before M2-M4 were read (frozen rule): `data/phase0/proxy_check.csv` (local, codes
filled in, SHA-256 `0139574402876b50...`), 100 of the 1,803 H units of sets A and B in P0-P2 (seed 20261211) and
all 148 cue-L2 units of sets A and B (fewer than the cap of 200). The pool size 1,803 is an M2 count and was seen
when the sample was drawn; no other M2-M4 number was read before the codes were written. Coded by Claude (main
session), 2026-12-13, one reader, no second coder: **not checked by Yuhan**.

### Proxy check (hand-coded, measured on the sample)
**Hostile (toward anyone): 28/100 = 28.00% [20.14%, 37.49%]. Fewer than half, so under the frozen rule M3 and M4
are reported below only as counts of terms, not as shares of hostility.** Toward 许飞: 0/100 = 0% [0%, 3.70%].

| Sampled H units by forum | Hostile | Note |
| --- | --- | --- |
| A 超级女声吧 | 24/30 = 80.00% [62.69%, 90.49%] | at contestants, judges, the show, other fan groups |
| A 厉娜吧 | 4/61 = 6.56% [2.58%, 15.68%] | mostly banter among fans (去死, 恶心 as jokes); 31 of the 61 are from giant 159646669 (1 hostile) |
| A 许飞吧 | 0/7 | all from one fan "family" chat thread, banter |
| B 飞雪吧 | 0/2 | fiction; a fan's copy of a Weibo exchange |

By period: P0 17/85, P1-P2 11/15. Units with an `identity_slur` term: 4 sampled, 3 hostile (coded, not quoted).
Coding rule used: hostile = an insult or attack aimed at a person or group (also a show or its judges), as the
thread context reads it; jokes between fans, self-mockery, fiction and non-personal uses (恶心 as nausea) are not
hostile. For "回复：N楼" one-liners the preceding floors were read.

**Cue-L2 units (all 148): refer to the 2012 story 7 = 4.73% [2.31%, 9.44%];** name the episode only 3; ordinary
words 138 (出卖 in fan banter, 不止一次 in a repeated 超女 complaint, 对号入座 in fiction disclaimers, song lyrics).
The 7 are one 厉娜吧 floor from 2017 and six 飞雪吧 floors from 2026-11. **Before 2012-07-01: 0 of 130 cue-L2 units
refer to the story (0% [0%, 2.87%]).** From 2012-07-01: 7 of 18 (38.89% [20.31%, 61.38%]).

Two leads, **not verified**, kept out of the measures: a 厉娜吧 floor dated 2012-04-29 recalls 厉娜 saying on
"80上线" that her next drama role is a villain, so either she appeared on the show before 2012-07-01 or that is a
different programme; and a 厉娜吧 floor of 2012-07-25 links a Youku video it calls 80上线 (id in the local file,
unit 205). Both are in `docs/leads.md`.

### M2 (H, term proxy, precision 28% as above)
| Set, group | H units, all periods | P0 | P1 | P2 | P3 | H and xufei_alias |
| --- | --- | --- | --- | --- | --- | --- |
| A all | 1,719/1,271,913 = 0.14% | 1,536 | 173 | 10 | 0 | 18 |
| A 许飞吧 | 202/95,242 | 161 | 40 | 1 | 0 | 9 |
| A 厉娜吧 | 1,080/1,108,005 | 1,055 | 25 | 0 | 0 | 4 |
| A 超级女声吧 | 437/68,666 | 320 | 108 | 9 | 0 | 5 |
| B 飞雪吧 | 85/28,946 = 0.29% | 83 | 0 | 1 | 1 | 48 |

Authors with an H unit: A 407 of 16,284; B 30 of 2,439. With a precision of 28% and 0 of 100 toward 许飞, these
are counts of hostile words, not of hostility toward 许飞.

### M3 and M4 (counts of terms within H; not shares, by the frozen rule)
- cue-L1 (a lina_alias term in the unit): A 115, B 26. cue-L2: A 3, B 0. cue-L3: 0 and 0.
- Thread context (cue anywhere earlier in the thread): cue-L1 A 1,421, B 66; cue-L2 A 980, B 17. This measures the
  forum, not the unit: in 厉娜吧 1,071 of 1,080 H units sit in threads that name 厉娜 (titles do), and the cue-L2
  context hits come from the ordinary-word 出卖 / 不止一次 floors above.
- M4 events: A 2, B 2. Neither events nor a link cue: A 1,599, B 59.
Per group and period: `data/phase0/crawl_measures.csv`.

### The corpus (measured)
Corpus file SHA-256 `80c5ab8477ddc6b3...` (`data/phase0/crawl_corpus.jsonl`, 1,308,414 units). Have-index: 67,302
pages and 3,232 comment pages held, 0 manifest files absent, 5 stored refusals left out (a later good copy
counts). Every opened thread of sets A and B has all its pages: A 64,767 of 64,767, B 1,672 of 1,672.

| Set | Threads | Units | Titles / floors / comments | Authors | P0 | P1 | P2 | P3 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A (step 2, tiers 2-3) | 775 | 1,271,913 | 775 / 1,265,657 / 5,481 | 16,284 | 1,230,652 | 37,427 | 3,771 | 63 |
| B (飞雪吧, tier 2) | 357 | 28,946 | 357 / 28,301 / 288 | 2,439 | 27,857 | 151 | 359 | 579 |
| C (tier 1, by title) | 104 opened, 9 gone | 7,555 | 104 / 7,406 / 45 | 1,030 | 7,224 | 124 | 22 | 185 |

Set A by forum: 许飞吧 95,242 units (282 threads), 厉娜吧 1,108,005 (296), 超级女声吧 68,666 (197). **The two giants
are both 厉娜吧 threads** (159646669, created 2007-01-01, 251,845 units; 720545719, created 2010-02-27, 248,577),
so 39% of set A is two threads of one forum, almost all P0. Rates for set A are given with and without them.

### M1 terms per year (cue terms, units; set A)
| Term (group) | to 2011 | 2012 | 2013-2019 | 2020-2025 | 2026 |
| --- | --- | --- | --- | --- | --- |
| all units | 1,214,944 | 20,501 | 32,634 | 3,771 | 63 |
| 厉娜 (lina_alias) | 86,950 | 173 | 1,138 | 14 | 0 |
| 娜娜 (lina_alias) | 7,199 | 2 | 225 | 2 | 1 |
| ln (lina_alias) | 6,754 | 1 | 0 | 0 | 0 |
| 出卖 (narrative) | 70 | 0 | 1 | 0 | 0 |
| 告密 | 7 | 1 | 1 | 0 | 0 |
| 雪藏 | 3 | 0 | 4 | 0 | 0 |
| 对号入座 | 4 | 0 | 0 | 2 | 0 |
| 打小报告, 白眼狼, 插刀 | 4, 4, 3 | 0 | 0 | 0 | 0 |
| 不止一次 (source_2012) | 15 | 0 | 0 | 0 | 0 |
| 无中生有 (source_2012) | 3 | 0 | 2 | 0 | 0 |
| 80上线 (source_2012) | 0 | 3 | 0 | 0 | 0 |
| 好朋友 (narrative, flagged) | 208 | 9 | 16 | 0 | 0 |

No other narrative or source_2012 term has a hit in set A. Set B: 出卖 10, 对号入座 4, 不止一次 3, 告密 3 (all 2026),
八零上线 1 (2026), 雪藏 1 (2026). Per-author counts and all other terms: `data/phase0/crawl_terms_by_year.csv`.
These are term counts, not hostility, and not yet checked by hand.

### M5 precedence (cue-L2 units, before / from 2012-07-01)
| Set, forum | Before | From | Earliest |
| --- | --- | --- | --- |
| A 许飞吧 | 5 | 2 | 2009-10-07 (floor) |
| A 厉娜吧 | 91 | 8 | 2006-11-30 (floor) |
| A 超级女声吧 | 18 | 2 | 2005-08-23 (floor) |
| B 飞雪吧 | 16 | 6 | 2006-06-08 (floor) |
| C 飞雪吧 / 厉娜吧 (existence only) | 4 / 0 | 1 / 3 | 2007-08-01 (title) / 2014-10-20 (title) |

Most pre-broadcast hits are 出卖 and 不止一次, both ordinary words. **Hand check: none of the 130 pre-broadcast
cue-L2 units of sets A and B refers to the 2012 story** (proxy check above). So in the threads that survive, no
narrative cue precedes the broadcast; this says nothing about deleted threads (survival per creation year is in
`data/phase0/crawl_m5.csv`). Set C's 4 pre-broadcast 飞雪吧 titles were not hand-checked.

### M6 (per unit, set A, all periods)
- 厉娜吧 giant 159646669: 30/251,845 = 0.01% [0.01%, 0.02%]
- 厉娜吧 giant 720545719: 0/248,577 = 0% [0%, 0.002%]
- set A without the giants: 96/771,491 = 0.01% [0.01%, 0.02%]

The giants do not carry more cue-L2 per unit than the rest of set A. On this measure, P2's worry (`docs/PROPOSALS.md`)
that terms live in the unread pages of the long threads is not borne out.
H part (term proxy): giant 159646669 390/251,845 = 0.15% [0.14%, 0.17%]; giant 720545719 0/248,577; set A without
the giants 1,329/771,491 = 0.17% [0.16%, 0.18%]. Same reading: the giants hold no extra hostile-term units.
By period, set A: P0 114/1,230,652 = 0.01%; P1 10/37,427 = 0.03% [0.01%, 0.05%]; P2 2/3,771 = 0.05%
[0.01%, 0.19%]; P3 0/63.

## Deviations
- **D1, 2026-12-11: lexicon 0.3.0.** Yuhan added the nicknames and cues she read in a hostile screenshot dated
  2012-12-05 (`docs/leads.md`): 丑恢 and 恢 (许飞), 霉 (厉娜), 卖了 and 舅舅党 (narrative), 贱婢 (hostility), 刘力扬 and
  0603 (`others_2006`), 天娱, 龙丹妮, 谢婷, 小红 and 贱婢红 (`tianyu`). One-character terms carry `exclude` lists
  (恢复, 倒霉, 小红书 ...). Added before any crawl-all result was read, from a sample outside the corpus.
  **Effect on the frozen rules: none.** 0.2.0 is kept byte for byte in `packs/lexicon-0.2.0.yaml` (SHA-256
  b8864ff1..., pinned by a test); M1-M6, the proxy check and the tier-1 rule use it. 0.3.0 counts are shown
  next to them, labelled exploratory. On the 44,677 units held, the new attack vocabulary has 0 hits
  (`docs/leads.md`).
