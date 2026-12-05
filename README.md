# News-image 20261204 — Friday 4 December 2026 in one image

Entry for the MakeFun competition `news-image-20261204`: sum up
Friday 4 December 2026's world news in a single 1024x1024 image.

v7 "4 heroes only": the page takes ONLY cards 1–4 — Bitcoin crashes
below $50,000 (closes $45,500, -13.9%), Kyiv holds a day of mourning
(13 killed), Kim rides home by dawn train (first China state visit in
44 years), and Iran's Hormuz tanker-mine claim (3 tankers, CLAIM, not
verified) — each as a large 2x2 hero card with a drawn animation-style
scene, a big number, a large colored serif headline (~40px) and the full
deck in large type (~20px), so every word reads at 300px. A slim masthead
("4 STORIES · ONE DAY ONLY"), a 4-number strip, and a one-line DATE CHECK
footer (Bitcoin trigger + first leg were 2–3 Dec; Trump pardons, Europa
Clipper, Kyiv mall, Buffett, Epstein vote — all Dec 2–3) complete the page.
Deliberate breadth-for-legibility trade: 4 stories, maximum readability.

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
page is checked against that file and the Phase 0 verification, and
repeated numbers are reconciled once (BTC $45,500 UTC-day close only;
Hormuz is a CLAIM, never stated as fact; Bitcoin's trigger + first
leg were Wed–Thu 2–3 Dec, Friday's break below $50,000 and the
$45,500 close are the Friday facts).

## License

MIT. Every scene is drawn in Python; no photos.
