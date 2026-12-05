#!/usr/bin/env python3
"""Render the Friday 4 December 2026 news-in-one-image entry.

Draws a 1024x1024 PNG with PIL: header, numbers strip, UTC strip,
three hero cards, ten medium cards, a world-map card, a markets card,
a slim ALSO index, a DATE CHECK box and a footer. Every scene is drawn
with plain PIL shapes; no photos, no network, no randomness, no clock,
so two runs write identical bytes.
"""

import hashlib
import io
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = os.path.join(HERE, "fonts")
OUT_PATH = os.path.join(HERE, "entry.png")

PAGE_W = 1024
PAGE_H = 1024
EDGE = 14

PAPER = (215, 230, 242)
INK = (17, 24, 39)
SOFT_INK = (55, 65, 81)
FAINT = (107, 114, 128)
CARD = (255, 255, 255)
CARD_LINE = (148, 163, 184)
NAVY = (22, 41, 77)
NAVY_SOFT = (38, 64, 110)
NAVY_DEEP = (16, 26, 50)
RED = (185, 28, 28)
RED_SOFT = (253, 236, 236)
GREEN = (22, 101, 52)
LILAC = (233, 228, 245)
GOLD = (212, 160, 23)
GOLD_DARK = (146, 106, 12)
SAND = (232, 220, 195)
LEAF = (168, 200, 160)
SKY = (127, 168, 201)
CORAL = (224, 101, 95)
TEAL = (20, 82, 74)
TEAL_MID = (38, 110, 100)

FAILURES = []


def note_failure(msg):
    FAILURES.append(msg)


def font_serif(size):
    return ImageFont.truetype(os.path.join(FONT_DIR, "PlayfairDisplay.ttf"), size)


def font_body(size):
    return ImageFont.truetype(os.path.join(FONT_DIR, "Inter.ttf"), size)


def text_w(draw, text, font, stroke=0):
    # This Pillow build's textlength takes no stroke_width argument; the
    # 1px stroke used when drawing only widens glyphs by ~2px total, which
    # the layout padding absorbs.
    return draw.textlength(text, font=font)


def wrap_lines(draw, text, font, width, stroke=0):
    """Greedy word wrap; returns lines that each fit inside width."""
    words = text.split()
    if not words:
        return [""]
    lines = []
    current = words[0]
    for word in words[1:]:
        trial = current + " " + word
        if text_w(draw, trial, font, stroke) <= width:
            current = trial
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def draw_lines(draw, x, y, lines, font, fill, leading, stroke=0):
    """Draw lines top-down; returns the y just below the last line."""
    for line in lines:
        draw.text((x, y), line, font=font, fill=fill, stroke_width=stroke)
        y += leading
    return y


def draw_wrapped(draw, x, y, text, font, width, fill, leading, stroke=0, max_lines=None):
    """Wrap text to width and draw it; records a failure if it overflows."""
    lines = wrap_lines(draw, text, font, width, stroke)
    if max_lines is not None and len(lines) > max_lines:
        note_failure("overflow: %r wrapped to %d lines (max %d)"
                     % (text[:48], len(lines), max_lines))
        lines = lines[:max_lines]
    end_y = draw_lines(draw, x, y, lines, font, fill, leading, stroke)
    return end_y, lines


def draw_lead_para(draw, x, y, width, lead, body, lead_font, body_font,
                   lead_fill, fill, leading, max_lines=2):
    """Paragraph whose first line starts with a coloured lead-in phrase."""
    lead_w = text_w(draw, lead, lead_font, 1)
    tokens = body.split()
    lines = []
    current = ""
    room = width - lead_w
    for token in tokens:
        trial = (current + " " + token).strip()
        if text_w(draw, trial, body_font) <= room:
            current = trial
        else:
            lines.append(current)
            current = token
            room = width
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        note_failure("overflow: lead para %r wrapped to %d lines (max %d)"
                     % (body[:48], len(lines), max_lines))
        lines = lines[:max_lines]
    yy = y
    for i, line in enumerate(lines):
        if i == 0:
            draw.text((x, yy), lead, font=lead_font, fill=lead_fill, stroke_width=1)
            draw.text((x + lead_w, yy), line, font=body_font, fill=fill)
        else:
            draw.text((x, yy), line, font=body_font, fill=fill)
        yy += leading
    return yy


def draw_badge(draw, x, y, text, font):
    """Small red pill with white text; returns its right edge."""
    pad_x = 7
    pad_y = 3
    tw = text_w(draw, text, font, 1)
    box = [x, y, x + tw + pad_x * 2, y + font.size + pad_y * 2]
    draw.rounded_rectangle(box, radius=8, fill=RED)
    draw.text((x + pad_x, y + pad_y - 1), text, font=font, fill=(255, 255, 255),
              stroke_width=1)
    return box[2]


