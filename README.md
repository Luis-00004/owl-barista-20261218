# Brewed to Perfection: A Sleepy Owl Barista's First Latte Art

[![Brewed to Perfection: A Sleepy Owl Barista's First Latte Art](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![Rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/Luis-00004/owl-barista-20261218/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![Reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/Luis-00004/owl-barista-20261218/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

A tiny owl on its first morning shift — one eye nearly shut, the other
struggling to stay open, ear tufts ruffled, Zzz still drifting off — pours
steamed milk from a steel pitcher into an oversized red mug. The latte art
that lands is a hilariously crooked heart: one lobe huge, the other tiny
and shrunken, the whole thing tilted, with a milk drip escaping over the
rim. Cozy cafe around it: warm window light, hanging lamps, a small
"FIRST SHIFT" chalkboard, and coffee beans scattered on the counter.

## How to run

```bash
python3 main.py            # writes /output/entry.png
python3 main.py out.png    # writes to a custom path
```

Requires Python 3 with Pillow. The illustration is drawn deterministically
with PIL shapes only (no network, no randomness) at 2048×2048 supersample,
then downscaled to exactly 1024×1024 PNG.
