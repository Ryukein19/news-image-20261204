#!/usr/bin/env python3
"""News-image 20261204 v7 '4 heroes only' — renders entry.png (1024x1024).

Iteration on v6 (commit dfb5bc3): the page takes ONLY cards 1-4 (the four
heroes) at maximum legibility — slim masthead, 4-number strip, 2x2 hero grid
with big scenes and big type (headlines ~40px, decks ~20px), optional one-line
DATE CHECK footer. Mediums, ALSO, map, UTC strip and the markets card are
dropped: they reference stories no longer on the page. Headline colors stay
v6's (one distinct dark saturated hue per hero). Hero scenes are rewritten
resolution-independent (native design 116x124, scaled to any panel). Data from
news-image-20261204-research-20261205.md + news-image-20261204-phase0-20261205.md.
Deterministic: no clock, no random.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "fonts")

# --- palette ---
CREAM = (246, 241, 229)
NAVY = (20, 38, 75)
NAVY2 = (30, 58, 107)
INK = (24, 24, 22)
GREY = (74, 74, 68)
LINE = (216, 210, 192)
CARD = (255, 255, 255)
RED = (179, 39, 30)
REDBG = (246, 217, 211)
GOLD = (217, 164, 65)
GOLD_BG = (246, 230, 196)
GREEN = (30, 122, 70)
BLUE = (31, 78, 156)
AMBER = (183, 121, 31)
SKY = (213, 228, 240)
SAND = (238, 226, 199)

TAG_FILL = {"CONFIRMED": GREEN, "OFFICIAL": BLUE, "REPORTED": AMBER, "CLAIM": RED}

# --- headline colors (v6: one distinct dark saturated hue per story) ---
# All dark-on-cream only; every color is dark enough to read at 300px
# (worst case ~6:1 contrast on the white card). Neighbouring headlines
# always differ in hue so the page reads as colorful at a glance.
HL_BTC = (148, 18, 32)      # 1 Bitcoin crash — deep crimson
HL_KYIV = (24, 58, 132)     # 2 Kyiv mourning — deep blue
HL_KIM = (0, 96, 96)        # 3 Kim train — dark teal
HL_HORMUZ = (146, 66, 8)    # 4 Hormuz mines — dark rust

_font_cache = {}


def font(size, serif=False):
    key = (size, serif)
    if key not in _font_cache:
        path = os.path.join(FONTS, "PlayfairDisplay.ttf" if serif else "Inter.ttf")
        _font_cache[key] = ImageFont.truetype(path, size)
    return _font_cache[key]


def text_w(draw, xy, s, fnt, fill):
    draw.text(xy, s, font=fnt, fill=fill)


def text_w_center(draw, cx, y, s, fnt, fill):
    draw.text((cx, y), s, font=fnt, fill=fill, anchor="ma")


def wrap(draw, s, fnt, width):
    """Greedy word wrap; returns list of lines that fit width."""
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def wrap_max(draw, s, fnt, width, max_lines):
    """Wrap to at most max_lines; cut words with an ellipsis if it overflows."""
    lines = wrap(draw, s, fnt, width)
    if len(lines) <= max_lines:
        return lines
    out = lines[:max_lines]
    last = out[-1]
    while last and draw.textlength(last + " …", font=fnt) > width:
        last = last.rsplit(" ", 1)[0] if " " in last else last[:-1]
    out[-1] = (last + " …") if last else "…"
    return out


def rrect(draw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def pill(draw, x, y, s, fnt, bg, fg):
    """Tag pill; returns width used."""
    w_ = int(draw.textlength(s, font=fnt)) + 14
    h_ = fnt.size + 8
    rrect(draw, [x, y, x + w_, y + h_], radius=h_ // 2, fill=bg)
    draw.text((x + 7, y + 4), s, font=fnt, fill=fg)
    return w_


def hline(draw, x0, x1, y, fill=LINE, width=1):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def vline(draw, x, y0, y1, fill=LINE, width=1):
    draw.line([(x, y0), (x, y1)], fill=fill, width=width)


# --- scene primitives (animation-style: thick outlines, flat cel fills) ---
def disc(draw, cx, cy, r, fill, outline=INK, width=3):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=outline, width=width)


def poly(draw, pts, fill, outline=INK, width=3):
    draw.polygon(pts, fill=fill, outline=outline)
    draw.line(pts + [pts[0]], fill=outline, width=width, joint="curve")


def bar(draw, x, y, w_, h_, fill, outline=INK, width=3):
    draw.rectangle([x, y, x + w_, y + h_], fill=fill, outline=outline, width=width)


def flame(draw, cx, base, s, col=(240, 120, 30)):
    """A cartoon flame of height s sitting on base y."""
    pts = [(cx, base - s), (cx + s * 0.42, base - s * 0.45), (cx + s * 0.28, base - s * 0.2),
           (cx + s * 0.45, base), (cx - s * 0.45, base), (cx - s * 0.28, base - s * 0.2),
           (cx - s * 0.42, base - s * 0.45)]
    poly(draw, pts, col)
    disc(draw, cx, base - s * 0.28, int(s * 0.16), (255, 210, 60), outline=(255, 210, 60), width=1)


def outline_text(draw, xy, s, fnt, fill, stroke=(255, 255, 255), sw=3):
    draw.text(xy, s, font=fnt, fill=fill, stroke_width=sw, stroke_fill=stroke)


# --- hero scenes (resolution-independent, native design 116x124) ---
# Each scene scales its native 116x124 design into any (w_, h_) panel:
# u/v are the horizontal/vertical scale factors, s = min(u, v) scales radii,
# line widths and font sizes so circles stay circles.
def scene_btc(d, x, y, w_, h_):
    u, v = w_ / 116.0, h_ / 124.0
    s = min(u, v)
    X = lambda a: x + a * u
    Y = lambda b: y + b * v
    LW = lambda a: max(2, int(round(a * s)))
    d.rectangle([x, y, x + w_, y + h_], fill=(16, 28, 58))
    for bx, bh, col in [(14, 52, (46, 78, 128)), (34, 38, (64, 104, 160)),
                        (54, 62, (46, 78, 128)), (74, 30, (64, 104, 160))]:
        bar(d, X(bx), Y(124 - 18 - bh), 14 * u, bh * v, col,
            outline=(16, 28, 58), width=LW(2))
    disc(d, X(58), Y(52), 30 * s, GOLD, outline=(255, 255, 255), width=LW(3))
    # Playfair has no U+20BF glyph (renders a tofu box) — draw the Bitcoin
    # mark by hand: a serif B with two vertical strokes through it.
    bsize = max(8, int(34 * s))
    d.text((X(58), Y(52)), "B", font=font(bsize, serif=True), fill=NAVY, anchor="mm")
    bw = d.textlength("B", font=font(bsize, serif=True))
    sw = max(2, int(round(4 * s)))
    for dx in (-bw * 0.18, bw * 0.18):
        d.line([(X(58) + dx, Y(52) - bsize * 0.55),
                (X(58) + dx, Y(52) + bsize * 0.55)], fill=NAVY, width=sw)
    pts = [(X(a), Y(b)) for a, b in [(10, 30), (38, 46), (58, 38),
                                     (96, 66), (104, 58), (112, 68)]]
    d.line(pts, fill=RED, width=LW(5), joint="curve")
    poly(d, [(X(96), Y(66)), (X(112), Y(68)), (X(104), Y(82))], RED,
         outline=RED, width=1)


def scene_kyiv(d, x, y, w_, h_):
    u, v = w_ / 116.0, h_ / 124.0
    s = min(u, v)
    X = lambda a: x + a * u
    Y = lambda b: y + b * v
    LW = lambda a: max(2, int(round(a * s)))
    d.rectangle([x, y, x + w_, y + h_], fill=(38, 44, 92))
    disc(d, X(88), Y(26), 12 * s, (255, 214, 130), outline=(255, 214, 130), width=1)
    d.rectangle([x, Y(124 - 34), x + w_, y + h_], fill=(24, 30, 64))
    for cx in (26, 58, 90):
        bar(d, X(cx - 4), Y(124 - 62), 8 * u, 30 * v, (240, 235, 220),
            outline=INK, width=LW(2))
        flame(d, X(cx), Y(124 - 62), 16 * s)
    d.rectangle([X(8), Y(8), X(52), Y(22)], fill=(31, 78, 156), outline=INK, width=LW(2))
    d.rectangle([X(8), Y(22), X(52), Y(36)], fill=(255, 213, 0), outline=INK, width=LW(2))
    d.line([(X(52), Y(8)), (X(52), Y(124 - 34))], fill=INK, width=LW(3))


def scene_kim(d, x, y, w_, h_):
    u, v = w_ / 116.0, h_ / 124.0
    s = min(u, v)
    X = lambda a: x + a * u
    Y = lambda b: y + b * v
    LW = lambda a: max(2, int(round(a * s)))
    d.rectangle([x, y, x + w_, y + h_], fill=(248, 196, 120))
    disc(d, X(84), Y(28), 16 * s, (255, 120, 60), outline=(255, 120, 60), width=1)
    d.rectangle([x, Y(124 - 26), x + w_, y + h_], fill=(120, 90, 70))
    for lx in (12, 34, 56):
        d.line([(X(lx), Y(44)), (X(lx + 26), Y(44))], fill=(255, 255, 255), width=LW(3))
    bar(d, X(12), Y(52), 92 * u, 34 * v, (30, 60, 110), outline=INK, width=LW(3))
    for wx in (22, 44, 66, 86):
        d.rectangle([X(wx), Y(60), X(wx + 12), Y(72)], fill=(180, 220, 245),
                    outline=INK, width=LW(2))
    disc(d, X(28), Y(92), 6 * s, INK, outline=INK, width=1)
    disc(d, X(88), Y(92), 6 * s, INK, outline=INK, width=1)
    d.line([(X(8), Y(98)), (X(108), Y(98))], fill=INK, width=LW(3))


def scene_hormuz(d, x, y, w_, h_):
    u, v = w_ / 116.0, h_ / 124.0
    s = min(u, v)
    X = lambda a: x + a * u
    Y = lambda b: y + b * v
    LW = lambda a: max(2, int(round(a * s)))
    d.rectangle([x, y, x + w_, y + h_], fill=(14, 90, 130))
    for wy in (124 - 30, 124 - 18):
        d.line([(x, Y(wy)), (x + w_, Y(wy))], fill=(120, 190, 220), width=LW(3))
    bar(d, X(12), Y(58), 88 * u, 26 * v, (40, 40, 48), outline=INK, width=LW(3))
    bar(d, X(20), Y(44), 22 * u, 14 * v, (200, 60, 40), outline=INK, width=LW(2))
    bar(d, X(48), Y(40), 18 * u, 18 * v, (220, 220, 210), outline=INK, width=LW(2))
    bar(d, X(72), Y(48), 20 * u, 10 * v, (217, 164, 65), outline=INK, width=LW(2))
    disc(d, X(92), Y(30), 9 * s, (60, 60, 70), outline=INK, width=LW(2))
    import math
    for ang in range(0, 360, 45):
        a = math.radians(ang)
        d.line([(X(92) + 9 * s * math.cos(a), Y(30) + 9 * s * math.sin(a)),
                (X(92) + 15 * s * math.cos(a), Y(30) + 15 * s * math.sin(a))],
               fill=INK, width=LW(2))
    flame(d, X(30), Y(44), 18 * s)


HERO_SCENES = {"btc": scene_btc, "kyiv": scene_kyiv, "kim": scene_kim, "hormuz": scene_hormuz}




# --- DATA: 4 heroes only (v7), every figure traced to research file or Phase 0 ---
# Heroes numbered 1-4. Tags: CONFIRMED / OFFICIAL / CLAIM.
HEROES = [
    # num, scene, place, tag, headline, deck, big number, headline color
    (1, "btc", "GLOBAL · CRYPTO", "CONFIRMED",
     "Bitcoin crashes below $50,000",
     "First break under $50,000 since Aug 2024. Closed $45,500, down 13.9%; $1.12B liquidated.",
     "$45,500", HL_BTC),
    (2, "kyiv", "KYIV · UKRAINE · WAR", "OFFICIAL",
     "Kyiv holds a day of mourning",
     "Flags at half-mast for 13 killed in Dec 2–3 strikes. New missiles hit again Friday evening.",
     "13", HL_KYIV),
    (3, "kim", "NORTH KOREA · DIPLOMACY", "OFFICIAL",
     "Kim rides home by dawn train",
     "Private train crossed home after Xi talks in Beijing. First China state visit in 44 years.",
     "44 yrs", HL_KIM),
    (4, "hormuz", "STRAIT OF HORMUZ · WAR", "CLAIM",
     "Iran says tankers hit sea mines",
     "IRGC claims three tankers hit mines since Thursday night. No ship named; not verified.",
     "3", HL_HORMUZ),
]

# Numbers strip: the four heroes' numbers only.
STRIP = [
    ("$45,500", "BITCOIN", 1),
    ("13", "KYIV MOURNED", 2),
    ("44 yrs", "KIM'S FIRST VISIT", 3),
    ("3", "HORMUZ TANKERS CLAIMED", 4),
]

# DATE CHECK footer (one line, 11px — measured 879px, fits the 984px width).
# Shortened wording keeps every fact; the full two-line version does not fit.
DATE_CHECK = ("DATE CHECK — NOT 4 DEC: Bitcoin trigger + first leg (2–3 Dec) · "
              "Trump 63 pardons (3 Dec) · Europa Clipper (3 Dec) · Kyiv mall "
              "(3 Dec) · Buffett (2 Dec) · Epstein (2 Dec)")


# --- card drawing ---
def draw_hero(d, x, y, w_, h_, item):
    """Big hero card (v7): scene band on top, badge row, large serif headline
    in the story color, full deck in large type. All type sized for the 300px
    read: headline 40px, deck 20px."""
    num, scene, place, tag, head, deck, big, hcol = item
    rrect(d, [x, y, x + w_, y + h_], 8, fill=CARD, outline=LINE, width=1)
    # scene band across the top (resolution-independent scenes)
    scene_h = 170
    HERO_SCENES[scene](d, x + 1, y + 1, w_ - 2, scene_h)
    d.line([(x + 1, y + scene_h + 1), (x + w_ - 1, y + scene_h + 1)], fill=LINE, width=1)
    tx = x + 16
    tw = w_ - 32
    ty = y + scene_h + 12
    # badge row: number badge + place + big number + tag pill
    disc(d, tx + 13, ty + 13, 13, NAVY, outline=NAVY, width=1)
    d.text((tx + 13, ty + 13), str(num), font=font(13), fill=(255, 255, 255), anchor="mm")
    text_w(d, (tx + 32, ty + 5), place, font(15), GREY)
    tag_w = int(d.textlength(tag, font=font(13))) + 18
    big_w = d.textlength(big, font=font(26, serif=True))
    text_w(d, (x + w_ - 16 - tag_w - 10 - big_w, ty + 2), big, font(26, serif=True), NAVY)
    pill(d, x + w_ - 16 - tag_w, ty, tag, font(13), TAG_FILL[tag], (255, 255, 255))
    # headline: 40px serif in the story color, up to 2 lines
    hl = wrap_max(d, head, font(40, serif=True), tw, 2)
    hy = ty + 36
    for ln in hl:
        text_w(d, (tx, hy), ln, font(40, serif=True), hcol)
        hy += 48
    # deck: 20px, up to 3 lines (never shrink type; shorten wording instead)
    lines = wrap_max(d, deck, font(20), tw, 3)
    dy = hy + 6
    for ln in lines:
        text_w(d, (tx, dy), ln, font(20), INK)
        dy += 25
    # source line
    text_w(d, (tx, y + h_ - 22), "4 DEC 2026 · ONE DAY ONLY", font(11), GREY)


# --- page assembly ---
def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # slim masthead (navy band)
    d.rectangle([0, 0, W, 58], fill=NAVY)
    text_w(d, (16, 6), "FRIDAY, 4 DECEMBER 2026", font(32, serif=True), (255, 255, 255))
    text_w(d, (16, 42), "4 STORIES · ONE DAY ONLY — EVERY ITEM DATED 4 DECEMBER",
           font(12), (200, 210, 230))
    pw = int(d.textlength("ONE DAY ONLY", font=font(13))) + 14
    pill(d, W - 16 - pw, 14, "ONE DAY ONLY", font(13), GOLD, NAVY)

    # numbers strip: the four heroes' numbers only
    rrect(d, [8, 66, 1016, 120], 6, fill=CARD, outline=LINE, width=1)
    cell_w = 1008 / 4
    for i, (num, label, story) in enumerate(STRIP):
        cx = 8 + cell_w * i + cell_w / 2
        if i:
            vline(d, 8 + cell_w * i, 74, 112)
        text_w_center(d, cx, 70, num, font(28, serif=True), NAVY)
        text_w_center(d, cx, 102, "%s (%d)" % (label, story), font(11), GREY)

    # four hero cards, 2x2 grid, filling the rest of the page
    for i, item in enumerate(HEROES):
        hx = 8 + (i % 2) * 508
        hy = 128 + (i // 2) * 428
        draw_hero(d, hx, hy, 500, 420, item)

    # DATE CHECK footer (one line, red box)
    rrect(d, [8, 984, 1016, 1016], 6, fill=REDBG, outline=RED, width=1)
    text_w(d, (20, 994), DATE_CHECK, font(11), RED)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote %s (%d bytes)" % (out, os.path.getsize(out)))


if __name__ == "__main__":
    assert len(HEROES) == 4, "v7 takes only the 4 hero cards"
    main()