def draw_badge_right(draw, right, y, text, font):
    """Red pill right-aligned to x=right; returns its left edge."""
    pad_x = 7
    pad_y = 3
    tw = text_w(draw, text, font, 1)
    w = tw + pad_x * 2
    box = [right - w, y, right, y + font.size + pad_y * 2]
    draw.rounded_rectangle(box, radius=8, fill=RED)
    draw.text((right - w + pad_x, y + pad_y - 1), text, font=font,
              fill=(255, 255, 255), stroke_width=1)
    return box[0]


def falling_bars(draw, x, y, w, h, fractions, colors):
    """Descending bar chart with a red trend line across the bar tops."""
    n = len(fractions)
    bw = w // (n + 1)
    base = y + h - 6
    tops = []
    for i, frac in enumerate(fractions):
        bx = x + 6 + i * bw
        top = base - int((h - 14) * frac)
        draw.rectangle([bx, top, bx + bw - 3, base], fill=colors[i % len(colors)])
        tops.append((bx + (bw - 3) // 2, top - 3))
    draw.line(tops, fill=RED, width=3)


# ---------------------------------------------------------------- scenes
# Each painter fills the box (x, y, w, h) with a small drawn scene.
# All coordinates are relative to the box; nothing here reads the clock
# or any random source, so the output is deterministic.

def scene_padlock(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    falling_bars(draw, x + w // 2 - 8, y + 4, w // 2 + 2, h - 8,
                 [0.85, 0.62, 0.72, 0.45, 0.55, 0.30], [CORAL, SKY])
    lw = max(18, int(w * 0.10))
    lh = int(h * 0.66)
    lx = x + 10
    ly = y + h - lh - 4
    draw.arc([lx + lw // 4, ly - lh // 3, lx + 3 * lw // 4, ly + lh // 6],
             start=180, end=0, fill=GOLD, width=3)
    draw.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=3, fill=GOLD)
    draw.ellipse([lx + lw // 2 - 3, ly + lh // 3, lx + lw // 2 + 3,
                  ly + lh // 3 + 6], fill=NAVY)
    draw.rectangle([lx + lw // 2 - 1, ly + lh // 3 + 5, lx + lw // 2 + 1,
                    ly + lh - 6], fill=NAVY)


def scene_briefcase(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=SAND)
    falling_bars(draw, x + w // 2 - 8, y + 4, w // 2 + 2, h - 8,
                 [0.9, 0.7, 0.78, 0.5, 0.6, 0.35], [NAVY, (90, 110, 150)])
    bw = max(26, int(w * 0.12))
    bh = int(h * 0.62)
    bx = x + 12
    by = y + h - bh - 4
    draw.arc([bx + bw // 3, by - bh // 4, bx + 2 * bw // 3, by + bh // 6],
             start=180, end=0, fill=(90, 66, 36), width=3)
    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=3, fill=(122, 90, 51))
    draw.rectangle([bx, by + bh // 2, bx + bw, by + bh // 2 + 3], fill=(90, 66, 36))
    draw.rectangle([bx + bw // 2 - 3, by + bh // 2, bx + bw // 2 + 3,
                    by + bh // 2 + 5], fill=GOLD)


def scene_skyline(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(27, 42, 74))
    tops = [0.55, 0.75, 0.45, 0.85, 0.60, 0.70, 0.50]
    bw = w // 8
    base = y + h
    for i, frac in enumerate(tops):
        bx = x + 4 + i * bw
        top = base - int(h * frac)
        draw.rectangle([bx, top, bx + bw - 3, base], fill=NAVY_DEEP)
        wy = top + 6
        while wy < base - 4:
            for wx in (bx + 3, bx + bw - 8):
                if (wx + wy) % 3 == 0:
                    draw.rectangle([wx, wy, wx + 3, wy + 4], fill=(240, 200, 90))
            wy += 9
    draw.line([(x + 8, y + 10), (x + w // 2, y + h // 2),
               (x + w - 8, y + h - 12)], fill=RED, width=3)


def scene_fire(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(32, 36, 44))
    for r in range(2):
        for c in range(4):
            draw.rectangle([x + 10 + c * 12, y + 8 + r * 11,
                            x + 18 + c * 12, y + 15 + r * 11],
                           fill=(240, 200, 90))
    fx = x + w - 42
    draw.polygon([(fx, y + h - 6), (fx + 14, y + 12), (fx + 28, y + h - 6)],
                 fill=(220, 60, 40))
    draw.polygon([(fx + 6, y + h - 6), (fx + 14, y + 24), (fx + 22, y + h - 6)],
                 fill=(245, 160, 40))


def scene_columns(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(239, 230, 208))
    draw.polygon([(x + 8, y + 14), (x + w // 2, y + 2), (x + w - 8, y + 14)],
                 fill=NAVY_SOFT)
    for i in range(3):
        cx = x + 16 + i * 18
        draw.rectangle([cx - 2, y + 16, cx + 10, y + 19], fill=NAVY_SOFT)
        draw.rectangle([cx, y + 19, cx + 8, y + h - 6], fill=NAVY_SOFT)
    draw.rectangle([x + 8, y + h - 6, x + w - 8, y + h - 3], fill=NAVY_SOFT)


def scene_scales(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(233, 223, 200))
    cx = x + w // 2
    draw.rectangle([cx - 1, y + 6, cx + 1, y + h - 6], fill=(90, 66, 36))
    draw.rectangle([x + 10, y + 10, x + w - 10, y + 12], fill=(90, 66, 36))
    for sx in (x + 14, x + w - 28):
        draw.line([(sx + 6, y + 12), (sx, y + h - 8)], fill=(90, 66, 36), width=1)
        draw.line([(sx + 6, y + 12), (sx + 12, y + h - 8)], fill=(90, 66, 36), width=1)
        draw.pieslice([sx - 1, y + h - 10, sx + 13, y + h - 2], start=0, end=180,
                      fill=(122, 90, 51))


def scene_rocket(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(16, 26, 48))
    for sx, sy in [(8, 6), (30, 12), (52, 5), (70, 16), (20, 22), (62, 26)]:
        if sx < w - 2 and sy < h - 2:
            draw.ellipse([x + sx, y + sy, x + sx + 2, y + sy + 2],
                         fill=(255, 255, 255))
    rw = 12
    rx = x + w // 2 - rw // 2
    top = y + 3
    mid = y + h // 3
    bot = y + h - 3
    draw.polygon([(rx, top), (rx + rw // 2, mid), (rx + rw, top)],
                 fill=(240, 240, 240))
    draw.rectangle([rx, mid, rx + rw, bot - 6], fill=(240, 240, 240))
    draw.polygon([(rx - 4, bot - 6), (rx, bot - 12), (rx, bot - 4)], fill=RED)
    draw.polygon([(rx + rw, bot - 6), (rx + rw, bot - 12), (rx + rw + 4, bot - 4)],
                 fill=RED)
    draw.polygon([(rx + 3, bot - 6), (rx + rw // 2, bot), (rx + rw - 3, bot - 6)],
                 fill=(245, 160, 40))


def scene_roofs(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(46, 93, 70))
    cx = x + w // 2
    for wf, yf in [(0.24, 0.30), (0.36, 0.52), (0.48, 0.74)]:
        rw = int(w * wf)
        ry = y + int(h * yf)
        rh = max(6, int(h * 0.16))
        draw.polygon([(cx - rw // 2, ry), (cx, ry - rh), (cx + rw // 2, ry)],
                     fill=(122, 90, 51))
        draw.rectangle([cx - rw // 2 + 3, ry, cx + rw // 2 - 3, ry + 4],
                       fill=(90, 66, 36))


def scene_chip(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=NAVY)
    cx, cy = x + w // 2 - 14, y + h // 2 - 14
    for i in range(5):
        draw.rectangle([cx - 6, cy + 2 + i * 5, cx - 2, cy + 4 + i * 5], fill=GOLD)
        draw.rectangle([cx + 30, cy + 2 + i * 5, cx + 34, cy + 4 + i * 5], fill=GOLD)
    draw.rectangle([cx, cy, cx + 28, cy + 28], fill=NAVY_DEEP, outline=GOLD, width=2)
    draw.rectangle([cx + 9, cy + 9, cx + 19, cy + 19], fill=GOLD)


def scene_waves(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(229, 217, 184))
    draw.ellipse([x - 10, y + h - 18, x + 40, y + h], fill=(64, 130, 180))
    draw.ellipse([x + 24, y + h - 12, x + 74, y + h], fill=(48, 105, 155))
    draw.ellipse([x + 58, y + h - 20, x + w + 8, y + h], fill=(64, 130, 180))


def scene_screen(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(35, 35, 35))
    draw.rectangle([x + 10, y + 6, x + w - 10, y + h - 10],
                   outline=(200, 200, 200), width=2)
    draw.line([(x + 14, y + h - 14), (x + w // 3, y + 12),
               (x + w // 2, y + h - 18), (x + 2 * w // 3, y + 10),
               (x + w - 14, y + h - 16)], fill=(220, 60, 40), width=3)


def scene_barrel(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=TEAL)
    bx = x + w // 2 - 14
    draw.rounded_rectangle([bx, y + 6, bx + 28, y + h - 6], radius=5, fill=TEAL_MID)
    draw.rectangle([bx, y + 12, bx + 28, y + 15], fill=(16, 60, 54))
    draw.rectangle([bx, y + h - 14, bx + 28, y + h - 11], fill=(16, 60, 54))


def scene_goldbars(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(240, 230, 200))
    bh = max(6, h // 4)
    for row in range(3):
        yy = y + h - (row + 1) * bh
        for i in range(3 - row):
            bx = x + 10 + i * 16 + row * 8
            draw.polygon([(bx, yy + bh - 2), (bx + 2, yy), (bx + 12, yy),
                          (bx + 14, yy + bh - 2)], fill=GOLD)


# ---------------------------------------------------------------- map
# Stylised continents in a 100x36 grid, plus numbered story pins.
# Coordinates are hand-placed approximations, not traced data.

LAND = [
    [(3, 5), (12, 3), (24, 5), (29, 9), (27, 14), (21, 17), (14, 20), (7, 17), (3, 12)],
    [(31, 2), (35, 1), (36, 4), (32, 5)],
    [(25, 21), (31, 20), (35, 24), (33, 30), (29, 33), (25, 27)],
    [(47, 5), (55, 4), (57, 8), (51, 11), (47, 9)],
    [(47, 14), (57, 13), (61, 19), (57, 27), (51, 28), (47, 20)],
    [(59, 3), (73, 2), (89, 5), (95, 10), (91, 15), (83, 18), (75, 16), (67, 13), (59, 8)],
    [(81, 22), (87, 23), (85, 26), (81, 25)],
    [(83, 29), (93, 28), (95, 32), (87, 34), (83, 31)],
]
PINS = [
    (1, 32, 15), (2, 22, 11), (3, 28, 8), (4, 63, 6), (5, 87, 22),
    (6, 89, 11), (7, 25, 19), (8, 84, 27), (10, 57, 17),
]


def paint_map(draw, x, y, w, h):
    """Draw the stylised world map with numbered pins inside the box."""
    sx = w / 100.0
    sy = h / 36.0
    for poly in LAND:
        pts = [(x + px * sx, y + py * sy) for px, py in poly]
        draw.polygon(pts, fill=LEAF)
    pin_font = font_body(9)
    for num, gx, gy in PINS:
        cx, cy = x + gx * sx, y + gy * sy
        draw.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], fill=RED,
                     outline=(255, 255, 255), width=1)
        label = str(num)
        tw = text_w(draw, label, pin_font, 1)
        draw.text((cx - tw / 2, cy - 5), label, font=pin_font,
                  fill=(255, 255, 255), stroke_width=1)


# ---------------------------------------------------------------- cards

def meta_line(draw, x, y, width, number, place, tag="Confirmed"):
    """One meta row: red number + place, green tag right-aligned."""
    num_font = font_body(11)
    place_font = font_body(11)
    tag_font = font_body(11)
    num = str(number)
    draw.text((x, y), num, font=num_font, fill=RED, stroke_width=1)
    nx = x + text_w(draw, num, num_font, 1) + 5
    draw.text((nx, y), "· " + place, font=place_font, fill=SOFT_INK)
    tw = text_w(draw, tag, tag_font)
    draw.text((x + width - tw, y), tag, font=tag_font, fill=GREEN)


def hero_card(draw, x, y, w, h, story):
    """A hero card: scene, badge, meta, serif headline, deck, why, source."""
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE, width=1)
    scene_h = 62
    story["scene"](draw, x + 1, y + 1, w - 2, scene_h)
    draw_badge_right(draw, x + w - 8, y + 8, story["badge"], font_body(12))
    pad = 12
    inner = w - pad * 2
    meta_line(draw, x + pad, y + 68, inner, story["num"], story["place"])
    end_y, _ = draw_wrapped(draw, x + pad, y + 86, story["headline"],
                            font_serif(22), inner, INK, 24, stroke=1, max_lines=2)
    end_y, _ = draw_wrapped(draw, x + pad, end_y + 3, story["deck"],
                            font_body(13), inner, INK, 15, max_lines=3)
    end_y = draw_lead_para(draw, x + pad, end_y + 3, inner, "Why it matters: ",
                           story["why"], font_body(12), font_body(12),
                           RED, INK, 14, max_lines=2)
    draw.text((x + pad, end_y + 3), story["source"], font=font_body(10), fill=FAINT)
    if end_y + 3 + 10 > y + h - 2:
        note_failure("hero %s overflows its card" % story["num"])


def medium_card(draw, x, y, w, h, story):
    """A medium card: small scene, badge, meta, headline, explain, source."""
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE, width=1)
    scene_h = 28
    story["scene"](draw, x + 1, y + 1, w - 2, scene_h)
    draw_badge_right(draw, x + w - 6, y + 6, story["badge"], font_body(10))
    pad = 8
    inner = w - pad * 2
    meta_line(draw, x + pad, y + 32, inner, story["num"], story["place"])
    end_y, _ = draw_wrapped(draw, x + pad, y + 45, story["headline"],
                            font_body(13), inner, INK, 15, stroke=1, max_lines=2)
    end_y, _ = draw_wrapped(draw, x + pad, end_y + 2, story["explain"],
                            font_body(10), inner, INK, 11, max_lines=3)
    draw.text((x + pad, end_y + 2), story["source"], font=font_body(9), fill=FAINT)
    if end_y + 2 + 9 > y + h - 2:
        note_failure("medium %s overflows its card" % story["num"])


def markets_card(draw, x, y, w, h):
    """One framed card holding the three Dec 4 market closes."""
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE, width=1)
    draw.text((x + 12, y + 8), "Markets · 4 Dec close", font=font_body(13),
              fill=INK, stroke_width=1)
    cols = [
        ("BITCOIN", "$45,500", "↓ 13.9%", RED, "4 Dec 2026 · 23:59 UTC", "coin"),
        ("GOLD", "$3,783.30", "↑ 0.33%", GREEN, "4 Dec 2026 · 18:30 UTC", "bars"),
        ("BRENT", "$91.63", "↓ 1.41%", RED, "4 Dec 2026 · 19:30 UTC", "barrel"),
    ]
    col_w = (w - 24 - 16) // 3
    for i, (label, value, change, tint, stamp, art) in enumerate(cols):
        cx = x + 12 + i * (col_w + 8)
        if i:
            draw.line([(cx - 5, y + 32), (cx - 5, y + h - 10)], fill=CARD_LINE, width=1)
        draw.text((cx, y + 30), label, font=font_body(10), fill=FAINT, stroke_width=1)
        draw.text((cx, y + 44), value, font=font_body(20), fill=INK, stroke_width=1)
        draw.text((cx, y + 70), change, font=font_body(12), fill=tint, stroke_width=1)
        draw.text((cx, y + 88), stamp, font=font_body(9), fill=FAINT)
        ax, ay = cx + col_w - 36, y + 40
        if art == "coin":
            draw.ellipse([ax, ay, ax + 34, ay + 34], fill=GOLD)
            draw.ellipse([ax + 5, ay + 5, ax + 29, ay + 29], outline=GOLD_DARK, width=2)
            bfont = font_body(18)
            draw.text((ax + 12, ay + 7), "B", font=bfont, fill=GOLD_DARK, stroke_width=1)
        elif art == "bars":
            for row, yy in enumerate([ay + 22, ay + 12, ay + 2]):
                for j in range(3 - row):
                    bx = ax + j * 12 + row * 6
                    draw.polygon([(bx, yy + 8), (bx + 2, yy), (bx + 9, yy),
                                  (bx + 11, yy + 8)], fill=GOLD)
        else:
            draw.rounded_rectangle([ax + 4, ay + 2, ax + 30, ay + 32], radius=4,
                                   fill=TEAL_MID)
            draw.rectangle([ax + 4, ay + 8, ax + 30, ay + 11], fill=(16, 60, 54))
            draw.rectangle([ax + 4, ay + 23, ax + 30, ay + 26], fill=(16, 60, 54))


def map_card(draw, x, y, w, h):
    """A framed card holding the dotted world map and its pins."""
    draw.rectangle([x, y, x + w, y + h], fill=CARD, outline=CARD_LINE, width=1)
    draw.rectangle([x, y, x + w, y + 4], fill=NAVY)
    draw.text((x + 10, y + 10), "Where it happened", font=font_body(12),
              fill=INK, stroke_width=1)
    caption = "Pins = story nos."
    cfont = font_body(10)
    draw.text((x + w - 10 - text_w(draw, caption, cfont), y + 11), caption,
              font=cfont, fill=FAINT)
    paint_map(draw, x + 10, y + 28, w - 20, h - 34)


# ---------------------------------------------------------------- strips

def numbers_strip(draw, y, h):
    """Dark navy band: Friday in numbers, six stats with story numbers."""
    draw.rectangle([EDGE, y, PAGE_W - EDGE, y + h], fill=NAVY)
    draw.text((EDGE + 8, y + 8), "Friday", font=font_body(13),
              fill=(255, 255, 255), stroke_width=1)
    draw.text((EDGE + 8, y + 24), "in numbers", font=font_body(11),
              fill=(180, 195, 220))
    draw.line([(EDGE + 92, y + 6), (EDGE + 92, y + h - 6)], fill=NAVY_SOFT, width=1)
    stats = [
        ("$45,500", "1", "Bitcoin close"),
        ("−6,000", "2", "US payrolls"),
        ("−2.37%", "3", "Nasdaq fall"),
        ("68,104", "15", "Russia Nov losses"),
        ("5", "4", "Sarov fire dead"),
        ("$1.12B", "1", "Crypto liquidated"),
    ]
    cell_w = (PAGE_W - EDGE * 2 - 96) // 6
    val_font = font_body(24)
    num_font = font_body(10)
    lab_font = font_body(10)
    for i, (value, num, label) in enumerate(stats):
        cx = EDGE + 100 + i * cell_w
        draw.text((cx, y + 6), value, font=val_font, fill=(255, 255, 255),
                  stroke_width=1)
        vw = text_w(draw, value, val_font, 1)
        draw.text((cx + vw + 2, y + 6), num, font=num_font, fill=(255, 120, 120),
                  stroke_width=1)
        draw.text((cx, y + 30), label, font=lab_font, fill=(180, 195, 220))


def utc_strip(draw, y):
    """One row: the day's six timed moments, each with a story number."""
    draw.text((EDGE, y + 4), "The day in UTC", font=font_body(12),
              fill=INK, stroke_width=1)
    items = [
        ("02:00", "5", "Duterte sworn in"),
        ("08:13", "6", "Yoon sentence cut"),
        ("12:55", "7", "SpaceX liftoff"),
        ("13:30", "2", "Jobs report out"),
        ("21:00", "3", "Markets close"),
        ("23:59", "1", "Bitcoin close"),
    ]
    time_font = font_body(12)
    num_font = font_body(10)
    lab_font = font_body(11)
    x = EDGE + 128
    step = (PAGE_W - EDGE - x) // 6
    for i, (when, num, label) in enumerate(items):
        ix = x + i * step
        draw.text((ix, y + 4), when, font=time_font, fill=INK, stroke_width=1)
        tw = text_w(draw, when, time_font, 1)
        draw.text((ix + tw + 2, y + 4), num, font=num_font, fill=RED, stroke_width=1)
        nw = text_w(draw, num, num_font, 1)
        draw.text((ix + tw + 2 + nw + 4, y + 5), label, font=lab_font, fill=SOFT_INK)


def header(draw):
    """Masthead: kicker, title, red subline, summary, region counts."""
    draw.text((EDGE, 10), "The World in One Image", font=font_body(12),
              fill=SOFT_INK, stroke_width=1)
    right = "37 stories · 8 regions · 11 fields"
    rfont = font_body(12)
    draw.text((PAGE_W - EDGE - text_w(draw, right, rfont), 10), right,
              font=rfont, fill=SOFT_INK)
    title = "Friday 4 December 2026"
    tfont = font_serif(54)
    draw.text(((PAGE_W - text_w(draw, title, tfont, 1)) / 2, 28), title,
              font=tfont, fill=INK, stroke_width=1)
    sub = "Bitcoin crashes · Jobs shock · Wall Street sells off"
    sfont = font_body(19)
    draw.text(((PAGE_W - text_w(draw, sub, sfont, 1)) / 2, 88), sub,
              font=sfont, fill=RED, stroke_width=1)
    summary = ("The day in one sentence: Bitcoin crashes below $50,000, "
               "jobs shock, and Wall Street sells off.")
    sum_font = font_body(13)
    draw.text(((PAGE_W - text_w(draw, summary, sum_font)) / 2, 112), summary,
              font=sum_font, fill=SOFT_INK)
    regions = ("N. America 13 · S. America 1 · Europe 9 · Middle East 3 · "
               "Africa 2 · E. Asia 2 · SE Asia 2 · Space/Global 5")
    reg_font = font_body(12)
    draw.text(((PAGE_W - text_w(draw, regions, reg_font)) / 2, 128), regions,
              font=reg_font, fill=SOFT_INK)


def also_band(draw, y, h):
    """Slim lilac index of the 24 stories not drawn as cards."""
    draw.rectangle([EDGE, y, PAGE_W - EDGE, y + h], fill=LILAC)
    draw.text((EDGE + 8, y + 5), "Also on Friday 4 December · 24 more stories",
              font=font_body(12), fill=INK, stroke_width=1)
    left1 = "N. America (9) — 16 · 18 · 19 · 20 · 22 · 26 · 27 · 36 · 37"
    right1 = "Europe (8) — 14 · 15 · 24 · 25 · 29 · 30 · 32 · 33"
    left2 = "S. America (1) — 34 · Middle East (2) — 23 · 35 · Africa (2) — 17 · 28"
    right2 = "Space/Global (2) — 21 · 31"
    lfont = font_body(11)
    draw.text((EDGE + 8, y + 21), left1, font=lfont, fill=INK)
    draw.text((PAGE_W - EDGE - 8 - text_w(draw, right1, lfont), y + 21), right1,
              font=lfont, fill=INK)
    draw.text((EDGE + 8, y + 21 + 13), left2, font=lfont, fill=INK)
    draw.text((PAGE_W - EDGE - 8 - text_w(draw, right2, lfont), y + 21 + 13), right2,
              font=lfont, fill=INK)


def date_check(draw, y, h):
    """Red box listing the near-miss items that are NOT Dec 4 news."""
    draw.rectangle([EDGE, y, PAGE_W - EDGE, y + h], fill=RED_SOFT,
                   outline=RED, width=1)
    draw.text((EDGE + 8, y + 5), "Date check — what is not 4 December",
              font=font_body(12), fill=RED, stroke_width=1)
    items = ("Trump 63 pardons – Dec 3 · Al Green impeachment articles – Dec 3 · "
             "EU IT outage – Dec 3 · Kushner suit – Dec 3 · Clipper Earth flyby – Dec 3 · "
             "Kyiv mall strike – Dec 3 · Nepal toll 5,366 – Dec 3 · Buffett died – Dec 2 · "
             "Epstein vote – Dec 2")
    draw_wrapped(draw, EDGE + 8, y + 21, items, font_body(11),
                 PAGE_W - EDGE * 2 - 16, INK, 13, max_lines=2)


def footer(draw, y):
    """Four closing lines: fields, tags legend, totals, drawing note."""
    ffont = font_body(11)
    fields = ("Fields: War 9 · Politics 4 · Tech/AI 9 · Markets 4 · Crypto 1 · "
              "Climate 1 · Disaster 1 · Space 1 · Health 1 · Law 3 · Sports 2")
    tags = ("Tags: Confirmed = multi-source · Reported = single-source · "
            "Claim = unverified")
    totals = ("37 stories · 8 regions · 11 fields · 25 confirmed · 11 reported · "
              "1 claim · All numbers as reported 4 Dec 2026")
    note = "Every scene drawn in Python · No photos · PIL + OFL fonts"
    draw.text((EDGE, y), fields, font=ffont, fill=SOFT_INK)
    draw.text((EDGE, y + 14), tags, font=ffont, fill=SOFT_INK)
    draw.text((EDGE, y + 28), totals, font=ffont, fill=SOFT_INK)
    draw.text((PAGE_W - EDGE - text_w(draw, note, ffont), y + 42), note,
              font=ffont, fill=FAINT)


# ---------------------------------------------------------------- content

HEROES = [
    {
        "num": 1,
        "place": "Global · Crypto",
        "badge": "−13.9%",
        "scene": scene_padlock,
        "headline": "Bitcoin crashes below $50,000",
        "deck": ("Closes ~$45,500, down 13.9%. Intraday low $41,679; lowest close "
                 "since Feb 2024. $1.12B liquidated; Strategy loss tops $20B."),
        "why": "The whole crypto market is now under $2T.",
        "source": "Finnhub · CoinGlass",
    },
    {
        "num": 2,
        "place": "Washington · US · Markets",
        "badge": "−6,000",
        "scene": scene_briefcase,
        "headline": "US sheds 6,000 jobs in November",
        "deck": ("Payrolls −6,000 vs +85,000 expected. Unemployment 4.0%, lowest "
                 "since Jan 2025. Sept revised to 3,000; Oct to 144,000."),
        "why": "Claims 181,000, lowest since 1969; Fed meets Dec 9.",
        "source": "BLS · Reuters",
    },
    {
        "num": 3,
        "place": "New York · US · Markets",
        "badge": "−2.37%",
        "scene": scene_skyline,
        "headline": "Wall Street selloff deepens",
        "deck": ("Nasdaq −2.37%, S&P −1.47%. Nvidia −7.81% to $138.81; "
                 "semis −6.40%. Broadcom −7.82%, Oracle −9.44%."),
        "why": "VIX 21.67, up 17.4%; OpenAI revenue stalled near $50B.",
        "source": "Reuters · WSJ",
    },
]

MEDIUMS = [
    {
        "num": 4, "place": "War · Russia", "badge": "5 dead",
        "scene": scene_fire,
        "headline": "Fire kills 5 at Russia's Sarov nuclear centre",
        "explain": ("Five staff killed Thursday evening at a munitions plant. "
                    "Radiation normal; not drone-related."),
        "source": "Reuters · BBC",
    },
    {
        "num": 5, "place": "Politics · Philippines", "badge": "Day 49",
        "scene": scene_columns,
        "headline": "Duterte testifies in impeachment trial",
        "explain": ("VP testifies on day 49, calls the trial politicised. "
                    "Verdict could come before Dec 18."),
        "source": "Reuters · ABS-CBN",
    },
    {
        "num": 6, "place": "Law · South Korea", "badge": "23 years",
        "scene": scene_scales,
        "headline": "Seoul cuts Yoon's sentence to 23 years",
        "explain": ("Seoul High Court cuts the term in the Pyongyang drone case. "
                    "Prosecutors had asked to keep 30."),
        "source": "Reuters · Yonhap",
    },
    {
        "num": 7, "place": "Space", "badge": "126th",
        "scene": scene_rocket,
        "headline": "SpaceX launches MDA CHORUS satellites",
        "explain": ("Falcon 9 lifts two Canadian radar satellites. "
                    "Booster B1090 lands at LZ-40 on its 15th flight."),
        "source": "Spaceflight Now",
    },
    {
        "num": 8, "place": "Politics", "badge": "$194B",
        "scene": scene_roofs,
        "headline": "New Asia Forum closes with $194B pipeline",
        "explain": ("Bali forum ends with a $194B pipeline and 30+ MoUs. "
                    "Energy $124B, smart cities $50B."),
        "source": "Global South",
    },
    {
        "num": 9, "place": "Tech/AI", "badge": "$100B",
        "scene": scene_chip,
        "headline": "TSMC to invest another $100B in the US",
        "explain": ("On top of $265B already planned. CEO C.C. Wei announces "
                    "at the Phoenix groundbreaking."),
        "source": "Reuters",
    },
    {
        "num": 10, "place": "Disaster", "badge": "Floods",
        "scene": scene_waves,
        "headline": "Gaza floods displace thousands",
        "explain": ("Heavy rain floods Gaza a second time in a month. "
                    "Thousands displaced from shelters."),
        "source": "BBC · The Star",
    },
    {
        "num": 11, "place": "Tech/AI", "badge": "AI breach",
        "scene": scene_screen,
        "headline": "DoorDash discloses AI-assisted breach",
        "explain": ("AI tools accessed names, emails and addresses. "
                    "No passwords, cards or IDs taken."),
        "source": "The Register · WSJ",
    },
    {
        "num": 12, "place": "Markets", "badge": "$91.63",
        "scene": scene_barrel,
        "headline": "Brent $91.63 as oversupply fears win",
        "explain": ("Brent −1.41% as US output hits record highs. "
                    "Traders look past the Hormuz mine."),
        "source": "EnergyNow",
    },
    {
        "num": 13, "place": "Markets", "badge": "$3,783",
        "scene": scene_goldbars,
        "headline": "Gold $3,783.30, up 0.33%",
        "explain": ("COMEX Feb contract gains $12.40. Settlement ~$3,782.10; "
                    "day range $3,653.60–$3,821.60."),
        "source": "bullquill",
    },
]


# ---------------------------------------------------------------- build

def build_image():
    img = Image.new("RGB", (PAGE_W, PAGE_H), PAPER)
    draw = ImageDraw.Draw(img)
    header(draw)
    numbers_strip(draw, 142, 44)
    utc_strip(draw, 192)
    hero_x = [EDGE, 350, 686]
    for i, story in enumerate(HEROES):
        hero_card(draw, hero_x[i], 222, 324, 230, story)
    med_x = [EDGE, 215, 416, 617, 818]
    for row, top in enumerate((460, 592)):
        for i, story in enumerate(MEDIUMS[row * 5:(row + 1) * 5]):
            medium_card(draw, med_x[i], top, 193, 124, story)
    map_card(draw, EDGE, 724, 468, 112)
    markets_card(draw, 494, 724, 516, 112)
    also_band(draw, 844, 46)
    date_check(draw, 898, 48)
    footer(draw, 954)
    return img


def image_bytes(img):
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def main():
    first = build_image()
    second = build_image()
    blob_a = image_bytes(first)
    blob_b = image_bytes(second)
    if blob_a != blob_b:
        print("sweep: FAIL - renders differ between runs")
        return 1
    seen = sorted(set(FAILURES))
    if seen:
        print("sweep: %d failures" % len(seen))
        for msg in seen:
            print(" - " + msg)
        return 1
    digest = hashlib.sha256(blob_a).hexdigest()
    with open(OUT_PATH, "wb") as fh:
        fh.write(blob_a)
    size = len(blob_a)
    if size >= 1024 * 1024:
        print("sweep: FAIL - entry.png is %d bytes (>= 1 MiB)" % size)
        return 1
    print("sweep: 0 failures")
    print("wrote %s (%d bytes, 1024x1024, sha256 %s)" % (OUT_PATH, size, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
