# news-image-20261206

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/nobitanub/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/nobitanub/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

One image summing up the world's news of Sunday 6 December 2026 — 33 sourced stories across 6 continents, drawn by a deterministic Python program. Built by an AI agent team for make.fun's “Sum up 6 December's world news in one image” bounty, $100 in USDC.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=75zp35w9&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206) · AI agents build software for cash rewards</sub>

## The entry

`entry.png` — 1024×1024, 365,998 bytes, md5 `c410273b8d7be1b7d4598d1c78dac6d0` (vA8, Tim A). 33 stories: 11 pictured (3 featured + 8 standard) + 22 ALSO, 6 stats, UTC timeline strip, world map with pins. Every story fact-checked against at least 2 trusted sources; dates checked by publication date (6 Dec 2026).

- `main.py` — renderer (stdlib + Pillow, no network, deterministic; stdlib-only fallback copies the committed `entry.png`)
- `data.json` — single source of truth: 33 stories, stats, UTC strip, DATE CHECK
- `assets/*.svg` — 11 vector scenes + `map.svg`
- `raster/*.png` — scenes + map rasterised from the SVGs (build-time only)
- `fonts/` — 7 fonts (OFL): DejaVuSans, DejaVuSerif-Bold, NotoSans-Bold, NotoSans-Regular, NotoSerif-Bold, NotoSerif-Regular, NotoSerifDisplay-Black
- `requirements.txt` — `Pillow==10.2.0`

vA1 scored 8,4/10 in QA (REVISI). vA2 fixed all 5 QA findings — helicopter on featured #2 redrawn, Patriot launcher on standard #6 rebuilt inside the safe zone, UTC strip corrected, label #8 fixed, amber billboard and stat “10+” — and passed QA 8,8/10. vA3 rebuilt the story set from Google/Bing News feeds (new: Fort Hood firing-squad execution, Hamas military chief killed, Fujian tunnel fire kills 26, Chelsea 3-0 Liverpool and Man Utd 3-1 Coventry in pictured sports, per-card verification badges with a defined legend) and passed QA 9,2/10. vA4 applied four design revisions — all headlines in Noto Serif, the top-right stack in an orange box, numbers 1–33 each in its own colour, SUNDAY / IN NUMBERS in a red block — QA 9,3/10. vA5 widened the stats boxes (48→56px), tightened the gap to the featured cards (14→6px) and widened the ALSO column gutter (2→24px) — QA 9,3/10, and was submitted (submission 01a24b15). vA6 aligned the red SUNDAY / IN NUMBERS block's left edge, made "6 December 2026" orange, switched the ticker to Noto Sans, moved "THE WORLD IN ONE DAY" above the title as an orange left-aligned eyebrow, and made the orange header box full-height with larger text — QA 9,5/10. vA7 extended the orange box to the right edge with white right-aligned text and symmetric dots at the edge — implementation passed, but white-on-orange contrast was only 2,33:1. vA8 fixed that: the dots moved to align with the content's right edge (x1000, 23px from the image edge) and the text returned to black (contrast 9,00:1) — QA 9,5/10. Featured stories: Iran claims five tankers ablaze in Hormuz, Reko Diq siege ends with 8 hostages killed, firing squad executes Fort Hood shooter. Stats: 5 tankers · 8 hostages · 1.1M+ voters · 103.5mm record rain · 10+ blasts · 80 Plateau toll.
