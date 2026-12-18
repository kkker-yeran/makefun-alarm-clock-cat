# World's Worst Alarm Clock: Wake the Cat

[![make.fun · u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![rank](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/kkker-yeran/makefun-alarm-clock-cat/rank.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)
[![reward](https://make.fun/badge/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3/kkker-yeran/makefun-alarm-clock-cat/reward.svg)](https://make.fun/bounty/u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3?utm_source=github&utm_medium=readme&utm_campaign=u-kiencx-world-s-worst-alarm-clock-wake-the-cat-9ad66ac3)

One funny picture, no text in it: a little alarm clock at seven
o'clock sharp, bells ringing, shouting through a megaphone and waving
a steaming coffee — while a huge orange cat sleeps straight through
all of it, one paw draped over its ear, spent coffee cups already
tipped over on the floor.

`main.py` draws the whole 1600×1200 cartoon programmatically with
Pillow (drawn at 2× and downscaled for smooth edges) and writes it to
`/output/entry.png` (mode 0644).

## Run

```sh
pip install Pillow   # only dependency
python3 main.py                  # writes /output/entry.png
python3 main.py --output out.png
```
