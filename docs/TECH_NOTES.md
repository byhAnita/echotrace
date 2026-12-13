# Technical notes

One entry per technique, meaning a place where a reader could ask "why not just do the simple thing?".
Features don't get an entry here; `CLAUDE.md` describes how the system behaves now.

## Raw store with a manifest, and record-and-replay crawling

**What it is.** Every HTTP response is written to `data/raw/<platform>/<key>/<run id>/` before anything parses it. The run folder also holds a `manifest.jsonl` with one line per request: url, final url, status, content type, fetch time and the body's SHA-256. `CrawlContext.get()` looks a URL up in the manifest first. If it is there, the saved body is replayed and nothing goes out on the network. Code: `backend/src/echotrace/fetch/store.py` and `context.py`, ported from Fanchive.

**What it replaced.** The obvious approach is to fetch a page, parse it in memory, and keep only the parsed rows.

**Why that falls short.**
- A crawl that stops partway (a refusal, a timeout, a closed laptop) has to start again from the top. Every page gets requested twice, and Tieba is the kind of site that blocks repeat visitors.
- A parser bug found later means crawling again, and the page may have been deleted or hidden in the meantime (§6.2).
- A count in `docs/coverage.md` has nothing a third party can check it against.

**What it buys.**
- Resuming a run is free. A replay is looked up by URL only, so whatever changes the response has to be in the URL.
- Parsers are pure functions over saved bytes, so they can be tested on trimmed copies with no network.
- Each published number can name its run id and manifest hash (design §7.4).

**What it costs.**
- Disk space.
- Raw pages contain user names, so `data/` must never be committed (it is gitignored), and test fixtures have to be trimmed and pseudonymized by hand.
- A 404 is recorded and replayed too, so a page that comes back later is only seen by a *new* run.

**Extended for POST (2026-12-10).** The Tieba app API answers every forum and every page at one URL
(`/c/f/frs/page?cmd=301001`), and only the protobuf body differs. Keyed by URL alone, a resumed run would
hand page 2 the saved bytes of page 1, and nothing would fail: the parser would read valid data for the
wrong page. `CrawlContext.post()` therefore keys the replay on `url#post-sha256=<body digest>`. A
fragment is never sent to a server, so the key cannot change the request, and the manifest's `url` column
stays readable. Two tests cover it, each seen failing against a mutated key (`test_posts_to_one_url_are_kept_apart_by_body_and_replayed`,
`test_a_post_404_is_recorded_under_its_body_and_replayed`). Cost: the key depends on the exact body bytes,
so two encodings of the same request are two cache entries. The probe's encoder therefore writes the canonical
protobuf form (fields in number order, zero fields left out).

## Rate-limit floor as a code constant

**What it is.** `RateLimiter` refuses any delay below `MIN_DELAY_FLOOR_S = 3.0`. A setting can slow a crawl down but never speed it up (design §10.1).

**What it replaced.** A delay read from a config value, with a default of 3 s.

**Why that falls short.** A config default is a suggestion. One edit to the config, or one test helper that passes 0, and the politeness rule is gone without anything failing.

**What it buys.** The ethics rule is enforced in code, and a test checks it (`test_limiter_refuses_a_delay_below_the_floor`).

**What it costs.** Full crawls are slow. That is accepted.

## A schema-less protobuf decoder, tested differentially against protobuf

**What it is.** The Tieba app API speaks Protocol Buffers. `backend/src/echotrace/sources/tieba/wire.py` (about 150 lines) splits any message into numbered fields by wire type, and `app_api.py` reads the dozen fields Phase 0 needs by number. The field numbers and types come from aiotieba 4.9.0's generated descriptors, read as data (an `ast` walk to the serialized descriptor, then `descriptor_pb2`), never imported.

**What it replaced.** The obvious approaches: run aiotieba itself, or generate `_pb2.py` code with `protoc` from its schema and depend on `protobuf` at runtime.

**Why those fall short.** Running aiotieba executes downloaded code and makes request choices we cannot see (it sends a login for some calls). Generated code is a third party's schema compiled into our package, for about 12 fields out of hundreds. Both are more code we did not write in the path of every response.

