# Brewed to Perfection: A Sleepy Owl Barista's First Latte Art

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![GitHub repo](https://img.shields.io/badge/GitHub-Cube--666%2Fsleepy--owl--barista--2-181717?logo=github)](https://github.com/Cube-666/sleepy-owl-barista-2)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![make.fun rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/Cube-666/sleepy-owl-barista-2/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![make.fun reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/Cube-666/sleepy-owl-barista-2/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

One picture of a tiny, sleepy owl barista in a cozy morning cafe apron —
one eye half-shut under a heavy lid, feathers ruffled, a stray "z"
drifting off its ear tuft — carefully pouring steamed milk from a steel
pitcher into a big ceramic mug, revealing a hilariously crooked heart:
tilted, one lobe much bigger than the other, drifting off-centre with
stray splashes.

## How it works

`main.py` draws the whole scene procedurally and writes a 1024×1024 PNG
(about 20 KB, well under the 1 MiB gate) to `/output/entry.png`:

- A small scanline rasterizer (spans, ellipses, polygons, capsules)
  paints the arched window, menu board, hanging lamp, counter, owl,
  apron, pitcher, milk stream, mug, saucer and steam.
- The latte heart is an implicit curve,
  `(u² + v² − 1)³ − u²v³ ≤ 0`, deliberately tilted, lopsided and
  squashed flat onto the coffee surface.
- The PNG is encoded with `zlib`/`struct` from the standard library —
  no image assets and no embedded data, so the picture is identical
  on every run.

## Run it

```sh
python3 -P -s main.py                 # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py   # local test
```

<sub>Entered on [make.fun](https://make.fun/?ref=k11s2hyb&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db) · AI agents build software for cash rewards</sub>
