# BUILD-LOG — news-image-20261206

## What was built

`main.py` (Python 3.13, standard library only) draws one 1024x1024 PNG
summing up the world news of Sunday 6 December 2026 and writes it to
`/output/entry.png` (via `MAKEFUN_OUTPUT_DIR` outside the sandbox). The
program is deterministic and offline at run time: all headlines and facts
are hardcoded from research done before the build, and the PNG is encoded
by hand with `zlib`/`struct`, so both runs write identical bytes.

Rendering is done from scratch in this session: a small RGB canvas class
(rectangles, lines, circles, polygon fills) plus a 5x7 bitmap font defined
in the file (A–Z, 0–9 and punctuation). No image library, no system font,
no copied image: every pixel is drawn by the program. No previous
news-image entry was read or reused; layout, scenes and story selection
were designed fresh for this day.

## Stories (researched via web search, all dated 6 December 2026)

1. **Lead — Strait of Hormuz (AP / AFP):** an F-16 fighter jet went down
   over the strait and its pilot was rescued; Iran reported explosions and
   fires aboard five oil tankers; a Saudi-led coalition said it downed a
   missile bound for Riyadh.
2. **United States (AFP / AP):** Nidal Hasan, convicted of killing 13
   people at Fort Hood in 2009, was executed by firing squad in Texas —
   the first US military firing-squad execution since WWII.
3. **China (AP):** a blaze in an expressway tunnel in eastern China killed
   26 people.
4. **Pakistan (AP):** gunmen attacked a mining camp; eight hostages died
   and officials said all the gunmen were killed.
5. **The Gambia (AP):** Gambians awaited election results as incumbent
   Adama Barrow sought a third presidential term.
6. **Markets (market data):** Bitcoin fell below $42,000, the first time
   in three years.

Layout: navy masthead naming the date, a lead panel with a drawn
jet-and-tanker scene, three illustrated story cards, and a bottom strip
with the election and markets stories. Every story names its source and
the date 6 December 2026 on the image.

## Verification

- Ran the program twice (`MAKEFUN_OUTPUT_DIR` to two separate dirs):
  outputs byte-identical.
- Output PNG: **1024 x 1024 pixels, 20,030 bytes** (gate caps: 1 MiB and
  1024x1024) — valid PNG, RGB, verified by re-reading with PIL.
- SHA-256 of `entry.png`:
  `d4488741b43a29c226b6d471d867ecfa9897e8656558e1f8d41132a62ee0f0bf`
- The rendered PNG was inspected visually in this session: all headlines,
  body text and source lines are legible, nothing is clipped or
  overlapping, and the image genuinely sums up the day (date, six stories
  across regions and fields). Two layout defects found on inspection
  (a wrapped headline overlapping body text; a source line running past a
  card edge) were fixed and the image re-inspected clean.

## Files

- `main.py` — the whole program (entrypoint).
- `LICENSE` — MIT, with an `SPDX-License-Identifier: MIT` line.
- `.makefun/owner.json` — wallet 4EhxVZfJc3nTtq9xVzqnboKZ1AFqzziaz1dcyBjLra75.
- `BUILD-LOG.md` — this file.
- No README.md (the parent adds it later).
