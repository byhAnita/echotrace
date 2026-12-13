# Crawl plan: tier 6, the early years of 许飞吧, 厉娜吧 and 飞雪吧 (drafted 2026-12-13)

The brief for the **crawl session** (worktree `D:/EchoTrace-crawl`, branch `feat/crawl-all`). It extends
`docs/crawl-all-plan.md`: every rule there still holds (one process talks to Baidu, have-index, no push, the
"Stop and wait for Yuhan" list) unless this file says otherwise. It runs after tier 5 (`tier5.txt`, approved
2026-12-13, cap 150). The paste-in instruction is at the end.

## Why
Yuhan (2026-12-13): read every thread, floor and floor comment of 许飞吧, 厉娜吧 and 飞雪吧 from 2005 to 2012
that we have not read yet, so the Tieba data covers the years from the 2006 contest to the broadcast.
Tiers 1-3 read 775 sampled threads plus title matches, not whole forums. Example of what that misses: a 厉娜吧
thread of 2012-06-28 announcing the 《八零上线》 broadcast (screenshot `data/raw/tieba_app/2011/80discussion.jpg`,
51 replies) is not in the corpus.

## What "every thread" can mean here (limit, measured)
No list reaches these years. The creation-sorted list stops about 2016-03 (许飞吧) / 2016-08 (厉娜吧), deep
pages of the reply-sorted list repeat page 1, and `/f/search` is off-limits (`docs/SOURCES.md`). A thread can
only be read if we already hold its id. The ids we hold for these years come from:
- the dated Wayback snapshots of each forum's front page (step 1);
- the featured, creation-sorted and reply-sorted app lists (step 3) and the 飞雪吧 lists (step 7);
- links to `/p/<tid>` inside text already read (forum unknown until opened).

So tier 6 reads **every held id**, not every thread. For scale: the 2012-07-18 Wayback snapshot of 许飞吧 shows a
counter of 605,944 threads; we hold 2,308 ids for that forum (all years). Coverage is reported against the held
frame, never against the forum.

## Selection (offline, 0 requests; counted by the main session, 2026-12-13)
- **Date by thread id.** Tieba thread ids are global and rise with creation time. In the corpus the largest id
  created before 2013 is 1733391109 (2012-07) and the smallest created in 2013 or later is 2272217902. Rule:
  `tid < 2272217902`. Threads in the gap may be from 2012-07 to 2013-xx; the read records the real creation time
  (`pb/page`), and the analysis drops units by their own time, not by this rule.
- **Held, unread:** ids in the lists above for forums `xufei`, `lina`, `feixueba` (same reader as
  `title_search.held_titles`), minus every tid in `data/phase0/crawl_threads.csv` and in tier 5.

| Forum | Held, pre-2013, unread | of which est. <= 100 pages | est. pages of those |
| --- | --- | --- | --- |
| 许飞吧 | 1,021 | 971 | 4,014 |
| 厉娜吧 | 375 | 348 | 1,701 |
| 飞雪吧 | 1,716 | 1,713 | 3,287 |
| **All** | **3,112** | **3,032** | **9,002** |

Page counts are **estimates** (largest reply count any list showed, 30 floors a page). Old Wayback counts can be
stale, and 20-50% of these threads may be gone (survival table in `docs/coverage.md`); a gone thread costs 1 request.

- **80 big threads** (est. > 100 pages) sum to about 59,000 est. pages, most of it a few 2007-2010 threads
  (largest: a 厉娜吧 thread at est. 8,534 pages). They are **not** in tier 6a.
- **914 linked ids** (pre-2013 by the same rule, not held in any list) appear in links in the corpus text. Their
  forum is unknown.

## Stages
Each stage that sends requests runs only under an approval line `# approved <YYYY-MM-DD> cap <K>` in its file.

| Stage | What | Requests (estimate) | Approved by | Run key |
| --- | --- | --- | --- | --- |
| 6-sel | write `tier6.txt` (no approval line) and `data/phase0/tier6_threads.csv` (tid, forum, source, est_pages); big ones to `tier6_big.txt` | 0 | paste-in | none |
| 6a | read in full, as tier 1, the 3,032 threads | ~9,000 pages + ~4,500 comment pages, ~13,500, ~11 h | `data/crawl_queue/tier6.txt` | `crawlall_t6` |
| 6L | open page 1 of the 914 linked ids; keep those in the three forums | 914, ~46 min | `data/crawl_queue/tier6_linked.txt` | `tier6_linked` |
| 6L-read | read the kept linked threads in full | after 6L | appended to `tier6.txt` with a new approval line | `crawlall_t6` |
| 6b | the big threads | ~59,000 + comments | **not approved**; decide after 6a | |

- Order inside 6a: thread id descending (2012 first, nearest the broadcast), the three forums mixed.
- 6L page 1 is stored as `pb_<tid>_pn1.bin`, so 6L-read does not ask it again (as the tier 5 probe).
- Linked ids in other forums (超级女声吧, 粽子吧, ...) are recorded with their forum in
  `data/phase0/tier6_linked.csv` and not read; Yuhan decides on them.
- 6b options for Yuhan, after 6a gives real `total_page` counts: read in full; pages 1-10 plus spread pages as
  step 8; or skip.

## Code (crawl session)
- `scripts/phase0/tier6.py select` (0 requests): the selection above, reusing `title_search.held_titles` and the
  have-index; prints the table. `tier6.py linked`: the 6L probe, as `zongzi.py probe`.
- `crawl_all.py`: tier 6 read from `tier6.txt` the same way as tiers 1 and 5.
- Tests for the id rule, the exclusion of read tids, and the big/linked split; each seen RED once.

## Results
Chunk log in `docs/crawl-all.md`, as for the other tiers. After the merge, the main session adds tier 6 to
`crawl_corpus.py build` and to `docs/coverage.md` (a new frame row "held ids, pre-2013"; the frozen
pre-registration is not changed).

## Paste-in instruction for the crawl session
Paste into the running crawl session (or a new one in `D:/EchoTrace-crawl`), after it has merged `dev`:

```text
Read D:/EchoTrace/docs/crawl-tier6-plan.md (merge dev into feat/crawl-all first; no other change to dev).
Finish tier 5 first (tier5.txt, approved cap 150).

Approval (Yuhan, 2026-12-13): I approve the tier-6 code (scripts/phase0/tier6.py; tier 6 in crawl_all.py),
stage 6-sel (0 requests), stage 6a with a cap of 15,000 requests, and stage 6L with a cap of 1,000 requests.
Write the approval lines into tier6.txt and tier6_linked.txt yourself only after the dry plan, and only if its
counts are within these caps; otherwise stop and report. 6L-read and 6b are NOT approved here. Pushing, merging
and any other red line still need me.

Keep the crawl running between chunks without waiting for me, write docs/crawl-all.md and commit before every
chunk, and stop only for the conditions in the plan's "Stop and wait for Yuhan" list.
```