**How it is tested.** A hand-written decoder is only as good as its agreement with the reference, so `tests/unit/test_tieba_wire.py` declares the messages (same numbers and types as aiotieba's) as descriptors inside the test, has Hypothesis generate values, has the `protobuf` library (a dev dependency only) serialize them, and asserts that our reader gets back what protobuf wrote. The same goes for the other direction: our request bodies must be byte-identical to protobuf's serialization, because the body's hash is also the replay key. Beyond plain values, the properties cover what a reader gets wrong quietly:
- negative `int32`/`int64` (sent as 10-byte varints) and wide varints in 32-bit fields;
- a field written twice (the last scalar wins, nested messages merge, repeated fields concatenate);
- any truncation of a valid message is rejected exactly when protobuf rejects it.

**What it bought.** 19 hand-made mutations of the decoder and parser (sign handling, merge, length checks, the text-fragment types, the page-1 quirk, the error check) each turned a test red. Four survived the first version of the tests, and each one showed a gap in the generators rather than in the code: values that protobuf never writes (a wide varint), a fixed-width field only ever nested, a group placed where another check caught it first, and two flags drawn from a range so wide they were almost always both true. On the five real responses saved by the D1 probe, the strict decoder raised nothing and agreed with the spike's output.

**Deliberate differences from protobuf, all stricter.** A field read with an unexpected wire type raises `WireError` instead of being kept as unknown and read as its default, so a server-side schema change is loud. Group wire types raise; Tieba sends none.

**What it costs.** The decoder knows no types: `app_api.py` must say which reader (`int32`, `int64`, `uint32`, `string`, `message`) each field needs, and a wrong choice there is only caught if the differential test declares the field with the right type. The test schema is copied by hand from aiotieba's descriptors.

## Seeded sampling, one generator per cell

**What it is.** The step-2 sample draws up to 35 threads from each (forum, snapshot year) cell with `random.Random(f"{seed}:{forum}:{year}")`, over the cell's threads sorted by id (`backend/src/echotrace/sources/tieba/frame.py`). A string seed is hashed by Python into a fixed generator state, so the same frame always gives the same sample.

**What it replaced.** The obvious approach: one `random.seed(42)` and one pass over all cells.

**Why that falls short.** With one shared generator, each cell's draw depends on how many numbers the cells before it used. Adding a forum, dropping a year or changing the order of the input reshuffles every later cell, so two runs of the sample cannot be compared thread by thread. A sample that cannot be reproduced also cannot be pre-registered.

**What it buys.** A cell's draw depends only on the seed and that cell's threads. A test (`test_a_cell_draw_is_fixed_by_the_seed_and_blind_to_other_cells`) checks it with Hypothesis, and a mutation that shares one generator across cells turns it red.

**What it costs.** The draw relies on Python's `random` staying stable for string seeds across versions (it has since 3.2, but it is not a published format). The frame and the seed are both recorded, so a sample can be rebuilt and compared.

## Dating a deleted thread by the ids around it

**What it is.** A thread that no longer opens has no creation time, but Tieba hands out thread ids in increasing order. So the opened threads with the nearest ids below and above a gone thread bound its creation time (`backend/src/echotrace/sources/tieba/tid_dates.py`). If both bounds fall in the same year, the gone thread is counted in that year; otherwise it goes to an `uncertain` row rather than being guessed.

**What it replaced.** Grouping by the year of the Wayback snapshot that listed the thread. A list page shows threads with *recent replies*, so a 2011 snapshot lists threads created in 2006. Survival by snapshot year mixes creation years, and H2 is about when things were written.

**Why not drop the gone threads.** Survival is opened / (opened + gone) per creation year. Dropping the gone threads from the creation-year table would leave only survivors, so every year would read as 100%.

**What it costs and how it is checked.** It rests on one premise, that ids grow with creation time. `calibration_breaks()` counts the neighbouring opened threads where a later id has an earlier time; the count goes next to the table in `docs/coverage.md`. A property test checks that when the premise holds the true time is always inside the bounds. Where opened threads are sparse the bounds are wide, and those threads end up `uncertain`.

## Wilson intervals, and a threshold on the lower bound
- **What:** every survival share in `docs/coverage.md` carries a Wilson 95% interval (`echotrace/stats.py`), and
  the proposed H2 rule asks that the interval's *lower* bound reach 50%.
- **Replaced:** a bare percentage, or the textbook p ± 1.96·sqrt(p(1-p)/n) interval.
- **Why that fell short:** the survival cells hold 2 to 56 threads. The textbook interval has width 0 at 0/n or
  n/n and leaves [0, 1] near the edges; a bare percentage lets a 5-thread cell at 100% look as solid as a
  56-thread one.
- **What it bought:** a cell of 5/5 has a lower bound of 57%, so a small cell cannot pass the threshold on luck.
- **Tests:** each bound must solve the score equation (k/n - p)^2 = z^2 p (1 - p) / n, which does not depend on how
  the closed form is coded; 4 mutations of the formula and guards all go red.
- **Cost:** one formula to explain. For large n it matches the simple interval.

## Exclusion lists for one-character nicknames, and a frozen copy of the pre-registered lexicon
- **What:** lexicon 0.3.0 adds attackers' one-character nicknames: 恢 (许飞) and 霉 (厉娜). As substrings they match
  恢复 ("recover") and 倒霉 ("bad luck") far more often than the nickname. Each such term now carries an `exclude`
  list of the ordinary words that contain it; an occurrence inside one of them is masked before matching.
- **Replaced:** plain substring matching, plus the `context_dependent` flag. The flag keeps a term out of the
  hostile-term proxy but still counts every 倒霉, so the term's count would mean nothing.
- **Why not a regex or a word segmenter:** a segmenter (jieba) splits slang and nicknames unpredictably, and a
  regex per term is harder to review than a word list in the pack. The list is visible, versioned data.
- **Frozen copy:** M1-M6 were pre-registered on 0.2.0. `packs/lexicon-0.2.0.yaml` is a byte copy of that
  version, pinned by a SHA-256 test; the tier-1 title search and the M1-M6 run load it explicitly, so editing
  the current pack cannot move a pre-registered number. Cheaper and clearer than `git show <commit>:` at run time.
- **Trap met:** a bare `0603` in YAML is the integer 387 (octal), and `str()` hid it. The loader now refuses any
  term that is not a string.
- **Cost:** an exclusion list is never complete; a missed ordinary word is a false hit. The counts per term show
  where to look.

## Channel cues as rules in a frozen pack, and a cue that cannot meet its own condition
- **What:** the 王牌 2020 channels (`docs/wangpai-cues.md`) are rules of the form "cue, and one of these terms"
  (人品 + 厉娜 or 回复). `packs/wangpai-cues-1.0.0.yaml` holds them as data: `cues`, `with`, `@group` for a lexicon
  group, `@P` for another cue of channel P. `echotrace.wangpai.Cues.find` applies them to one comment, after
  stripping `#...#` hashtag spans (every post in one hashtag carries 尴尬, so the hashtag would match every time).
- **Replaced:** the rules as prose in the doc, applied by hand or by ad hoc code per channel. Neither can be pinned
  before the data is read, and code per channel hides a rule change inside a diff.
- **Frozen like a pre-registration:** a SHA-256 test pins the pack, so a cue added after seeing comments is a new
  version file, visible as a deviation. A second test checks that every term in the pack is written in the
  signed-off doc, so the pack cannot carry a cue Yuhan did not see.
- **Trap avoided:** 八零上线 is both an N cue (lexicon `source_2012`) and an attribution cue whose condition is "and an
  N cue". Checked naively, the word meets its own condition and every bare mention becomes an attributed one
  (L3). Each cue's condition is checked on the terms found *other than that cue*.
- **Cost:** the rules are as coarse as substring co-occurrence in one comment; the target rule and every collision
  stay with hand coding. Mutation-checked: 21 deliberate breaks, each caught by a test.

## A borrowed cookie as a per-request header, outside the replay key
**What.** The Weibo crawl (`echotrace.sources.weibo`) needs a logged-in cookie. It is read from `.env` by the
script and passed to `ctx.get(..., headers={"Cookie": ...})` on every request. The Fetcher's cookie jar still
refuses to store or send any cookie, so nothing the server sets (`Set-Cookie`) is kept between requests.
**Instead of.** The open-source crawlers put the cookie into a session object (or a settings file) and let the
HTTP library manage it, so the server can refresh and change it during the crawl.
**Why.** The raw store's replay key is the URL, and the manifest records only URL, status and hashes: a header
never reaches disk, so the cookie cannot leak into `data/raw/` or a commit, and a resumed run sends exactly what
the first did. A test writes a run and greps every file for the cookie; it fails if the cookie is moved into the
URL (mutation-verified). A server-refreshed cookie is not followed: when it expires the run stops with a
refusal, and Yuhan copies a fresh one.
**Cost.** Long runs may need a new cookie by hand. The cookie still sits in plain text in `.env` (gitignored).

## Reading a Weibo post's time from its id
**What.** A Weibo post or comment id is a time-ordered id (like Twitter's Snowflake): the bits above the lowest 22
count seconds, so (id >> 22) + 515483463 is the unix time of creation. `echotrace.sources.weibo.id_time` does this.
**Instead of.** Reading the time printed on the page or on a screenshot. On 2026-12-13 those disagreed by an hour
for 韩真真's post (screenshot 10:56, live page 11:56), and the HAR with the raw `created_at` was not exported yet.
**Why.** The id is in the post's URL, so any link we hold is dated without opening anything. Checked on the 4,533
posts and comments in our HARs: every one within 2 s of its `created_at`; one test pins a seen pair, and four
mutations (offset, shift, time zone, the size guard) go red.
**Cost.** The offset was found from our own data, not from Weibo documentation; it is a property of the ids, and
could differ for very old or other kinds of ids (checked only on 2020 posts and comments). Seconds only.

## Sanitized HAR export as the collection format for Weibo
**What.** Yuhan scrolls a post's comments in her own browser with DevTools open and saves the network log with
"Export HAR (sanitized)". `echotrace.sources.weibo.har_items` pulls the buildComments responses out of it as the
same `RawItem`s a crawl run yields, so the one parser (`parse_page`) and summary serve both routes.
**Instead of.** (1) Our logged-in crawler: weibo.com's robots.txt disallows every path for unnamed crawlers, and
the project honours robots.txt. (2) "Copy response" per request in DevTools: one paste per page, easy to miss or
duplicate a page. (3) Saving the rendered HTML: the comments are drawn by script, and the HTML loses ids,
timestamps and reply counts.
**Why.** A HAR holds every response the page received, with its URL (so the cursor and sort order are known)
and the time it was fetched. The sanitized export drops cookies; the importer still refuses any file with a
Cookie, Set-Cookie or Authorization header or a cookie list, before reading anything (four tests,
mutation-verified). Nothing is sent from the project.
**Cost.** Human time per post, and a large file (37 MB for 17 comment pages, most of it other page traffic).
Weibo's per-sort cap applies exactly as it would to a crawler.
