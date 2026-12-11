# EchoTrace（回声溯源）— Project Design Draft

> **Status:** Draft v0.2 · 2026-12-10 (maintainer decisions of 2026-12-10 folded in; see §16)
> **Working name:** EchoTrace / 回声溯源
> **One-line purpose:** An open-source, reproducible pipeline and PWA that measures how much of the online hostility toward 许飞 (Xu Fei) between 2012 and 2026 can be linked, at several graded levels, to 厉娜 (Li Na)'s 2012 remarks on 《八零上线》 about a friend who “betrayed” her (告密 / 背刺 / 插刀). Readers draw their own conclusions from the graded data.

---

## 0. How to read this document

- This is a **design draft** for development in Claude Code. Sections marked **[DECIDE]** are open decisions. Sections marked **[PREREG]** must be frozen and git-tagged **before** any production crawl or labeling (see §2).
- Chinese terms appear the first time they are used and in the glossary (§15). Code identifiers stay in English.
- The project does **not** claim to prove or disprove causation. It reports graded, error-corrected, coverage-annotated measurements.

---

## 1. Background and claim under examination

### 1.1 The claim

In 2026, on the show 《后会友期》, 许飞 said that 厉娜's 2012 veiled remark (隐指 / 暗指) about being betrayed by a close friend led to about fifteen years of online abuse (网暴十五年) against her.

The claim breaks into separable empirical questions (§3). The project measures those questions; it does not adjudicate the underlying 2007 dispute (whether anyone actually 告密). That dispute is out of scope.

### 1.2 Why a measurement is non-trivial

Before 《后会友期》, 许飞 was criticized online for several unrelated reasons (see §5.3, reason categories). Any honest measurement has to **separate** these from hostility linked to the 告密 narrative, and normalize for how much attention 许飞 was getting at the time.

### 1.3 Context timeline (context only, NOT evidence)

The timeline is shown in the PWA as background. Every entry carries an **evidence grade**, and wording must be neutral. Both parties' accounts are listed with equal weight.

