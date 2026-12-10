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

## Rate-limit floor as a code constant

**What it is.** `RateLimiter` refuses any delay below `MIN_DELAY_FLOOR_S = 3.0`. A setting can slow a crawl down but never speed it up (design §10.1).

**What it replaced.** A delay read from a config value, with a default of 3 s.

**Why that falls short.** A config default is a suggestion. One edit to the config, or one test helper that passes 0, and the politeness rule is gone without anything failing.

**What it buys.** The ethics rule is enforced in code, and a test checks it (`test_limiter_refuses_a_delay_below_the_floor`).

**What it costs.** Full crawls are slow. That is accepted.
