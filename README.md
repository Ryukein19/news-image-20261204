# News-image 20261204 — Friday 4 December 2026 in one image

Entry for the MakeFun competition `news-image-20261204`: sum up
Friday 4 December 2026's world news in a single 1024x1024 image.

37 stories ranked hottest-first: Bitcoin crashes below $50,000
(closes ~$45,500, -13.9%), the US sheds 6,000 jobs in November, and
Wall Street sells off (Nasdaq -2.37%). Four hero cards with drawn
scenes (Bitcoin, Kyiv mourning, Kim's dawn train, Hormuz CLAIM), ten
medium cards with story-specific visuals, a UTC day strip, a world map
with 14 story pins, Dec 4 market closes, an ALSO index of the remaining
23 stories, and a DATE CHECK box listing the near-miss items that are
NOT Dec 4 (Trump pardons, Europa Clipper flyby, Kyiv mall strike, Nepal
toll, Buffett, Epstein vote — all Dec 2-3).

## Build

`render.py` draws `entry.png` with PIL + the OFL fonts in `fonts/`
(Playfair Display, Inter). Deterministic: two runs write identical
bytes. `main.py` is a pure-stdlib copier (kit-starter pattern) that
copies `entry.png` to the output directory.

```sh
python3 render.py   # writes entry.png (1024x1024, <1 MiB)
```

All figures come from `news-image-20261204-research-20261205.md`
(the research file is kept out of this repo); every number on the
page is checked by the sweep in `render.py` against that file, and
repeated numbers are reconciled once (BTC $45,500 UTC-day close only,
gold Feb contract $3,783.30 only, Brent change vs $92.94 only,
jobs September final +3,000 only).

## License

MIT. Every scene is drawn in Python; no photos.
