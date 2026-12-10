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
