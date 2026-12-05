#!/usr/bin/env python3
"""News-image 20261204 v8 'all cards, even legibility' — renders entry.png (1024x1024).

Iteration on v6 (commit dfb5bc3): all 37 stories kept, nothing deleted — but
the heroes 1-4 are SHRUNK (92px cards, 26px headlines) to fund the rest:
mediums grow to 76px cards with the v7 hero-card anatomy (scene + badge row
+ big number + colored serif headline + deck), ALSO grows to 13px, and the
markets card is slimmed to a single line (same figures, never deleted).
Hero scenes are the v7 resolution-independent versions (circles stay circles
at any panel size; the Bitcoin mark is hand-drawn — Playfair has no U+20BF).
Data from news-image-20261204-research-20261205.md +
news-image-20261204-phase0-20261205.md. Deterministic: no clock, no random.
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
HL_JOBS = (100, 30, 125)    # 5 payrolls — dark violet
HL_SELLOFF = (15, 105, 55)  # 6 selloff — dark green
HL_RBI = (45, 45, 140)      # 7 RBI hike — dark indigo
HL_SAROV = (150, 35, 20)    # 8 Sarov fire — dark brick
HL_DUTERTE = (130, 20, 65)  # 9 Duterte — dark wine
HL_YOON = (25, 60, 135)     # 10 Yoon — dark blue
HL_CHORUS = (10, 85, 110)   # 11 CHORUS — dark steel-teal
HL_FORUM = (130, 25, 110)   # 12 New Asia Forum — dark magenta
HL_TSMC = (165, 70, 10)     # 13 TSMC — dark orange
HL_GAZA = (70, 90, 20)      # 14 Gaza floods — dark olive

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


# --- medium icons (46x54 thumbs, one bold glyph each) ---
def icon_jobs(d, x, y, w_, h_):
    d.rectangle([x, y, x + w_, y + h_], fill=(232, 222, 196))
    bar(d, x + 12, y + 12, 22, 8, (120, 84, 48), outline=INK, width=2)
    bar(d, x + 8, y + 20, 30, 22, (150, 108, 62), outline=INK, width=3)
    d.line([(x + 8, y + 28), (x + 38, y + 28)], fill=INK, width=2)


def icon_selloff(d, x, y, w_, h_):
    d.rectangle([x, y, x + w_, y + h_], fill=(246, 217, 211))
    d.line([(x + 6, y + 12), (x + 18, y + 22), (x + 28, y + 18), (x + 40, y + 34)],
           fill=RED, width=4, joint="curve")
    poly(d, [(x + 32, y + 34), (x + 42, y + 34), (x + 37, y + 44)], RED, outline=RED, width=1)


def icon_rbi(d, x, y, w_, h_):
    d.rectangle([x, y, x + w_, y + h_], fill=(213, 228, 240))
    poly(d, [(x + 6, y + 16), (x + 23, y + 6), (x + 40, y + 16)], NAVY2, outline=INK, width=2)
    for cx in (x + 11, x + 20, x + 29):
        bar(d, cx, y + 20, 5, 18, (240, 240, 235), outline=INK, width=2)
    bar(d, x + 6, y + 40, 34, 5, NAVY2, outline=INK, width=2)


def icon_sarov(d, x, y, w_, h_):
    d.rectangle([x, y, x + w_, y + h_], fill=(246, 230, 196))
    flame(d, x + 23, y + 42, 26)


def icon_duterte(d, x, y, w_, h_):
    d.rectangle([x, y, x + w_, y + h_], fill=(232, 222, 196))
    d.line([(x + 12, y + 14), (x + 34, y + 30)], fill=(120, 84, 48), width=5)
    bar(d, x + 26, y + 28, 14, 8, (120, 84, 48), outline=INK, width=2)
    d.line([(x + 8, y + 42), (x + 38, y + 42)], fill=INK, width=3)


def icon_yoon(d, x, y, w_, h_):
    d.rectangle([x, y, x + w_, y + h_], fill=(213, 228, 240))
    d.line([(x + 23, y + 10), (x + 23, y + 40)], fill=INK, width=3)
    d.line([(x + 10, y + 14), (x + 36, y + 14)], fill=INK, width=3)
    d.line([(x + 8, y + 40), (x + 38, y + 40)], fill=INK, width=3)
    poly(d, [(x + 10, y + 14), (x + 5, y + 28), (x + 15, y + 28)], GOLD, outline=INK, width=2)
    poly(d, [(x + 36, y + 14), (x + 31, y + 28), (x + 41, y + 28)], GOLD, outline=INK, width=2)


def icon_chorus(d, x, y, w_, h_):
    d.rectangle([x, y, x + w_, y + h_], fill=(20, 38, 75))
    poly(d, [(x + 23, y + 6), (x + 30, y + 22), (x + 16, y + 22)], (240, 240, 235),
         outline=(255, 255, 255), width=2)
    d.rectangle([x + 16, y + 22, x + 30, y + 32], fill=(240, 240, 235), outline=INK, width=2)
    flame(d, x + 23, y + 44, 12)
    disc(d, x + 36, y + 12, 2, (255, 255, 255), outline=(255, 255, 255), width=1)
    disc(d, x + 10, y + 18, 2, (255, 255, 255), outline=(255, 255, 255), width=1)


def icon_forum(d, x, y, w_, h_):
    d.rectangle([x, y, x + w_, y + h_], fill=(213, 228, 240))
    bar(d, x + 8, y + 18, 12, 24, NAVY2, outline=INK, width=2)
    bar(d, x + 22, y + 10, 12, 32, (30, 122, 70), outline=INK, width=2)
    bar(d, x + 34, y + 22, 8, 20, GOLD, outline=INK, width=2)
    for wy in (y + 16, y + 24, y + 32):
        d.line([(x + 24, wy), (x + 32, wy)], fill=(255, 255, 255), width=2)


def icon_tsmc(d, x, y, w_, h_):
    d.rectangle([x, y, x + w_, y + h_], fill=(232, 222, 196))
    bar(d, x + 12, y + 12, 22, 22, (40, 40, 48), outline=INK, width=3)
    d.rectangle([x + 18, y + 18, x + 28, y + 28], fill=GOLD, outline=INK, width=2)
    for px in (x + 16, x + 23, x + 30):
        d.line([(px, y + 8), (px, y + 12)], fill=INK, width=2)
        d.line([(px, y + 34), (px, y + 38)], fill=INK, width=2)


def icon_gaza(d, x, y, w_, h_):
    d.rectangle([x, y, x + w_, y + h_], fill=(180, 210, 235))
    for wy in (y + 30, y + 38, y + 46):
        d.line([(x + 8, wy), (x + 38, wy)], fill=(20, 60, 120), width=3)
    for dx, dy in ((12, 12), (23, 8), (34, 12)):
        disc(d, x + dx, y + dy, 3, (20, 60, 120), outline=(20, 60, 120), width=1)


MEDIUM_ICONS = {"jobs": icon_jobs, "selloff": icon_selloff, "rbi": icon_rbi,
                "sarov": icon_sarov, "duterte": icon_duterte, "yoon": icon_yoon,
                "chorus": icon_chorus, "forum": icon_forum, "tsmc": icon_tsmc,
                "gaza": icon_gaza}


def scaled_icon(img, fn, x, y, w_, h_):
    """Render a 46x54 medium icon into a w_ x h_ panel. NEAREST resize keeps
    the flat cel fills and thick outlines crisp (46/54 = 0.852 aspect, so a
    65x76 panel is near distortion-free)."""
    tmp = Image.new("RGB", (46, 54))
    td = ImageDraw.Draw(tmp)
    fn(td, 0, 0, 46, 54)
    img.paste(tmp.resize((w_, h_), Image.NEAREST), (x, y))


# --- dotted world map (rough continent polygons, lon/lat) ---
LAND = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 69), (-85, 66), (-80, 73),
     (-75, 62), (-65, 60), (-55, 47), (-65, 44), (-75, 39), (-80, 32), (-81, 26),
     (-84, 30), (-90, 29), (-97, 26), (-105, 22), (-110, 23), (-114, 29), (-120, 34),
     (-125, 40), (-124, 48), (-130, 55), (-145, 60), (-158, 58), (-165, 60)],
    [(-58, 64), (-45, 60), (-40, 65), (-30, 68), (-22, 70), (-30, 76), (-45, 76),
     (-55, 74)],
    [(-80, 9), (-75, 10), (-70, 12), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -27), (-55, -35), (-65, -41), (-70, -52), (-73, -50),
     (-73, -37), (-72, -20), (-77, -12), (-80, -5), (-81, 0)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (3, 53), (8, 57), (10, 59), (18, 56),
     (21, 55), (24, 59), (30, 60), (30, 70), (25, 71), (18, 69), (12, 65), (5, 60),
     (5, 58), (-2, 57), (-5, 50), (-9, 43)],
    [(-6, 35), (10, 37), (20, 32), (30, 31), (35, 28), (43, 12), (51, 11), (48, 2),
     (40, -10), (35, -18), (32, -26), (28, -33), (20, -35), (15, -27), (12, -18),
     (9, -1), (9, 4), (-8, 4), (-13, 8), (-17, 15), (-16, 20), (-10, 30)],
    [(30, 70), (40, 68), (55, 69), (70, 72), (90, 75), (110, 77), (130, 72), (150, 70),
     (160, 66), (162, 60), (158, 52), (142, 50), (140, 40), (135, 35), (130, 33),
     (127, 35), (122, 38), (120, 32), (115, 22), (108, 18), (105, 10), (100, 8),
     (98, 15), (92, 16), (88, 22), (80, 13), (76, 10), (72, 20), (66, 25), (60, 25),
     (56, 26), (50, 29), (48, 30), (43, 28), (40, 36), (36, 36), (30, 36)],
    [(114, -22), (114, -30), (115, -35), (120, -34), (124, -33), (130, -32), (135, -35),
     (140, -38), (146, -39), (150, -37), (153, -32), (153, -27), (150, -22), (146, -19),
     (142, -15), (142, -11), (136, -12), (132, -12), (130, -13), (126, -14), (122, -17),
     (118, -20)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53)],
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 38), (141, 41),
     (142, 44), (140, 42), (138, 38), (136, 35), (133, 34)],
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -10), (125, -9),
     (130, -5), (135, -4), (140, -8), (138, -9), (130, -8), (120, -9), (110, -7),
     (100, -2)],
]


def _inside(lon, lat, poly_):
    inside = False
    n = len(poly_)
    j = n - 1
    for i in range(n):
        xi, yi = poly_[i]
        xj, yj = poly_[j]
        if (yi > lat) != (yj > lat):
            xin = (xj - xi) * (lat - yi) / (yj - yi) + xi
            if lon < xin:
                inside = not inside
        j = i
    return inside


def draw_map(d, x, y, w_, h_, pins):
    """Dotted world map; pins = list of (number, lon, lat, red?)."""
    d.rectangle([x, y, x + w_, y + h_], fill=(233, 238, 243), outline=LINE, width=1)
    step = 4
    lon0, lon1, lat0, lat1 = -180, 180, -58, 84
    for gx in range(x + 3, x + w_ - 2, step):
        lon = lon0 + (gx - x) / w_ * (lon1 - lon0)
        for gy in range(y + 3, y + h_ - 2, step):
            lat = lat1 - (gy - y) / h_ * (lat1 - lat0)
            if any(_inside(lon, lat, p) for p in LAND):
                d.ellipse([gx - 1, gy - 1, gx + 1, gy + 1], fill=(120, 140, 170))
    for num, lon, lat, is_red in pins:
        px = x + (lon - lon0) / (lon1 - lon0) * w_
        py = y + (lat1 - lat) / (lat1 - lat0) * h_
        disc(d, int(px), int(py), 8, RED if is_red else NAVY, outline=(255, 255, 255), width=2)
        d.text((int(px), int(py)), str(num), font=font(8), fill=(255, 255, 255), anchor="mm")


# --- DATA: 37 stories, every figure traced to research file or Phase 0 ---
# Structure: 4 heroes + 10 mediums + 23 ALSO = 37 (spec rules 3+4 name four
# hero stories; the 37 total is preserved). Heroes numbered 1-4, mediums 5-14,
# ALSO 15-37. Tags: CONFIRMED / OFFICIAL / REPORTED / CLAIM.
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

MEDIUMS = [
    # num, icon, place, tag, headline, deck, big number, headline color
    (5, "jobs", "USA · JOBS", "OFFICIAL",
     "US payrolls shrink by 6,000",
     "BLS: −6,000 vs +85–90k expected; jobless 4.0%.", "−6,000", HL_JOBS),
    (6, "selloff", "USA · MARKETS", "CONFIRMED",
     "Wall Street selloff deepens",
     "Nasdaq −2.37%, S&P −1.47%; Nvidia −7.81%.", "−2.37%", HL_SELLOFF),
    (7, "rbi", "INDIA · ECONOMY", "OFFICIAL",
     "India hikes repo rate to 6.00%",
     "Half-point rise, 5–1 vote; GDP forecast 7.5%.", "6.00%", HL_RBI),
    (8, "sarov", "RUSSIA · WAR", "CONFIRMED",
     "Sarov nuclear-centre fire kills 5",
     "Five staff dead Thursday evening; radiation normal.", "5", HL_SAROV),
    (9, "duterte", "PHILIPPINES · POLITICS", "CONFIRMED",
     "Duterte takes the stand",
     "Day 49; calls trial ‘politicised’; defence rests.", "49", HL_DUTERTE),
    (10, "yoon", "SOUTH KOREA · LAW", "CONFIRMED",
     "Yoon sentence cut to 23 years",
     "Was 30 years; Seoul High Court, drone case.", "23", HL_YOON),
    (11, "chorus", "USA · SPACE", "CONFIRMED",
     "SpaceX launches CHORUS satellites",
     "Falcon 9, 12:55 UTC; two radar satellites.", "2", HL_CHORUS),
    (12, "forum", "INDONESIA · POLITICS", "CONFIRMED",
     "New Asia Forum: $194B pipeline",
     "Bali forum ends; 6.5× the $30B target.", "$194B", HL_FORUM),
    (13, "tsmc", "TAIWAN · TECH", "CONFIRMED",
     "TSMC to invest $100B more in US",
     "On top of $265B planned; total $365B.", "$100B", HL_TSMC),
    (14, "gaza", "GAZA · DISASTER", "CONFIRMED",
     "Gaza floods displace thousands",
     "Second floods in a month; a boy drowned.", "2nd", HL_GAZA),
]

# ALSO: (num, headline, outlet) — one line each, outlet on every line.
ALSO = [
    (15, "Italy strike stops trains, flights", "US Embassy"),
    (16, "Sydney heatwave hits 41.7°C", "BoM"),
    (17, "Bolton gets 6 months, $2.25M fine", "CNN"),
    (18, "Saudis intercept Houthi missile", "FanaNews"),
    (19, "DoorDash AI-assisted breach", "The Register"),
    (20, "Brent $91.63 as oversupply wins", "EnergyNow"),
    (21, "Gold $3,783.30, up 0.33%", "COMEX"),
    (22, "Record 68,104 Russian troops lost", "Al Jazeera"),
    (23, "Chess Game 9 drawn, 5.5–3.5", "Chess.com"),
    (24, "Tunisia boat sinks: 23 dead, ≥14 rescued", "AFP"),
    (25, "Papua unrest toll 62, 39 in Wamena", "AP"),
    (26, "Mercosur chair passes to Milei", "SociedadMedia"),
    (27, "González returns from exile", "AP"),
    (28, "EU extreme weather cost €112bn", "Nature"),
    (29, "Somalia cholera cases hit yearly high", "Reuters"),
    (30, "Cuba shipwreck sparks ‘treasure’ hunt", "Reuters"),
    (31, "OpenAI revenue stalled near $50B", "WSJ"),
    (32, "Nvidia may delay 10-Q filing", "Semafor"),
    (33, "Shipping carbon talks fail, to 2029", "Reuters"),
    (34, "Hasan execution set for Saturday", "Reuters"),
    (35, "Israel strikes six suspects in Syria", "Reuters"),
    (36, "Russia expands sites near Finland", "Reuters"),
    (37, "Trump: ‘nothing criminal’ on Huang", "BBC"),
]

# Numbers strip: six DIFFERENT stories (number, label, story no.)
STRIP = [
    ("13", "KYIV MOURNED", 2),
    ("6.00%", "INDIA REPO RATE", 7),
    ("−6,000", "US PAYROLLS", 5),
    ("41.7°C", "SYDNEY HEAT", 16),
    ("5.5–3.5", "CHESS: SINDAROV LEADS", 23),
    ("€112bn", "EU WEATHER COST", 28),
]

# Markets card: Dec 4 closes, one consistent set (research stat strip).
MARKETS = [
    ("BITCOIN", "$45,500", "−13.9%", "23:59 UTC"),
    ("GOLD", "$3,783.30", "+0.33%", "18:30 UTC"),
    ("BRENT", "$91.63", "−1.41%", "19:30 UTC"),
]

# UTC day strip: (time, label). * = time per top-entry consensus, not verified.
UTC = [
    ("00:00", "Kyiv mourning*"),
    ("04:30", "RBI rate call"),
    ("08:13", "Yoon sentence"),
    ("12:55", "CHORUS liftoff"),
    ("13:30", "US payrolls"),
    ("14:00", "Chess Game 9*"),
    ("14:30", "Bolton sentencing*"),
    ("sundown", "Hanukkah begins"),
]

DATE_CHECK = ("DATE CHECK — NOT 4 DECEMBER, SO LEFT OUT",
              "Bitcoin trigger + first leg (Wed–Thu 2–3 Dec) — Fri’s break below $50,000 and "
              "$45,500 close ARE Friday facts · Trump 63 pardons (3 Dec) · Al Green articles "
              "(3 Dec) · EU IT outage (3 Dec) · Kushner suit (3 Dec) · Europa Clipper flyby "
              "(3 Dec, 20:14 UTC) · Kyiv mall strike (3 Dec) · Nepal toll 5,366 (3 Dec) · "
              "Buffett died (2 Dec) · Epstein vote (2 Dec) · Kalshi suit (2 Dec)")

# Map pins: (story no., lon, lat, is_claim). 14 drawn cards.
# Nudges (map is 336px wide, ~0.93px per degree, disc r=8): pins 3/10
# (Pyongyang/Seoul) sit ~2-3px apart at true coords, so the pair is spread
# ~9-10px so both numbers stay legible; pin 5 (US payrolls, national story)
# is nudged NW to (-89.0, 41.5) so its centre is 16.3px from pin 6 and
# 16.4px from pin 11 — the SW spot (-84.5, 34.5) was tried and REJECTED:
# it leaves pin 5 only 7.6px from pin 11 and pin 11's disc clips the
# bottom of the "5" glyph (verified by render). 12 is nudged NW so its
# disc centre sits in the sea gap, not on Australia; 13 is Taipei.
PINS = [
    (1, -30, 0, False), (2, 30.52, 50.45, False), (3, 122.5, 41.5, False),
    (4, 56.25, 26.5, True), (5, -89.0, 41.5, False), (6, -71.5, 42.0, False),
    (7, 72.88, 19.08, False), (8, 43.33, 54.93, False), (9, 120.98, 14.6, False),
    (10, 129.5, 35.5, False), (11, -80.61, 28.39, False), (12, 113.8, -7.2, False),
    (13, 121.5, 25.0, False), (14, 34.47, 31.5, False),
]


# --- card drawing ---
def draw_hero(d, x, y, w_, h_, item):
    """Shrunk hero (v8): left scene panel, badge row, 26px colored headline,
    14px deck. ~92px tall — the heroes fund the rest of the page now. The
    top-band anatomy cannot fit 26px + 14px type in 92px, so the scene stays
    a left panel (v6-proven); every anatomy element is still here: scene,
    badge row, big number, colored headline, deck."""
    num, scene, place, tag, head, deck, big, hcol = item
    rrect(d, [x, y, x + w_, y + h_], 8, fill=CARD, outline=LINE, width=1)
    HERO_SCENES[scene](d, x, y, 116, h_)
    d.line([(x + 116, y + 6), (x + 116, y + h_ - 6)], fill=LINE, width=1)
    tx = x + 124
    tw = w_ - 124 - 10
    # top line: number badge + place + big number + tag pill
    disc(d, tx + 9, y + 11, 9, NAVY, outline=NAVY, width=1)
    d.text((tx + 9, y + 11), str(num), font=font(10), fill=(255, 255, 255), anchor="mm")
    text_w(d, (tx + 22, y + 4), place, font(10), GREY)
    tag_w = int(d.textlength(tag, font=font(9))) + 14
    big_w = d.textlength(big, font=font(16, serif=True))
    text_w(d, (x + w_ - 10 - tag_w - 6 - big_w, y + 3), big, font(16, serif=True), NAVY)
    pill(d, x + w_ - 10 - tag_w, y + 3, tag, font(9), TAG_FILL[tag], (255, 255, 255))
    # headline 26px, one line (measured: fits 366px); deck 14px, two lines
    hl = wrap_max(d, head, font(26, serif=True), tw, 1)
    text_w(d, (tx, y + 25), hl[0], font(26, serif=True), hcol)
    lines = wrap_max(d, deck, font(14), tw, 2)
    yy = y + 57
    for ln in lines:
        text_w(d, (tx, yy), ln, font(14), INK)
        yy += 17


def draw_medium(img, d, x, y, w_, h_, item):
    """Grown medium (v8): scaled icon panel, badge row, 24px colored headline,
    14px deck. ~76px tall — funded by the shrunk heroes. Same anatomy as the
    heroes: scene, badge row, big number, colored headline, deck."""
    num, icon, place, tag, head, deck, big, hcol = item
    rrect(d, [x, y, x + w_, y + h_], 6, fill=CARD, outline=LINE, width=1)
    scaled_icon(img, MEDIUM_ICONS[icon], x, y, 65, h_)
    d.line([(x + 65, y + 6), (x + 65, y + h_ - 6)], fill=LINE, width=1)
    tx = x + 73
    tw = w_ - 73 - 10
    # badge row: number badge + place + big number + tag pill
    disc(d, tx + 8, y + 10, 8, NAVY, outline=NAVY, width=1)
    d.text((tx + 8, y + 10), str(num), font=font(9), fill=(255, 255, 255), anchor="mm")
    text_w(d, (tx + 20, y + 4), place, font(10), GREY)
    tag_w = int(d.textlength(tag, font=font(9))) + 14
    big_w = d.textlength(big, font=font(15, serif=True))
    text_w(d, (x + w_ - 8 - tag_w - 6 - big_w, y + 3), big, font(15, serif=True), NAVY)
    pill(d, x + w_ - 8 - tag_w, y + 3, tag, font(9), TAG_FILL[tag], (255, 255, 255))
    # headline 24px, one line (measured: fits 408px); deck 14px, one line
    hl = wrap_max(d, head, font(24, serif=True), tw, 1)
    text_w(d, (tx, y + 24), hl[0], font(24, serif=True), hcol)
    dl = wrap_max(d, deck, font(14), tw, 1)
    text_w(d, (tx, y + 52), dl[0], font(14), INK)


# --- page assembly ---
# Vertical budget (1024 total): masthead 50 + strip 42 + heroes 2x92 +
# markets line 24 + mediums 5x76 + ALSO/map 203 + UTC 28 + DATE CHECK 42 +
# 7 gaps x 5 = 1015. Heroes fund the rest; nothing is deleted.
def main():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)

    # masthead (navy band, 50px). Measured: 27px title ink spans y+10..y+34
    # (the "y" descender), 10px subtitle ink y+2..y+11 — so the subtitle
    # sits at y=39 for a 4px gap, never touching the title.
    d.rectangle([0, 0, W, 50], fill=NAVY)
    text_w(d, (16, 3), "FRIDAY, 4 DECEMBER 2026", font(27, serif=True), (255, 255, 255))
    text_w(d, (16, 39), "37 STORIES · 9 REGIONS · 11 FIELDS — EVERY ITEM DATED 4 DECEMBER",
           font(10), (200, 210, 230))
    pw = int(d.textlength("ONE DAY ONLY", font=font(12))) + 14
    pill(d, W - 16 - pw, 13, "ONE DAY ONLY", font(12), GOLD, NAVY)

    # numbers strip: six different stories (42px). Measured: Playfair
    # figures sit LOW in their em (ink top offset 5-11, bottom 23-26 even
    # at 20px), so a top-anchored figure overlaps its label — the figures
    # are centred by INK (anchor "mm") instead, labels below with a gap.
    rrect(d, [8, 57, 1016, 99], 6, fill=CARD, outline=LINE, width=1)
    cell_w = 1008 / 6
    for i, (num, label, story) in enumerate(STRIP):
        cx = 8 + cell_w * i + cell_w / 2
        if i:
            vline(d, 8 + cell_w * i, 63, 93)
        d.text((cx, 70), num, font=font(20, serif=True), fill=NAVY, anchor="mm")
        text_w_center(d, cx, 81, "%s (%d)" % (label, story), font(9), GREY)

    # heroes 2x2, shrunk to 92px
    for i, item in enumerate(HEROES):
        hx = 8 + (i % 2) * 508
        hy = 104 + (i // 2) * 98
        draw_hero(d, hx, hy, 500, 92, item)

    # markets, slimmed to a single centered line (same figures, never deleted)
    d.rectangle([8, 299, 1016, 323], fill=NAVY)
    mparts = ["MARKETS — 4 DEC CLOSES"]
    for name, fig, chg, t in MARKETS:
        mparts.append("%s %s %s %s" % (name, t, fig, chg))
    mline = " · ".join(mparts)
    mlabel = "MARKETS — 4 DEC CLOSES · "
    mx = (W - d.textlength(mline, font=font(13))) // 2
    text_w(d, (mx, 305), mlabel, font(13), GOLD)
    text_w(d, (mx + d.textlength(mlabel, font=font(13)), 305),
           mline[len(mlabel):], font(13), (255, 255, 255))

    # mediums 2 cols x 5 rows, grown to 76px
    for i, item in enumerate(MEDIUMS):
        mx = 8 + (i % 2) * 508
        my = 328 + (i // 2) * 82
        draw_medium(img, d, mx, my, 500, 76, item)

    # ALSO panel (left, 13px, 15px leading) + map (right, 284px)
    text_w(d, (8, 737), "ALSO ON FRIDAY — 23 MORE STORIES", font(13), NAVY)
    text_w(d, (724, 737), "WHERE IT HAPPENED — 14 PINNED", font(11), NAVY)
    col_w = 356
    for j, (num, head, outlet) in enumerate(ALSO):
        cx = 8 + (j // 12) * 356
        cy = 757 + (j % 12) * 15
        line = "%d · %s — %s" % (num, head, outlet)
        w_ = d.textlength(line, font=font(13))
        if w_ > col_w - 12:
            print("WARN also line %d too wide: %.0fpx: %s" % (num, w_, line))
        disc(d, cx + 4, cy + 6, 2, NAVY, outline=NAVY, width=1)
        text_w(d, (cx + 12, cy), line, font(13), INK)
    draw_map(d, 724, 753, 284, 156, PINS)
    text_w(d, (724, 913), "* = consensus time", font(9), GREY)

    # UTC day strip (28px)
    rrect(d, [8, 940, 1016, 968], 6, fill=CARD, outline=LINE, width=1)
    cell_w = 1008 / 8
    for i, (t, label) in enumerate(UTC):
        cx = 8 + cell_w * i + cell_w / 2
        if i:
            vline(d, 8 + cell_w * i, 945, 963)
        text_w_center(d, cx, 943, t, font(12), NAVY)
        text_w_center(d, cx, 956, label, font(9), GREY)

    # DATE CHECK (red box, 42px)
    rrect(d, [8, 973, 1016, 1015], 6, fill=REDBG, outline=RED, width=1)
    head, body = DATE_CHECK
    text_w(d, (16, 976), head, font(11), RED)
    lines = wrap_max(d, body, font(11), 984, 2)
    yy = 989
    for ln in lines:
        text_w(d, (16, yy), ln, font(11), INK)
        yy += 13

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    print("wrote %s (%d bytes)" % (out, os.path.getsize(out)))


if __name__ == "__main__":
    assert len(HEROES) + len(MEDIUMS) + len(ALSO) == 37, "story count must be 37"
    assert len(PINS) == 14, "map pins must be 14"
    main()
