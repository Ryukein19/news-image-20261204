#!/usr/bin/env python3
"""News-image 20261204 v4-fix — 'Friday, in one day' day-arc broadsheet.

Draws entry.png (1024x1024, <1 MiB) with PIL + OFL fonts in fonts/.
Every figure is verified (research + Phase 0 files, kept out of this
repo). Deterministic: no randomness, no clock, fixed layout.
All scenes are drawn in code, animation style: thick outlines, flat
cel-shaded colour, rounded expressive shapes. No photos.

Fixes vs v4 (a7f2d41): red data badges moved completely OFF the artwork
into a dedicated badge row in the card's text zone (no badge overlaps any
drawn element); all scenes restyled as bold animation illustrations;
M6 deck no longer conflates the selloff with the 10-Q delay; all 13
PLACE · FIELD labels restored.
"""
import hashlib
import math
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
RED_DK = (140, 18, 18)
TEAL = (15, 118, 110)
INK = (22, 26, 34)
MUTED = (96, 98, 106)
WHITE = (255, 255, 255)
SKY_NIGHT = (10, 22, 44)
SKY_NIGHT2 = (18, 36, 70)
DAWN_TOP = (46, 32, 74)
DAWN_MID = (150, 70, 90)
DAWN_BAND = (224, 122, 62)
SEA_DK = (9, 26, 48)
SEA_LT = (24, 68, 110)
OUTLINE = (16, 20, 32)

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


def pill_w(dr, label, size=11):
    """Pill width without drawing (measuring must not paint)."""
    return int(dr.textlength(label, font=sans(size))) + 12


