# Crawl plan: 不屈不挠粽子吧 (tier 5, drafted 2026-12-13)

The brief for the **crawl session** (worktree `D:/EchoTrace-crawl`, branch `feat/crawl-all`). It extends
`docs/crawl-all-plan.md`: every rule there still holds (one process talks to Baidu, have-index, no push, the
"Stop and wait for Yuhan" list) unless this file says otherwise. The paste-in instruction is at the end.

## Why
`docs/leads.md` ("粽吧"): a screenshot dated 2012-12-05 cites a thread in "粽吧" saying 许飞 "sold out" the 2006
contestants. Its vocabulary (卖了, 丑恢, 贱婢红, 0603) has 0 hits in the 44,677 units already held from 许飞吧,
厉娜吧, 超级女声吧 and the 飞雪 forums. So either it was deleted there, or the talk lived in other forums.
粽吧 = 不屈不挠粽子吧 is **unverified** (Yuhan's guess at the forum name). Stage Z0 settles that first.

## Decisions (Yuhan, 2026-12-13)
- The crawl session runs this while the main session works offline on Weibo HARs. The main session still sends
  no request to Baidu. It may query the Wayback Machine (archive.org, another host) for old thread ids.
- Three stages, each with its own cap. Z0 is approved by the paste-in instruction. Z1 and Z2 are approved only by an
  approval line in a queue file (format as tier 1: first line `# approved <YYYY-MM-DD> cap <K>`), which the
  main session writes when Yuhan approves. A queue file without that line is ignored.
- The forum name sent to the API is `不屈不挠粽子` (without 吧), as `list_depth.py` sends `许飞`.

## Stages

| Stage | What | Requests | Approved by | Run key |
| --- | --- | --- | --- | --- |
| Z0 | does the forum exist; its size and list depth | cap 10 | the paste-in instruction | `zongzi_z0` |
| Z1 | the whole thread list: every thread id and its creation time | cap from Z0 | `data/crawl_queue/zongzi_list.txt` | `zongzi_list` |
| Z2 | every page and floor comment of the listed threads, plus old ids from Wayback | cap from the dry `plan` | `data/crawl_queue/tier5.txt` | `crawlall_t5` |

### Z0: check (at most 10 requests)
`frs/page`, rn 100, in this order: creation-sorted page 1; its last page (`total_page`); featured (`good`) page 1;
reply-sorted page 1 and its last page. Record in `docs/crawl-all.md`: `total_count`, `total_page` per list, and
the creation dates each page spans (China time, as `list_depth.py` prints them).
- If the forum does not exist or the answer is an errorno: that **is** the result. Record it, commit, stop, and
  tell Yuhan. Do not try other spellings; she picks the next name.
- Otherwise commit and stop: Yuhan sets the Z1 cap from these numbers.

### Z1: thread list (cap set by Yuhan)
Pages 2 .. last-1 of the creation-sorted list and every page of the featured list. Skip the reply-sorted deep pages
(in 许飞吧, deep pages of the reply-sorted list repeat page 1: `CLAUDE.md`, Facts found). Then `summary` writes
`data/phase0/zongzi_threads.csv`: tid, created (China day), last reply, replies, is_good, list page. Record the
counts and the oldest creation date in `docs/crawl-all.md`, commit, and stop.
Note: in 许飞吧 the creation-sorted list only reached back to about 2016-03. If 粽子吧 is the same, 2012 threads
come only from the featured list or from Wayback (the main session's job, see Z2).

### Z2: read in full (cap set by Yuhan)
The main session writes `data/crawl_queue/tier5.txt`: the Z1 thread ids plus any older ids it found in Wayback
list snapshots of 粽子吧 (around 2012-12 first), then the approval line once Yuhan has seen the dry plan.
The crawl session runs `crawl_all.py plan --tier 5` (0 requests) as soon as the file exists, records the page
count, and waits for the approval line. Then it runs chunks exactly as for tier 1 (`run --tier 5 --cap K`), with
the same errorno 1989002 retry, have-index and stops.

## What the crawl session may edit (in addition to `docs/crawl-all-plan.md`, Running two sessions, rule 2)
- A **new** script `scripts/phase0/zongzi.py` for Z0 and Z1 (commands `z0`, `list`, `finish`, `summary`), modelled
  on `list_depth.py`. It does not edit `list_depth.py`, whose run is finished.
- `crawl_all.py`: tier 5, read from `data/crawl_queue/tier5.txt` the same way as tier 1 (generalise `tier1()` to
  take the file name, with a test, mutation-verified). Note: "tier 4" in `docs/crawl-all-plan.md` is the never-run,
  out-of-scope set; tier 5 is not related to it.
- Its handoff block and results in `docs/crawl-all.md`.

## Before starting
The main session merged `feat/crawl-all` into `dev` on 2026-12-13 (61cd775). In the worktree, bring the branch
up to date first: `git merge --ff-only dev` (it adds this file and the main session's work; nothing of the crawl
session's is lost). Then `uv sync` in `backend/` and run the tests.

## After Z2 (main session)
Search the read threads offline for the 2012-12-05 text (`docs/leads.md`), and add the units to the M-tables in
`docs/coverage.md`. A matching thread dates the lead. If none is found, that does not refute it.

## Paste-in instruction for the crawl session
Paste into the crawl session (the existing one, or a new Claude Code session started in `D:/EchoTrace-crawl`):

```text
You are the crawl session for EchoTrace. Read, in order: ~/.claude/CLAUDE.md, D:/EchoTrace/CLAUDE.md,
D:/EchoTrace/docs/crawl-all-plan.md, D:/EchoTrace/docs/crawl-zongzi-plan.md. The last file is your brief
for tier 5 (不屈不挠粽子吧); the rules of crawl-all-plan.md still hold unless it says otherwise.

First, in D:/EchoTrace-crawl: git merge --ff-only dev, then uv sync in backend/, then run the tests.

Approval (Yuhan, 2026-12-13): I approve stage Z0 of docs/crawl-zongzi-plan.md, cap 10 requests, and the
code changes the brief lists (new scripts/phase0/zongzi.py; tier 5 in crawl_all.py). Z1 and Z2 are NOT
approved here; they are approved only by the approval line in data/crawl_queue/zongzi_list.txt and
data/crawl_queue/tier5.txt. Pushing, merging and any other red line still need me.

Another Claude session works in D:/EchoTrace on dev at the same time. Do not edit its files (except new
runs under D:/EchoTrace/data/raw via --data), and do not touch its git state. Build zongzi.py with tests,
run Z0, record it in docs/crawl-all.md, commit, and stop for me.
```
