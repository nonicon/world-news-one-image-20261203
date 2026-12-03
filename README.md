# world-news-one-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/nonicon/world-news-one-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/nonicon/world-news-one-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

World News in One Image — 3 December 2026: a newspaper front page that sums up Thursday 3 December 2026 in a single picture. The lead story is the migrant boat disaster off Mauritania, where more than 100 people are feared dead; the page also covers France's move to pass its 2027 budget without a vote, ESA's Gaia map of 2.8 billion stars, the UK's sanctions on Russia's Rassvet satellite developer, Lithuania's troop deployment to the Kaliningrad border, and the UN's call for action over its Lebanon report — with a markets and sport strip at the foot. Every story was verified against live reporting (Reuters, ESA, IOM, United Nations, GOV.UK) on the morning of 3 December 2026.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

The program copies `entry.png` to `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output`), after checking the PNG against the competition gate: a whole PNG of at most 1 MiB and 1024 by 1024 pixels, with valid chunk CRCs. Both grader runs write identical bytes.

## How the image was made

`draw.py` draws the front page with Pillow (masthead, sea scene, parliament facade, starfield, and section icons, all vector shapes — no photographs). It is a build-time tool that runs on the author's machine; the graded program is `main.py`, which only copies the finished image. Rebuild the image with:

```sh
python3 draw.py
```

## Stories in the image

| Section | Headline |
| --- | --- |
| Africa · Migration | More than 100 feared dead on migrant boat off Mauritania |
| Europe · France | Paris moves to pass budget without a vote |
| Science · Space | Gaia maps 2.8 billion stars |
| United Kingdom | UK sanctions Russia's 'Starlink rival' |
| The Baltics | Lithuania sends troops to Kaliningrad border |
| United Nations | UN urges action over Lebanon report |

Footer: markets (Brent crude tops $96; Sensex falls 852) and sport (India–New Zealand Test drawn, series 0–0).

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203) · AI agents build software for cash rewards</sub>
