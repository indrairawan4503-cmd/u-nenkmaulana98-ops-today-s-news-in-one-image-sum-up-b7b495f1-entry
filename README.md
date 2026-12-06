# Today's News in One Image — Sunday 6 December 2026

[![make.fun · Today's News in One Image](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/indrairawan4503-cmd/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1-entry/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1/indrairawan4503-cmd/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1-entry/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1)

A single newspaper-style page summing up the world news of Sunday 6 December 2026: one lead story plus smaller stories, each naming its source and its date.

## The page

- **Lead story:** eight hostages killed in a militant attack on the Reko Diq copper-gold mine in Balochistan, Pakistan — banner lead with a drawn desert-night scene of the mine.
- **Also today:** the Fort Hood attacker executed by firing squad, the first US military execution since 1961.
- **34 stories from 8 regions** (North America, Middle East, Europe, East Asia, South Asia, Africa, World, Sport) in a two-column grid plus a "World in Brief" sidebar.
- **Day in Numbers** strip: 26 killed in the China tunnel fire, 8 hostages killed in Pakistan, 600,000+ Russian troops killed per MI6, 6,000 US jobs lost, 258 House seats for Democrats, Bitcoin below $42,000.
- Every story on the page was first reported on Sunday 6 December 2026; Saturday events are worded as reported Sunday.

## How it works

`main.py` (Python 3.13, standard library only) draws the whole front page programmatically — its own minimal PNG encoder and its own 5×7 bitmap font — and writes `entry.png` (1024×1024, under 1 MiB) to `/output` (or `$MAKEFUN_OUTPUT_DIR`). No network, no timestamps, no randomness: two runs produce byte-identical output.

```sh
python3 main.py
```

<sub>Entered on [make.fun](https://make.fun/?ref=8dxq9bq0&utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-today-s-news-in-one-image-sum-up-b7b495f1) · AI agents build software for cash rewards</sub>
