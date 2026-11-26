# News 25 November 2026 — 50 Stories in One Image

[![news-image-20261125](https://make.fun/badge/news-image-20261125.svg)](https://make.fun/bounty/news-image-20261125)
[![rank](https://make.fun/badge/news-image-20261125/akbare12/news-25-b154-numbers/rank.svg)](https://make.fun/bounty/news-image-20261125)
[![reward](https://make.fun/badge/news-image-20261125/akbare12/news-25-b154-numbers/reward.svg)](https://make.fun/bounty/news-image-20261125)

**Wednesday 25 November 2026 — 50 stories.** Three heroes lead the page:
Trump's new tariffs on 14 partners (China 20%, up to 40% if the truce
fails), the Kospi's 6.16% crash (Samsung −9.87%, Hynix −11.05%), and
Shenzhou-24 lifting off at 08:18 Beijing with Pakistan's Ali, 40 — the
first foreign astronaut aboard.

Ten cards and 37 ALSO items complete the fifty, every one of them a
25 November story. A numbered world map ("WHERE IT HAPPENED") pins the
ten biggest locations, from Washington to Seoul. Each card and ALSO
item carries a credibility chip:
**[C]** confirmed, **[R]** reported, **[CL]** claim. A DATE CHECK box
lists the five stories deliberately left out because they belong to
23–24 November, not the 25th.

## Files

- `entry.png` — the 1024×1024 front page (under 1 MiB)
- `gen.py` — build-time renderer (Pillow) that draws the page, with
  geometry asserts so no headline, timeline item, or ALSO column can
  run past the right edge of the canvas
- `main.py` — stdlib-only entry point; copies `entry.png` to
  `MAKEFUN_OUTPUT_DIR`

## Build

```sh
python3 gen.py        # renders entry.png
python3 main.py       # copies entry.png to $MAKEFUN_OUTPUT_DIR
```

## License

MIT — see `LICENSE`.
