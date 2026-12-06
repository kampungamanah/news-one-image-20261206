# The Sunday Page — 6 December 2026

![Bounty](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)
![Rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/kampungamanah/news-one-image-20261206/rank.svg)
![Reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/kampungamanah/news-one-image-20261206/reward.svg)

Built for [Today's News in One Image](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1),
the make.fun bounty that asks for one image summing up a single day's
world news like a newspaper front page.

## What the page shows

Sunday 6 December 2026, as reported that morning. The lead story —
set large across the top of the page — is the firing-squad execution
of Nidal Hasan, the former Army major who killed 13 people at Fort
Hood in 2009 (CNN). Four smaller cards fill the grid beneath it:

- **China** — a truck fire in Fujian's Jikeng tunnel kills 26 (Xinhua).
- **Pakistan** — eight hostages, including an Australian, die in a
  militant attack on a Balochistan copper mine (Reuters).
- **Formula 1** — Isack Hadjar takes his first pole position at the
  Abu Dhabi season finale (Formula 1).
- **Space** — SpaceX pushes its Falcon 9 launch of 32 Eutelsat
  satellites from Vandenberg to Monday (Desert Sun).

Each card carries a kicker, a headline, two or three lines of fact, a
small flat illustration of the scene, and a source line naming the
outlet and the date 6 December 2026.

## How it is drawn

`main.py` is self-contained standard-library Python. There is no
image library and no font file: the letters come from a stroke font
defined in the source, lowercase set as small caps, and the scenes —
courthouse, burning tunnel, mine entrance, F1 car, rocket — are
polygons, discs and thick lines on a supersampled canvas that is
box-filtered down to 1024x1024. The PNG is encoded by hand with
`struct` and `zlib`. Nothing is fetched at runtime; the day's news
is baked into the program, and repeated runs are byte-identical
(63,012 bytes at the time of writing, well under the 1 MiB cap).

## Running it

```sh
python3 main.py            # writes /output/entry.png
OUTPUT_PATH=page.png python3 main.py
```