def pill(dr, x, y, label, size=11, h=16):
    """Status pill; returns width used."""
    f = sans(size)
    w = int(dr.textlength(label, font=f)) + 12
    dr.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=PILL[label],
                         outline=OUTLINE, width=1)
    dr.text((x + 6, y + (h - size) // 2 - 1), label, font=f, fill=WHITE)
    return w


def badge_w(dr, label, size=11):
    """Badge width without drawing."""
    return int(dr.textlength(label, font=sans(size))) + 12


def badge(dr, x, y, label, size=11, h=17):
    """Red data badge (text zone only — never over artwork)."""
    f = sans(size)
    w = int(dr.textlength(label, font=f)) + 12
    dr.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=RED,
                         outline=OUTLINE, width=2)
    dr.text((x + 6, y + (h - size) // 2 - 1), label, font=f, fill=WHITE)
    return w


def num_badge(dr, x, y, n, d=17):
    """Numbered gold circle badge with thick outline."""
    f = sans(11)
    dr.ellipse([x, y, x + d, y + d], fill=GOLD, outline=OUTLINE, width=2)
    t = str(n)
    twd = dr.textlength(t, font=f)
    dr.text((x + (d - twd) / 2, y + 2), t, font=f, fill=NAVY)
    return d


def _stars(dr, x, y, w, h, pts):
    for (sx, sy, r) in pts:
        dr.ellipse([x + sx - r, y + sy - r, x + sx + r, y + sy + r], fill=(226, 231, 244))


def _glow(dr, cx, cy, r, cols):
    """Layered solid halos (no alpha): warm glow around a light source."""
    for i, c in enumerate(cols):
        rr = r * (len(cols) - i) // len(cols)
        dr.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=c)


def _flame(dr, fx, fy, s):
    """Cartoon flame: red outer, orange mid, yellow core, thick outline."""
    dr.polygon([(fx - 9 * s, fy), (fx - 7 * s, fy - 12 * s), (fx - 2 * s, fy - 8 * s),
                (fx + 1 * s, fy - 18 * s), (fx + 5 * s, fy - 9 * s),
                (fx + 9 * s, fy - 13 * s), (fx + 9 * s, fy)],
               fill=(226, 74, 28), outline=OUTLINE, width=2)
    dr.polygon([(fx - 5 * s, fy), (fx - 3 * s, fy - 9 * s), (fx + 1 * s, fy - 5 * s),
                (fx + 3 * s, fy - 11 * s), (fx + 5 * s, fy)],
               fill=(255, 196, 66), outline=OUTLINE, width=1)


def _moon(dr, x, y, r):
    """Big cartoon moon: pale disc, darker crescent bite, crater dots."""
    dr.ellipse([x, y, x + 2 * r, y + 2 * r], fill=(238, 234, 214),
               outline=OUTLINE, width=2)
    dr.ellipse([x + r // 2, y + r // 2, x + r, y + r], fill=(214, 208, 182))
    dr.ellipse([x + r, y + r // 3, x + r + r // 3, y + r // 3 + r // 3],
               fill=(214, 208, 182))
    dr.ellipse([x + r // 4, y + r, x + r // 2, y + r + r // 4], fill=(214, 208, 182))


# ================= hero scenes (animation style, ~328x80) =================

def scene_kyiv(dr, x, y, w, h):
    """Night sky, chunky skyline with glowing windows, candle row with warm
    glow, big Ukrainian flag at half-mast."""
    dr.rectangle([x, y, x + w, y + h], fill=SKY_NIGHT)
    _stars(dr, x, y, w, h, [(16, 10, 2), (60, 7, 1), (110, 14, 2), (170, 8, 1),
                             (230, 12, 2), (290, 8, 1), (140, 24, 1), (260, 26, 1)])
    _moon(dr, x + w - 52, y + 6, 13)
    base = y + h - 26
    # skyline: chunky rounded buildings, thick outlines, cel-shaded sides
    for bx, bw, bh in [(0, 44, 40), (48, 32, 56), (84, 48, 34), (136, 30, 50),
                       (170, 42, 30), (216, 34, 44), (254, 42, 36), (298, 30, 48)]:
        top = base - bh + 16
        dr.rounded_rectangle([x + bx, top, x + bx + bw, base + 16], radius=3,
                             fill=(30, 48, 78), outline=OUTLINE, width=2)
        dr.rectangle([x + bx + bw - 9, top + 3, x + bx + bw - 2, base + 14],
                     fill=(20, 34, 58))
        for wy in range(top + 8, base + 10, 11):
            for wx in range(x + bx + 6, x + bx + bw - 8, 11):
                if (wx + wy) % 22 == 0:
                    dr.rectangle([wx, wy, wx + 4, wy + 5], fill=(255, 205, 95),
                                 outline=OUTLINE, width=1)
    # flag pole + big flag at half-mast (left)
    dr.rectangle([x + 12, y + 6, x + 15, base + 16], fill=(210, 210, 210),
                 outline=OUTLINE, width=1)
    dr.polygon([(x + 15, y + 14), (x + 52, y + 10), (x + 52, y + 20), (x + 15, y + 24)],
               fill=(40, 96, 196), outline=OUTLINE, width=2)
    dr.polygon([(x + 15, y + 24), (x + 52, y + 20), (x + 52, y + 30), (x + 15, y + 34)],
               fill=(245, 205, 70), outline=OUTLINE, width=2)
    # candle row: 6 big candles, thick outlines, glowing flames
    for i in range(6):
        cx = x + 74 + i * 38
        _glow(dr, cx + 5, base + 2, 13, [(64, 48, 24), (96, 72, 32), (140, 100, 40)])
        dr.rectangle([cx, base + 8, cx + 10, base + 20], fill=(240, 232, 214),
                     outline=OUTLINE, width=2)
        _flame(dr, cx + 5, base + 8, 1)
    # ground shadow band
    dr.rectangle([x, base + 20, x + w, y + h], fill=(8, 16, 34))


def scene_train(dr, x, y, w, h):
    """Dawn gradient, big low sun with rays, green rounded train with thick
    outline and motion lines crossing a chunky bridge."""
    for i in range(h):
        t = i / max(1, h - 1)
        if t < 0.45:
            u = t / 0.45
            r = int(DAWN_TOP[0] + (DAWN_MID[0] - DAWN_TOP[0]) * u)
            g = int(DAWN_TOP[1] + (DAWN_MID[1] - DAWN_TOP[1]) * u)
            b = int(DAWN_TOP[2] + (DAWN_MID[2] - DAWN_TOP[2]) * u)
        else:
            u = (t - 0.45) / 0.55
            r = int(DAWN_MID[0] + (DAWN_BAND[0] - DAWN_MID[0]) * u)
            g = int(DAWN_MID[1] + (DAWN_BAND[1] - DAWN_MID[1]) * u)
            b = int(DAWN_MID[2] + (DAWN_BAND[2] - DAWN_MID[2]) * u)
        dr.line([(x, y + i), (x + w, y + i)], fill=(r, g, b))
    # big low sun with rays (right)
    sx, sy = x + w - 52, y + h - 34
    for k in range(10):
        a = k * math.pi / 5
        dr.line([(sx + int(20 * math.cos(a)), sy + int(20 * math.sin(a))),
                 (sx + int(29 * math.cos(a)), sy + int(29 * math.sin(a)))],
                fill=(255, 214, 130), width=3)
    dr.ellipse([sx - 18, sy - 18, sx + 18, sy + 18], fill=(255, 216, 140),
               outline=OUTLINE, width=2)
    # motion streaks behind the train
    for my in (y + 16, y + 24, y + 32):
        dr.line([(x + 8, my), (x + 66, my)], fill=(255, 226, 160), width=3)
    # bridge: thick deck + chunky arches
    by = y + h - 22
    dr.rectangle([x, by, x + w, by + 7], fill=(58, 48, 42), outline=OUTLINE, width=2)
    for ax in range(x + 10, x + w - 10, 40):
        dr.arc([ax, by - 12, ax + 34, by + 10], 180, 360, fill=(58, 48, 42), width=4)
    for ax in range(x + 10, x + w - 10, 40):
        dr.rectangle([ax + 15, by + 7, ax + 19, y + h], fill=(58, 48, 42))
    # green armoured train: rounded body, cel shade, gold stripe, bright windows
    ty = by - 32
    dr.rounded_rectangle([x + 26, ty, x + w - 26, ty + 30], radius=8,
                         fill=(34, 110, 64), outline=OUTLINE, width=3)
    dr.rounded_rectangle([x + 26, ty + 20, x + w - 26, ty + 30], radius=6,
                         fill=(22, 78, 44))
    dr.rectangle([x + 30, ty + 13, x + w - 30, ty + 17], fill=(214, 178, 70),
                 outline=OUTLINE, width=1)
    for i in range(6):
        wx = x + 40 + i * 44
        dr.rounded_rectangle([wx, ty + 5, wx + 28, ty + 12], radius=2,
                             fill=(255, 240, 180), outline=OUTLINE, width=1)
    # smoke puffs (rounded clouds) from the chimney
    dr.ellipse([x + w - 52, ty - 12, x + w - 34, ty + 2], fill=(240, 236, 228),
               outline=OUTLINE, width=2)
    dr.ellipse([x + w - 40, ty - 20, x + w - 22, ty - 6], fill=(240, 236, 228),
               outline=OUTLINE, width=2)
    # wheels
    for wx in (x + 56, x + w - 72):
        dr.ellipse([wx, ty + 28, wx + 14, ty + 38], fill=(20, 20, 22),
                   outline=OUTLINE, width=2)
        dr.ellipse([wx + 5, ty + 33, wx + 9, ty + 37], fill=(200, 200, 200))


def scene_tanker(dr, x, y, w, h):
    """Night sea: big moon, chunky tanker with thick outline and containers,
    cartoon spiky mine, layered flame, stylised scallop waves."""
    dr.rectangle([x, y, x + w, y + h], fill=SKY_NIGHT)
    _stars(dr, x, y, w, h, [(20, 10, 2), (76, 14, 1), (150, 8, 2), (220, 12, 1),
                             (290, 9, 2), (120, 22, 1)])
    _moon(dr, x + w - 56, y + 6, 12)
    sy = y + h - 28
    # sea: dark base + scalloped wave crests
    dr.rectangle([x, sy, x + w, y + h], fill=SEA_DK)
    for wx in range(x - 4, x + w, 30):
        dr.arc([wx, sy - 8, wx + 30, sy + 10], 180, 360, fill=(90, 140, 190), width=3)
    for wx in range(x + 8, x + w, 30):
        dr.line([(wx, sy + 14), (wx + 14, sy + 14)], fill=(70, 110, 155), width=2)
    # tanker: chunky hull with thick outline, cel shade, red containers
    hx = x + 28
    dr.rounded_rectangle([hx, sy - 22, hx + 196, sy + 4], radius=4,
                         fill=(24, 24, 30), outline=OUTLINE, width=3)
    dr.rectangle([hx + 4, sy - 6, hx + 192, sy + 2], fill=(48, 48, 58))
    for i, cx in enumerate(range(hx + 10, hx + 178, 30)):
        c = (150, 56, 44) if i % 2 == 0 else (176, 92, 40)
        dr.rounded_rectangle([cx, sy - 40, cx + 24, sy - 22], radius=2,
                             fill=c, outline=OUTLINE, width=2)
    dr.rectangle([hx + 202, sy - 46, hx + 220, sy + 4], fill=(36, 36, 42),
                 outline=OUTLINE, width=2)
    dr.rectangle([hx + 206, sy - 54, hx + 216, sy - 46], fill=(220, 220, 220),
                 outline=OUTLINE, width=1)
    # cartoon mine: dark spiky sphere with white highlight + red danger ring
    mx, my, mr = x + w - 52, sy - 6, 11
    dr.ellipse([mx - mr - 5, my - mr - 5, mx + mr + 5, my + mr + 5],
               outline=(226, 74, 28), width=2)
    for k in range(8):
        a = k * math.pi / 4
        dr.line([(mx + int(mr * 0.7 * math.cos(a)), my + int(mr * 0.7 * math.sin(a))),
                 (mx + int((mr + 7) * math.cos(a)), my + int((mr + 7) * math.sin(a)))],
                fill=(150, 150, 150), width=3)
    dr.ellipse([mx - mr, my - mr, mx + mr, my + mr], fill=(74, 74, 80),
               outline=OUTLINE, width=2)
    dr.ellipse([mx - 6, my - 7, mx - 1, my - 2], fill=(220, 220, 220))
    # layered flame above the tanker mid-deck (kept inside the scene)
    _flame(dr, hx + 100, sy - 14, 1.5)


# ================= medium scenes (animation style, ~193x27) =================

def scene_bank(dr, x, y, w, h):
    """Chunky navy bank temple with thick outlines + red up arrow."""
    dr.rectangle([x, y, x + w, y + h], fill=(240, 234, 216))
    dr.polygon([(x + 52, y + 1), (x + w // 2, y + 8), (x + w - 52, y + 1)],
               fill=NAVY, outline=OUTLINE, width=2)
    dr.rectangle([x + 56, y + 8, x + w - 56, y + 11], fill=NAVY, outline=OUTLINE, width=1)
    for i in range(3):
        cx = x + 62 + i * 34
        dr.rectangle([cx, y + 11, cx + 9, y + h - 4], fill=NAVY, outline=OUTLINE, width=1)
    dr.rectangle([x + 52, y + h - 5, x + w - 52, y + h - 2], fill=NAVY)
    # red up arrow (right)
    ax = x + w - 22
    dr.polygon([(ax, y + 3), (ax + 12, y + 3), (ax + 6, y + 11)], fill=RED,
               outline=OUTLINE, width=1)
    dr.rectangle([ax + 3, y + 10, ax + 9, y + h - 6], fill=RED, outline=OUTLINE, width=1)


def scene_bars_down(dr, x, y, w, h):
    """Chunky descending bars with thick outlines + red falling arrow line."""
    dr.rectangle([x, y, x + w, y + h], fill=(240, 234, 216))
    vals = [0.9, 0.72, 0.8, 0.56, 0.64, 0.42]
    bw = (w - 16) // len(vals)
    for i, v in enumerate(vals):
        bh = int((h - 8) * v)
        c = (178, 72, 60) if i % 2 else (96, 118, 158)
        dr.rounded_rectangle([x + 8 + i * bw, y + h - 4 - bh,
                              x + 8 + (i + 1) * bw - 4, y + h - 4], radius=2,
                             fill=c, outline=OUTLINE, width=2)
    dr.line([(x + 6, y + 4), (x + w - 10, y + h - 8)], fill=RED, width=3)
    dr.polygon([(x + w - 14, y + h - 12), (x + w - 4, y + h - 12),
                (x + w - 9, y + h - 2)], fill=RED, outline=OUTLINE, width=1)


def scene_skyline_line(dr, x, y, w, h):
    """Dark city blocks with glowing windows + red falling chart line."""
    dr.rectangle([x, y, x + w, y + h], fill=(32, 40, 58))
    for bx, bw, bh in [(4, 24, 16), (32, 20, 22), (56, 28, 13), (88, 22, 19),
                       (114, 26, 15), (144, 22, 21), (170, 18, 12)]:
        dr.rectangle([x + bx, y + h - 4 - bh, x + bx + bw, y + h - 4],
                     fill=(16, 22, 36), outline=OUTLINE, width=2)
        for wy in range(y + h - bh + 2, y + h - 8, 7):
            for wx in range(x + bx + 4, x + bx + bw - 4, 7):
                if (wx + wy) % 14 == 0:
                    dr.rectangle([wx, wy, wx + 3, wy + 3], fill=(255, 205, 95))
    dr.line([(x + 4, y + 5), (x + w // 2, y + 13), (x + w - 6, y + h - 8)],
            fill=(240, 80, 60), width=3)


def scene_train_halt(dr, x, y, w, h):
    """Blue train front with thick outline + big red X (halted)."""
    dr.rectangle([x, y, x + w, y + h], fill=(240, 234, 216))
    dr.rounded_rectangle([x + 60, y + 2, x + w - 60, y + h - 6], radius=5,
                         fill=(62, 86, 128), outline=OUTLINE, width=3)
    dr.rounded_rectangle([x + 70, y + 6, x + w - 70, y + 13], radius=2,
                         fill=(205, 224, 242), outline=OUTLINE, width=1)
    dr.rectangle([x + 70, y + 16, x + w - 70, y + 19], fill=(214, 178, 70))
    dr.line([(x + 14, y + h - 3), (x + w - 14, y + h - 3)], fill=(70, 70, 70), width=3)
    # big red X over the right side
    cx0, cy0 = x + w - 34, y + 3
    dr.line([(cx0, cy0), (cx0 + 20, cy0 + 20)], fill=RED, width=5)
    dr.line([(cx0 + 20, cy0), (cx0, cy0 + 20)], fill=RED, width=5)


def scene_sun(dr, x, y, w, h):
    """Big cartoon sun: bold disc, thick rays, red thermometer bar."""
    dr.rectangle([x, y, x + w, y + h], fill=(252, 228, 164))
    cx, cy = x + w // 2 - 8, y + h // 2
    for k in range(10):
        a = k * math.pi / 5
        dr.line([(cx + int(15 * math.cos(a)), cy + int(15 * math.sin(a))),
                 (cx + int(22 * math.cos(a)), cy + int(22 * math.sin(a)))],
                fill=(232, 138, 40), width=3)
    dr.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=(242, 122, 34),
               outline=OUTLINE, width=2)
    dr.ellipse([cx - 8, cy - 8, cx - 1, cy - 1], fill=(255, 205, 110))
    # thermometer bar (right)
    dr.rounded_rectangle([x + w - 18, y + 3, x + w - 10, y + h - 3], radius=3,
                         fill=WHITE, outline=OUTLINE, width=2)
    dr.rectangle([x + w - 16, y + h - 9, x + w - 12, y + h - 5], fill=RED)
    dr.ellipse([x + w - 19, y + h - 9, x + w - 9, y + h - 1], fill=RED,
               outline=OUTLINE, width=1)


def scene_gavel(dr, x, y, w, h):
    """Courthouse triangle + chunky gavel with thick outlines."""
    dr.rectangle([x, y, x + w, y + h], fill=(240, 234, 216))
    dr.polygon([(x + 8, y + 9), (x + 52, y + 1), (x + 96, y + 9)],
               fill=NAVY, outline=OUTLINE, width=2)
    for i in range(3):
        cx = x + 18 + i * 26
        dr.rectangle([cx, y + 11, cx + 7, y + h - 3], fill=NAVY, outline=OUTLINE, width=1)
    # gavel (right): angled head + handle
    dr.rounded_rectangle([x + w - 52, y + 4, x + w - 22, y + 13], radius=3,
                         fill=(132, 92, 46), outline=OUTLINE, width=2)
    dr.rectangle([x + w - 40, y + 12, x + w - 34, y + h - 4], fill=(96, 64, 30),
                 outline=OUTLINE, width=1)
    dr.rectangle([x + w - 48, y + h - 5, x + w - 26, y + h - 2], fill=(120, 84, 40),
                 outline=OUTLINE, width=1)


def scene_scales(dr, x, y, w, h):
    """Gold balance scales, tilted beam, thick outlines."""
    dr.rectangle([x, y, x + w, y + h], fill=(240, 234, 216))
    cx = x + w // 2
    dr.rectangle([cx - 2, y + 3, cx + 2, y + h - 4], fill=NAVY, outline=OUTLINE, width=1)
    dr.line([(cx - 36, y + 6), (cx + 36, y + 10)], fill=NAVY, width=3)
    for s, py in ((-1, 6), (1, 10)):
        px = cx + s * 30
        dr.line([(px, py), (px - 9, py + 12)], fill=NAVY, width=2)
        dr.line([(px, py), (px + 9, py + 12)], fill=NAVY, width=2)
        dr.polygon([(px - 13, py + 12), (px + 13, py + 12), (px, py + 19)],
                   fill=GOLD, outline=OUTLINE, width=2)
    dr.ellipse([cx - 5, y + 2, cx + 5, y + 9], fill=GOLD, outline=OUTLINE, width=1)


def scene_folder(dr, x, y, w, h):
    """Manila folder with white paper + red SECRET stamp band."""
    dr.rectangle([x, y, x + w, y + h], fill=(240, 234, 216))
    dr.rounded_rectangle([x + 52, y + 6, x + w - 52, y + h - 3], radius=3,
                         fill=(206, 168, 96), outline=OUTLINE, width=2)
    dr.rectangle([x + 52, y + 3, x + 88, y + 8], fill=(206, 168, 96),
                 outline=OUTLINE, width=1)
    dr.rectangle([x + 60, y + 10, x + w - 60, y + h - 7], fill=(252, 248, 238),
                 outline=OUTLINE, width=1)
    dr.line([(x + 66, y + 15), (x + w - 66, y + 15)], fill=MUTED, width=2)
    dr.line([(x + 66, y + 20), (x + w - 76, y + 20)], fill=MUTED, width=2)
    dr.rectangle([x + w // 2 - 30, y + h - 12, x + w // 2 + 30, y + h - 3],
                 fill=RED, outline=OUTLINE, width=1)
    dr.text((x + w // 2 - 24, y + h - 11), "SECRET", font=sans(9), fill=WHITE)


def scene_intercept(dr, x, y, w, h):
    """Night sky, two missile trails converging into a cartoon starburst."""
    dr.rectangle([x, y, x + w, y + h], fill=(18, 34, 60))
    _stars(dr, x, y, w, h, [(14, 6, 1), (52, 10, 2), (100, 5, 1), (160, 8, 1)])
    bx, by = x + w // 2, y + 10
    dr.line([(x + 8, y + h - 6), (bx, by)], fill=(245, 205, 100), width=2)
    dr.line([(x + w - 8, y + h - 8), (bx, by)], fill=(130, 185, 245), width=2)
    for k in range(8):
        a = k * math.pi / 4
        dr.line([(bx, by), (bx + int(13 * math.cos(a)), by + int(13 * math.sin(a)))],
                fill=(255, 195, 70), width=2)
    dr.ellipse([bx - 5, by - 5, bx + 5, by + 5], fill=(255, 232, 150),
               outline=OUTLINE, width=1)
    dr.arc([x + w // 2 - 34, y + h - 18, x + w // 2 + 34, y + h + 8], 180, 360,
           fill=(130, 205, 175), width=3)


def scene_price_tag(dr, x, y, w, h):
    """White price tag, thick outline, WAS $9 struck through, NOW $7 bold.
    (The tag is the scene itself; the red COURT RULING badge now lives in
    the card's text zone and never touches it.)"""
    dr.rectangle([x, y, x + w, y + h], fill=(240, 234, 216))
    dr.rounded_rectangle([x + 34, y + 3, x + w - 34, y + h - 3], radius=6,
                         fill=WHITE, outline=OUTLINE, width=3)
    dr.ellipse([x + 38, y + 9, x + 45, y + 16], fill=(200, 200, 200),
               outline=OUTLINE, width=1)
    tf = sans(11)
    dr.text((x + 52, y + 7), "WAS $9 · NOW $7", font=tf, fill=INK)
    dr.line([(x + 53, y + 13), (x + 99, y + 13)], fill=RED, width=3)


# ================= map =================

def draw_map(dr, x, y, w, h):
    """Stylised continents with thick outlines + big numbered pins."""
    land = (172, 188, 150)
    land_dk = (148, 166, 124)
    sea = (216, 230, 224)
    dr.rectangle([x, y, x + w, y + h], fill=sea, outline=NAVY, width=1)
    # rough continent blobs (own coordinates, sized for 388x158)
    dr.polygon([(x + 18, y + 28), (x + 70, y + 12), (x + 118, y + 20),
                (x + 128, y + 46), (x + 96, y + 64), (x + 52, y + 60),
                (x + 22, y + 50)], fill=land, outline=NAVY, width=2)  # N America
    dr.polygon([(x + 104, y + 76), (x + 132, y + 72), (x + 146, y + 94),
                (x + 132, y + 126), (x + 112, y + 116), (x + 102, y + 94)],
               fill=land, outline=NAVY, width=2)  # S America
    dr.polygon([(x + 182, y + 16), (x + 208, y + 10), (x + 222, y + 24),
                (x + 210, y + 40), (x + 188, y + 38)], fill=land_dk,
               outline=NAVY, width=2)  # Europe
    dr.polygon([(x + 184, y + 50), (x + 214, y + 46), (x + 232, y + 64),
                (x + 226, y + 94), (x + 204, y + 108), (x + 188, y + 84),
                (x + 180, y + 62)], fill=land, outline=NAVY, width=2)  # Africa
    dr.polygon([(x + 226, y + 14), (x + 300, y + 8), (x + 348, y + 20),
                (x + 352, y + 44), (x + 318, y + 60), (x + 268, y + 56),
                (x + 238, y + 38)], fill=land, outline=NAVY, width=2)  # Asia
    dr.polygon([(x + 306, y + 106), (x + 338, y + 102), (x + 348, y + 118),
                (x + 328, y + 130), (x + 306, y + 124)], fill=land,
               outline=NAVY, width=2)  # Oceania
    pins = {1: (204, 24), 2: (336, 38), 3: (260, 62), 4: (286, 52),
            5: (66, 42), 6: (90, 32), 7: (192, 40), 8: (332, 114),
            9: (326, 64), 10: (322, 28), 11: (78, 58), 12: (242, 48),
            13: (316, 124)}
    f = sans(11)
    for n, (px, py) in pins.items():
        cx, cy = x + px - 9, y + py - 9
        dr.ellipse([cx + 1, cy + 2, cx + 19, cy + 20], fill=(0, 0, 0, 0))
        dr.ellipse([cx, cy, cx + 18, cy + 18], fill=RED, outline=WHITE, width=2)
        dr.ellipse([cx, cy, cx + 18, cy + 18], outline=OUTLINE, width=1)
        t = str(n)
        twd = dr.textlength(t, font=f)
        dr.text((cx + (18 - twd) / 2, cy + 3), t, font=f, fill=WHITE)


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
         deck="Nasdaq −2.37%, S&P −1.47%. Nvidia −7.81%.",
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
    dict(n=13, place="AUSTRALIA · COURTS", tag="OFFICIAL", badge="COURT RULING", scene="tag",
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
    dr.rectangle([0, 0, W, 106], fill=NAVY)
    dr.rectangle([0, 104, W, 106], fill=GOLD)
    kick = "ONE DAY · ONE PAGE · ALL TIMES UTC"
    kf = sans(13)
    dr.text(((W - dr.textlength(kick, font=kf)) / 2, 8), kick, font=kf, fill=GOLD_LT)
    tf = serif(50)
    title = "Friday 4 December 2026"
    dr.text(((W - dr.textlength(title, font=tf)) / 2, 24), title, font=tf, fill=WHITE)
    tick = ("Kyiv mourns its 13 · Kim comes home by train · Mines in Hormuz · "
            "India's surprise rate hike · US payrolls fall 6,000 · Sydney bakes at 41.7°C")
    sf = sans(13)
    fit_or_flag(dr, tick, sf, 1000, "masthead ticker")
    dr.text(((W - dr.textlength(tick, font=sf)) / 2, 86), tick, font=sf, fill=(210, 216, 228))
    rf = sans(11)
    r1 = "28 STORIES · 6 CONTINENTS"
    r2 = "EVERY ITEM DATED 4 DEC"
    dr.text((W - 12 - dr.textlength(r1, font=rf), 10), r1, font=rf, fill=GOLD_LT)
    dr.text((W - 12 - dr.textlength(r2, font=rf), 24), r2, font=rf, fill=WHITE)


def section_numbers(dr, y0=110, h=44):
    dr.rectangle([0, y0, W, y0 + h], fill=CREAM)
    dr.line([(0, y0), (W, y0)], fill=NAVY, width=2)
    dr.line([(0, y0 + h), (W, y0 + h)], fill=NAVY, width=2)
    lf = sans(12)
    dr.text((12, y0 + 6), "FRIDAY IN", font=lf, fill=NAVY, stroke_width=1, stroke_fill=NAVY)
    dr.text((12, y0 + 22), "NUMBERS", font=lf, fill=NAVY, stroke_width=1, stroke_fill=NAVY)
    x0, x1 = 150, 1012
    slot = (x1 - x0) / 6.0
    vf = serif(22)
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
        dr.text((cx - lw / 2, y0 + 28), lab2, font=lf2, fill=MUTED)
        if i:
            dr.line([(x0 + slot * i, y0 + 7), (x0 + slot * i, y0 + h - 7)],
                    fill=(200, 192, 172), width=1)


def section_utc(dr, y0=158, h=32):
    dr.rectangle([0, y0, W, y0 + h], fill=TEAL)
    # sun (dawn) at left, moon (night) at right
    dr.ellipse([14, y0 + 10, 28, y0 + 24], fill=GOLD_LT)
    dr.ellipse([1002, y0 + 9, 1014, y0 + 23], fill=(235, 232, 210))
    dr.ellipse([1006, y0 + 7, 1018, y0 + 21], fill=TEAL)
    lf = sans(12)
    lab = "THE DAY IN UTC"
    dr.text((34, y0 + 9), lab, font=lf, fill=WHITE, stroke_width=1, stroke_fill=WHITE)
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
        dr.text((cx - ww / 2, y0 + 17), what, font=tf, fill=(220, 240, 236))


def draw_hero(dr, hero, x, y, w, h):
    """Hero card: clean scene on top, then badge row (badge + pill),
    then num + place row, headline, deck, WHY IT MATTERS, source.
    No badge ever touches the artwork."""
    dr.rectangle([x, y, x + w, y + h], fill=CREAM_CARD, outline=NAVY, width=1)
    SCENES[hero["scene"]](dr, x + 1, y + 1, w - 2, 80)
    # badge row: red data badge left, status pill right
    by = y + 84
    badge(dr, x + 8, by, hero["badge"], size=11)
    pw = pill_w(dr, hero["tag"], size=11)
    pill(dr, x + w - 8 - pw, by, hero["tag"], size=11)
    # num + place row
    my = y + 104
    num_badge(dr, x + 8, my, hero["n"])
    mf = sans(11)
    dr.text((x + 29, my + 2), hero["place"], font=mf, fill=INK, stroke_width=1, stroke_fill=INK)
    # headline
    cy = y + 123
    hf = serif(19)
    lines = wrap(dr, hero["head"], hf, w - 16)
    cy = draw_wrapped(dr, x + 8, cy, lines, hf, NAVY, 20, max_lines=2)
    cy += 2
    df = sans(12)
    dlines = wrap(dr, hero["deck"], df, w - 16)
    cy = draw_wrapped(dr, x + 8, cy, dlines, df, INK, 13, max_lines=2)
    cy += 2
    why = "WHY IT MATTERS: " + hero["why"]
    wf = sans(12)
    fit_or_flag(dr, why, wf, w - 16, "hero why %d" % hero["n"])
    dr.text((x + 8, cy), "WHY IT MATTERS: ", font=wf, fill=RED, stroke_width=1, stroke_fill=RED)
    px = x + 8 + dr.textlength("WHY IT MATTERS: ", font=wf)
    dr.text((px, cy), hero["why"], font=wf, fill=INK)
    cy += 13 + 2
    sf = sans(11)
    dr.text((x + 8, cy), hero["src"], font=sf, fill=MUTED)
    if cy + 11 > y + h:
        _overflow.append("hero %d content overflows card" % hero["n"])


def draw_medium(dr, med, x, y, w, h):
    """Medium card: clean mini-scene on top, then badge row (badge + pill),
    then num + full PLACE · FIELD row, headline, deck, source.
    No badge ever touches the artwork."""
    dr.rectangle([x, y, x + w, y + h], fill=CREAM_CARD, outline=NAVY, width=1)
    SCENES[med["scene"]](dr, x + 1, y + 1, w - 2, 27)
    # badge row: red data badge left, status pill right (10px fits all pairs)
    by = y + 30
    badge(dr, x + 6, by, med["badge"], size=10, h=16)
    pw = pill_w(dr, med["tag"], size=10)
    pill(dr, x + w - 6 - pw, by, med["tag"], size=10, h=16)
    # num + full PLACE · FIELD row (no truncation — pill moved to badge row)
    my = y + 48
    num_badge(dr, x + 6, my, med["n"], d=16)
    mf = sans(11)
    fit_or_flag(dr, med["place"], mf, w - 30, "medium place %d" % med["n"])
    dr.text((x + 26, my + 2), med["place"], font=mf, fill=INK)
    # headline
    cy = y + 66
    hf = serif(14)
    lines = wrap(dr, med["head"], hf, w - 12)
    cy = draw_wrapped(dr, x + 6, cy, lines, hf, NAVY, 14, max_lines=2)
    cy += 1
    df = sans(11)
    dlines = wrap(dr, med["deck"], df, w - 12)
    cy = draw_wrapped(dr, x + 6, cy, dlines, df, INK, 12, max_lines=2)
    cy += 1
    sf = sans(10)
    dr.text((x + 6, cy), med["src"], font=sf, fill=MUTED)
    if cy + 10 > y + h:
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


def section_datecheck(dr, y0=888, h=56):
    dr.rectangle([12, y0, W - 12, y0 + h], fill=WHITE, outline=RED, width=2)
    hf = sans(12)
    dr.text((22, y0 + 4), "DATE CHECK — NOT 4 DECEMBER, SO LEFT OUT",
            font=hf, fill=RED, stroke_width=1, stroke_fill=RED)
    bf = sans(11)
    lines = wrap(dr, DATE_CHECK, bf, W - 44)
    draw_wrapped(dr, 22, y0 + 19, lines, bf, INK, 12, max_lines=3)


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
    hx, hw, hh = 12, 328, 220
    for i, hero in enumerate(HEROES):
        draw_hero(dr, hero, hx + i * (hw + 8), 196, hw, hh)
    mx, mw, mh = 12, 195, 132
    for r in range(2):
        for c in range(5):
            med = MEDIUMS[r * 5 + c]
            draw_medium(dr, med, mx + c * (mw + 6), 422 + r * (mh + 6), mw, mh)
    # map card + ALSO panel
    my = 694
    dr.rectangle([12, my, 12 + 400, my + 190], fill=CREAM_CARD, outline=NAVY, width=2)
    hf = sans(12)
    dr.text((22, my + 6), "WHERE IT HAPPENED", font=hf, fill=NAVY, stroke_width=1, stroke_fill=NAVY)
    cf = sans(11)
    cap = "Pins = story nos. 1–13"
    dr.text((12 + 400 - 10 - dr.textlength(cap, font=cf), my + 7), cap, font=cf, fill=MUTED)
    draw_map(dr, 12 + 6, my + 26, 388, 158)
    section_also(dr, 420, my, 592, 190)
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
