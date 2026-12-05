#!/usr/bin/env python3
"""Render the Dec 4 news-image entry, v9 — rebuilt in the visual style of the
current #1 entry ("Hale Resonator"): warm cream paper, huge navy serif date,
red FRIDAY IN NUMBERS strip, teal UTC timeline band, flat illustration bands
with story-specific data visuals, dark navy serif headlines, red circular
badges, status pills, green-landmass map, DATE CHECK + legend.

Content: 42 verified Dec 4 stories (3 heroes + 12 mediums + 27 ALSO).
Every figure traces to news-image-20261204-research-20261205.md or
news-image-20261204-phase0-20261205.md. No invented facts.

Run: python3 render.py  ->  writes entry.png (1024x1024, deterministic).
"""
import hashlib
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------- palette
PAPER   = (245, 240, 230)   # warm cream / ivory
CARD    = (251, 248, 240)   # lighter cream
BORDER  = (216, 205, 184)   # thin card border
NAVY    = (31, 42, 68)      # dark navy: date, headlines, OFFICIAL pill
RED     = (179, 39, 30)     # badges, rules, CLAIM pill, first number
TEAL    = (14, 107, 107)    # timeline band, CONFIRMED pill
TEAL_DK = (10, 82, 82)
GOLD    = (166, 124, 46)    # masthead caps, timeline label, top-right block
OCHRE   = (154, 107, 31)    # REPORTED pill
INK     = (43, 43, 38)      # body text
GREY    = (110, 104, 90)    # source lines, notes
MAP_BG  = (220, 232, 236)   # pale blue sea
MAP_LAND = (157, 185, 138)  # green landmasses
WHITE   = (255, 255, 255)

# ---------------------------------------------------------------- fonts
def font(name, size):
    return ImageFont.truetype(str(HERE / "fonts" / name), size)

SERIF = lambda s: font("PlayfairDisplay.ttf", s)
SANS  = lambda s: font("Inter.ttf", s)

