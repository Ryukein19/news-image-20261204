#!/usr/bin/env python3
"""News-image 20261204 v4 — 'Friday, in one day' day-arc broadsheet.

Draws entry.png (1024x1024, <1 MiB) with PIL + OFL fonts in fonts/.
Every figure is verified (research + Phase 0 files, kept out of this
repo). Deterministic: no randomness, no clock, fixed layout.
All scenes are drawn in code; no photos.
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024

# ---- palette (v4 concept brief) ----
NAVY = (13, 27, 46)
NAVY_DARK = (8, 18, 32)
CREAM = (246, 241, 230)
CREAM_CARD = (253, 250, 243)
GOLD = (201, 162, 39)
GOLD_LT = (232, 196, 90)
RED = (185, 28, 28)
TEAL = (15, 118, 110)
INK = (22, 26, 34)
MUTED = (96, 98, 106)
WHITE = (255, 255, 255)
SKY_NIGHT = (10, 22, 44)
DAWN_TOP = (40, 34, 68)
DAWN_BAND = (214, 116, 64)
SEA_DK = (9, 26, 48)

PILL = {
    "CONFIRMED": (21, 128, 61),
    "OFFICIAL": (29, 78, 216),
    "REPORTED": (180, 83, 9),
    "CLAIM": (185, 28, 28),
    "TODAY": (126, 34, 206),
}

HERE = os.path.dirname(os.path.abspath(__file__))
SERIF_PATH = os.path.join(HERE, "fonts", "PlayfairDisplay.ttf")
SANS_PATH = os.path.join(HERE, "fonts", "Inter.ttf")

_overflow = []


def serif(size):
    return ImageFont.truetype(SERIF_PATH, size)


def sans(size):
    return ImageFont.truetype(SANS_PATH, size)


def wrap(dr, s, f, maxw):
    """Greedy word wrap; returns lines that fit maxw."""
    words = s.split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = wd if not cur else cur + " " + wd
        if dr.textlength(trial, font=f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(dr, x, y, lines, f, fill, lh, max_lines=None):
    """Draw pre-wrapped lines; record overflow instead of clipping."""
    if max_lines is not None and len(lines) > max_lines:
        _overflow.append("wrapped %d lines > %d max: %r" % (len(lines), max_lines, lines[0][:40]))
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        dr.text((x, y + i * lh), ln, font=f, fill=fill)
    return y + len(lines) * lh


def fit_or_flag(dr, s, f, maxw, what):
    """Single-line text must fit; flag (never silently clip)."""
    if dr.textlength(s, font=f) > maxw:
        _overflow.append("%s too wide: %r" % (what, s[:50]))
        return False
    return True


def pill_w(dr, label):
    """Pill width without drawing (measuring must not paint)."""
    return int(dr.textlength(label, font=sans(11))) + 12


def pill(dr, x, y, label, h=16):
    """Status pill; returns width used."""
    f = sans(11)
    w = int(dr.textlength(label, font=f)) + 12
    dr.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=PILL[label])
    dr.text((x + 6, y + 2), label, font=f, fill=WHITE)
    return w


def badge_w(dr, label):
    """Badge width without drawing."""
    return int(dr.textlength(label, font=sans(11))) + 12


def badge(dr, x, y, label, fill=RED):
    """Data badge; returns width used."""
    f = sans(11)
    w = int(dr.textlength(label, font=f)) + 12
    dr.rectangle([x, y, x + w, y + 17], fill=fill)
    dr.text((x + 6, y + 3), label, font=f, fill=WHITE)
    return w


def num_badge(dr, x, y, n, d=17):
    """Numbered gold circle badge."""
    f = sans(11)
    dr.ellipse([x, y, x + d, y + d], fill=GOLD)
    t = str(n)
    twd = dr.textlength(t, font=f)
    dr.text((x + (d - twd) / 2, y + 2), t, font=f, fill=NAVY)
    return d


# ================= scenes (all drawn shapes, no photos) =================

def _stars(dr, x, y, w, h, pts):
    for (sx, sy, r) in pts:
        dr.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r], fill=(220, 225, 240))


def scene_kyiv(dr, x, y, w, h):
    """Night sky, skyline with lit windows, candle row, flag at half-mast."""
    dr.rectangle([x, y, x + w, y + h], fill=SKY_NIGHT)
    _stars(dr, x, y, w, h, [(18, 12, 2), (52, 7, 1), (96, 16, 2), (150, 9, 1),
                             (205, 14, 2), (258, 8, 1), (295, 18, 2), (120, 26, 1)])
    # skyline
    base = y + h - 34
    for bx, bw, bh in [(0, 46, 52), (48, 34, 74), (84, 52, 44), (138, 30, 66),
                       (170, 44, 38), (216, 36, 58), (254, 44, 46), (298, 30, 62)]:
        dr.rectangle([x + bx, base - bh + 22, x + bx + bw, base + 22], fill=(24, 38, 62))
        for wy in range(base - bh + 28, base + 16, 10):
            for wx in range(x + bx + 6, x + bx + bw - 4, 10):
                if (wx + wy) % 20 == 0:
                    dr.rectangle([wx, wy, wx + 3, wy + 4], fill=(240, 200, 90))
    # flag pole at half-mast (left)
    dr.rectangle([x + 12, y + 8, x + 14, base + 22], fill=(200, 200, 200))
    dr.rectangle([x + 14, y + 16, x + 44, y + 24], fill=(36, 90, 190))
    dr.rectangle([x + 14, y + 24, x + 44, y + 32], fill=(240, 200, 60))
    # candle row
    for i in range(7):
        cx = x + 66 + i * 34
        dr.rectangle([cx, base + 6, cx + 8, base + 22], fill=(232, 226, 210))
        dr.ellipse([cx + 1, base - 2, cx + 7, base + 8], fill=(255, 190, 60))
        dr.ellipse([cx + 3, base + 1, cx + 5, base + 6], fill=(255, 230, 140))


def scene_train(dr, x, y, w, h):
    """Dawn sky, green armoured train crossing a bridge."""
    for i in range(h):
        t = i / max(1, h - 1)
        r = int(DAWN_TOP[0] + (DAWN_BAND[0] - DAWN_TOP[0]) * t)
        g = int(DAWN_TOP[1] + (DAWN_BAND[1] - DAWN_TOP[1]) * t)
        b = int(DAWN_TOP[2] + (DAWN_BAND[2] - DAWN_TOP[2]) * t)
        dr.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))
    # sun low on horizon
    dr.ellipse([x + w - 66, y + h - 52, x + w - 26, y + h - 12], fill=(255, 214, 130))
    # bridge
    by = y + h - 26
    dr.rectangle([x, by, x + w, by + 8], fill=(52, 44, 40))
    for ax in range(x + 8, x + w - 8, 34):
        dr.arc([ax, by - 12, ax + 30, by + 10], 180, 360, fill=(52, 44, 40), width=3)
    # green train
    ty = by - 34
    dr.rounded_rectangle([x + 22, ty, x + w - 22, ty + 30], radius=6, fill=(28, 92, 54))
    dr.rectangle([x + 22, ty + 12, x + w - 22, ty + 16], fill=(200, 170, 60))
    for i in range(6):
        wx = x + 36 + i * 42
        dr.rectangle([wx, ty + 5, wx + 26, ty + 11], fill=(255, 236, 170))
    dr.rectangle([x + w - 46, ty + 18, x + w - 28, ty + 28], fill=(20, 20, 20))
    dr.ellipse([x + 44, ty + 28, x + 56, ty + 36], fill=(18, 18, 18))
    dr.ellipse([x + w - 64, ty + 28, x + w - 52, ty + 36], fill=(18, 18, 18))


def scene_tanker(dr, x, y, w, h):
    """Night sea, tanker silhouette, mine with spikes, flame."""
    dr.rectangle([x, y, x + w, y + h], fill=SKY_NIGHT)
    _stars(dr, x, y, w, h, [(22, 10, 2), (70, 16, 1), (140, 8, 2), (210, 12, 1),
                             (270, 9, 2), (310, 18, 1)])
    # moon
    dr.ellipse([x + w - 48, y + 8, x + w - 22, y + 34], fill=(235, 232, 210))
    # sea
    sy = y + h - 30
    dr.rectangle([x, sy, x + w, y + h], fill=SEA_DK)
    for wx in range(x + 6, x + w - 6, 26):
        dr.line([(wx, sy + 8), (wx + 14, sy + 8)], fill=(60, 90, 130), width=2)
        dr.line([(wx + 8, sy + 18), (wx + 22, sy + 18)], fill=(50, 78, 116), width=2)
    # tanker
    hx = x + 30
    dr.rectangle([hx, sy - 22, hx + 190, sy + 2], fill=(16, 16, 20))
    for cx in range(hx + 8, hx + 180, 26):
        dr.rectangle([cx, sy - 38, cx + 20, sy - 22], fill=(110, 40, 34))
    dr.rectangle([hx + 196, sy - 44, hx + 214, sy + 2], fill=(30, 30, 34))
    dr.rectangle([hx + 200, sy - 52, hx + 210, sy - 44], fill=(200, 200, 200))
    # mine (spiky circle) right
    mx, my, mr = x + w - 58, sy - 8, 11
    for k in range(8):
        import math
        a = k * math.pi / 4
        dr.line([(mx + int(mr * 0.8 * math.cos(a)), my + int(mr * 0.8 * math.sin(a))),
                 (mx + int((mr + 6) * math.cos(a)), my + int((mr + 6) * math.sin(a)))],
                fill=(120, 120, 120), width=2)
    dr.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(70, 70, 74))
    # flame above tanker mid
    fx = hx + 95
    dr.polygon([(fx - 12, sy - 22), (fx - 4, sy - 44), (fx + 2, sy - 30),
                (fx + 8, sy - 48), (fx + 14, sy - 22)], fill=(230, 110, 30))
    dr.polygon([(fx - 6, sy - 22), (fx - 1, sy - 36), (fx + 5, sy - 22)], fill=(255, 200, 60))


def scene_bank(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    dr.rectangle([x + 8, y + 10, x + w - 8, y + 16], fill=NAVY)
    dr.polygon([(x + 6, y + 10), (x + w // 2, y + 1), (x + w - 6, y + 10)], fill=NAVY)
    for i in range(4):
        cx = x + 16 + i * ((w - 32) // 3)
        dr.rectangle([cx, y + 18, cx + 7, y + h - 8], fill=NAVY)
    dr.rectangle([x + 8, y + h - 8, x + w - 8, y + h - 4], fill=NAVY)
    dr.polygon([(x + w - 34, y + h - 26), (x + w - 22, y + h - 26),
                (x + w - 22, y + h - 12), (x + w - 14, y + h - 12)], fill=RED)


def scene_bars_down(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    vals = [0.85, 0.7, 0.78, 0.55, 0.62, 0.4]
    bw = (w - 16) // len(vals)
    for i, v in enumerate(vals):
        bh = int((h - 14) * v)
        c = (150, 60, 60) if i % 2 else (90, 110, 150)
        dr.rectangle([x + 8 + i * bw, y + h - 6 - bh, x + 8 + (i + 1) * bw - 3, y + h - 6], fill=c)
    dr.line([(x + 6, y + 8), (x + w - 8, y + h - 12)], fill=RED, width=3)


def scene_skyline_line(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(30, 38, 56))
    for bx, bw, bh in [(4, 22, 26), (30, 18, 36), (52, 26, 22), (82, 20, 32), (106, 24, 26)]:
        dr.rectangle([x + bx, y + h - 8 - bh, x + bx + bw, y + h - 8], fill=(16, 22, 36))
        for wy in range(y + h - bh - 2, y + h - 12, 7):
            for wx in range(x + bx + 4, x + bx + bw - 3, 7):
                if (wx + wy) % 14 == 0:
                    dr.rectangle([wx, wy, wx + 2, wy + 3], fill=(240, 200, 90))
    dr.line([(x + 4, y + 10), (x + w // 2, y + 20), (x + w - 6, y + h - 14)], fill=(230, 70, 60), width=3)


def scene_train_halt(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    dr.rectangle([x + 22, y + 6, x + w - 22, y + h - 10], fill=(52, 72, 110))
    dr.rectangle([x + 30, y + 12, x + w - 30, y + 22], fill=(200, 220, 240))
    dr.rectangle([x + 30, y + 28, x + w - 30, y + 32], fill=(200, 170, 60))
    dr.line([(x + 14, y + h - 6), (x + w - 14, y + h - 6)], fill=(60, 60, 60), width=3)
    dr.line([(x + w - 34, y + 4), (x + w - 8, y + 30)], fill=RED, width=4)
    dr.line([(x + w - 8, y + 4), (x + w - 34, y + 30)], fill=RED, width=4)


def scene_sun(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(252, 226, 160))
    cx, cy = x + w // 2, y + h // 2 - 4
    for k in range(8):
        import math
        a = k * math.pi / 4
        dr.line([(cx + int(20 * math.cos(a)), cy + int(20 * math.sin(a))),
                 (cx + int(28 * math.cos(a)), cy + int(28 * math.sin(a)))],
                fill=(230, 140, 40), width=3)
    dr.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(240, 120, 30))
    dr.rectangle([x + w - 26, y + 6, x + w - 18, y + h - 6], fill=(200, 60, 50))
    dr.rectangle([x + w - 22, y + 10, x + w - 20, y + h - 10], fill=WHITE)


def scene_gavel(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    dr.rectangle([x + 10, y + 8, x + w - 10, y + 14], fill=NAVY)
    dr.polygon([(x + 12, y + 8), (x + w // 2, y + 1), (x + w - 12, y + 8)], fill=NAVY)
    for i in range(3):
        cx = x + 20 + i * ((w - 40) // 2)
        dr.rectangle([cx, y + 16, cx + 6, y + h - 10], fill=NAVY)
    dr.rectangle([x + w - 44, y + h - 24, x + w - 14, y + h - 18], fill=(120, 84, 40))
    dr.rectangle([x + w - 40, y + h - 30, x + w - 18, y + h - 24], fill=(90, 60, 26))


def scene_scales(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    cx = x + w // 2
    dr.rectangle([cx - 2, y + 6, cx + 2, y + h - 10], fill=NAVY)
    dr.line([(cx - 34, y + 10), (cx + 34, y + 10)], fill=NAVY, width=3)
    for s in (-1, 1):
        px = cx + s * 30
        dr.line([(px, y + 10), (px - 8, y + 26)], fill=NAVY, width=2)
        dr.line([(px, y + 10), (px + 8, y + 26)], fill=NAVY, width=2)
        dr.polygon([(px - 12, y + 26), (px + 12, y + 26), (px, y + 34)], fill=GOLD)
    dr.ellipse([cx - 5, y + 4, cx + 5, y + 12], fill=GOLD)


def scene_folder(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    dr.rectangle([x + 16, y + 12, x + w - 16, y + h - 8], fill=(196, 160, 90))
    dr.rectangle([x + 16, y + 8, x + 52, y + 13], fill=(196, 160, 90))
    dr.rectangle([x + 24, y + 18, x + w - 24, y + h - 14], fill=(250, 246, 236))
    dr.line([(x + 30, y + 26), (x + w - 30, y + 26)], fill=MUTED, width=2)
    dr.line([(x + 30, y + 32), (x + w - 40, y + 32)], fill=MUTED, width=2)
    dr.rectangle([x + w // 2 - 34, y + h - 22, x + w // 2 + 34, y + h - 10], fill=RED)
    dr.text((x + w // 2 - 28, y + h - 20), "SECRET", font=sans(9), fill=WHITE)


def scene_intercept(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(16, 30, 54))
    _stars(dr, x, y, w, h, [(14, 8, 1), (48, 14, 2), (96, 7, 1)])
    dr.line([(x + 8, y + h - 10), (x + w // 2, y + 12)], fill=(240, 200, 90), width=2)
    dr.line([(x + w - 8, y + h - 16), (x + w // 2, y + 12)], fill=(120, 180, 240), width=2)
    bx, by = x + w // 2, y + 12
    for k in range(8):
        import math
        a = k * math.pi / 4
        dr.line([(bx, by), (bx + int(16 * math.cos(a)), by + int(16 * math.sin(a)))],
                fill=(255, 190, 60), width=2)
    dr.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(255, 230, 140))
    dr.arc([x + w // 2 - 30, y + h - 26, x + w // 2 + 30, y + h + 6], 180, 360,
           fill=(120, 200, 170), width=3)


def scene_price_tag(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    dr.rounded_rectangle([x + 22, y + 8, x + w - 22, y + h - 8], radius=6, fill=WHITE)
    dr.ellipse([x + 32, y + 12, x + 38, y + 18], fill=(200, 200, 200))
    dr.text((x + 46, y + 10), "WAS $9", font=sans(11), fill=MUTED)
    dr.text((x + 46, y + 22), "NOW $7", font=sans(12), fill=INK)
    dr.line([(x + 26, y + h - 12), (x + w - 26, y + 12)], fill=RED, width=3)


# ================= map =================

def draw_map(dr, x, y, w, h):
    """Stylised continents + numbered pins (story nos. 1-13)."""
    land = (168, 184, 148)
    sea = (214, 228, 222)
    dr.rectangle([x, y, x + w, y + h], fill=sea)
    # rough continent blobs (own coordinates)
    dr.polygon([(x + 18, y + 30), (x + 70, y + 14), (x + 118, y + 22),
                (x + 128, y + 48), (x + 96, y + 66), (x + 52, y + 62),
                (x + 22, y + 52)], fill=land)  # N America
    dr.polygon([(x + 104, y + 78), (x + 132, y + 74), (x + 146, y + 96),
                (x + 132, y + 128), (x + 112, y + 118), (x + 102, y + 96)],
               fill=land)  # S America
    dr.polygon([(x + 182, y + 18), (x + 208, y + 12), (x + 222, y + 26),
                (x + 210, y + 42), (x + 188, y + 40)], fill=land)  # Europe
    dr.polygon([(x + 184, y + 52), (x + 214, y + 48), (x + 232, y + 66),
                (x + 226, y + 96), (x + 204, y + 110), (x + 188, y + 86),
                (x + 180, y + 64)], fill=land)  # Africa
    dr.polygon([(x + 226, y + 16), (x + 300, y + 10), (x + 348, y + 22),
                (x + 352, y + 46), (x + 318, y + 62), (x + 268, y + 58),
                (x + 238, y + 40)], fill=land)  # Asia
    dr.polygon([(x + 306, y + 108), (x + 338, y + 104), (x + 348, y + 120),
                (x + 328, y + 132), (x + 306, y + 126)], fill=land)  # Oceania
    pins = {1: (204, 26), 2: (336, 40), 3: (260, 64), 4: (286, 54),
            5: (66, 44), 6: (90, 34), 7: (192, 42), 8: (332, 116),
            9: (326, 66), 10: (322, 30), 11: (78, 60), 12: (242, 50),
            13: (316, 126)}
    f = sans(11)
    for n, (px, py) in pins.items():
        cx, cy = x + px - 8, y + py - 8
        dr.ellipse([cx, cy, cx + 16, cy + 16], fill=RED, outline=WHITE, width=1)
        t = str(n)
        twd = dr.textlength(t, font=f)
        dr.text((cx + (16 - twd) / 2, cy + 2), t, font=f, fill=WHITE)


# ================= content data (all figures verified) =================

HEROES = [
    dict(n=1, place="UKRAINE · WAR", tag="OFFICIAL", badge="DAY OF MOURNING",
         scene="kyiv",
         head="Kyiv holds a day of mourning for 13 killed",
         deck="Flags at half-mast for 13 killed; four died at the Oasis mall. Missiles struck again Friday.",
         why="A third straight day of strikes.",
         src="Kyiv City Admin · Reuters"),
    dict(n=2, place="NORTH KOREA · DIPLOMACY", tag="OFFICIAL", badge="DAWN RETURN",
         scene="train",
         head="Kim returns home by train after China state visit",
         deck="Private train crossed home at dawn after Xi talks in Beijing and a Tianjin port tour.",
         why="Ties rattle Seoul and Tokyo.",
         src="KCNA · Yonhap"),
    dict(n=3, place="IRAN · STRAIT OF HORMUZ", tag="CLAIM", badge="UNVERIFIED CLAIM",
         scene="tanker",
         head="Iran says more tankers hit sea mines",
         deck="IRGC said Friday three tankers exploded since Thursday night; no ship named, unverified.",
         why="A fifth of world oil sails here.",
         src="IRGC via Al Jazeera · Reuters"),
]

MEDIUMS = [
    dict(n=4, place="INDIA · ECONOMY", tag="OFFICIAL", badge="6.00%↑", scene="bank",
         head="India surprises with half-point rate hike",
         deck="Repo 5.50% → 6.00%, 5–1 vote. Growth forecast up to 7.5%.",
         src="RBI"),
    dict(n=5, place="USA · JOBS", tag="OFFICIAL", badge="−6,000", scene="bars",
         head="US payrolls shrink by 6,000",
         deck="Payrolls −6,000; jobless 4.0%. Claims 181,000, low since 1969.",
         src="BLS"),
    dict(n=6, place="USA · MARKETS", tag="CONFIRMED", badge="−2.37%", scene="skyline",
         head="Wall Street selloff deepens",
         deck="Nasdaq −2.37%, S&P −1.47%. Nvidia −7.81% on 10-Q delay.",
         src="Reuters · WSJ"),
    dict(n=7, place="ITALY · LABOUR", tag="CONFIRMED", badge="24-HOUR STRIKE", scene="halt",
         head="24-hour general strike stops Italy",
         deck="Grassroots unions halt trains, flights and schools for a day.",
         src="US Embassy Rome"),
    dict(n=8, place="SYDNEY · WEATHER", tag="CONFIRMED", badge="41.7°C", scene="sun",
         head="Sydney's first big heatwave",
         deck="Airport hit 41.7°C at 13:00. Fire bans across Greater Sydney.",
         src="BoM · Reuters"),
    dict(n=9, place="MANILA · POLITICS", tag="CONFIRMED", badge="DAY 49", scene="gavel",
         head="Sara Duterte takes the stand",
         deck="VP calls trial 'politicised'. Defence rests.",
         src="Reuters · ABS-CBN"),
    dict(n=10, place="SOUTH KOREA · LAW", tag="CONFIRMED", badge="23 YEARS", scene="scales",
         head="Seoul cuts Yoon's sentence to 23 years",
         deck="Term cut from 30 to 23 years. Prosecutors wanted 30 kept.",
         src="Reuters · Yonhap"),
    dict(n=11, place="USA · JUSTICE", tag="OFFICIAL", badge="6 MONTHS", scene="folder",
         head="Bolton gets 6 months for classified notes",
         deck="Sentenced in Greenbelt. $2.25M fine.",
         src="CNN · WSJ"),
    dict(n=12, place="RIYADH · YEMEN", tag="OFFICIAL", badge="INTERCEPTED", scene="intercept",
         head="Saudis down Houthi missile",
         deck="Destroyed early Friday. Second night running; no injuries.",
         src="Coalition via FanaNews"),
    dict(n=13, place="AUSTRALIA · COURT", tag="OFFICIAL", badge="COURT RULING", scene="tag",
         head="Woolworths 'Prices Dropped' ruled misleading",
         deck="All 12 sample tickets misled. 266 products hit.",
         src="ACCC · Federal Court"),
]

ALSO = [
    (14, "Chess Game 9 drawn — Sindarov leads 5.5–3.5", "Chess.com", None),
    (15, "Tunisia boat sinks — 23 dead, incl. 4 children; ≥14 rescued", "Reuters", None),
    (16, "Papua toll 62 — 39 in Wamena, 11,111 displaced", "AP", "OFFICIAL"),
    (17, "Mercosur chair passes to Milei", "SociedadMedia", None),
    (18, "González returns from exile — landed 01:16 UTC", "AP", None),
    (19, "New Asia Forum closes with $194B pipeline", "Global South World", None),
    (20, "Russia expands military sites near Finland", "Reuters", None),
    (21, "Somalia cholera cases hit yearly high", "Reuters", None),
    (22, "Shipwreck off Cuba kicks off 'treasure' hunt", "Reuters", None),
    (23, "OpenAI revenue stalled near $50B", "WSJ", "REPORTED"),
    (24, "Nvidia expected to delay its 10-Q filing", "Semafor", "REPORTED"),
    (25, "Shipping carbon-price talks fail, pushed to 2029", "Reuters", None),
    (26, "Nidal Hasan execution set for Saturday", "Reuters", None),
    (27, "Israel strikes six armed suspects in Syria", "Reuters", None),
    (28, "Bitcoin falls to lowest close since Feb 2024 — $45,500", "CoinDesk", None),
]

NUMBERS = [
    ("13", "mourned in Kyiv", "1"),
    ("6.00%", "India repo rate", "4"),
    ("−6,000", "US payrolls", "5"),
    ("41.7°C", "Sydney Airport", "8"),
    ("5.5–3.5", "Sindarov leads", "14"),
    ("€112bn", "EU weather cost 2026", None),
]

UTC_ITEMS = [
    ("00:00", "Kyiv mourning", "1"),
    ("04:30", "RBI rate call", "4"),
    ("08:13", "Yoon sentence", "10"),
    ("12:55", "CHORUS liftoff", None),
    ("13:30", "US payrolls", "5"),
    ("14:00", "Chess Game 9", "14"),
    ("14:30", "Bolton sentencing", "11"),
    ("sundown", "Hanukkah begins", None),
]

DATE_CHECK = ("Bitcoin's quantum-rout trigger + first leg (Wed–Thu 2–3 Dec) · "
              "Trump 63 pardons (3 Dec) · Al Green impeachment articles (3 Dec) · "
              "EU Commission IT outage (3 Dec) · Kushner suit (3 Dec) · "
              "Europa Clipper flyby (3 Dec, 20:14 UTC) · Kyiv mall strike itself "
              "(3 Dec — mourned Fri) · Nepal toll 5,366 (3 Dec) · Buffett died "
              "(2 Dec) · Epstein vote (2 Dec) · Kalshi suit (2 Dec).")

SCENES = {"kyiv": scene_kyiv, "train": scene_train, "tanker": scene_tanker,
          "bank": scene_bank, "bars": scene_bars_down, "skyline": scene_skyline_line,
          "halt": scene_train_halt, "sun": scene_sun, "gavel": scene_gavel,
          "scales": scene_scales, "folder": scene_folder,
          "intercept": scene_intercept, "tag": scene_price_tag}


# ================= layout =================

def section_masthead(dr):
    dr.rectangle([0, 0, W, 112], fill=NAVY)
    dr.rectangle([0, 110, W, 112], fill=GOLD)
    kick = "ONE DAY · ONE PAGE · ALL TIMES UTC"
    kf = sans(13)
    dr.text(((W - dr.textlength(kick, font=kf)) / 2, 8), kick, font=kf, fill=GOLD_LT)
    tf = serif(54)
    title = "Friday 4 December 2026"
    dr.text(((W - dr.textlength(title, font=tf)) / 2, 26), title, font=tf, fill=WHITE)
    tick = ("Kyiv mourns its 13 · Kim comes home by train · Mines in Hormuz · "
            "India's surprise rate hike · US payrolls fall 6,000 · Sydney bakes at 41.7°C")
    sf = sans(13)
    fit_or_flag(dr, tick, sf, 1000, "masthead ticker")
    dr.text(((W - dr.textlength(tick, font=sf)) / 2, 90), tick, font=sf, fill=(210, 216, 228))
    rf = sans(11)
    r1 = "28 STORIES · 6 CONTINENTS"
    r2 = "EVERY ITEM DATED 4 DEC"
    dr.text((W - 12 - dr.textlength(r1, font=rf), 10), r1, font=rf, fill=GOLD_LT)
    dr.text((W - 12 - dr.textlength(r2, font=rf), 24), r2, font=rf, fill=WHITE)


def section_numbers(dr, y0=116, h=46):
    dr.rectangle([0, y0, W, y0 + h], fill=CREAM)
    dr.line([(0, y0), (W, y0)], fill=NAVY, width=2)
    dr.line([(0, y0 + h), (W, y0 + h)], fill=NAVY, width=2)
    lf = sans(12)
    lab = "FRIDAY IN"
    dr.text((12, y0 + 8), lab, font=lf, fill=NAVY, stroke_width=1, stroke_fill=NAVY)
    dr.text((12, y0 + 24), "NUMBERS", font=lf, fill=NAVY, stroke_width=1, stroke_fill=NAVY)
    x0, x1 = 150, 1012
    slot = (x1 - x0) / 6.0
    vf = serif(24)
    for i, (val, lab2, sup) in enumerate(NUMBERS):
        cx = x0 + slot * (i + 0.5)
        vw = dr.textlength(val, font=vf)
        fit_or_flag(dr, val, vf, slot - 8, "numbers value %s" % val)
        dr.text((cx - vw / 2, y0 + 4), val, font=vf, fill=NAVY)
        if sup:
            sf = sans(11)
            dr.text((cx + vw / 2 + 2, y0 + 4), sup, font=sf, fill=GOLD)
        lf2 = sans(11)
        lw = dr.textlength(lab2, font=lf2)
        fit_or_flag(dr, lab2, lf2, slot - 4, "numbers label %s" % lab2)
        dr.text((cx - lw / 2, y0 + 30), lab2, font=lf2, fill=MUTED)
        if i:
            dr.line([(x0 + slot * i, y0 + 8), (x0 + slot * i, y0 + h - 8)], fill=(200, 192, 172), width=1)


def section_utc(dr, y0=166, h=34):
    dr.rectangle([0, y0, W, y0 + h], fill=TEAL)
    # sun (dawn) at left, moon (night) at right
    dr.ellipse([14, y0 + 11, 28, y0 + 25], fill=GOLD_LT)
    dr.ellipse([1002, y0 + 10, 1014, y0 + 24], fill=(235, 232, 210))
    dr.ellipse([1006, y0 + 8, 1018, y0 + 22], fill=TEAL)
    lf = sans(12)
    lab = "THE DAY IN UTC"
    dr.text((34, y0 + 10), lab, font=lf, fill=WHITE, stroke_width=1, stroke_fill=WHITE)
    x0, x1 = 150, 998
    slot = (x1 - x0) / 8.0
    tf = sans(11)
    for i, (tm, what, sup) in enumerate(UTC_ITEMS):
        cx = x0 + slot * (i + 0.5)
        twd = dr.textlength(tm, font=tf)
        fit_or_flag(dr, tm, tf, slot - 4, "utc time %s" % tm)
        dr.text((cx - twd / 2, y0 + 3), tm, font=tf, fill=WHITE, stroke_width=1, stroke_fill=WHITE)
        if sup:
            dr.text((cx + twd / 2 + 2, y0 + 3), sup, font=tf, fill=GOLD_LT)
        ww = dr.textlength(what, font=tf)
        fit_or_flag(dr, what, tf, slot - 4, "utc label %s" % what)
        dr.text((cx - ww / 2, y0 + 18), what, font=tf, fill=(220, 240, 236))


def draw_hero(dr, hero, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=CREAM_CARD, outline=NAVY, width=1)
    SCENES[hero["scene"]](dr, x + 1, y + 1, w - 2, 91)
    bw = badge_w(dr, hero["badge"])
    badge(dr, x + w - 8 - bw, y + 7, hero["badge"])
    cy = y + 91 + 4
    num_badge(dr, x + 8, cy, hero["n"])
    mf = sans(11)
    dr.text((x + 29, cy + 2), hero["place"], font=mf, fill=INK, stroke_width=1, stroke_fill=INK)
    pw = pill_w(dr, hero["tag"])
    pill(dr, x + w - 8 - pw, cy, hero["tag"])
    cy += 17 + 3
    hf = serif(20)
    lines = wrap(dr, hero["head"], hf, w - 16)
    cy = draw_wrapped(dr, x + 8, cy, lines, hf, NAVY, 23, max_lines=2)
    cy += 3
    df = sans(12)
    dlines = wrap(dr, hero["deck"], df, w - 16)
    cy = draw_wrapped(dr, x + 8, cy, dlines, df, INK, 14, max_lines=2)
    cy += 3
    why = "WHY IT MATTERS: " + hero["why"]
    wf = sans(12)
    fit_or_flag(dr, why, wf, w - 16, "hero why %d" % hero["n"])
    dr.text((x + 8, cy), "WHY IT MATTERS: ", font=wf, fill=RED, stroke_width=1, stroke_fill=RED)
    px = x + 8 + dr.textlength("WHY IT MATTERS: ", font=wf)
    dr.text((px, cy), hero["why"], font=wf, fill=INK)
    cy += 14 + 3
    sf = sans(11)
    dr.text((x + 8, cy), hero["src"], font=sf, fill=MUTED)
    if cy + 11 > y + h:
        _overflow.append("hero %d content overflows card" % hero["n"])


def draw_medium(dr, med, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=CREAM_CARD, outline=NAVY, width=1)
    SCENES[med["scene"]](dr, x + 1, y + 1, w - 2, 32)
    bw = badge_w(dr, med["badge"])
    badge(dr, x + w - 8 - bw, y + 6, med["badge"])
    cy = y + 32 + 2
    num_badge(dr, x + 6, cy, med["n"], d=16)
    mf = sans(11)
    place = med["place"]
    pw = pill_w(dr, med["tag"])
    pill_x = x + w - 6 - pw
    if dr.textlength(place, font=mf) > pill_x - (x + 26) - 4:
        place = place.split(" · ")[0]
    dr.text((x + 26, cy + 2), place, font=mf, fill=INK)
    pill(dr, pill_x, cy, med["tag"])
    cy += 17 + 2
    hf = serif(15)
    lines = wrap(dr, med["head"], hf, w - 12)
    cy = draw_wrapped(dr, x + 6, cy, lines, hf, NAVY, 15, max_lines=2)
    cy += 2
    df = sans(12)
    dlines = wrap(dr, med["deck"], df, w - 12)
    cy = draw_wrapped(dr, x + 6, cy, dlines, df, INK, 12, max_lines=2)
    cy += 2
    sf = sans(11)
    dr.text((x + 6, cy), med["src"], font=sf, fill=MUTED)
    if cy + 11 > y + h:
        _overflow.append("medium %d content overflows card" % med["n"])


def section_also(dr, x, y, w, h):
    dr.rectangle([x, y, x + w, y + h], fill=NAVY)
    hf = sans(12)
    head = "ALSO ON FRIDAY 4 DECEMBER"
    dr.text((x + 10, y + 5), head, font=hf, fill=GOLD_LT, stroke_width=1, stroke_fill=GOLD_LT)
    rf = sans(11)
    dr.text((x + w - 10 - dr.textlength("15 MORE STORIES", font=rf), y + 5),
            "15 MORE STORIES", font=rf, fill=(200, 208, 220))
    tf = sans(11)
    tag_cols = {"OFFICIAL": (120, 165, 255), "REPORTED": (235, 175, 70),
                "CLAIM": (255, 120, 100)}
    ly = y + 22
    for (n, head_ln, outlet, tag) in ALSO:
        num = str(n)
        dr.text((x + 10, ly), num, font=tf, fill=GOLD_LT, stroke_width=1, stroke_fill=GOLD_LT)
        nx = x + 10 + dr.textlength(num, font=tf) + 6
        ow = dr.textlength(outlet, font=tf)
        rx = x + w - 10 - ow
        tw = 0
        if tag:
            tw = dr.textlength(tag, font=tf) + 8
            rx -= tw
        avail = rx - nx - 4
        fit_or_flag(dr, head_ln, tf, avail, "also line %d" % n)
        dr.text((nx, ly), head_ln, font=tf, fill=WHITE)
        if tag:
            dr.text((rx, ly), tag, font=tf, fill=tag_cols[tag], stroke_width=1,
                    stroke_fill=tag_cols[tag])
        dr.text((x + w - 10 - ow, ly), outlet, font=tf, fill=GOLD_LT)
        ly += 11
    if ly > y + h:
        _overflow.append("ALSO panel overflows by %d px" % (ly - (y + h)))


def section_datecheck(dr, y0=886, h=56):
    dr.rectangle([12, y0, W - 12, y0 + h], fill=WHITE, outline=RED, width=2)
    hf = sans(12)
    dr.text((22, y0 + 5), "DATE CHECK — NOT 4 DECEMBER, SO LEFT OUT",
            font=hf, fill=RED, stroke_width=1, stroke_fill=RED)
    bf = sans(11)
    lines = wrap(dr, DATE_CHECK, bf, W - 44)
    draw_wrapped(dr, 22, y0 + 21, lines, bf, INK, 12, max_lines=3)


def section_footer(dr, y0=948, h=64):
    f = sans(11)
    segs = [("Tags: ", INK), ("CONFIRMED", PILL["CONFIRMED"]),
            (" = 2+ outlets · ", INK), ("OFFICIAL", PILL["OFFICIAL"]),
            (" = government / court / agency · ", INK),
            ("REPORTED", PILL["REPORTED"]), (" = single-source · ", INK),
            ("CLAIM", PILL["CLAIM"]), (" = one side, unverified · ", INK),
            ("TODAY", PILL["TODAY"]), (" = scheduled for 4 Dec", INK)]
    total = sum(dr.textlength(t, font=f) for t, _ in segs)
    cx = (W - total) / 2
    for t, c in segs:
        dr.text((cx, y0 + 2), t, font=f, fill=c)
        cx += dr.textlength(t, font=f)
    gf = sans(12)
    g1 = ("ONE DAY ONLY — Every story on this page happened, or was first reported, "
          "on Friday 4 December 2026 (UTC).")
    g2 = "Disputed claims are attributed; earlier news is excluded, not counted as today's."
    for i, g in enumerate((g1, g2)):
        gw = dr.textlength(g, font=gf)
        fit_or_flag(dr, g, gf, W - 24, "guarantee line %d" % i)
        dr.text(((W - gw) / 2, y0 + 20 + i * 15), g, font=gf, fill=NAVY,
                stroke_width=1, stroke_fill=NAVY)
    df = sans(11)
    d = "Drawings are illustrations, not photos. Scenes drawn in code."
    dr.text(((W - dr.textlength(d, font=df)) / 2, y0 + 51), d, font=df, fill=MUTED)


def build():
    img = Image.new("RGB", (W, H), CREAM)
    dr = ImageDraw.Draw(img)
    section_masthead(dr)
    section_numbers(dr)
    section_utc(dr)
    hx, hw, hh = 12, 328, 224
    for i, hero in enumerate(HEROES):
        draw_hero(dr, hero, hx + i * (hw + 8), 206, hw, hh)
    mx, mw, mh = 12, 195, 122
    for r in range(2):
        for c in range(5):
            med = MEDIUMS[r * 5 + c]
            draw_medium(dr, med, mx + c * (mw + 6), 436 + r * (mh + 6), mw, mh)
    # map card + ALSO panel
    my = 692
    dr.rectangle([12, my, 12 + 400, my + 192], fill=CREAM_CARD, outline=NAVY, width=2)
    hf = sans(12)
    dr.text((22, my + 6), "WHERE IT HAPPENED", font=hf, fill=NAVY, stroke_width=1, stroke_fill=NAVY)
    cf = sans(11)
    cap = "Pins = story nos. 1–13"
    dr.text((12 + 400 - 10 - dr.textlength(cap, font=cf), my + 7), cap, font=cf, fill=MUTED)
    draw_map(dr, 12 + 6, my + 26, 388, 160)
    section_also(dr, 420, my, 592, 192)
    section_datecheck(dr)
    section_footer(dr)
    return img


def main():
    img = build()
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    with open(out, "rb") as fh:
        data = fh.read()
    print("wrote %s (%d bytes, %dx%d, sha256 %s)"
          % (out, len(data), W, H, hashlib.sha256(data).hexdigest()))
    if _overflow:
        print("sweep: %d failures" % len(_overflow))
        for o in _overflow:
            print("  OVERFLOW: " + o)
        sys.exit(1)
    print("sweep: 0 failures")


if __name__ == "__main__":
    main()
