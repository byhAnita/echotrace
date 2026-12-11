# Proposals: changes deliberately not made yet

Each entry says what would settle it.

## P1. Comparison group: other 2006 超女 contestants (deferred 2026-12-10)

**What:** measure hostility toward 2 or 3 other 2006 contestants on the same venues and in the
same months, with the same pipeline.

**Why:** without a baseline, a rise in abuse across a whole platform (Tieba in general, Weibo in
general) looks like a rise aimed at 许飞. A comparison group separates the two.

**Why not now:** it multiplies crawling and labelling work. The decision was to analyse
hostility toward 许飞 and the disputed events (design draft §5.3) first.

**What would settle it:** once the H4 monthly series for 许飞 exists, check whether its bursts
line up with her own events (§1.3) or with platform-wide changes. If several bursts have no 许飞
event behind them, the comparison group becomes necessary.

## P2. Crawl every page and every floor comment of the sampled threads (deferred 2026-12-10; approved 2026-12-11)

**Status:** approved by Yuhan on 2026-12-11 as tiers 1-3, run by a second session. Plan: `docs/crawl-all-plan.md`.

**What:** fetch all pages of every sampled thread, and every floor's comments (楼中楼), instead of
pages up to 10 plus sampled pages of the longer threads (Batch C step 8).

**Why:** step 8 leaves 74 of the 775 step-2 threads partly unread. The unread part is concentrated in a few
huge threads (12,890 and 12,429 pages), so a term that lives mostly in them would be undercounted.

**Why not now:** it costs about 64,000 `pb/page` requests for step 2's threads alone, about 54 hours at
the 3 s floor (calculated from the `total_page` the API reported), plus comment requests. Yuhan chose
the capped plan on 2026-12-10 and asked to keep this as a possible later feature.

**What would settle it:** in step 8, compare the term rate per post in the spread pages of the long
threads with the rate in the fully read threads. If the long threads carry markedly more hits per post,
a full crawl of them (or a larger page sample) is worth its cost.