Evidence grades:
- `A` official or contemporaneous media report, with link
- `B` first-person statement by a party (interview, livestream, show), with timestamp
- `C` third-party account (another artist's livestream, etc.)
- `D` fan research (粉丝考据) with no primary document
- `?` date or content still to verify

| Date | Event | Grade |
|---|---|---|
| 2006 | 《超级女声》 (Super Girl): both in Changsha division; 10→8 round, 厉娜 votes for 许飞 (“于公于私，于情于理”) | A |
| 2006-09-25 | Sina chat: asked about a duo (“飞雪组合”), 许飞 says separate development is better | A (link TBD) |
| 2006-11-09 | 厉娜 tells media “we are not a group” | A (link TBD) |
| 2007-05 | Both join 步酷音乐 under 天娱 (EE-Media) | A |
| 2007 (late) | 厉娜's second album is paused; she later attributes this to a leak of private-gig information | B (厉娜's account) |
| 2008-02 | Song 《木偶》 released on 许飞's album; fans claim it was in 厉娜's pool | D |
| 2009 | 艾梦萌 later says 厉娜 suspected 许飞 at this time | C |
| 2010 | 厉娜 attends 许飞's birthday and guitar-school event | ? |
| 2011 | 厉娜 says she received three 律师函 and was told the source was 许飞 | B (厉娜's account) |
| 2012-07-01 | 厉娜 on 《八零上线》: says an unnamed “very good friend” from the competition days went to the boss and said things about her, which she learned from the company; no name given. Excerpts: `docs/transcripts/balingshangxian-2012.md` | B (air date confirmed by maintainer) |
| 2012 | Tieba rumor “许飞把06超女集体发卖” (a reposted screenshot of unknown source dates such comments to 2012-12-05, after the air date: `docs/leads.md`) | D — **date vs. air date is key (H2)** |
| 2012 | 许飞–天娱 arbitration; reported ¥3M penalty | A (link TBD) |
| 2014 | 厉娜's 天娱 contract ends | A (link TBD) |
| 2015-10-08 | 许飞 posts a wedding photo of 黄晓明 and Angelababy with her own face edited in (P图), on their wedding day | C (reposted screenshot; `docs/leads.md`) |
| 2020-04-03 | 《王牌对王牌》 06 reunion: 许飞 questions 尚雯婕 on stage | A |
| 2020-07-31 | 许飞 repeats the P图 to promote 《中餐厅》, replaces it and apologises within about three hours | A (press reports; `docs/leads.md`) |
| 2026 (≈Oct) | 《后会友期》: direct confrontation; 许飞 denies deliberate betrayal, later says she may have mentioned it in passing; 厉娜 acknowledges her attribution rests on what the company told her | A/B |

**Rule:** the timeline is never used as a label input or as evidence in the analysis.

---

## 2. Credibility and neutrality principles

### 2.1 Disclosure

The maintainer also maintains **Fanchive**, a fan archive whose first collection is 厉娜's public posts at /d:/fanchive (https://github.com/byhAnita/fanchive). This must be disclosed at the top of the README and on the PWA's About page. The rest of this section exists so that readers do not need to trust the maintainer.

**No Fanchive data is used.** Where this project needs the same public source (厉娜's own posts, for H5), it crawls them itself, re-implementing Fanchive's public crawl method (§6.1), so the data path is the same for anyone who reruns it.

### 2.2 Mechanisms

1. **Pre-registration [PREREG].** Before production crawling: research questions (§3), coding scheme (§5), affiliation rule for L4 (§5.2), denominators (§4), statistical methods (§9), and inclusion/exclusion rules are committed to `docs/prereg/` and tagged `prereg-v1`. Any later change goes into `docs/prereg/DEVIATIONS.md` with date, reason, and whether it was made before or after seeing outcome data.
2. **Cross-camp annotation.** The human gold set is labeled by annotators drawn from three pools: 许飞 fans, 厉娜 fans, and neutral readers. Agreement is reported overall and by pool.
3. **Publish regardless of direction.** Results are published whatever they show, including inconclusive results with wide intervals.
4. **Reproducibility.** Code, prompts, codebook, manifests, and aggregates are public. Anyone can recrawl and compare content hashes (§7.4).
5. **Neutral naming and copy.** No “澄清” (debunk), “真相” (truth), or “狼人” framing in the project name, README, or UI. Neutral copy is checked by a lint list (`docs/style/banned-phrases.txt`).

---

## 3. Research questions [PREREG]

| ID | Question | Primary measure |
|---|---|---|
| **H1 Share** | Of hostile content about 许飞 in each period, what share is linked to the 告密 narrative, at each level L1–L4? | Error-corrected prevalence with 95% CI, per period and per venue |
| **H2 Precedence** | Did the 告密 / 背刺 narrative about 许飞 appear **before** the 《八零上线》 air date, or only after? | Earliest dated L2+ item; counts in pre/post windows; coverage-adjusted |
| **H3 Origin & spread** | In which venues and which kinds of accounts did L2+ content first appear and spread? | First-appearance by venue; share by author affiliation (L4) |
| **H4 Continuity** | Was hostility continuous over 2012–2026, or concentrated in bursts (e.g., after 《王牌对王牌》 2020, 《乘风破浪的姐姐》, 《后会友期》 2026)? | Time series, burst detection, share of volume in top-k months |
| **H5 Li Na's later conduct** | In her later public posts, did 厉娜 discourage or reinforce identification of the friend (对号入座)? | Labeled set of 厉娜's own public posts, crawled by this project (§6.1), not taken from Fanchive |

Secondary: per-reason breakdown of L0 hostility (§5.3), normalized by exposure (§4).

**Priority (decided 2026-12-10):** first, hostility toward 许飞 (H1, H2, H4), broken down by the disputed events in §5.3. A comparison group of other 2006 contestants is deferred: `docs/PROPOSALS.md` P1.

**H2 answerability:** Phase 0 measures how much early Tieba content can still be reached. The coverage threshold below which H2 is reported as “not answerable” is set from that measurement, before `prereg-v1`. **Adopted (Yuhan, 2026-12-11; `docs/coverage.md`):** per forum, the lower Wilson 95% bound of survival for threads created 2011-01-01 to 2012-06-30 is at least 50%, and at least 1,000 units from that window are read. On today's numbers only 许飞吧 passes (厉娜吧 56% [43%, 68%], 超级女声吧 31% [20%, 45%]).

**H4a Rediscovery (adopted 2026-12-11, Q12):** is the link to 厉娜's own statements (L3) present from 2012, or does it appear later, in bursts around events where 许飞 was criticized for her own conduct (《王牌对王牌》 2020-04-03, the P图 post 2020-07-31)? Measured per period and venue as the share of L3 among L2+ items, and the date of the earliest L3 item vs. the earliest L2 item. Weibo enters as the crawled comments of chosen posts (Q4, revised 2026-12-11), reported with their selection stated.

**Phase 0 go/no-go (provisional, 2026-12-11; `docs/coverage.md`):** H1 go, Tieba only; H2 go for 许飞吧 only; H3 no-go until a second venue is reachable; H4 go for Tieba 2016–2026, no-go for 2012–2015; H5 go from 2018-12-07 only. Final after the crawl-all measures M1–M6.

**Post-《后会友期》 caveat:** content after the 2026 broadcast is dominated by discussion of the claim itself. It is labeled `reflexive` (§5.1) and reported separately from H1's main 2012–2025 window.

---

## 4. Units of analysis and denominators [PREREG]

- **Item:** one post or comment, including 楼中楼 (nested replies). Thread titles are items too.
- **Account:** pseudonymous `author_hash` (§10.2). Every headline number is reported **both** per item and per unique account, because one account posting 500 times is not 500 people.
- **Period:** calendar month; periods for H1 are pre-registered windows, e.g.
  - P0: 2006-09 → 2012-06-30 (day before the 《八零上线》 air date)
  - P1: 2012-07-01 → 2019-12
  - P2: 2020-01 → 2026 broadcast date − 1
  - P3: 2026 broadcast date → crawl date (reflexive-heavy; reported separately)
- **Denominators:**
  - `D_mention`: all items mentioning 许飞 in the period (exposure)
  - `D_hostile`: all items labeled hostile toward 许飞
  - H1 share = L-level hostile items / `D_hostile`; also report hostile / `D_mention` for context.
- **Exposure covariate:** monthly count of media articles about 许飞 (manual or semi-automatic list) to show whether hostility tracks visibility.

---

## 5. Coding scheme (codebook) [PREREG]

The full codebook lives in `docs/codebook/codebook.md` with positive and negative examples for every category. This section is the skeleton.

### 5.1 Dimension A — stance toward 许飞

| Code | Meaning |
|---|---|
| `none` | Not about 许飞, or merely mentions her |
| `neutral` | About 许飞, no evaluative stance |
| `supportive` | Positive toward 许飞 |
| `critical` | Negative but argued (criticizes conduct, work, statements) |
| `abusive` | Insults, slurs, dehumanizing language, wishes of harm, doxxing, sexual harassment (the core of 网暴) |
| `reflexive` | Discusses the “Li Na caused the abuse” claim itself (mostly P3) |

`hostile = critical ∪ abusive`. Report both together and `abusive` alone.

### 5.2 Dimension B — link to 厉娜 / the betrayal narrative

Applies only when A ∈ {critical, abusive}.

| Level | Definition | Example cue (illustrative) |
|---|---|---|
| **L0** | Hostility with no reference to 厉娜 or the betrayal narrative | Criticism of 《王牌对王牌》 remarks only |
| **L1** | 厉娜 is mentioned in the same item or its parent, but no betrayal narrative | “当年还和厉娜炒CP” |
| **L2** | Uses the betrayal narrative explicitly: 告密、背刺、插刀、出卖、打小报告、卖队友、白眼狼 (in this context) | “背刺好朋友的人” |
| **L3** | L2 **and** attributes the narrative to 厉娜's own public statements: the 2012 《八零上线》 episode (by name or by its wording, lexicon `source_2012`) or a later statement | “厉娜节目里都说了”, “跑到老板面前说她” |
| **L4** | L2 or L3 **and** the author is affiliated with 厉娜's fandom under the pre-registered rule | — |

**Anchor to the source (decided 2026-12-10).** L2 and L3 are defined against what the 2012 episode actually says (`docs/transcripts/balingshangxian-2012.md`): an unnamed friend from the competition days went to the boss and said things about her, and she learned this second-hand from the company. The episode contains none of 许飞, 告密, 背刺, 插刀, 出卖, 律师函, 私活. Consequences:
- An item that names 许飞 as that friend is making the identification itself (对号入座); the coder records it as the author's claim, not the source's.
- Details that appear only in later accounts (paused second album, private-gig leak, 律师函) count toward L3 only when the item attributes them to 厉娜.
- The word 背叛 in the episode is probably the host's summary (speaker check pending); project copy never uses it in its own voice.

**L4 affiliation rule [DECIDE, then PREREG]** — proposed default: in the 12 months before the item, the author made ≥ N posts in 厉娜吧 (or ≥ N comments under 厉娜's Weibo), of which a majority are labeled supportive of 厉娜. N chosen in Phase 0 from the activity distribution. Limitations: fans who never posted in observable venues are invisible; this is a **lower bound**.

### 5.3 Dimension C — stated reasons (multi-label, for L0–L4)

| Code | Description |
|---|---|
| `betrayal` | 告密 / 背刺 / 插刀 narrative |
| `rumor_2012_sellout` | “许飞把06超女集体发卖” rumor |
| `wangpai_2020` | 《王牌对王牌》 2020: questioning 尚雯婕 on stage |
| `sisters_show` | 《乘风破浪的姐姐》 remark “既不女也不团” [verify season/year] |
| `diva_reports` | Hosts / staff reports of 耍大牌 (diva behavior) |
| `photoshop_huangxiaoming` | Edited photo involving 黄晓明's wedding timing |
| `singer_vote_rigging` | 《歌手》 踢馆 nominee vote-rigging (刷票) allegation |
| `sexuality_rumor` | 2006 onward same-sex rumors (同性传闻) — **treated as protected-attribute abuse; counted, never quoted** |
| `appearance` | Looks, voice, gender expression |
| `other_specific` | Specific reason not in the list (free-text note) |
| `no_reason` | Hostile without any stated reason |

Reason list is closed at `prereg-v1`. New recurring reasons found later go into `other_specific` and are reported as a deviation.

### 5.4 Lexicon (seed — recall only, never used as a label)

Stored in `packs/lexicon.yaml`, versioned. Seed terms to be curated in Phase 0:

- 许飞 aliases: 许飞, 飞飞, 小飞, xf, XF, 许老师 (context-dependent) …
- 厉娜 aliases: 厉娜, 娜娜, ln, LN …
- 2012 source phrases (`source_2012`, L3 recall cues): 跑到老板面前, 老板面前, 朋友间的背叛, 我上你就下, 无中生有, 远离这样的朋友, 不止一次, 八零上线 (candidate variants: 八零后上线, 80上线)
- CP / duo: 飞雪, 飞雪组合
- Narrative terms: 告密, 背刺, 插刀, 出卖, 打小报告, 卖队友, 白眼狼, 二五仔, 发卖, 泄密, 私活, 律师函, 雪藏, 对号入座, 好朋友
- Shows: 八零上线, 王牌对王牌, 后会友期, 乘风破浪, 浪姐, 歌手, 超级女声, 超女
- Hostility, identity slurs, event cues (added in 0.2.0, 2026-12-11): general insults (`hostility`), slurs about gender expression or sexuality (`identity_slur`, counted, never quoted) and cues for the 5.3 events (`events`). The full list and the frozen crawl-all comparison are in `docs/coverage.md`.
- Attackers' nicknames and narrative slang (0.3.0, 2026-12-11, from Yuhan's reading of a screenshot dated 2012-12-05, `docs/leads.md`): 丑恢/恢 (许飞), 霉 (厉娜), 卖了, 舅舅党, 贱婢; groups `others_2006` (刘力扬, 0603) and `tianyu` (天娱, 龙丹妮, 谢婷, 小红, 贱婢红). One-character terms carry `exclude` lists. 0.2.0 stays frozen for M1-M6 (`packs/lexicon-0.2.0.yaml`; `docs/coverage.md`, Deviations D1).
- **Term drift (Phase 0 task, decided 2026-12-10):** slang such as 背刺 may postdate 2012 (unverified). **Result (2026-12-11, `docs/coverage.md`):** in 54,622 units of Tieba text, every narrative and `source_2012` term has 0–5 hits in any period, and 背刺 has none, so drift cannot be estimated from this corpus; the worry stays open. Before the lexicon is frozen, count each narrative term per year over the reachable corpus and record the table in `docs/coverage.md`. Counts come from the text of the sampled threads, not from search hits (D3, decided 2026-12-10): in-forum search is disallowed by robots.txt, and search ranking and page caps would bias the counts. A term that is rare before 2016 must not be the only recall path for early items, or H2 is biased toward “later”.
- Variant handling: Traditional ↔ Simplified (OpenCC, as in Fanchive), pinyin initials, homophones (谐音), spaced or symbol-split characters.

---

## 6. Data sources and coverage

### 6.1 Sources (phase-ordered)

| Phase | Source | Scope |
|---|---|---|
| 1 | Baidu Tieba (百度贴吧): 许飞吧, 厉娜吧, 飞雪王道吧（CP吧）、06超女吧 (+ 超级女声吧 [DECIDE]) | Threads and all floors, incl. 楼中楼 |
| 1 | Weibo (微博): comment sections under 许飞's and 厉娜's own posts | Comments + replies |
| 1 | Internet Archive Wayback Machine | Snapshots of the above URLs, flagged `archive_source=wayback` |
| 1 | 《八零上线》 transcript | AI subtitle JSON processed into timestamped excerpts (`docs/transcripts/`); speakers checked by hand against the video; short excerpts only in releases |
| 1 | 厉娜's own public posts | For H5. Crawled by this project with the same public method Fanchive uses: Weibo via her Baidu homepage mirror (2018-12-07 onward), Sina blog (2007–2010). Fanchive's stored data is not used |
| 2 | Douban groups (豆瓣小组), Bilibili comments, Zhihu answers | Only if Phase 0 shows meaningful pre-2020 coverage |

### 6.2 Known coverage risks

1. **Tieba 2019 hiding.** On 2019-05-13 Baidu Tieba hid posts created before 2017-01-01; restoration was partial and uneven. 2012–2016 is exactly the critical window for H1/H2. **Measured in Phase 0 (`docs/coverage.md`):** threads created before 2016 are missing from every thread list (a listing cutoff at 2016-03 / 2016-08), but 53–93% per creation year for 2006–2011 still open by id. 2013–2015 has no sampling frame.
2. **Asymmetric deletion.** Moderators (吧务) of 许飞吧 likely removed attacks on 许飞; 厉娜吧 may not have. Cross-venue comparisons can be biased in either direction. Report per venue; never pool venues without a sensitivity analysis. **Measured:** threads created in the months before the broadcast mostly survive in 许飞吧 (2012: 30/36) but not in 厉娜吧 (5/24) or 超级女声吧 (5/35). Each low cell comes from one snapshot, so it may be one deletion event (unverified).
3. **Weibo depth.** Old Weibo posts often expose only a limited number of comment pages, and deleted accounts vanish. The Baidu mirror of 厉娜's Weibo starts 2018-12-07 and most likely does not carry comments, so H5 has **no own-post data for 2010–2018** (including 2012), and comment sections need another route. **Measured:** anonymous m.weibo.cn access is blocked by the visitor wall (D2), so comment depth was not measured.
4. **Survivorship.** Absence of early L2 items is weak evidence of absence. H2 results are always reported with the coverage estimate for the pre-air-date window.

### 6.3 Coverage accounting

For every (venue, month): `expected` (from thread-list counts, page counts, or archived index pages where available), `observed`, `coverage = observed/expected` (or `unknown`). Every chart in the PWA shows coverage beneath it.

---

## 7. System architecture

### 7.1 Reuse from Fanchive

Kept as is or lightly adapted: Python 3.12, httpx, Beautiful Soup + lxml, pydantic, OpenCC; PostgreSQL 16 + SQLAlchemy 2 + Alembic; React 19 + Vite + TypeScript + vite-plugin-pwa; pytest + Hypothesis, ruff, mypy strict, vitest; Docker Compose; GitHub Actions with a Postgres service container; YAML `packs/`; the two-step `crawl` (save raw) → `load` (parse + normalize) split; polite crawling (public pages only, ≥ 3 s between requests, no login or captcha bypass).

**Deferred (decided 2026-12-10):** Postgres, Alembic, the release bundle and the PWA are not built until Phase 0's coverage numbers exist. Phase 0 is scripts plus `docs/coverage.md` (plan: `docs/phase0-plan.md`).

**Ported in Phase 0 (2026-12-10):** Fanchive's fetch layer (rate limiter with the 3 s floor, retrying fetcher, raw store with `manifest.jsonl`, record-and-replay `CrawlContext`) into `backend/src/echotrace/fetch/`, with its tests. Code only, no Fanchive data or pack values. Why: `docs/TECH_NOTES.md`.

**Changed:** no public API server. The PWA reads a versioned **static data release** (§7.5). This removes hosting cost, makes every chart traceable to a release, and rules out full-text search by design (§10).

### 7.2 Repository layout

```
echotrace/
├── backend/               # src layout, as Fanchive: backend/src/echotrace/
│   ├── echotrace/
│   │   ├── crawl/            # platform adapters: tieba.py, weibo.py, wayback.py
│   │   │   └── base.py       # Adapter protocol: discover() → fetch() → parse() → normalize()
│   │   ├── load/             # raw → normalized rows
│   │   ├── provenance/       # manifests, hashing
│   │   ├── recall/           # lexicon + embedding candidate retrieval
│   │   ├── label/            # LLM labeling, provider routing, prompt registry
│   │   ├── audit/            # gold set, agreement, confusion matrices
│   │   ├── analyze/          # prevalence correction, time series, H1–H5
│   │   ├── release/          # build static release bundle
│   │   └── cli.py            # echotrace crawl|load|recall|label|audit|analyze|release
│   ├── migrations/
│   └── tests/
├── packs/
│   ├── venues/               # tieba_xufei.yaml, tieba_lina.yaml, tieba_06.yaml, weibo_xufei.yaml …
│   ├── lexicon.yaml
│   └── events.yaml           # context timeline with evidence grades
├── prompts/
│   ├── label_v1.md
│   └── snapshots/            # golden-file outputs for regression
├── docs/
│   ├── prereg/               # frozen at prereg-v1; DEVIATIONS.md
│   ├── codebook/
│   ├── ethics.md
│   ├── coverage.md
│   ├── style/banned-phrases.txt
│   └── transcripts/balingshangxian-2012.md   # excerpts + timestamps
├── web/                      # PWA (Fanchive UI reused)
├── release/                  # gitignored except manifest schema; bundles published as GH release assets
├── docker-compose.yml
└── .github/workflows/
```

### 7.3 Data model (sketch)

```sql
venues(id, platform, kind, name, pack_ref)
fetches(id, url, fetched_at, http_status, raw_path, raw_sha256, adapter_version)
threads(id, venue_id, external_id, title, created_at, url, author_hash, archive_source)
items(id, thread_id, parent_item_id, floor, external_id, created_at, created_at_precision,
      author_hash, text_raw, text_norm, text_norm_sha256, url, archive_source,  -- live|wayback|other
      fetch_id, is_thread_title bool)
authors(author_hash, platform, first_seen, last_seen)              -- no names, no raw IDs
author_activity(author_hash, venue_id, month, n_items, n_supportive_lina)
labels(id, item_id, labeler_kind, labeler_id, model, prompt_version, codebook_version,
       stance, link_level, reasons text[], confidence, rationale, created_at)
gold(item_id, stance, link_level, reasons, adjudicated_by, annotator_pool_votes jsonb)
coverage(venue_id, month, expected, observed, method)
events(id, date, date_precision, title_zh, title_en, grade, source_urls text[])
```

### 7.4 Provenance and third-party verification

- Each `load` emits `manifest.jsonl`: `{platform, url, external_id, created_at, fetched_at, text_norm_sha256}`.
- The manifest is published, **content is not**. A third party who recrawls can run `echotrace verify --manifest ...` to compare hashes item by item and report: matched / changed / missing now.
- Normalization (`text_norm`) is deterministic and versioned so hashes are stable: NFKC, OpenCC to Simplified, whitespace collapse, emoji/sticker codes normalized, strip platform boilerplate.

### 7.5 Static release bundle

```
release/v1.0.0/
├── manifest.json       # versions: code, codebook, prompt, model(s), prereg tag, crawl window
├── coverage.json
├── events.json
├── aggregates/
│   ├── h1_share_by_period.json
│   ├── h2_precedence.json
│   ├── h3_origin.json
│   ├── h4_timeseries_monthly.json
│   └── h5_lina_posts.json
├── quotes.json         # curated short excerpts (§10.3)
├── metrics.json        # kappa, confusion matrices, per-class P/R, correction params
└── SHA256SUMS
```

---

## 8. Labeling pipeline

### 8.1 Stages

1. **Recall.** Lexicon match + embedding similarity to seed examples → candidate set. Log recall on the gold set (items outside candidates that gold labels as hostile = recall misses).
2. **LLM labeling.** Structured output validated by pydantic; on validation failure retry once, then route to `needs_human`. Provider-agnostic routing with failover; record `model` and `prompt_version` per label. Prompt is prefix-cache-friendly: static codebook + few-shots first, item + parent context last.
3. **Context.** Each request includes: thread title, the parent floor (for 楼中楼), up to k preceding floors (k pre-registered), item date, venue.
4. **Human audit.** Stratified sample for the gold set; all `needs_human`; all items the PWA would quote.

### 8.2 Output schema

```json
{
  "stance": "none|neutral|supportive|critical|abusive|reflexive",
  "link_level": "NA|L0|L1|L2|L3",
  "reasons": ["betrayal", "wangpai_2020"],
  "target_is_xufei": true,
  "evidence_span": "short span from the item that justifies the label",
  "confidence": 0.0,
  "notes": ""
}
```

`L4` is **never** assigned by the model. It is computed afterwards from `author_activity` under the pre-registered rule.

### 8.3 Quality controls

- **Golden-file prompt snapshots:** fixed item set; any prompt or model change re-runs it; CI fails on label-distribution drift beyond a threshold unless the change is acknowledged.
- **Mutation tests:** perturb items (swap 许飞↔other artist, remove the narrative term, add sarcasm markers) and assert expected label changes.
- **Gold set:** ~600–800 items, stratified by venue × period × candidate score. Two independent annotators per item from different pools; a third adjudicates. Report Cohen's / Krippendorff's κ overall and by pool pair.
- **Model vs gold:** per-class precision/recall, confusion matrices, published in `metrics.json`.
- **Language difficulty notes:** sarcasm (阴阳怪气), homophones, abbreviations, quoted-to-criticize text, images with text (OCR is Phase 2 [DECIDE]).

---

## 9. Analysis methods [PREREG]

- **Prevalence correction.** Raw classifier counts are biased by classifier error. Primary method: confusion-matrix correction (Rogan–Gladen for binary splits; matrix inversion for multi-class, clipped to [0,1]); secondary: prediction-powered inference. 95% CIs by bootstrap over both the gold set and the corpus.
- **H1.** Corrected share of L1/L2/L3/L4 within `D_hostile`, per period and venue; item-level and account-level.
- **H2.** Earliest dated L2+ item per venue; counts in fixed windows (e.g., ±90 days, ±365 days) around the air date; pre-window coverage shown alongside. No causal language; an interrupted-time-series fit is descriptive only.
- **H3.** First-appearance venue for L2+; L4 share among L2/L3; diffusion across venues by month.
- **H4.** Monthly series of hostile items, abusive items, and L2+ items, normalized by `D_mention` and the exposure covariate; burst detection (e.g., Kleinberg or simple z-score on rolling baseline); share of total volume in top-k months.
- **H5.** 厉娜's own posts labeled for: references to the betrayal, discouraging identification (劝阻对号入座), reinforcing identification.
- **Sensitivity analyses:** excluding Wayback items; excluding the top 1% most active accounts; alternative L4 thresholds; alternative context window k; coverage-weighted vs unweighted.

---

## 10. Privacy, ethics, legal

### 10.1 Crawling

Public pages only; no login or captcha bypass; ≥ 3 s between requests with jitter; honor robots.txt where present Weibo: decided 2026-12-11 (D4 in `docs/SOURCES.md`), see below. Raw data stays on the crawler's machine and is never committed.

**Tieba app API (decided 2026-12-10, D1 in `docs/SOURCES.md`).** The Tieba web answers anonymous requests with a captcha wall, so Tieba is read through the Android app's API on `tiebac.baidu.com` (`/c/f/frs/page`, `/c/f/pb/page`), the route the open-source library aiotieba uses. This is not a public web page, and we say so openly. Requests carry our own user agent, and the protobuf body declares the Android client type (`_client_type = 2`, `_client_version = "12.64.1.1"`), as aiotieba's does. No login, sign, device id or cookie is sent, and nothing is bypassed: an error or refusal stops the run. robots.txt on that host disallows neither path. Baidu's terms of service on automated access are **unverified**. `/f/search` stays off-limits (robots.txt disallows it for every crawler it names). Weibo is out of Phase 0 (D2).

**Weibo comments (decided 2026-12-11, D4 in `docs/SOURCES.md`).** Comments of chosen posts are read from `weibo.com/ajax/statuses/buildComments`, the endpoint the post page itself calls, with a cookie from a Weibo account Yuhan lent for this and does not otherwise use; she accepts that it may be banned. Yuhan copies the cookie into `.env` herself; it is sent as a header and never stored, logged or committed. Our own user agent, 5 s between requests, a request budget per run; a login page, bot check or `ok` other than 1 stops the run. It runs alongside the Tieba crawl (a different host). Weibo's terms on automated access are **unverified**. Code: `echotrace.sources.weibo`, `scripts/weibo/comments.py`. **Superseded the same day (D5):** weibo.com's robots.txt disallows all paths for any unnamed crawler, so the crawler is not run. Yuhan scrolls each chosen post in her own browser and exports a sanitized HAR (no cookies); `comments.py har` parses the comment responses offline. Weibo serves a capped list per sort order (the 热度 list of an 11,502-comment post stopped at 278 top-level comments), so Weibo data is a sample of the most-liked and newest comments of chosen posts, and is reported as such.

### 10.2 Pseudonymization

`author_hash = HMAC-SHA256(secret_salt, platform + ":" + user_id)`. The salt is local, never published, and differs per deployment. Display names are never stored in normalized tables.

### 10.3 Publication boundary (PWA and release)

- Aggregates + **short excerpts** (≤ 60 Chinese characters, one excerpt per item) + **source link**.
- **No usernames, no avatars, no account-level rankings, no per-account pages.**
- **No full-text search** over the corpus.
- `sexuality_rumor` and other protected-attribute abuse: counted, **never quoted**.
- Excerpts are human-reviewed before release.
- **Takedown channel:** a GitHub issue template + email; honored within a stated time.
- Purpose: the tool must not become a way to locate and attack people who posted years ago.

### 10.4 Legal notes (not legal advice)

The maintainer is in Sweden; GDPR likely applies to processing personal data in the corpus, even of non-EU users, and the supervisory authority is IMY (Integritetsskyddsmyndigheten). Check the research/archiving provisions and document a legitimate-interest assessment in `docs/ethics.md` before Phase 1. Platform terms of service and Chinese PIPL are also relevant. The 《八零上线》 transcript: publish only short excerpts with timestamps, not a full transcript. Code license MIT (as Fanchive); data releases under a separate notice that content belongs to original authors.

---

## 11. PWA

Reuse Fanchive's UI shell and design system. Chinese-first UI with English toggle.

| Page | Content |
|---|---|
| 概览 Overview | The question, the levels L0–L4 explained in plain language, headline numbers with CIs and coverage |
| 时间线 Timeline | Context events (with evidence grade badges) overlaid on monthly series (H4) |
| 分级 Levels | H1 breakdown by period × venue; toggle item-level / account-level |
| 先后 Precedence | H2 view: earliest items and window counts with coverage bar |
| 来源 Origin | H3 diffusion across venues |
| 例句 Excerpts | Filterable curated excerpts by level / reason / period, each with source link |
| 方法 Methods | Codebook, prereg link, deviations, κ, confusion matrices, known limitations |
| 覆盖 Coverage | Coverage heatmap venue × month |
| 关于 About | Disclosure (§2.1), takedown, license, how to reproduce |

Every chart: release version, coverage strip, CI, and a “what this does NOT show” note.

---

## 12. Roadmap

| Phase | Goal | Exit criteria |
|---|---|---|
| **0 Feasibility** (1–2 wks) | Measure accessible coverage per venue for 2006–2016; Weibo comment depth (dropped 2026-12-10, D2: visitor wall; Phase 2); Wayback hits; early-years Tieba reachability (sets the H2 threshold); seed lexicon + term-per-year table; author activity distribution for L4 threshold | `docs/coverage.md` with numbers; go/no-go per research question. **Status 2026-12-11:** written from Batch C; provisional until the crawl-all measures M1–M6; H2 threshold and L4 N adopted 2026-12-11 |
| **1 Prereg** | Codebook v1 with examples, prereg docs, transcript excerpts | `prereg-v1` tag pushed |
| **2 Crawl + load** | Tieba + Weibo + Wayback adapters, provenance manifest, `verify` command | Full crawl of Phase 1 sources; manifest published |
| **3 Label + audit** | Recall, LLM labeling, gold set with cross-camp annotators | κ reported; per-class metrics meet pre-set floor or limitations documented |
| **4 Analyze** | H1–H5 + sensitivity analyses | `release/v1.0.0` built and checksummed |
| **5 PWA** | Static PWA reading release bundle | Deployed; Methods + Coverage + About complete |
| **6 Extend** | Douban / Bilibili / Zhihu, OCR | Per Phase 0 findings |

---

## 13. Testing and CI

- Adapters: recorded raw fixtures (sanitized) + parser golden files; Hypothesis for normalization invariants (idempotence, OpenCC round-trips).
- Hash stability tests for `text_norm`.
- Label schema validation tests; prompt golden snapshots; mutation tests (§8.3).
- Analysis: synthetic corpora with known prevalence and known classifier error, asserting correction recovers truth within tolerance.
- Release: schema validation of every JSON file; `SHA256SUMS` check; PWA renders from a fixture release.
- Lint: banned-phrase check on README, UI strings, docs.

---

## 14. Open questions [DECIDE]

1. Episode identifier and video URL of the 《八零上线》 episode (air date decided: 2012-07-01).
2. Recruiting annotators from 许飞's fandom; compensation and anonymity.
3. Whether to include 超级女声吧 and other 超女 forums in Phase 1. Phase 0 data: it carries most `events` cues (尚雯婕 104 units) and lost 30 of 35 sampled threads created before the broadcast (`docs/coverage.md`).
4. Weibo access approach (anonymous public pages only vs. a logged-in session). Anonymous access is blocked (D2); a logged-in session is a separate decision. **2026-12-11:** Yuhan asked for the comments on 许飞's Weibo around 《王牌对王牌》 2020 and the P图 dispute. Routes: (a) a logged-in crawl: Weibo's terms and Yuhan's account at risk, and Claude does not log in on her behalf; (b) Yuhan saves the comment pages of a few chosen posts from her own browser, and the project parses the saved files offline, as a hand-collected sample with its selection stated; (c) the Baidu mirror Fanchive used: posts only as far as known (unverified for comments), and it is a Baidu host, so not while the Tieba crawl runs. **Resolved 2026-12-11:** route (b) adopted. Posts first: 2020-07-31 (P图) and its apology, then around 2020-04-03. Open-source Weibo crawlers all need a logged-in cookie, so they are route (a) (`docs/leads.md`). **Revised 2026-12-11:** (a) with a lent account, crawled by our own code (10.1, D4). **Revised again 2026-12-11:** back to (b), as sanitized HAR exports, because weibo.com's robots.txt disallows crawling (10.1, D5).
5. L4 threshold N and lookback window. N adopted 2026-12-11 (`docs/coverage.md`, Authors); the lookback window stays open: N = the top-10% value of 厉娜吧's author-years in the full Phase 2 crawl (about 11 on the Phase 0 sample, an estimate); sensitivity at the top 5% and 20%.
6. LLM providers: data-handling terms for third-party user content; whether to use a local model for first pass.
7. OCR for screenshot posts: Phase 2 or never.
8. Season and year of the 《乘风破浪的姐姐》 remark; verify each `reasons` category's anchor event with a dated source.
9. Quote length cap (60 chars proposed) and whether to show item date to the day or month.
10. Speaker attribution in the transcript's key passage (25:18–27:31): maintainer checks it against the video.
11. H2 answerability threshold: resolved 2026-12-11, adopted as in §3 (survival lower bound ≥ 50% and ≥ 1,000 units in 2011-01-01 to 2012-06-30, per forum).
12. Rediscovery (raised by Yuhan, 2026-12-11, `docs/leads.md`): was the 《八零上线》 episode little known in 2012, and dug up later, when 许飞 was criticized for her own conduct (《王牌对王牌》 2020, the P图 dispute), mostly on Weibo? Testable as: the share of L3 items (linked to 厉娜's own statements) among L2+ items, per period and venue, and the date of the earliest L3 item vs. the earliest L2 item. Tieba covers 2012 but not 2013-2015; Weibo 2020 needs Q4. **Resolved 2026-12-11:** adopted as H4a (§3).

---

## 15. Glossary

| Chinese | Pinyin | Meaning in this project |
|---|---|---|
| 许飞 | Xǔ Fēi | Subject of the claim |
| 厉娜 | Lì Nà | Made the 2012 veiled remark |
| 《超级女声》 / 超女 | Chāojí Nǚshēng | 2006 talent show where both competed |
| 《八零上线》 | Bālíng Shàngxiàn | 2012 show with 厉娜's veiled remark |
| 《王牌对王牌》 | Wángpái duì Wángpái | 2020 reunion episode |
| 《乘风破浪的姐姐》 / 浪姐 | Chéngfēng Pòlàng de Jiějie | Reality show; “既不女也不团” remark |
| 《后会友期》 | Hòuhuì Yǒuqī | 2026 show where the claim was made |
| 天娱 | Tiānyú | EE-Media, the management company |
| 告密 | gàomì | Informing on someone |
| 背刺 | bèicì | Backstabbing |
| 插刀 | chādāo | Stabbing a friend (betrayal) |
| 出卖 | chūmài | Selling someone out |
| 打小报告 | dǎ xiǎo bàogào | Snitching to superiors |
| 发卖 | fāmài | “Selling out” (the 2012 rumor) |
| 网暴 | wǎngbào | Online abuse / cyberbullying |
| 隐指 / 暗指 | yǐnzhǐ / ànzhǐ | Veiled reference |
| 对号入座 | duìhào rùzuò | Identifying a real person from a veiled story |
| 私活 | sīhuó | Private gigs outside the agency |
| 律师函 | lǜshī hán | Lawyer's letter |
| 雪藏 | xuěcáng | Being shelved by a company |
| 耍大牌 | shuǎ dàpái | Diva behavior |
| 刷票 | shuāpiào | Vote rigging |
| 踢馆 | tīguǎn | Challenger slot on 《歌手》 |
| 吧务 | bāwù | Tieba forum moderators |
| 楼中楼 | lóu zhōng lóu | Nested replies under a Tieba floor |
| 阴阳怪气 | yīnyáng guàiqì | Sarcasm, passive-aggressive tone |
| 谐音 | xiéyīn | Homophone substitution |
| 粉丝考据 | fěnsī kǎojù | Fan research |

---

## 16. Decision log

| Date | Item | Decision |
|---|---|---|
| 2026-12-10 | Codebook anchor | L2/L3 and the lexicon are anchored to the actual 2012 wording (§5.2, §5.4) |
| 2026-12-10 | Term drift | Term-per-year table is a Phase 0 task (§5.4) |
| 2026-12-10 | Comparison group | Deferred as a future feature (`docs/PROPOSALS.md` P1); 许飞 hostility and the disputed events first |
| 2026-12-10 | H2 threshold | Measure early Tieba reachability in Phase 0, then set the threshold before `prereg-v1` |
| 2026-12-10 | H5 data | No Fanchive data; crawl 厉娜's public posts with the same public method (§6.1) |
| 2026-12-10 | Air date | 2012-07-01, confirmed by maintainer |
| 2026-12-10 | Jurisdiction | Maintainer is in Sweden (§10.4) |
| 2026-12-10 | Build scope | Postgres / PWA deferred until Phase 0 numbers exist (§7.1) |
| 2026-12-10 | Transcript speakers | Maintainer checks against the video |
| 2026-12-10 | Phase 0 plan | Approved: `docs/phase0-plan.md`. Reconnaissance stop after Batch B; 超级女声吧 measured in Phase 0; Baidu-mirror port for H5 moves to Phase 2 |
| 2026-12-10 | Tieba route (D1) | The app API on `tiebac.baidu.com`, anonymous, with our own user agent, declaring the Android client type (10.1); Wayback snapshots as a dated cross-check and the early-years sampling frame |
| 2026-12-10 | Weibo (D2) | Dropped from Phase 0, recorded as blocked (visitor wall); revisit in Phase 2 |
| 2026-12-10 | Term per year (D3) | Counted in the text of sampled threads, not in search hits; `/f/search` stays off-limits (5.4) |
| 2026-12-11 | Crawl all (P2) | Approved as tiers 1-3, run by a second session (`docs/crawl-all-plan.md`) |
| 2026-12-11 | Hostile words | Search for hostile words as well as narrative terms: lexicon 0.2.0 and the comparison are frozen in `docs/coverage.md` before the crawl-all results |
| 2026-12-11 | Tier 1 approved | The full title-search queue (113 threads, `data/crawl_queue/tier1.txt`), cap 600 requests; the crawl session runs it next |
| 2026-12-11 | H2 threshold (Q11) | Adopted: per forum, Wilson 95% lower bound of survival ≥ 50% and ≥ 1,000 units read, for threads created 2011-01-01 to 2012-06-30 (§3) |
| 2026-12-11 | L4 N (Q5) | Adopted: top 10% of 厉娜吧's author-years in the full Phase 2 crawl; sensitivity at top 5% and 20% |
| 2026-12-11 | Lexicon 0.3.0 | Yuhan's screenshot terms added (5.4); 0.2.0 stays frozen for M1–M6 (`docs/coverage.md`, D1) |
| 2026-12-11 | Weibo route (Q4) | (b): Yuhan saves comment pages of chosen 许飞 posts in her own browser; parsed offline; no logged-in crawler |
| 2026-12-11 | Rediscovery (Q12) | Adopted as H4a, a pre-registered sub-question of H4 (§3) |
| 2026-12-11 | Weibo route (Q4), revised | (a): our own crawler with a cookie from an account Yuhan lends and does not otherwise use (ban accepted); our UA, 5 s, budget per run; runs alongside the Tieba crawl (10.1, `docs/SOURCES.md` D4) |
| 2026-12-11 | Weibo route (Q4), revised again | (b) as sanitized HAR exports from Yuhan's browser, parsed offline; the crawler is not run, since weibo.com robots.txt disallows all crawling (10.1, D5) |
