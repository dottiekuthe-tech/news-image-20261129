# news-image-20261129

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/dottiekuthe-tech/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/dottiekuthe-tech/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129)

A program that sums up Sunday 29 November 2026's world news in one image:
a newspaper front page, drawn entirely in code, for the
[make.fun bounty](https://make.fun/bounty/news-image-20261129).

## The six stories

1. **Spain swings right as Sánchez concedes defeat** — the People's Party
   won 133 seats and far-right Vox 52, giving the right a majority in the
   350-seat parliament; Sánchez conceded after eight years in power.
2. **Pakistan sends troops to Saudi Arabia** — Islamabad announced the
   first deployment under the Mecca defence pact with Saudi Arabia and
   Turkey, as Houthi attacks on the kingdom continue.
3. **Iran says two tankers hit mines in Hormuz** — Iran's Revolutionary
   Guards said two oil tankers struck naval mines and caught fire in the
   Strait of Hormuz. The claim could not be independently verified.
4. **Israel approves pilot Gaza stabilisation force** — Israel's cabinet
   approved an initial pilot of the International Stabilization Force to
   enter Gaza with one mission: disarming Hamas.
5. **Drone strikes kill 14 civilians in West Kordofan** — two drone
   strikes hit a market vehicle and a restaurant in Sudan's West Kordofan,
   monitors said, blaming army drones. The army denies it.
6. **Japan's births rise for first time in 11 years** — births to Japanese
   nationals in Japan rose to 320,458 in the first half of 2026, up 1,379
   on a year earlier, health ministry data showed.

Sources: Reuters, EFE, IRGC / Xinhua, AFP, The Japan Times — 29 November 2026.

## How it works

`main.py` is pure Python 3.13 standard library. The PNG encoder is
hand-rolled on `zlib`/`struct`, the lettering is a hand-drawn 5×7 bitmap
font, and the page is a newspaper front page: masthead, lead story,
2×2 grid and a bottom story. No network, no clock, no randomness —
running it twice writes byte-identical output.

## Run it

```sh
python3 main.py
# writes /output/entry.png — 1024x1024 PNG, well under 1 MiB
```

## License

MIT — see [LICENSE](LICENSE).
