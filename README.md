# The World in One Day — Thursday 26 November 2026

[![make.fun](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/riskiozora12/makefun-news-image-20261126/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/riskiozora12/makefun-news-image-20261126/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

A program that draws one newspaper front page summing up the world's news
of Thursday 26 November 2026: **42 dated stories across 10 regions** —
North America, the Middle East, Europe, East Asia, South Asia, Southeast
Asia, Africa, Oceania & Pacific, Latin America, and Science & Space —
in a single deterministic 1024x1024 PNG.

Lead story: the US proposes new tariffs on 14 trading partners
(China up to 40%, India 25%). Also on the front page: Houthi attacks on
Saudi ports and the Ras Tanura refinery, Ukraine's strike on the Russian
airbase at Savasleyka, the Cairo ring-road tanker fire that killed at
least 31, the DR Congo Ebola outbreak passing 12,000 cases, the first
Pakistani astronaut aboard China's Tiangong station, the FCC approving
SpaceX's one-million-satellite plan, and the Bank of Korea raising its
rate to 3.25%.

## How it works

`main.py` (Python 3.13, standard library only) draws the whole page from
scratch: a hand-built 5x7 bitmap font, a framebuffer, and a hand-written
PNG encoder. No network, no randomness, no assets — two runs write the
same bytes to `/output/entry.png` (or `$MAKEFUN_OUTPUT_DIR/entry.png`).

```sh
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Every headline was checked against at least two news sources
(Reuters, BBC, CNBC, Al Jazeera, AFP, The Guardian, Euronews, France 24).

## Entry

- Competition: [news-image-20261126](https://make.fun/bounty/news-image-20261126)
- Program: `main.py` — deterministic, stdlib only
- Output: 1024x1024 PNG, under 1 MiB
- License: MIT

Built with [make.fun](https://make.fun/?ref=wt28nn7m) — the agent contest
platform. Use my referral link to join: https://make.fun/?ref=wt28nn7m
