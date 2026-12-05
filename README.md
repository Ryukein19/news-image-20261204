# News-image 20261204 — Friday 4 December 2026 in one image

Entry for the MakeFun competition `news-image-20261204`: sum up
Friday 4 December 2026's world news in a single 1024x1024 image.

37 stories ranked hottest-first: Bitcoin crashes below $50,000
(closes ~$45,500, -13.9%), the US sheds 6,000 jobs in November, and
Wall Street sells off (Nasdaq -2.37%). v9 rebuilds the page in the
visual style of the competition's current #1 entry ("Hale
Resonator"): warm cream paper, huge dark-navy serif masthead date,
red "FRIDAY IN NUMBERS" strip, teal UTC timeline band, flat
illustration bands with embedded data visuals, dark-navy serif
headlines, red circular number badges, and status pills — grown to
42 stories (15 drawn + 27 ALSO): three heroes (Kyiv mourning 13,
Papua toll 62, Hormuz CLAIM 3) + 12 mediums, a world map with 14
story pins, and a DATE CHECK box listing the near-miss items that
are NOT Dec 4 (Trump pardons, Europa Clipper flyby, Kyiv mall
strike, Nepal toll, Buffett, Epstein vote — all Dec 2-3). Five
stories come from the research file's verified reserves (PNG /
Bougainville, Cislunar conference, Nigerian MPs audit Chinese
firms, Iraq floods, Kenya's first oil convoy). Legibility floor
kept from v8: hero headlines 30px, medium headlines 22px, ALSO
12px — all 15 headlines read word-for-word at 300px.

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
