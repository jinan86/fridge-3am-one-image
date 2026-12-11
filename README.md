# One Image: The Fridge at 3 A.M.

[![make.fun · u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/jinan86/fridge-3am-one-image/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/jinan86/fridge-3am-one-image/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

Entry for [One Image: The Fridge at 3 A.M.](https://make.fun/c/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d) on make.fun.

## The picture

![The fridge at 3 a.m.: pickles playing poker](entry.png)

It's 3 a.m. inside the fridge: four pickles are deep in a serious poker game around a green felt table — cards in hand, chips stacked, two more pickles sneaking out of the open jar — while a milk carton in sunglasses stands guard at the edge of the shelf, arms akimbo. Up on the top shelf, a slice of cake with a cherry on top pretends it was never touched (the fork beside it is still clean).

The image is drawn procedurally, pixel by pixel, in pure Python — no image files, no external libraries, no network.

## How to run

```bash
python3 main.py
```

This writes the 800×800 picture to `/output/entry.png`. It is fully deterministic: two runs produce byte-identical output.

## How it works

`main.py` (pure Python stdlib only: `math`, `os`, `struct`, `zlib`) builds the scene on a small raster canvas — fridge walls and shelves, warm bulb glow against the dark, the poker table as the focal point, the pickle players, the milk-carton guard, the cake, the wall clock showing 3:00 — then applies a warm-light + vignette pass and encodes the PNG by hand (zlib + CRC, one filter byte per scanline).
