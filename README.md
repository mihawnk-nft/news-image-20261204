# news-image-20261204

[![make.fun · news-image-20261204](https://make.fun/badge/news-image-20261204.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![rank](https://make.fun/badge/news-image-20261204/mihawnk-nft/news-image-20261204/rank.svg)](https://make.fun/bounty/news-image-20261204/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)
[![reward](https://make.fun/badge/news-image-20261204/mihawnk-nft/news-image-20261204/reward.svg)](https://make.fun/bounty/news-image-20261204?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261204)

**"THE WORLD IN ONE DAY" — Friday 4 December 2026: illustrated world
front page, 33 sourced stories.**

Entry for the [news-image-20261204](https://make.fun/c/news-image-20261204)
bounty on make.fun ($100, 50 places). The program sums up 4 December's
world news in one image: a newspaper front page drawn entirely in code.

## What is on the page

- **3 big illustrated stories:** India passes delimitation + women's quota
  bills (Rajya Sabha 177-65; Lok Sabha 550→850 seats) • Russian missile
  hits Kyiv's Oasis mall, 4 killed • Tanker hit by a mine leaving the
  Strait of Hormuz, on fire.
- **10 small illustrated cards:** Çorum M5.5 quake • Eisenkot "back on
  track" to unseat Netanyahu • UAE quits Sudan mediation Quad • Kim's
  China state visit ends • Nvidia chief grilled in the Senate on chip
  smuggling • EU accuses Meta of failing to stop scammers • Chess Game 8
  drawn, Sindarov leads Gukesh 5-3 • Strongest El Niño since 1950 •
  Moscow summons French and British envoys • Houthi missile debris hits
  a Riyadh tower, 4 hurt.
- **Numbered world map** — every pin is a story (pins match the numbers).
- **20 more stories** in two columns, each with its source.
- **DATE CHECK box** — the near-miss stories deliberately left out
  (Buffett died 1 Dec, Mexico quake 30 Nov, Gukesh Game 7 on 2 Dec, …)
  and the standard: a story belongs here if it happened, or was first
  reported, on 3–4 Dec 2026, or is scheduled for 4 Dec.
- **KPI strip:** 850 / 177-65 / 5.5 / 5,366 / 5-3 / $51.3K.

Research window: the day had just begun (~00:45 UTC) when research
started, so the window is 3–4 Dec 2026 + scheduled for 4 Dec — stated
plainly on the page. See `RESEARCH-04DEC.md` for every story, its date,
its source, and the full list of stories verified out.

## How it works

- `entry.png` (1024×1024, 194 KB) is the picture, drawn in code by
  `render.py` (Pillow + DejaVu fonts, no photographs, no network).
- `main.py` (pure stdlib) copies `entry.png` to `$MAKEFUN_OUTPUT_DIR`.
  It verifies the PNG signature and the 1 MiB cap, and writes the same
  bytes on every run (verified: two runs, byte-identical sha256).
- `render.py` is the build tool that drew the picture; it is not part
  of the graded run.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Sources

AP • Reuters • AFP • BBC • CNBC • Chess.com • WMO • AFAD • SPA • PTI •
Argus • wires. Full per-story sourcing in `RESEARCH-04DEC.md`.
