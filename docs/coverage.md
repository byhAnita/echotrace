# Phase 0 coverage (EchoTrace)

Status: being written (Batch D). This file will hold the venue × year table, the term-per-year table, Wayback,
Weibo, the author distribution, a go/no-go for each of H1–H5, and the proposed H2 threshold
(`docs/phase0-plan.md`, Batch D). The first section was committed before any crawl-all result was read, and
must not be edited after that; changes go under "Deviations" with a date and a reason.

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

- Queue: `data/crawl_queue/tier1.txt` (113 tids, no approval line yet); without hostile-only matches:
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

## Deviations
None yet.
