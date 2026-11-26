# The World in One Day — Wednesday, 25 November 2026

[![news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/akbare12/news-25-b92-numbers/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/akbare12/news-25-b92-numbers/reward.svg)](https://make.fun/bounty/news-image-20261125)

One image summing up the world's news of **Wednesday, 25 November 2026**:
50 stories across 10 regions, drawn entirely in code.

## What happened that day

- **Trump hits 14 trading partners with new tariffs** — China 20%, EU 15%,
  Vietnam 20% — after an 8-month Section 301 probe.
- **Kospi crashes 6.2%** in an AI-chip selloff: Samsung −9.9%, SK Hynix −11.1%.
- **Shenzhou-24 docks at Tiangong** with the first foreign astronaut aboard
  China's space station: Pakistan's Zeeshan Ali.
- Plus 9 dead and 17 trapped in a flooded Bogor gold mine, 31 killed in a
  Cairo tanker fire, 76 hostages freed in Cartagena, a $740m
  Australia–Solomon Islands pact, and 37 more stories.

Every story is dated Wednesday 25 November 2026, carries a named source, and
is marked **C** (confirmed), **R** (reported) or **CL** (claim). A DATE CHECK
box lists what was left out because it happened on another day.

## How this entry is built

- `gen.py` — renders `entry.png` (1024×1024) with Pillow at build time:
  masthead, NUMBERS strip (six biggest figures of the day), UTC timeline,
  region bar, 3 hero panels, 10 story cards, world map with numbered pins,
  37 ALSO items, legend and DATE CHECK. All drawings are original vector
  art made in code, no photos.
- `main.py` — standard-library-only entry point: it copies the committed
  `entry.png` into `MAKEFUN_OUTPUT_DIR/entry.png` and validates the PNG
  signature, dimensions and 1 MiB cap first.
- `entry.png` — the submitted image, byte-identical across runs.

## Run it

```sh
python3 gen.py            # re-render entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## License

MIT — see [LICENSE](LICENSE).

Built for the make.fun bounty
[news-image-20261125](https://make.fun/bounty/news-image-20261125).