# ---------------------------------------------------------------- helpers
def text_w(d, xy, s, f, fill, anchor="la"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def wrap(d, s, f, max_w):
    """Greedy wrap to <= max_w per line; returns list of lines."""
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def wrap_max(d, s, f, max_w, max_lines):
    """Wrap, then hard-truncate to max_lines (never overflows the card)."""
    lines = wrap(d, s, f, max_w)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        while lines and d.textlength(lines[-1] + "…", font=f) > max_w:
            lines[-1] = lines[-1][:-1]
        lines[-1] = lines[-1].rstrip(" ,;:.") + "…"
    return lines

def pill(d, x_right, y, label, fill):
    """Status pill, right-aligned at x_right, top y. Returns its left edge."""
    f = SANS(9)
    tw = d.textlength(label, font=f)
    pad, h = 7, 15
    x0 = x_right - (tw + 2 * pad)
    d.rounded_rectangle([x0, y, x_right, y + h], radius=7, fill=fill)
    d.text((x0 + pad, y + 3), label, font=f, fill=WHITE)
    return x0

def badge(d, cx, cy, n, r):
    """Red circular number badge, white number."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED,
              outline=(255, 255, 255), width=2)
    f = SANS(15 if r >= 15 else 12)
    d.text((cx, cy), str(n), font=f, fill=WHITE, anchor="mm")

def card_frame(d, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=CARD,
                        outline=BORDER, width=1)

# ---------------------------------------------------------------- layout
MARGIN = 8
CW = W - 2 * MARGIN  # 1008 content width
# vertical bands (measured from font ink boxes: Playfair 46px ink spans
# +13..+59 from its anchor; Inter 15px ink +2..+17)
Y_MAST, Y_NUM, Y_TIME = 0, 92, 130
Y_HERO, H_HERO = 152, 184
Y_MED, H_MED = 336, 144
Y_BOT, H_BOT = 768, 192
Y_DC, H_DC = 960, 48
Y_FOOT = 1008

# ---------------------------------------------------------------- data
# Tags: CONFIRMED = 2+ outlets / official source; OFFICIAL = govt/court/agency;
# CLAIM = one side, unverified; REPORTED = single-source.
PILL_FILL = {"CONFIRMED": TEAL, "OFFICIAL": NAVY, "CLAIM": RED,
             "REPORTED": OCHRE}

# heroes: (num, place, headline, deck, source, tag, bignum, art_key, art_bg)
HEROES = [
    (1, "KYIV · UKRAINE · WAR", "Kyiv mourns 13, then missiles return",
     "Flags at half-mast for 13 killed in Dec 2–3 strikes; missiles hit again Friday.",
     "Reuters / Kyiv City", "OFFICIAL", "13", "kyiv", (110, 127, 149)),
    (2, "PAPUA · INDONESIA · UNREST", "Papua toll rises to 62",
     "Police: 62 dead Friday (39 in Wamena), 69 injured, 11,111 displaced.",
     "AP / Polri", "OFFICIAL", "62", "papua", (138, 155, 110)),
    (3, "STRAIT OF HORMUZ · WAR", "Iran claims 3 tankers hit mines",
     "IRGC: three tankers hit mines since Thu night; no ship named, not verified.",
     "Reuters / IRGC", "CLAIM", "3", "hormuz", (46, 95, 107)),
]

# mediums: (num, place, headline, deck, source, tag, bignum, art_key, art_bg)
MEDIUMS = [
    (4, "GLOBAL · CRYPTO", "Bitcoin crashes below $50,000",
     "First break under $50,000 since Aug 2024; closed $45,500, −13.9%.",
     "Finnhub / CoinGlass", "CONFIRMED", "$45,500", "bitcoin", (239, 231, 216)),
    (5, "NORTH KOREA · DIPLOMACY", "Kim rides home by dawn train",
     "Private train crossed home at dawn after Xi talks in Beijing.",
     "KCNA / Yonhap", "OFFICIAL", "44 yrs", "kim", (217, 179, 108)),
    (6, "USA · JOBS", "US payrolls shrink by 6,000",
     "BLS: −6,000 vs +85–90k expected; jobless 4.0%.",
     "BLS / Reuters", "OFFICIAL", "−6,000", "payrolls", (239, 231, 216)),
    (7, "USA · MARKETS", "Wall Street selloff deepens",
     "Nasdaq −2.37%, S&P −1.47%; Nvidia −7.81%.",
     "WSJ / Reuters", "CONFIRMED", "−2.37%", "selloff", (242, 223, 216)),
    (8, "INDIA · ECONOMY", "India hikes repo rate to 6.00%",
     "Half-point rise, 5–1 vote; GDP forecast 7.5%.",
     "RBI / Reuters", "OFFICIAL", "6.00%", "repo", (223, 235, 232)),
    (9, "RUSSIA · SAROV · WAR", "Sarov nuclear-centre fire kills 5",
     "Five staff dead Thursday evening; radiation normal.",
     "Reuters / BBC", "CONFIRMED", "5", "sarov", (58, 63, 74)),
    (10, "PHILIPPINES · POLITICS", "Duterte takes the stand",
     "Day 49; calls trial ‘politicised’; defence rests.",
     "Reuters / ABS-CBN", "CONFIRMED", "49", "duterte", (239, 231, 216)),
    (11, "SOUTH KOREA · LAW", "Yoon sentence cut to 23 years",
     "Was 30 years; Seoul High Court, drone case.",
     "Reuters / Yonhap", "CONFIRMED", "23", "yoon", (239, 231, 216)),
    (12, "USA · SPACE", "SpaceX launches CHORUS satellites",
     "Falcon 9, 12:55 UTC; two radar satellites.",
     "Spaceflight Now", "CONFIRMED", "2", "chorus", (35, 46, 69)),
    (13, "INDONESIA · POLITICS", "New Asia Forum: $194B pipeline",
     "Bali forum ends; 6.5× the $30B target.",
     "Global South World", "CONFIRMED", "$194B", "forum", (223, 235, 232)),
    (14, "TAIWAN · TECH", "TSMC to invest $100B more in US",
     "On top of $265B planned; total $365B.",
     "Reuters", "CONFIRMED", "$100B", "tsmc", (239, 231, 216)),
    (15, "GAZA · DISASTER", "Gaza floods displace thousands",
     "Second floods in a month; a boy drowned.",
     "BBC / The Star", "CONFIRMED", "2nd", "gaza", (214, 226, 232)),
]

# ALSO 16–42: 22 kept from v8 (Papua promoted to hero 2) + 5 verified
# reserves R4 (mandatory, only Oceania story), R3, R5, R7, R8.
ALSO = [
    (16, "Italy strike stops trains, flights", "US Embassy"),
    (17, "Sydney heatwave hits 41.7°C", "BoM"),
    (18, "Bolton gets 6 months, $2.25M fine", "CNN"),
    (19, "Saudis intercept Houthi missile", "FanaNews"),
    (20, "DoorDash AI-assisted breach", "The Register"),
    (21, "Brent $91.63 as oversupply wins", "EnergyNow"),
    (22, "Gold $3,783.30, up 0.33%", "COMEX"),
    (23, "Record 68,104 Russian troops lost", "Al Jazeera"),
    (24, "Chess Game 9 drawn, 5.5–3.5", "Chess.com"),
    (25, "Tunisia boat sinks: 23 dead, ≥14 rescued", "AFP"),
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
    (38, "PNG says no to Bougainville for now", "RNZ"),
    (39, "Cislunar “key to national security”", "Axios"),
    (40, "Nigerian MPs seek audit of Chinese firms", "BBC"),
    (41, "Iraq floods close schools in Kirkuk", "Nchiwise"),
    (42, "Kenya’s first oil convoy leaves Turkana", "Nchiwise"),
]

# numbers strip: (big, label, red?)
NUMBERS = [
    ("62", "Papua toll reported Fri", True),
    ("13", "mourned in Kyiv", False),
    ("6.00%", "India repo rate", False),
    ("−6,000", "US jobs November", False),
    ("−2.37%", "Nasdaq close", False),
    ("41.7°C", "Sydney Airport", False),
]

# timeline: 6 items (the 8 did not fit at >=11px; 14:00 Chess and 14:30
# Bolton are consensus-only times, so they are the two dropped).
TIMELINE = [
    ("00:00", "Kyiv mourning*"),
    ("04:30", "RBI rate call"),
    ("08:13", "Yoon sentence"),
    ("12:55", "CHORUS liftoff"),
    ("13:30", "US payrolls"),
    ("sundown", "Hanukkah begins"),
]

# map pins: same 14 locations as v8, numbered by the v9 story each marks.
# (Papua, story 2, has no v8 pin, so no pin 2 appears on the map.)
# (lon, lat) per pin: 1 Kyiv, 3 Hormuz, 4 Bitcoin/global, 5 Kim,
# 6 payrolls, 7 selloff, 8 India, 9 Sarov, 10 Duterte, 11 Yoon,
# 12 CHORUS, 13 New Asia Forum, 14 TSMC, 15 Gaza.
PINS = [
    (1, 30.52, 50.45), (2, 138.9, -4.1), (3, 56.25, 26.5),
    (4, -30.0, 0.0), (5, 116.0, 45.0), (6, -89.0, 41.5), (7, -71.5, 42.0),
    (8, 72.88, 19.08), (9, 43.33, 54.93), (10, 120.98, 14.6),
    (11, 129.5, 35.5), (12, -80.61, 28.39), (13, 113.8, -7.2),
    (14, 121.5, 25.0), (15, 34.47, 31.5),
]

DATE_CHECK = (
    "DATE CHECK — NOT 4 DECEMBER, SO LEFT OUT: Bitcoin trigger + first leg "
    "(Wed–Thu 2–3 Dec) · Fri’s break below $50,000 and $45,500 close ARE "
    "Friday facts · Trump 63 pardons (3 Dec) · Al Green (3 Dec) · EU IT outage "
    "(3 Dec) · Kushner suit (3 Dec) · Europa Clipper (3 Dec) · Kyiv mall strike "
    "(3 Dec) · Nepal 5,366 (3 Dec) · Buffett (2 Dec) · Epstein vote (2 Dec) · "
    "Kalshi suit (2 Dec)"
)
LEGEND = ("CONFIRMED 2+ outlets · OFFICIAL govt/court/agency\n"
          "CLAIM one side, unverified · REPORTED single-source\n"
          "Drawings are illustrations, not photos.")

# ---------------------------------------------------------------- illustrations
# Every illustration is a small flat data visual for its story, drawn with
# plain shapes in muted dusty colours. (x, y, w, h) = the band rectangle.
def art_kyiv(d, x, y, w, h):
    # skyline + 3 mourning candles + Ukrainian flag
    d.rectangle([x, y, x + w, y + h], fill=(110, 127, 149))
    for bx, bw, bh in [(6, 26, 30), (36, 18, 42), (58, 30, 24),
                       (92, 16, 36), (112, 24, 28)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=NAVY)
    for cx in (150, 185, 220):
        d.rectangle([x + cx - 3, y + h - 30, x + cx + 3, y + h - 8],
                    fill=(240, 235, 220))
        d.ellipse([x + cx - 5, y + h - 40, x + cx + 5, y + h - 30],
                  fill=(240, 190, 60))
    d.rectangle([x + w - 52, y + 8, x + w - 8, y + 20], fill=(70, 130, 200))
    d.rectangle([x + w - 52, y + 20, x + w - 8, y + 32], fill=(240, 200, 40))

def art_papua(d, x, y, w, h):
    # green hills + aid cross (62 dead, 69 injured, 11,111 displaced)
    d.rectangle([x, y, x + w, y + h], fill=(138, 155, 110))
    d.polygon([(x, y + h), (x, y + h - 22), (x + 70, y + h - 34),
               (x + 140, y + h - 16), (x + w, y + h - 26), (x + w, y + h)],
              fill=(110, 130, 85))
    d.polygon([(x, y + h), (x, y + h - 10), (x + 90, y + h - 20),
               (x + w, y + h - 8), (x + w, y + h)], fill=(90, 112, 70))
    cx, cy, r = x + w - 34, y + 24, 15
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
    d.rectangle([cx - 3, cy - 10, cx + 3, cy + 10], fill=WHITE)
    d.rectangle([cx - 10, cy - 3, cx + 10, cy + 3], fill=WHITE)

def art_hormuz(d, x, y, w, h):
    # dark sea, tanker, spiked mine, flame
    d.rectangle([x, y, x + w, y + h], fill=(46, 95, 107))
    d.rectangle([x, y + h - 16, x + w, y + h], fill=(30, 70, 82))
    d.polygon([(x + 20, y + h - 30), (x + 150, y + h - 30),
               (x + 140, y + h - 16), (x + 30, y + h - 16)], fill=(20, 20, 24))
    d.rectangle([x + 40, y + h - 44, x + 90, y + h - 30], fill=(179, 39, 30))
    d.rectangle([x + 100, y + h - 40, x + 120, y + h - 30], fill=(240, 235, 220))
    mx, my = x + w - 42, y + 26
    for dx, dy in [(0, -12), (0, 12), (-12, 0), (12, 0),
                   (-9, -9), (9, -9), (-9, 9), (9, 9)]:
        d.line([mx, my, mx + dx, my + dy], fill=(20, 20, 24), width=3)
    d.ellipse([mx - 9, my - 9, mx + 9, my + 9], fill=(20, 20, 24))
    d.polygon([(x + 165, y + 12), (x + 172, y + 26), (x + 158, y + 26)],
              fill=(240, 150, 40))

def art_bitcoin(d, x, y, w, h):
    # bars + falling red line, first break under $50,000
    d.rectangle([x, y, x + w, y + h], fill=(239, 231, 216))
    base = y + h - 10
    for i, bh in enumerate((16, 22, 14, 26, 12)):
        d.rectangle([x + 14 + i * 16, base - bh, x + 26 + i * 16, base],
                    fill=(110, 127, 149))
    pts = [(x + 96, y + 8), (x + 120, y + 14), (x + 144, y + 11),
           (x + 168, y + 20), (x + 192, y + 28), (x + 214, y + 34)]
    d.line(pts, fill=RED, width=3)
    d.polygon([(x + 214, y + 34), (x + 206, y + 28), (x + 206, y + 38)],
              fill=RED)

def art_kim(d, x, y, w, h):
    # dawn train on tracks, sun
    d.rectangle([x, y, x + w, y + h], fill=(217, 179, 108))
    d.ellipse([x + w - 40, y + 6, x + w - 12, y + 34], fill=(240, 150, 40))
    d.rectangle([x + 14, y + h - 34, x + w - 30, y + h - 14], fill=NAVY)
    for wx in range(24, w - 40, 26):
        d.rectangle([x + wx, y + h - 30, x + wx + 14, y + h - 20],
                    fill=(240, 235, 220))
    for wx in (30, 70, 110, 150, 190):
        d.ellipse([x + wx - 5, y + h - 12, x + wx + 5, y + h - 2],
                  fill=(30, 30, 34))
    d.line([x + 8, y + h - 4, x + w - 8, y + h - 4], fill=(90, 70, 40),
           width=2)

def art_payrolls(d, x, y, w, h):
    # expected +85k bar (grey, up) vs actual −6,000 (red, down)
    d.rectangle([x, y, x + w, y + h], fill=(239, 231, 216))
    mid = y + h // 2
    d.line([x + 10, mid, x + w - 10, mid], fill=GREY, width=2)
    d.rectangle([x + 40, y + 8, x + 90, mid - 2], fill=(150, 145, 130))
    d.rectangle([x + 140, mid + 2, x + 190, mid + 18], fill=RED)
    d.text((x + 52, y + h - 12), "+85k", font=SANS(9), fill=GREY)

def art_selloff(d, x, y, w, h):
    # steep red falling line with dots
    d.rectangle([x, y, x + w, y + h], fill=(242, 223, 216))
    pts = [(x + 14, y + 6), (x + 50, y + 10), (x + 86, y + 16),
           (x + 122, y + 15), (x + 158, y + 24), (x + 194, y + 32),
           (x + 220, y + 36)]
    d.line(pts, fill=RED, width=3)
    for px, py in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)
    d.polygon([(x + 220, y + 36), (x + 210, y + 30), (x + 210, y + 40)],
              fill=RED)

def art_repo(d, x, y, w, h):
    # teal gauge arc, needle at 6.00%
    d.rectangle([x, y, x + w, y + h], fill=(223, 235, 232))
    cx, cy, r = x + w // 2, y + h - 8, 30
    d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=TEAL, width=5)
    d.line([cx, cy, cx + 20, cy - 20], fill=RED, width=3)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], fill=NAVY)
    d.text((cx - 8, y + 6), "6%", font=SANS(10), fill=TEAL)

def art_sarov(d, x, y, w, h):
    # night plant + flame
    d.rectangle([x, y, x + w, y + h], fill=(58, 63, 74))
    d.rectangle([x + 14, y + h - 22, x + 60, y + h - 6], fill=(30, 32, 40))
    d.rectangle([x + 70, y + h - 30, x + 78, y + h - 6], fill=(30, 32, 40))
    d.rectangle([x + 90, y + h - 18, x + 130, y + h - 6], fill=(30, 32, 40))
    fx = x + w - 48
    d.polygon([(fx, y + 8), (fx + 12, y + 26), (fx + 22, y + 12),
               (fx + 30, y + 30), (fx + 14, y + 40), (fx, y + 30)],
              fill=(240, 150, 40))
    d.polygon([(fx + 8, y + 22), (fx + 14, y + 32), (fx + 20, y + 24),
               (fx + 24, y + 34), (fx + 12, y + 40)], fill=(240, 200, 60))

def art_duterte(d, x, y, w, h):
    # witness stand + microphone
    d.rectangle([x, y, x + w, y + h], fill=(239, 231, 216))
    d.polygon([(x + 60, y + h - 8), (x + 80, y + 12), (x + 150, y + 12),
               (x + 170, y + h - 8)], fill=(140, 105, 70))
    d.rectangle([x + 70, y + h - 26, x + 160, y + h - 8], fill=(160, 125, 85))
    d.line([x + 180, y + 14, x + 165, y + 34], fill=(60, 60, 60), width=3)
    d.ellipse([x + 176, y + 8, x + 188, y + 20], fill=(60, 60, 60))
    d.rectangle([x + 14, y + 10, x + 44, y + 22], fill=(70, 130, 200))
    d.rectangle([x + 14, y + 22, x + 44, y + 34], fill=(240, 200, 40))

def art_yoon(d, x, y, w, h):
    # scales of justice
    d.rectangle([x, y, x + w, y + h], fill=(239, 231, 216))
    cx = x + w // 2
    d.rectangle([cx - 2, y + 8, cx + 2, y + h - 10], fill=NAVY)
    d.line([cx - 55, y + 14, cx + 55, y + 14], fill=NAVY, width=3)
    for sx in (cx - 55, cx + 55):
        d.line([sx, y + 14, sx, y + 30], fill=NAVY, width=2)
        d.polygon([(sx - 16, y + 30), (sx + 16, y + 30), (sx, y + 40)],
                  fill=(166, 124, 46))
    d.rectangle([cx - 24, y + h - 10, cx + 24, y + h - 6], fill=NAVY)

def art_chorus(d, x, y, w, h):
    # night sky, rocket, two satellites
    d.rectangle([x, y, x + w, y + h], fill=(35, 46, 69))
    for sx, sy in [(20, 10), (60, 20), (200, 8), (150, 26), (90, 34)]:
        d.ellipse([x + sx - 1, y + sy - 1, x + sx + 1, y + sy + 1],
                  fill=WHITE)
    rx = x + w // 2
    d.polygon([(rx, y + 4), (rx - 9, y + 18), (rx + 9, y + 18)],
              fill=(240, 235, 220))
    d.rectangle([rx - 9, y + 18, rx + 9, y + 28], fill=(200, 200, 200))
    d.polygon([(rx - 4, y + 28), (rx + 4, y + 28), (rx, y + 36)],
              fill=(240, 150, 40))
    d.rectangle([x + 18, y + h - 22, x + 34, y + h - 14], fill=(140, 180, 200))
    d.rectangle([x + w - 34, y + 12, x + w - 18, y + 20],
                fill=(140, 180, 200))

def art_forum(d, x, y, w, h):
    # skyline + rising arrow, $194B pipeline
    d.rectangle([x, y, x + w, y + h], fill=(223, 235, 232))
    for bx, bw, bh in [(14, 26, 26), (44, 20, 36), (68, 30, 22),
                       (102, 18, 32), (124, 26, 26)]:
        d.rectangle([x + bx, y + h - bh, x + bx + bw, y + h], fill=TEAL)
    pts = [(x + 150, y + h - 12), (x + 175, y + 26), (x + 195, y + 18),
           (x + 215, y + 8)]
    d.line(pts, fill=(60, 140, 60), width=3)
    d.polygon([(x + 215, y + 8), (x + 205, y + 8), (x + 215, y + 18)],
              fill=(60, 140, 60))

def art_tsmc(d, x, y, w, h):
    # chip with pins
    d.rectangle([x, y, x + w, y + h], fill=(239, 231, 216))
    cx, cy = x + w // 2, y + h // 2
    for i in range(4):
        px = cx - 15 + i * 10
        d.line([px, cy - 18, px, cy - 14], fill=NAVY, width=2)
        d.line([px, cy + 14, px, cy + 18], fill=NAVY, width=2)
        py = cy - 15 + i * 10
        d.line([cx - 18, py, cx - 14, py], fill=NAVY, width=2)
        d.line([cx + 14, py, cx + 18, py], fill=NAVY, width=2)
    d.rectangle([cx - 14, cy - 14, cx + 14, cy + 14], fill=NAVY)
    d.rectangle([cx - 8, cy - 8, cx + 8, cy + 8], fill=TEAL)
    d.text((cx - 4, cy - 6), "$", font=SANS(10), fill=WHITE)

def art_gaza(d, x, y, w, h):
    # rain cloud + flood waves + house
    d.rectangle([x, y, x + w, y + h], fill=(214, 226, 232))
    d.ellipse([x + 60, y + 6, x + 110, y + 26], fill=(120, 125, 135))
    d.ellipse([x + 90, y + 2, x + 140, y + 22], fill=(140, 145, 155))
    for rx in (80, 100, 120, 140):
        d.line([x + rx, y + 30, x + rx - 4, y + 40], fill=TEAL, width=2)
    for wy in (y + h - 18, y + h - 10):
        pts = [(x + 10 + i * 20, wy + (4 if i % 2 else -4))
               for i in range(11)]
        d.line(pts, fill=(60, 110, 140), width=2)
    d.rectangle([x + 160, y + h - 28, x + 200, y + h - 8], fill=(140, 105, 70))
    d.polygon([(x + 156, y + h - 28), (x + 180, y + h - 38),
               (x + 204, y + h - 28)], fill=(179, 39, 30))

ART = {"kyiv": art_kyiv, "papua": art_papua, "hormuz": art_hormuz,
       "bitcoin": art_bitcoin, "kim": art_kim, "payrolls": art_payrolls,
       "selloff": art_selloff, "repo": art_repo, "sarov": art_sarov,
       "duterte": art_duterte, "yoon": art_yoon, "chorus": art_chorus,
       "forum": art_forum, "tsmc": art_tsmc, "gaza": art_gaza}

# ---------------------------------------------------------------- cards
def draw_hero(d, x, y, w, h, item):
    num, place, headline, deck, source, tag, bignum, key, bg = item
    card_frame(d, x, y, w, h)
    d.rectangle([x + 1, y + 1, x + w - 1, y + 56], fill=bg)
    ART[key](d, x + 1, y + 1, w - 2, 55)
    badge(d, x + 18, y + 16, num, 15)
    text_w(d, (x + 12, y + 62), place, SANS(10), GREY)
    text_w(d, (x + w - 12, y + 58), bignum, SANS(20), NAVY, anchor="ra")
    yy = y + 74
    for ln in wrap_max(d, headline, SERIF(30), w - 24, 2):
        text_w(d, (x + 12, yy), ln, SERIF(30), NAVY)
        yy += 30
    yy = y + 136
    for ln in wrap_max(d, deck, SANS(15), w - 24, 2):
        text_w(d, (x + 12, yy), ln, SANS(15), INK)
        yy += 16
    text_w(d, (x + 12, y + h - 13), source, SANS(10), GREY)
    pill(d, x + w - 12, y + h - 17, tag, PILL_FILL[tag])

def draw_medium(d, x, y, w, h, item):
    num, place, headline, deck, source, tag, bignum, key, bg = item
    card_frame(d, x, y, w, h)
    d.rectangle([x + 1, y + 1, x + w - 1, y + 42], fill=bg)
    ART[key](d, x + 1, y + 1, w - 2, 41)
    badge(d, x + 14, y + 12, num, 12)
    text_w(d, (x + 10, y + 47), place, SANS(9), GREY)
    bfill = RED if bignum.startswith(("−", "-")) else NAVY
    text_w(d, (x + w - 10, y + 43), bignum, SANS(16), bfill, anchor="ra")
    yy = y + 58
    for ln in wrap_max(d, headline, SERIF(22), w - 20, 2):
        text_w(d, (x + 10, yy), ln, SERIF(22), NAVY)
        yy += 23
    yy = y + 106
    for ln in wrap_max(d, deck, SANS(13), w - 20, 2):
        text_w(d, (x + 10, yy), ln, SANS(13), INK)
        yy += 15
    text_w(d, (x + 10, y + h - 11), source, SANS(9), GREY)
    pill(d, x + w - 10, y + h - 16, tag, PILL_FILL[tag])

# ---------------------------------------------------------------- sections
def letterspaced(d, x, y, s, f, fill, track=2):
    cx = x
    for ch in s:
        d.text((cx, y), ch, font=f, fill=fill)
        cx += d.textlength(ch, font=f) + track
    return cx

def draw_masthead(d):
    letterspaced(d, MARGIN, 6, "THE WORLD IN ONE DAY", SANS(11), GOLD, 2)
    text_w(d, (MARGIN, 6), "Friday 4 December 2026", SERIF(46), NAVY)
    text_w(d, (MARGIN, 68),
           "Kyiv mourns, then missiles return · Papua toll rises · "
           "Hormuz claim unverified", SERIF(14), NAVY)
    for i, s in enumerate(("42 STORIES", "6 CONTINENTS", "TIMES UTC")):
        text_w(d, (W - MARGIN, 6 + i * 12), s, SANS(11), GOLD, anchor="ra")
    text_w(d, (W - MARGIN, 44), "15 drawn · 27 more inside", SANS(10),
           GREY, anchor="ra")
    d.rectangle([MARGIN, 91, W - MARGIN, 92], fill=RED)

def draw_numbers(d):
    text_w(d, (MARGIN, 100), "FRIDAY IN", SANS(10), RED)
    text_w(d, (MARGIN, 112), "NUMBERS", SANS(10), RED)
    xs = [130, 278, 426, 574, 722, 870]
    for (big, label, is_red), x in zip(NUMBERS, xs):
        text_w(d, (x, 96), big, SANS(20), RED if is_red else NAVY)
        text_w(d, (x, 118), label, SANS(9), GREY)

def draw_timeline(d):
    d.rectangle([MARGIN, Y_TIME, W - MARGIN, Y_TIME + 22], fill=TEAL)
    text_w(d, (16, Y_TIME + 5), "TIMELINE UTC", SANS(11), (232, 196, 110))
    parts = [f"{t} {s}" for t, s in TIMELINE]
    text_w(d, (130, Y_TIME + 5), "  ·  ".join(parts), SANS(12), WHITE)

# rough continent outlines (lon, lat) — read as a world map at card size
LAND = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 68), (-95, 70), (-80, 73),
     (-65, 62), (-55, 52), (-60, 45), (-75, 38), (-80, 32), (-85, 30),
     (-90, 21), (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-125, 48),
     (-140, 60), (-155, 58), (-165, 60)],
    [(-58, 64), (-45, 60), (-40, 65), (-30, 68), (-20, 70), (-30, 76),
     (-50, 76), (-60, 74)],
    [(-80, 10), (-75, 5), (-80, -5), (-80, -15), (-75, -25), (-70, -35),
     (-65, -45), (-60, -52), (-55, -45), (-50, -30), (-40, -20), (-35, -10),
     (-40, 0), (-50, 5), (-60, 8), (-70, 11)],
    [(-18, 15), (-15, 28), (-10, 35), (-5, 35), (0, 36), (10, 37),
     (20, 32), (30, 31), (35, 28), (43, 12), (50, 11), (48, 0),
     (40, -10), (35, -20), (30, -30), (20, -35), (15, -30), (12, -18),
     (13, -5), (9, 4), (0, 5), (-8, 5), (-15, 10)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (28, 59), (30, 60), (30, 70), (25, 71), (18, 69),
     (12, 65), (5, 60), (0, 55), (-5, 50), (-10, 45)],
    [(30, 36), (35, 36), (40, 38), (45, 40), (50, 42), (55, 45), (60, 50),
     (65, 55), (70, 60), (75, 68), (80, 72), (90, 75), (100, 77),
     (110, 76), (120, 73), (130, 72), (140, 72), (150, 70), (160, 66),
     (170, 66), (178, 65), (170, 60), (162, 55), (158, 50), (150, 45),
     (142, 40), (140, 35), (135, 33), (130, 32), (127, 35), (122, 38),
     (120, 32), (115, 25), (110, 20), (108, 12), (105, 8), (100, 6),
     (97, 10), (92, 15), (90, 22), (85, 20), (80, 15), (75, 10),
     (72, 20), (65, 25), (60, 25), (55, 26), (50, 29), (48, 30),
     (45, 30), (40, 32), (35, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (135, -35), (140, -38), (145, -38), (150, -37), (153, -30),
     (150, -22), (146, -19), (142, -15), (140, -12), (136, -12),
     (132, -11), (128, -14), (122, -17), (118, -20)],
    [(130, 31), (132, 35), (136, 37), (140, 40), (142, 44), (140, 42),
     (136, 38), (132, 34)],
    [(-5, 50), (-3, 53), (-1, 55), (1, 57), (2, 55), (0, 52), (-3, 50)],
    [(167, -38), (170, -40), (174, -42), (178, -44), (176, -47),
     (172, -45), (168, -42)],
]

def draw_map(d):
    text_w(d, (MARGIN, Y_BOT + 2), "WHERE IT HAPPENED — 15 PINNED",
           SANS(11), NAVY)
    mx, my, mw, mh = MARGIN, Y_BOT + 20, 330, 168
    d.rectangle([mx, my, mx + mw, my + mh], fill=MAP_BG, outline=BORDER)
    def proj(lon, lat):
        return (mx + (lon + 180) / 360 * mw,
                my + (84 - lat) / 142 * mh)
    for poly in LAND:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=MAP_LAND)
    for n, lon, lat in PINS:
        px, py = proj(lon, lat)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=RED,
                  outline=WHITE, width=1)
        d.text((px, py), str(n), font=SANS(8), fill=WHITE, anchor="mm")

def draw_also(d):
    x0 = 346
    text_w(d, (x0, Y_BOT + 2), "ALSO ON FRIDAY 4 DECEMBER", SANS(13), NAVY)
    text_w(d, (W - MARGIN, Y_BOT + 2), "16–42", SANS(12), GOLD, anchor="ra")
    cols = [ALSO[:14], ALSO[14:]]
    for ci, col in enumerate(cols):
        cx = x0 + ci * 338
        for i, (n, txt, src) in enumerate(col):
            y = Y_BOT + 18 + i * 12.2
            line = f"{n} · {txt} — {src}"
            text_w(d, (cx, y), line, SANS(12), INK)

def draw_datecheck(d):
    d.rectangle([MARGIN, Y_DC + 2, W - MARGIN, Y_DC + 3], fill=RED)
    lines = wrap(d, DATE_CHECK, SANS(11), 690)
    yy = Y_DC + 8
    for ln in lines:
        text_w(d, (MARGIN, yy), ln, SANS(11), INK)
        yy += 13
    yy = Y_DC + 8
    for ln in LEGEND.split("\n"):
        text_w(d, (716, yy), ln, SANS(10), GREY)
        yy += 13

def draw_footer(d):
    text_w(d, (W // 2, Y_FOOT + 1),
           "THE WORLD IN ONE DAY — FRIDAY 4 DECEMBER 2026 · 42 STORIES · "
           "SOURCES AS LABELLED", SANS(10), GREY, anchor="ma")

# ---------------------------------------------------------------- main
def build():
    im = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(im)
    draw_masthead(d)
    draw_numbers(d)
    draw_timeline(d)
    hx = [MARGIN, 344, 680]
    for x, item in zip(hx, HEROES):
        draw_hero(d, x, Y_HERO, 328, H_HERO, item)
    mx = [MARGIN, 262, 516, 770]
    for r in range(3):
        for c in range(4):
            draw_medium(d, mx[c], Y_MED + r * H_MED, 246, H_MED,
                        MEDIUMS[r * 4 + c])
    draw_map(d)
    draw_also(d)
    draw_datecheck(d)
    draw_footer(d)
    return im

def main():
    im = build()
    out = HERE / "entry.png"
    im.save(out)
    b = out.read_bytes()
    print(f"entry.png {len(b)} bytes sha256 "
          f"{hashlib.sha256(b).hexdigest()}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
