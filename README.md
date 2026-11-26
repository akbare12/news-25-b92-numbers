# The World in Numbers — 25 November 2026

[![news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/akbare12/news-25-b92-numbers/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/akbare12/news-25-b92-numbers/reward.svg)](https://make.fun/bounty/news-image-20261125)

One page, 1024x1024, summing up Wednesday 25 November 2026 in numbers:
**50 stories across 10 regions** — 3 heroes, 10 cards, 37 more in ALSO.
Counts: 3 + 10 + 37 = 50 stories; regions North America 13, East Asia 10,
Africa 6, Southeast Asia 6, Latin America 4, Europe 3, Oceania 3,
Middle East 2, South Asia 1, Global 2.

## Heroes

- **Trump hits 14 partners with new tariffs** — China 20%, EU 15%, after an
  8-month Section 301 probe. Duties could start in January.
- **Kospi crashes 6.16%** — Samsung -9.87%, SK Hynix -11.05%, as the AI
  sell-off spreads; foreigners sold 1.95 trillion won.
- **First foreign astronaut boards Tiangong** — Pakistan's Muhammad Zeeshan
  Ali, 40, docks aboard Shenzhou-24 after a 3.5-hour flight.

## Numbers strip

20% China tariff · -6.16% Kospi · -11.05% SK Hynix · 76 hostages freed in
Cartagena · 31 killed in the Cairo tanker fire · 9 dead in the Bogor gold mine.

## Trust marks

Every hero, card and ALSO item carries a certainty letter — **C** confirmed,
**R** reported, **CL** claim — explained in the HOW SURE legend. The DATE
CHECK box names what was left out because it happened on another day
(Huawei verdict 24 Nov, PIF Tower 24 Nov, Hormuz mines 23-24 Nov).

## How it is built

`gen.py` (Pillow, build time only) renders `entry.png`. Every scene is drawn
on its own layer exactly sized to its box, so no scene can bleed into a
neighbouring panel; number badges live in their own band or a measured pill
inside their card. `main.py` is standard-library only: it copies `entry.png`
into `MAKEFUN_OUTPUT_DIR`.

## Verify

```sh
python3 gen.py          # renders entry.png, fails on any text overflow
python3 main.py         # copies entry.png to out/entry.png
```
