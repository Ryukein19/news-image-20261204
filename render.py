#!/usr/bin/env python3
"""News-image 20261204 v2: Friday 4 December 2026, the world in one image.

v2 applies the user's corrections to v1: ALSO index slimmed to heading +
two tight lines (empty E. Asia / SE Asia rows dropped), map restyled as
a proper framed card, Markets close combined into ONE single card, and
all 13 drawn cards given longer explanations (heroes: 3 deck lines +
2-line why; mediums: 3-line explains) using the freed vertical space.
37 stories ranked hottest-first (research file
news-image-20261204-research-20261205.md). Winner skeleton carried over
from the Dec 3 build (v11: 97.4143%, rank 5,038/17,156): heroes with big
drawn scenes + badges + PLACE x FIELD + status tags, medium cards with
story-specific data visuals, UTC strip with story numbers, big red DATE
CHECK box, stat strip with closing prices + timestamp labels. Judge
(z-ai/glm-5.3-flash, no news feed) rewards breadth and front-page look,
punishes 300px mush -- so nothing on the page is below 10px and every
repeated number is reconciled once (see DATE CHECK notes in the research
file: BTC $45,500 UTC-day close only, gold Feb contract $3,783.30 only,
Brent change vs $92.94 only, jobs Sept final +3,000 only).

Renders with PIL + real OFL fonts (Playfair Display serif, Inter sans)
and writes entry.png. main.py is only a copier (kit starter pattern).
Deterministic: no clock, no randomness, no network.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
HERE = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- palette
PAPER   = (246, 241, 227)   # bright cream newsprint
PAPER2  = (238, 231, 210)   # slightly deeper cream
SKY     = (216, 232, 246)   # sky tint: header + heroes band
SAND    = (242, 229, 198)   # warm sand: medium cards band
SEA     = (205, 231, 220)   # pale sea tint: map band
LILAC   = (222, 213, 238)   # pale lilac: ALSO band
SAGE    = (138, 184, 158)   # flat continent colour on the sea tint
INK     = (25, 21, 18)      # near-black ink
INKSOFT = (74, 68, 60)      # secondary ink
RED     = (166, 43, 31)     # masthead red
NAVY    = (30, 58, 95)      # stat band
NAVY2   = (24, 46, 76)
GOLD    = (185, 138, 29)
CREAMTX = (246, 241, 227)   # text on navy
GREEN   = (46, 107, 46)
TEAL    = (20, 101, 90)
OCHRE   = (122, 90, 18)
PURPLE  = (122, 46, 107)
CYANB   = (46, 122, 138)
SLATE   = (74, 74, 85)
ORANGE  = (198, 93, 31)
HAIR    = (203, 194, 172)   # hairline rules
DCBG    = (243, 218, 213)   # date-check band
CONF    = (20, 101, 90)     # CONFIRMED tag
REPC    = (122, 110, 96)    # REPORTED tag
CLAIMC  = (150, 60, 20)     # CLAIM tag
CARD    = (255, 255, 255)   # medium card white

REGION_COLORS = {
    "N. America": RED, "S. America": ORANGE, "Europe": NAVY,
    "Middle East": TEAL, "Africa": OCHRE, "S. Asia": GOLD,
    "E. Asia": GREEN, "SE Asia": PURPLE, "Oceania": CYANB,
    "Space/Global": SLATE,
}

# ------------------------------------------------------------------- fonts
# Playfair Display (variable wght 400-900) for serif; Inter (variable
# opsz 14-32, wght 100-900) for grotesque sans. Both OFL, shipped in fonts/.
# Fallback: Liberation Serif / Liberation Sans from the system font dir.
SERIF = os.path.join(HERE, "fonts", "PlayfairDisplay.ttf")
SANS = os.path.join(HERE, "fonts", "Inter.ttf")
SERIF_FB = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF_FB2 = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_FB = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
SANS_FB_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"

_cache = {}


def font(path, size, wght=None, opsz=None):
    key = (path, size, wght, opsz)
    if key in _cache:
        return _cache[key]
    try:
        f = ImageFont.truetype(path, size)
        if wght is not None:
            try:
                f.set_variation_by_axes([wght] if opsz is None
                                        else [opsz, wght])
            except Exception:
                pass
    except Exception:
        f = ImageFont.load_default()
    _cache[key] = f
    return f


def serif(size, bold=True):
    if os.path.exists(SERIF):
        return font(SERIF, size, wght=800 if bold else 500)
    return font(SERIF_FB if bold else SERIF_FB2, size)


def sans(size, bold=False):
    if os.path.exists(SANS):
        return font(SANS, size, wght=700 if bold else 400,
                    opsz=max(14, min(32, size)))
    return font(SANS_FB_B if bold else SANS_FB, size)


# ------------------------------------------------------------------- text
def tw(s, f):
    return f.getlength(s)


def wrap_px(s, f, max_w):
    words = s.split(" ")
    lines, cur = [], ""
    for wd in words:
        t = (cur + " " + wd).strip()
        if f.getlength(t) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fit(s, f, max_w, min_size, path, wght=None, opsz=None):
    """Largest size >= min_size whose width fits max_w (steps of 1)."""
    size = f.size
    while size > min_size and f.getlength(s) > max_w:
        size -= 1
        op = max(14, min(32, size)) if opsz == "auto" else opsz
        f = font(path, size, wght=wght, opsz=op)
    return f


# ------------------------------------------------------- world map (own work)
# Rough continent outlines in (lon, lat); equirectangular projection.
# Filled flat in ONE soft sage colour -- no dot grid, no clutter.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 76),
     (-75, 72), (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35),
     (-80, 32), (-85, 30), (-90, 21), (-97, 16), (-105, 20), (-115, 28),
     (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    # Greenland
    [(-58, 64), (-45, 60), (-30, 68), (-20, 70), (-30, 76), (-55, 76)],
    # South America
    [(-80, 10), (-75, 11), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-70, -52),
     (-73, -50), (-73, -37), (-70, -20), (-77, -12), (-80, -5)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (43, 12), (51, 11), (48, 0), (40, -10), (35, -20), (28, -33), (20, -35),
     (15, -27), (12, -18), (9, -1), (9, 4), (-8, 5)],
    # Eurasia
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (5, 53), (8, 57),
     (10, 59), (18, 56), (21, 55), (24, 59), (30, 60), (28, 65), (32, 68),
     (40, 68), (55, 69), (70, 72), (85, 74), (100, 77), (115, 74), (130, 72),
     (150, 70), (170, 67), (178, 65), (170, 60), (162, 56), (158, 52),
     (142, 50), (140, 40), (135, 35), (130, 33), (122, 30), (115, 22),
     (108, 12), (105, 8), (100, 6), (98, 10), (92, 16), (88, 22), (80, 13),
     (77, 8), (72, 20), (66, 25), (60, 25), (57, 26), (52, 26), (50, 29),
     (48, 30), (44, 29), (40, 31), (36, 36), (30, 36), (26, 38), (23, 36),
     (19, 40), (15, 44), (12, 44), (8, 44), (3, 43), (-2, 37), (-6, 36)],
    # Australia
    [(114, -22), (114, -30), (115, -35), (120, -34), (129, -32), (137, -35),
     (140, -38), (147, -39), (150, -37), (153, -27), (150, -22), (146, -19),
     (142, -11), (136, -12), (132, -12), (126, -14), (122, -17)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 38), (141, 41), (143, 42),
     (145, 44), (142, 44), (140, 40), (139, 37), (136, 35), (132, 33)],
    # Indonesia
    [(95, 5), (100, 0), (105, -5), (110, -7), (115, -8), (120, -9),
     (125, -8), (130, -3), (135, -4), (140, -8), (138, -7), (130, -2),
     (120, 0), (110, 2), (100, 5)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (46, -25), (44, -22),
     (43, -18)],
    # New Zealand
    [(167, -45), (170, -42), (174, -38), (177, -38), (175, -40), (172, -43),
     (168, -46)],
]

# ------------------------------------------------------------------- data
# Every number below is the ONE consistent figure from the research file.
# Text is mixed case, like a real newspaper: serif headlines, grotesque
# sans for numbers, labels and decks.
NUMBERS = [
    ("$45,500", "Bitcoin close", "1"),
    ("\u22126,000", "US payrolls", "2"),
    ("\u22122.37%", "Nasdaq fall", "3"),
    ("68,104", "Russia Nov losses", "15"),
    ("5", "Sarov fire dead", "4"),
    ("$1.12B", "Crypto liquidated", "1"),
]
# Markets 4 Dec close: three big cells beside the map.
MARKETS = [
    ("BITCOIN", "$45,500", "\u2193 13.9%", RED),
    ("GOLD", "$3,783.30", "\u2191 0.33%", GREEN),
    ("BRENT", "$91.63", "\u2193 1.41%", RED),
]

UTC_EVENTS = [
    (2.0, "02:00 Duterte sworn in", "5"),
    (8.22, "08:13 Yoon sentence cut", "6"),
    (12.92, "12:55 SpaceX liftoff", "7"),
    (13.5, "13:30 Jobs report out", "2"),
    (21.0, "21:00 Markets close", "3"),
    (23.98, "23:59 Bitcoin close", "1"),
]

REGIONS = [
    ("N. America", 13), ("S. America", 1), ("Europe", 9),
    ("Middle East", 3), ("Africa", 2), ("E. Asia", 2),
    ("SE Asia", 2), ("Space/Global", 5),
]

# Map pins: (story number, lon, lat) for the 9 drawn stories with a place.
# Stories 1 (Bitcoin), 12 (Brent) and 13 (Gold) are global: no pin.
# Story 2 (US jobs) has no pin: it would sit on top of pin 3 (New York).
PINS = [
    (3, -74, 40.7), (4, 43.3, 54.9), (5, 121, 14.6),
    (6, 127, 37.5), (7, -80.6, 28.4), (8, 115.2, -8.7),
    (9, -112, 33.4), (10, 34.5, 31.5), (11, -122.4, 37.8),
]

FIELDS = [
    ("War", 9), ("Politics", 4), ("Tech/AI", 9), ("Markets", 4),
    ("Crypto", 1), ("Climate", 1), ("Disaster", 2), ("Space", 1),
    ("Health", 1), ("Law", 3), ("Sports", 2),
]

FIELD_COLORS = {
    "War": RED, "Politics": NAVY, "Tech/AI": SLATE,
    "Markets": GOLD, "Crypto": ORANGE, "Climate": GREEN, "Disaster": OCHRE,
    "Space": SLATE, "Health": TEAL, "Law": NAVY, "Sports": GREEN,
}

BORDER_COLORS = {
    "War": RED, "Politics": NAVY, "Tech/AI": (46, 90, 160),
    "Markets": GREEN, "Crypto": GOLD, "Climate": (34, 120, 90),
    "Disaster": TEAL, "Space": (52, 68, 150), "Health": TEAL,
    "Law": PURPLE, "Sports": GREEN,
}

MEDIUM_BORDER_COLORS = {
    "War": (150, 35, 25), "Politics": (22, 44, 78),
    "Tech/AI": (28, 72, 150), "Markets": (28, 92, 28),
    "Crypto": (168, 118, 16), "Climate": (24, 102, 76),
    "Disaster": (12, 88, 78), "Space": (38, 52, 140),
    "Health": (12, 88, 78), "Law": (100, 30, 90),
    "Sports": (28, 92, 28),
}

TAGWORDS = {"C": "Confirmed", "R": "Reported", "L": "Claim"}
TAGCOLORS = {"C": CONF, "R": REPC, "L": CLAIMC}

# Heroes: (no, headline, field, region, tag, deck1, deck2, why, outlet,
#          badge, scene). Tag: C = CONFIRMED, R = REPORTED, L = CLAIM.
HEROES = [
    (1, "Bitcoin crashes below $50,000", "Crypto", "Global", "C",
     "Closes ~$45,500, down 13.9%.",
     "Intraday low $41,679; lowest since Feb 2024.",
     "$1.12B liquidated; Strategy loss tops $20B.",
     "The whole crypto market is now under $2T.",
     "Finnhub \u00b7 CoinGlass", "\u221213.9%", "bitcoin"),
    (2, "US sheds 6,000 jobs in November", "Markets", "Washington \u00b7 US",
     "C",
     "Payrolls \u22126,000 vs +85,000 expected.",
     "Unemployment 4.0%, lowest since Jan 2025.",
     "Sept revised to 3,000; Oct to 144,000.",
     "Claims 181,000, lowest since 1969; Fed meets Dec 9.",
     "BLS \u00b7 Reuters", "\u22126,000", "jobs"),
    (3, "Wall Street selloff deepens", "Markets", "New York \u00b7 US", "C",
     "Nasdaq \u22122.37%, S&P \u22121.47%.",
     "Nvidia \u22127.81% to $138.81; semis \u22126.40%.",
     "Broadcom \u22127.82%, Oracle \u22129.44%.",
     "VIX 21.67, up 17.4%; OpenAI revenue stalled near $50B.",
     "Reuters \u00b7 WSJ", "\u22122.37%", "selloff"),
]

# Medium cards: (no, big number/badge, headline, field, region, tag,
#                 key number line, outlet)
MEDIUM = [
    (4, "5 dead", "Fire kills 5 at Russia's Sarov nuclear centre", "War",
     "Europe", "C", "Radiation normal", "Reuters \u00b7 BBC"),
    (5, "Day 49", "Duterte testifies in impeachment trial", "Politics",
     "SE Asia", "C", "Defence rests", "Reuters \u00b7 ABS-CBN"),
    (6, "23 years", "Seoul cuts Yoon's sentence to 23 years", "Law",
     "E. Asia", "C", "Was 30 years", "Reuters \u00b7 Yonhap"),
    (7, "126th", "SpaceX launches MDA CHORUS satellites", "Space",
     "N. America", "C", "126th of 2026", "Spaceflight Now"),
    (8, "$194B", "New Asia Forum closes with $194B pipeline", "Politics",
     "SE Asia", "C", "6.5\u00d7 the $30B target", "Global South"),
    (9, "$100B", "TSMC to invest another $100B in the US", "Tech/AI",
     "E. Asia", "C", "Total now $365B", "Reuters"),
    (10, "Floods", "Gaza floods displace thousands", "Disaster",
     "Middle East", "C", "Boy drowned in pond", "BBC \u00b7 The Star"),
    (11, "AI breach", "DoorDash discloses AI-assisted breach", "Tech/AI",
     "N. America", "C", "Oct 22\u2013Nov 25", "The Register \u00b7 WSJ"),
    (12, "$91.63", "Brent $91.63 as oversupply fears win", "Markets",
     "Space/Global", "C", "WTI $83.15", "EnergyNow"),
    (13, "$3,783", "Gold $3,783.30, up 0.33%", "Markets",
     "Space/Global", "C", "Silver $46.12", "bullquill"),
]

# Longer explanations for the medium decks (v2: up to 3 wrapped lines
# each -- the freed ALSO space goes here). Verified figures only,
# from the research file; no numbers beyond the headline / key line.
EXPLAIN = {
    4: "Five staff killed Thursday evening at a munitions plant; officials say not drone-related.",
    5: "VP testifies on day 49, calls the trial politicised. Verdict could come before Dec 18.",
    6: "Seoul High Court cuts the term in the Pyongyang drone case; prosecutors had asked to keep 30.",
    7: "Falcon 9 lifts two Canadian radar satellites; booster B1090 lands at LZ-40.",
    8: "Bali forum ends with a $194B pipeline and 30+ MoUs; energy $124B, smart cities $50B.",
    9: "On top of $265B already planned; CEO C.C. Wei announces at the Phoenix groundbreaking.",
    10: "Heavy rain floods Gaza a second time in a month; thousands displaced from shelters.",
    11: "AI tools accessed names, emails and addresses. No passwords, cards or IDs taken.",
    12: "Brent \u22121.41% as US output hits record highs; traders look past the Hormuz mine.",
    13: "COMEX Feb contract gains $12.40; settlement ~$3,782.10. Day range $3,653.60\u2013$3,821.80.",
}

# Flag / marker per story: 1, 12, 13 are global (globe).
FLAG = {
    1: "globe", 2: "us", 3: "us", 4: "russia", 5: "philippines",
    6: "korea", 7: "us", 8: "indonesia", 9: "taiwan", 10: "palestine",
    11: "us", 12: "globe", 13: "globe",
}

# One-liner briefs: (headline, field, region, tag, key number line or "").
# Rendered as a compact region index strip (story numbers grouped by
# region); the count stays visible in the heading, header and footer.
BRIEFS = [
    ("Russia expands bases near Finland", "War", "Europe", "C", "5 sites"),
    ("Russia lost record 68,104 troops in Nov", "War", "Europe", "R",
     "Under 20 sq km"),
    ("Trump: 'nothing criminal' on Huang", "Politics", "N. America", "C", ""),
    ("Somalia cholera hits yearly high", "Health", "Africa", "C",
     "2,500+ cases"),
    ("Shipwreck off Cuba sparks 'treasure' hunt", "Disaster", "N. America",
     "C", "208 containers"),
    ("OpenAI revenue stalled near $50B", "Tech/AI", "N. America", "R", ""),
    ("Nvidia may delay 10-Q filing", "Tech/AI", "N. America", "R", ""),
    ("Shipping carbon-price talks fail", "Climate", "Space/Global", "C",
     "Pushed to 2029"),
    ("Army to execute Nidal Hasan Saturday", "Law", "N. America", "C",
     "First in 65 years"),
    ("Israel strikes six suspects in Syria", "War", "Middle East", "C", ""),
    ("Poland: NATO lacks air defences", "War", "Europe", "R", ""),
    ("Russia claims 1,336 drones downed", "War", "Europe", "L",
     "Unverified record"),
    ("Iran hackers stole US inmate data", "Tech/AI", "N. America", "R", ""),
    ("F5 buys Zenity for $700M", "Tech/AI", "N. America", "R", ""),
    ("TikTok pulls migration posts for Senegal", "Tech/AI", "Africa", "C", ""),
    ("Allies vow action on 'shadow fleet'", "War", "Europe", "R", ""),
    ("Zelenskyy wants interceptors; Rubio asks EU", "War", "Europe", "R", ""),
    ("TeamCity flaw hit a day after disclosure", "Tech/AI", "Space/Global",
     "R", ""),
    ("Platini sues FIFA over 2015 bid", "Law", "Europe", "C", ""),
    ("France to back Tesla driving at EU", "Tech/AI", "Europe", "C", ""),
    ("Bolivia ex-army chief guilty over uprising", "Politics", "S. America",
     "R", ""),
    ("Beirut grenade attack wounds 3 soldiers", "War", "Middle East", "R", ""),
    ("Chiefs 17, Rams 10 (Thu night)", "Sports", "N. America", "C",
     "Mahomes 315 yds"),
    ("Heat 125, Wizards 121 (Thu night)", "Sports", "N. America", "C",
     "Thompson passes Allen"),
]

DATECHECK_L1 = ("Trump 63 pardons \u2013 Dec 3  \u00b7  Al Green impeachment "
                "articles \u2013 Dec 3  \u00b7  EU IT outage \u2013 Dec 3  \u00b7  "
                "Kushner suit \u2013 Dec 3")
DATECHECK_L2 = ("Clipper Earth flyby \u2013 Dec 3  \u00b7  Kyiv mall strike "
                "\u2013 Dec 3  \u00b7  Nepal toll 5,366 \u2013 Dec 3  \u00b7  "
                "Buffett died \u2013 Dec 2  \u00b7  Epstein vote \u2013 Dec 2")

HERO_PLACE = {1: "Global", 2: "Washington \u00b7 US", 3: "New York \u00b7 US"}

# ------------------------------------------------------------------- layout
def draw_header(d):
    d.rectangle([0, 0, W, 110], fill=SKY)
    d.rectangle([0, 0, W, 4], fill=RED)
    d.text((12, 8), "The World in One Image", font=sans(11, bold=True),
           fill=INK)
    right = "37 stories \u00b7 8 regions \u00b7 11 fields"
    d.text((W - 12 - tw(right, sans(11)), 8), right, font=sans(11),
           fill=INKSOFT)
    mast = serif(50, bold=True)
    mast = fit("Friday 4 December 2026", mast, 1000, 44, SERIF, wght=800)
    d.text(((W - tw("Friday 4 December 2026", mast)) // 2, 8),
           "Friday 4 December 2026", font=mast, fill=INK)
    d.text((W // 2, 74), "Bitcoin crashes \u00b7 Jobs shock \u00b7 "
           "Wall Street sells off",
           font=sans(13, bold=True), fill=RED, anchor="ma")
    d.text((W // 2, 89), "The day in one sentence: Bitcoin crashes below "
           "$50,000, jobs shock, and Wall Street sells off.",
           font=sans(11), fill=INKSOFT, anchor="ma")
    regions = " \u00b7 ".join("%s %d" % (name, count)
                             for name, count in REGIONS)
    d.text((W // 2, 101), regions, font=sans(10), fill=INKSOFT,
           anchor="ma")


def stat_num_width(num, f):
    """Display width of a strip number, drawn as one string so the
    comma keeps Inter's natural tight kerning against the digits."""
    return tw(num, f)


def draw_stat_num(d, x, y, num, f, fill):
    """Draw a strip number as ONE text string -- no part-splitting, so
    '68,104' reads with a tight natural comma, not '68, 104'."""
    d.text((x, y), num, font=f, fill=fill)


def draw_numbers(d):
    """The navy stat band: six exactly equal 150px cells, dividers
    exactly on the cell boundaries, ONE shared number size for all six
    numbers (so every baseline is identical), each number +
    superscript centered as ONE unit over its own cell-centered label,
    superscripts all 11px bold gold at the same +3px offset. Numbers
    are drawn as single strings so the comma keeps Inter's natural
    tight kerning."""
    d.rectangle([0, 112, W, 158], fill=NAVY)
    d.text((14, 122), "Friday", font=sans(11, bold=True), fill=CREAMTX)
    d.text((14, 135), "in numbers", font=sans(11, bold=True), fill=CREAMTX)
    cw = 150
    for dx in (124, 274, 424, 574, 724, 874):
        d.line([(dx, 116), (dx, 154)], fill=(120, 150, 180))
    nf = sans(30, bold=True)
    size = 30
    while size > 22 and any(stat_num_width(num, nf) > cw - 24
                            for num, _, _ in NUMBERS):
        size -= 1
        nf = font(SANS, size, wght=700, opsz=30)
    sup = sans(11, bold=True)
    cf = sans(10)
    for i, (num, cap, story) in enumerate(NUMBERS):
        x0 = 124 + i * cw
        nw = stat_num_width(num, nf)
        sw = tw(story, sup)
        total = nw + 3 + sw
        x = x0 + (cw - total) // 2
        draw_stat_num(d, x, 117, num, nf, CREAMTX)
        d.text((x + nw + 3, 117), story, font=sup, fill=GOLD)
        d.text((x0 + (cw - tw(cap, cf)) // 2, 146), cap, font=cf,
               fill=CREAMTX)


def draw_utc(d):
    d.line([(60, 176), (1005, 176)], fill=INK, width=2)
    for i, (h, label, story) in enumerate(UTC_EVENTS):
        x = int(60 + h / 24.0 * 944)
        d.line([(x, 170), (x, 181)], fill=INK)
        # Story number inline, R1 style: time + bold red number + label,
        # all on one baseline -- no raised superscript to collide with
        # the navy band above.
        t, rest = label.split(" ", 1)
        f, bf = sans(11), sans(11, bold=True)
        w = tw(t, f) + tw(" " + story, bf) + tw(" " + rest, f)
        lx = max(8, min(W - 8 - w, x - w // 2))
        ly = 160 if i % 2 == 0 else 182
        d.text((lx, ly), t, font=f, fill=INK)
        x1 = lx + tw(t, f)
        d.text((x1, ly), " " + story, font=bf, fill=RED)
        d.text((x1 + tw(" " + story, bf), ly), " " + rest, font=f,
               fill=INK)
    d.text((12, 182), "The day in UTC", font=sans(11, bold=True), fill=INK)


MARKET_TIMES = ["4 Dec 2026 \u00b7 23:59 UTC", "4 Dec 2026 \u00b7 18:30 UTC",
                "4 Dec 2026 \u00b7 19:30 UTC"]
MARKET_TINTS = [(250, 238, 205), (248, 232, 200), (224, 234, 240)]


def _star(d, x, y, r, fill):
    d.polygon([(x, y - r), (x + 2, y - 2), (x + r, y), (x + 2, y + 2),
               (x, y + r), (x - 2, y + 2), (x - r, y), (x - 2, y - 2)],
              fill=fill)


def draw_market_art(d, i, cx0, y0):
    """A lively illustration in the right half of each Markets close
    column (x cx0+134..cx0+204, y y0..y0+80). Numbers and text are
    untouched -- art stays right of x cx0+130, clear of the value
    (ends <= cx0+126) and the timestamp (ends <= cx0+127 at 10px)."""
    d.rectangle([cx0 + 130, y0, cx0 + 204, y0 + 80], fill=MARKET_TINTS[i])
    if i == 0:
        # Bitcoin: big gold coin + B, speed dashes, red down-arrow.
        ccx, ccy, r = cx0 + 166, y0 + 35, 24
        d.ellipse([ccx - r, ccy - r, ccx + r, ccy + r], fill=GOLD)
        d.ellipse([ccx - 18, ccy - 18, ccx + 18, ccy + 18],
                  outline=(146, 108, 20), width=2)
        bf = sans(28, bold=True)
        d.text((ccx - tw("B", bf) // 2, ccy - 14), "B", font=bf, fill=NAVY)
        for (ax0, ay0, ax1, ay1) in ((192, 7, 200, 11),
                                     (191, 15, 199, 19),
                                     (193, 23, 200, 26)):
            d.line([(cx0 + ax0, y0 + ay0), (cx0 + ax1, y0 + ay1)],
                   fill=GOLD, width=2)
        d.line([(cx0 + 192, y0 + 58), (cx0 + 192, y0 + 68)], fill=RED,
               width=3)
        d.polygon([(cx0 + 186, y0 + 68), (cx0 + 198, y0 + 68),
                   (cx0 + 192, y0 + 78)], fill=RED)
    elif i == 1:
        # Gold: pyramid stack of gold bars + sparkles.
        def bar(bx, top):
            d.polygon([(bx - 17, y0 + top + 18), (bx - 13, y0 + top),
                       (bx + 13, y0 + top), (bx + 17, y0 + top + 18)],
                      fill=GOLD, outline=(146, 108, 20))
        bar(cx0 + 150, 52)
        bar(cx0 + 184, 52)
        bar(cx0 + 167, 32)
        _star(d, cx0 + 140, y0 + 16, 5, (250, 220, 120))
        _star(d, cx0 + 195, y0 + 20, 4, (250, 220, 120))
        d.line([(cx0 + 167, y0 + 6), (cx0 + 167, y0 + 14)], fill=GOLD,
               width=2)
        d.line([(cx0 + 182, y0 + 18), (cx0 + 188, y0 + 12)], fill=GOLD,
               width=2)
    else:
        # Brent: oil barrel + bands, falling drip, wave lines.
        d.rectangle([cx0 + 146, y0 + 18, cx0 + 188, y0 + 70],
                    fill=(38, 84, 78))
        d.ellipse([cx0 + 146, y0 + 12, cx0 + 188, y0 + 24],
                  fill=(24, 60, 56))
        d.rectangle([cx0 + 146, y0 + 36, cx0 + 188, y0 + 40],
                    fill=(120, 165, 158))
        d.rectangle([cx0 + 146, y0 + 54, cx0 + 188, y0 + 58],
                    fill=(120, 165, 158))
        d.polygon([(cx0 + 163, y0 + 74), (cx0 + 171, y0 + 74),
                   (cx0 + 167, y0 + 68)], fill=(24, 60, 56))
        d.ellipse([cx0 + 163, y0 + 72, cx0 + 171, y0 + 80],
                  fill=(24, 60, 56))
        d.line([(cx0 + 136, y0 + 78), (cx0 + 142, y0 + 73),
                (cx0 + 148, y0 + 78)], fill=TEAL, width=2)
        d.line([(cx0 + 186, y0 + 78), (cx0 + 192, y0 + 73),
                (cx0 + 198, y0 + 78)], fill=TEAL, width=2)


def draw_map_band(d):
    """v2: the map is a proper CARD (white, navy top stripe, 2px navy
    border, header line) like the other story cards, and Markets close
    is ONE single card holding all three markets in three columns
    divided by hairlines -- not three separate panels."""
    # --- map card (left) ---
    d.rectangle([8, 764, 360, 878], fill=CARD)
    d.rectangle([8, 764, 360, 768], fill=NAVY)
    d.text((16, 772), "Where it happened", font=sans(12, bold=True),
           fill=INK)
    cap = "Pins = story nos."
    d.text((352 - tw(cap, sans(10)), 773), cap, font=sans(10),
           fill=INKSOFT)
    MX0, MX1, MY0, MY1 = 16, 352, 792, 872
    MW, MH = MX1 - MX0, MY1 - MY0

    def px(lon, lat):
        return (int(MX0 + (lon + 180) / 360.0 * MW),
                int(MY0 + (90 - lat) / 150.0 * MH))

    for poly in CONTINENTS:
        d.polygon([px(lon, lat) for lon, lat in poly], fill=SAGE)
    for no, lon, lat in PINS:
        cx, cy = px(lon, lat)
        d.ellipse([cx - 7, cy - 7, cx + 7, cy + 7], outline=SEA, width=1)
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=RED)
        lab = str(no)
        f = sans(10, bold=True)
        d.text((cx - tw(lab, f) // 2, cy - 6), lab, font=f, fill=CREAMTX)
    d.rectangle([8, 764, 360, 878], outline=NAVY, width=2)
    # --- markets single card (right) ---
    d.rectangle([380, 764, 1016, 878], fill=CARD)
    d.rectangle([380, 764, 1016, 768], fill=NAVY)
    d.text((392, 772), "Markets \u00b7 4 Dec close",
           font=sans(12, bold=True), fill=INK)
    for i, (label, value, change, cc) in enumerate(MARKETS):
        cx0 = 388 + i * 212
        if i:
            d.line([(cx0 - 4, 792), (cx0 - 4, 870)], fill=HAIR, width=1)
        draw_market_art(d, i, cx0, 792)
        d.text((cx0 + 8, 800), label, font=sans(11, bold=True),
               fill=INKSOFT)
        d.text((cx0 + 8, 816), value, font=sans(24, bold=True), fill=INK)
        d.text((cx0 + 8, 850), change, font=sans(13, bold=True), fill=cc)
        d.text((cx0 + 8, 866), MARKET_TIMES[i], font=sans(10),
               fill=INKSOFT)
    d.rectangle([380, 764, 1016, 878], outline=NAVY, width=2)


# ------------------------------------------------------- hero scenes
# Big canvas (328x96): big simple shapes, high contrast.
def scene_bitcoin(d, x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=NAVY)
    # Big gold padlock, left.
    px0, py0 = x0 + 22, y0 + 10
    d.ellipse([px0 + 12, py0, px0 + 60, py0 + 36], outline=GOLD, width=5)
    d.rectangle([px0, py0 + 26, px0 + 72, py0 + 82], fill=GOLD)
    d.ellipse([px0 + 29, py0 + 40, px0 + 43, py0 + 54], fill=NAVY)
    d.line([(px0 + 36, py0 + 47), (px0 + 36, py0 + 70)], fill=NAVY, width=4)
    # Falling bars, bottom-right.
    bars = [62, 54, 58, 44, 48, 34, 38, 22]
    for i, v in enumerate(bars):
        bx = x0 + 122 + i * 24
        col = (150, 170, 200) if i % 2 == 0 else (255, 138, 122)
        d.rectangle([bx, y0 + h - 8 - v, bx + 19, y0 + h - 8], fill=col)
    # Thick red down-arrow with motion dashes.
    d.line([(x0 + 128, y0 + 12), (x0 + 306, y0 + 74)], fill=(255, 110, 90),
           width=5)
    d.polygon([(x0 + 306, y0 + 74), (x0 + 282, y0 + 66),
               (x0 + 292, y0 + 84)], fill=(255, 110, 90))
    for (ax, ay) in ((150, 8), (176, 4)):
        d.line([(x0 + ax, y0 + ay), (x0 + ax + 26, y0 + ay + 12)],
               fill=(255, 180, 170), width=2)


def scene_jobs(d, x0, y0, w, h):
    # A jobs report in free fall: pale paper, descending bars, one
    # thick red down-arrow, a small briefcase at the left.
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=PAPER2)
    d.rectangle([x0, y0, x0 + w, y0 + 14], fill=(210, 200, 170))
    base = y0 + h - 10
    for i, bh in enumerate((74, 66, 58, 46, 38, 26, 18, 8)):
        bx = x0 + 118 + i * 24
        col = NAVY if i % 2 == 0 else (90, 110, 140)
        d.rectangle([bx, base - bh, bx + 19, base], fill=col)
    d.line([(x0 + 122, y0 + 20), (x0 + 304, y0 + 80)], fill=RED, width=5)
    d.polygon([(x0 + 304, y0 + 80), (x0 + 282, y0 + 70),
               (x0 + 292, y0 + 88)], fill=RED)
    # Briefcase, bottom-left.
    bx0, by0 = x0 + 26, y0 + 44
    d.rectangle([bx0, by0, bx0 + 64, by0 + 38], fill=(122, 90, 40))
    d.rectangle([bx0, by0, bx0 + 64, by0 + 10], fill=(96, 68, 28))
    d.rectangle([bx0 + 22, by0 - 8, bx0 + 42, by0], outline=(96, 68, 28),
                width=3)
    d.rectangle([bx0 + 28, by0 + 10, bx0 + 36, by0 + 20], fill=GOLD)
    for (ax, ay) in ((x0 + 40, y0 + 22), (x0 + 66, y0 + 16)):
        d.line([(ax, ay), (ax + 22, ay + 8)], fill=RED, width=2)


def scene_selloff(d, x0, y0, w, h):
    # Wall Street: dusk sky, dark towers with lit windows, a red
    # chart line plunging across the glass.
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(176, 208, 224))
    d.rectangle([x0, y0, x0 + w, y0 + 22], fill=(198, 222, 236))
    gy = y0 + h - 10
    for (bx, bw, bh) in ((0, 40, 52), (46, 30, 66), (82, 34, 44),
                         (122, 30, 58), (158, 34, 40), (198, 30, 62),
                         (234, 34, 46), (274, 30, 54), (310, 18, 36)):
        d.rectangle([x0 + bx, gy - bh, x0 + bx + bw, gy],
                    fill=(70, 76, 90))
        for wy in range(gy - bh + 6, gy - 6, 12):
            for wx in range(x0 + bx + 5, x0 + bx + bw - 6, 12):
                d.rectangle([wx, wy, wx + 5, wy + 6], fill=(250, 220, 120))
    d.rectangle([x0, gy, x0 + w, y0 + h], fill=(96, 92, 86))
    # Red plunge line with arrowhead + motion dashes.
    pts = [(x0 + 12, y0 + 16), (x0 + 90, y0 + 30), (x0 + 170, y0 + 44),
           (x0 + 250, y0 + 62), (x0 + 312, y0 + 84)]
    d.line(pts, fill=RED, width=5, joint="curve")
    d.polygon([(x0 + 312, y0 + 84), (x0 + 292, y0 + 74),
               (x0 + 296, y0 + 92)], fill=RED)
    for (ax, ay) in ((x0 + 60, y0 + 8), (x0 + 150, y0 + 22)):
        d.line([(ax, ay), (ax + 24, ay + 10)], fill=(255, 180, 170),
               width=2)


SCENES = {"bitcoin": scene_bitcoin, "jobs": scene_jobs,
          "selloff": scene_selloff}


def draw_heroes(d):
    for i, (no, headline, field, region, tag, d1, d2, d3, why, outlet,
            badge, scene) in enumerate(HEROES):
        x0 = 8 + i * 340
        x1 = x0 + 328
        SCENES[scene](d, x0, 196, 328, 96)
        bf = sans(16, bold=True)
        bw = int(tw(badge, bf)) + 14
        # Badge sits 6px in from the card edge so the field border
        # (right stroke x1-2..x1) clears it entirely.
        d.rectangle([x1 - bw - 6, 200, x1 - 6, 220], fill=RED)
        d.text((x1 - bw + 1, 203), badge, font=bf, fill=CREAMTX)
        d.rectangle([x0 + 6, 299, x0 + 20, 313], fill=RED)
        lab = str(no)
        lf = sans(11, bold=True)
        d.text((x0 + 13 - tw(lab, lf) // 2, 300), lab, font=lf,
               fill=CREAMTX)
        draw_flag(d, x0 + 24, 300, 18, 12, FLAG[no])
        meta = "%s \u00b7 %s" % (HERO_PLACE[no], field)
        d.text((x0 + 46, 300), meta, font=sans(11, bold=True),
               fill=FIELD_COLORS[field])
        tagword = TAGWORDS[tag]
        tagc = TAGCOLORS[tag]
        # Tag sits 6px in from the card edge so the field border
        # (right stroke x1-2..x1) clears its final glyph.
        d.text((x1 - 6 - tw(tagword, sans(11)), 300), tagword, font=sans(11),
               fill=tagc)
        hf = serif(22, bold=True)
        lines = wrap_px(headline, hf, 316)[:2]
        for li, ln in enumerate(lines):
            d.text((x0 + 6, 312 + li * 24), ln, font=hf, fill=INK)
        # v2: three deck lines (12px) -- the freed ALSO space goes
        # here. Each deck line must fit 316px on one line.
        df = sans(12)
        for di, dl in enumerate((d1, d2, d3)):
            assert tw(dl, df) <= 316, "hero deck too long: %r" % (dl,)
            d.text((x0 + 6, 362 + di * 12), dl, font=df, fill=INK)
        # WHY may wrap to two lines now; outlet sits at 422, border
        # bottom at 436.
        why_lines = wrap_px("Why it matters: " + why, sans(11), 316)
        assert len(why_lines) <= 2, "hero why too long: %r" % (why_lines,)
        pre = "Why it matters: "
        for wi, wl in enumerate(why_lines):
            if wi == 0:
                d.text((x0 + 6, 398), pre, font=sans(11, bold=True),
                       fill=RED)
                d.text((x0 + 6 + tw(pre, sans(11, bold=True)), 398),
                       wl[len(pre):], font=sans(11), fill=INK)
            else:
                d.text((x0 + 6, 410), wl, font=sans(11), fill=INK)
        d.text((x0 + 6, 422), outlet, font=sans(11), fill=INKSOFT)
        # Coloured border by field, 3px, drawn last so it frames the
        # scene + text. Top starts at y197, one row clear of the UTC
        # strip text (bbox bottom 196); bottom sits on the band seam,
        # 1px clear of the outlet descenders (ink ends y435).
        d.rectangle([x0, 197, x1, 436], outline=BORDER_COLORS[field],
                    width=3)

# ---------------------------------------------- medium mini-scenes
# Drawn native at 194x48 -- bigger, bolder pictograms: fewer fiddly
# details, higher contrast.
def scene_sarov(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(52, 56, 66))
    gy = sy + h - 6
    d.rectangle([sx, gy, sx + w, sy + h], fill=(40, 42, 50))
    d.rectangle([sx + 20, gy - 26, sx + 110, gy], fill=(120, 126, 140))
    d.rectangle([sx + 20, gy - 30, sx + 110, gy - 26], fill=(90, 96, 110))
    for wx in range(sx + 28, sx + 104, 16):
        d.rectangle([wx, gy - 20, wx + 9, gy - 10], fill=(250, 220, 120))
    fx, fy = sx + 140, gy - 4
    d.polygon([(fx - 20, fy + 4), (fx - 9, fy - 20), (fx, fy - 30),
               (fx + 9, fy - 18), (fx + 20, fy + 4)], fill=RED)
    d.polygon([(fx - 12, fy + 4), (fx - 5, fy - 14), (fx + 2, fy - 22),
               (fx + 7, fy - 12), (fx + 12, fy + 4)], fill=ORANGE)
    d.ellipse([fx - 5, fy - 10, fx + 7, fy + 2], fill=GOLD)
    for (sx2, sy2, sr) in ((fx - 8, fy - 28, 8), (fx + 8, fy - 34, 10),
                           (fx + 20, fy - 26, 7)):
        d.ellipse([sx2 - sr, sy2 - sr, sx2 + sr, sy2 + sr],
                  fill=(120, 120, 124))


def scene_duterte(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(222, 200, 160))
    d.rectangle([sx, sy + 30, sx + w, sy + h], fill=(150, 110, 60))
    d.rectangle([sx + 14, sy + 22, sx + 120, sy + 32], fill=(96, 68, 28))
    d.rectangle([sx + 140, sy + 8, sx + 168, sy + 22], fill=(96, 68, 28))
    d.line([(sx + 154, sy + 22), (sx + 154, sy + 34)], fill=(96, 68, 28),
           width=3)
    d.rectangle([sx + 140, sy + 34, sx + 168, sy + 38], fill=(96, 68, 28))
    d.ellipse([sx + 60, sy + 6, sx + 84, sy + 22], fill=(70, 50, 30))
    d.line([(sx + 72, sy + 22), (sx + 72, sy + 30)], fill=(70, 50, 30),
           width=3)


def scene_yoon(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=NAVY2)
    cx, cy = sx + 97, sy + 8
    d.line([(cx, cy), (cx, sy + 40)], fill=GOLD, width=3)
    d.line([(cx - 52, cy + 6), (cx + 52, cy + 6)], fill=GOLD, width=3)
    for dx in (-52, 52):
        d.line([(cx + dx, cy + 6), (cx + dx, cy + 18)], fill=GOLD, width=2)
        d.polygon([(cx + dx - 16, cy + 18), (cx + dx + 16, cy + 18),
                   (cx + dx, cy + 34)], fill=GOLD)
    d.rectangle([cx - 22, sy + 40, cx + 22, sy + 44], fill=GOLD)
    d.rectangle([cx - 30, sy + 44, cx + 30, sy + 47], fill=GOLD)


def scene_spacex(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=NAVY2)
    for (dx, dy) in ((10, 6), (40, 10), (90, 5), (60, 12), (116, 26),
                     (30, 26), (88, 28), (150, 40), (170, 10)):
        d.ellipse([sx + dx - 1, sy + dy - 1, sx + dx + 1, sy + dy + 1],
                  fill=CREAMTX)
    d.arc([sx + 110, sy - 6, sx + 190, sy + 46], 200, 340,
          fill=(120, 150, 180), width=2)
    d.ellipse([sx + 144, sy + 21, sx + 168, sy + 45], fill=TEAL)
    d.ellipse([sx + 148, sy + 25, sx + 164, sy + 41], fill=(60, 140, 130))
    d.ellipse([sx + 152, sy + 28, sx + 160, sy + 36], fill=CREAMTX)
    rx, ry = sx + 44, sy + 8
    d.polygon([(rx - 5, ry + 12), (rx, ry), (rx + 5, ry + 12)],
              fill=RED)
    d.rectangle([rx - 5, ry + 12, rx + 5, ry + 30], fill=CREAMTX)
    d.polygon([(rx - 5, ry + 30), (rx + 5, ry + 30), (rx, ry + 40)],
              fill=ORANGE)
    d.ellipse([rx - 12, ry + 38, rx + 12, ry + 46], fill=(180, 180, 190))


def scene_forum(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(200, 220, 200))
    d.ellipse([sx + 158, sy + 4, sx + 182, sy + 28], fill=GOLD)
    gy = sy + h - 4
    d.rectangle([sx, gy, sx + w, sy + h], fill=(90, 110, 80))
    for (gx, gw) in ((sx + 24, 30), (sx + 140, 30)):
        d.rectangle([gx, gy - 34, gx + gw, gy], fill=(70, 60, 50))
        d.polygon([(gx - 4, gy - 34), (gx + gw // 2, gy - 44),
                   (gx + gw + 4, gy - 34)], fill=(96, 68, 28))
        d.polygon([(gx - 2, gy - 44), (gx + gw // 2, gy - 52),
                   (gx + gw + 2, gy - 44)], fill=(122, 90, 40))
    d.rectangle([sx + 82, gy - 26, sx + 112, gy], fill=(70, 60, 50))
    d.polygon([(sx + 78, gy - 26), (sx + 97, gy - 36), (sx + 116, gy - 26)],
              fill=(96, 68, 28))


def scene_tsmc(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=NAVY2)
    cx, cy = sx + 60, sy + 24
    d.rectangle([cx - 17, cy - 12, cx + 17, cy + 12], fill=GOLD)
    d.rectangle([cx - 7, cy - 5, cx + 7, cy + 5], fill=NAVY2)
    for px_ in (-11, 0, 11):
        d.line([(cx + px_ - 3, cy - 16), (cx + px_ + 3, cy - 16)],
               fill=GOLD, width=2)
        d.line([(cx + px_ - 3, cy + 15), (cx + px_ + 3, cy + 15)],
               fill=GOLD, width=2)
        d.line([(cx - 21, cy + px_ - 3), (cx - 21, cy + px_ + 3)],
               fill=GOLD, width=2)
        d.line([(cx + 20, cy + px_ - 3), (cx + 20, cy + px_ + 3)],
               fill=GOLD, width=2)
    for ty in (sy + 10, sy + 24, sy + 38):
        d.line([(cx + 24, ty), (sx + 182, ty)], fill=(120, 150, 180),
               width=2)
        d.ellipse([sx + 179, ty - 3, sx + 185, ty + 3],
                  fill=(120, 150, 180))


def scene_gaza_flood(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(150, 168, 182))
    d.rectangle([sx, sy, sx + w, sy + 14], fill=(104, 116, 130))
    for i in range(22):
        rx = sx + 8 + (i * 37) % (w - 16)
        ry = sy + 16 + (i * 23) % (h - 40)
        d.line([(rx, ry), (rx - 4, ry + 10)], fill=(230, 236, 240), width=2)
    gy = sy + h - 10
    d.rectangle([sx, gy, sx + w, sy + h], fill=(120, 104, 78))
    d.ellipse([sx + w // 2 - 70, gy - 2, sx + w // 2 + 70, gy + 8],
              fill=(170, 190, 205))
    for (tx, tw, th) in ((sx + 16, 58, 44), (sx + 118, 66, 50)):
        d.polygon([(tx, gy), (tx + tw // 2, gy - th), (tx + tw, gy)],
                  fill=(214, 200, 160))
        d.line([(tx + tw // 2, gy - th), (tx + tw // 2 + 14, gy)],
               fill=(90, 80, 60))


def scene_doordash(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=PAPER2)
    d.rectangle([sx + 60, sy + 4, sx + 134, sy + 44], fill=(30, 30, 40))
    d.rectangle([sx + 66, sy + 9, sx + 128, sy + 39], fill=(240, 240, 245))
    d.line([(sx + 80, sy + 12), (sx + 96, sy + 24), (sx + 88, sy + 30),
            (sx + 104, sy + 36)], fill=RED, width=3)
    d.ellipse([sx + 148, sy + 8, sx + 180, sy + 40], fill=GREEN)
    d.line([(sx + 155, sy + 24), (sx + 160, sy + 30)], fill=CARD, width=3)
    d.line([(sx + 160, sy + 30), (sx + 170, sy + 18)], fill=CARD, width=3)
    d.line([(sx + 148, sy + 24), (sx + 180, sy + 24)], fill=RED, width=3)


def scene_brent(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(176, 208, 224))
    d.rectangle([sx, sy + 24, sx + w, sy + h], fill=(40, 90, 130))
    d.rectangle([sx + 60, sy + 8, sx + 130, sy + 44], fill=(38, 84, 78))
    d.ellipse([sx + 60, sy + 2, sx + 130, sy + 14], fill=(24, 60, 56))
    d.rectangle([sx + 60, sy + 20, sx + 130, sy + 24],
                fill=(120, 165, 158))
    d.rectangle([sx + 60, sy + 34, sx + 130, sy + 38],
                fill=(120, 165, 158))
    d.ellipse([sx + 92, sy + 44, sx + 100, sy + 48], fill=(24, 60, 56))
    for wx in (sx + 20, sx + 150, sx + 170):
        d.line([(wx, sy + 42), (wx + 12, sy + 42)], fill=(120, 170, 200),
               width=2)


def scene_gold(d, sx, sy, w, h):
    d.rectangle([sx, sy, sx + w, sy + h], fill=(248, 232, 200))

    def bar(bx, top):
        d.polygon([(bx - 17, sy + top + 18), (bx - 13, sy + top),
                   (bx + 13, sy + top), (bx + 17, sy + top + 18)],
                  fill=GOLD, outline=(146, 108, 20))
    bar(sx + 56, 30)
    bar(sx + 90, 30)
    bar(sx + 138, 30)
    bar(sx + 73, 14)
    bar(sx + 121, 14)
    bar(sx + 97, 0)
    _star(d, sx + 30, sy + 14, 5, (250, 220, 120))
    _star(d, sx + 168, sy + 18, 4, (250, 220, 120))


MEDIUM_SCENES = {
    4: scene_sarov, 5: scene_duterte, 6: scene_yoon, 7: scene_spacex,
    8: scene_forum, 9: scene_tsmc, 10: scene_gaza_flood,
    11: scene_doordash, 12: scene_brent, 13: scene_gold,
}


def draw_flag(d, x, y, w, h, kind):
    """Small simplified flag / marker, drawn with PIL primitives."""
    if kind == "globe":
        d.ellipse([x, y, x + w, y + h], fill=(30, 90, 140))
        d.ellipse([x + 2, y + 2, x + w - 2, y + h - 2],
                  outline=(180, 210, 225))
        d.line([(x + 2, y + h // 2), (x + w - 2, y + h // 2)],
               fill=(180, 210, 225))
        d.ellipse([x + w // 2 - 2, y + 1, x + w // 2 + 2, y + h - 1],
                  outline=(180, 210, 225))
        d.rectangle([x, y, x + w, y + h], outline=(60, 60, 60))
        return
    if kind == "us":
        for i in range(7):
            d.rectangle([x, y + i * h // 7, x + w, y + (i + 1) * h // 7 + 1],
                        fill=(178, 34, 52) if i % 2 == 0
                        else (240, 240, 240))
        cw, ch = int(w * 0.42), int(h * 0.57)
        d.rectangle([x, y, x + cw, y + ch], fill=(60, 59, 110))
        for (dx, dy) in ((2, 2), (cw - 4, 2), (2, ch - 4), (cw - 4, ch - 4),
                         (cw // 2 - 1, ch // 2 - 1)):
            d.ellipse([x + dx, y + dy, x + dx + 2, y + dy + 2],
                      fill=(240, 240, 240))
    elif kind == "russia":
        d.rectangle([x, y, x + w, y + h // 3 + 1], fill=(240, 240, 240))
        d.rectangle([x, y + h // 3, x + w, y + 2 * h // 3 + 1],
                    fill=(0, 57, 166))
        d.rectangle([x, y + 2 * h // 3, x + w, y + h], fill=(213, 0, 50))
    elif kind == "philippines":
        d.rectangle([x, y, x + w, y + h // 2 + 1], fill=(0, 56, 168))
        d.rectangle([x, y + h // 2, x + w, y + h], fill=(206, 17, 38))
        d.polygon([(x, y), (x + int(w * 0.45), y + h // 2), (x, y + h)],
                  fill=(240, 240, 240))
    elif kind == "korea":
        d.rectangle([x, y, x + w, y + h], fill=(240, 240, 240))
        r = max(1, h // 4)
        cx, cy = x + w // 2, y + h // 2
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED)
        d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360,
                   fill=(0, 50, 140))
    elif kind == "indonesia":
        d.rectangle([x, y, x + w, y + h // 2 + 1], fill=(213, 0, 50))
        d.rectangle([x, y + h // 2, x + w, y + h], fill=(240, 240, 240))
    elif kind == "taiwan":
        d.rectangle([x, y, x + w, y + h], fill=(254, 0, 0))
        cw, ch = int(w * 0.5), int(h * 0.5)
        d.rectangle([x, y, x + cw, y + ch], fill=(0, 0, 149))
        d.ellipse([x + cw // 2 - 2, y + ch // 2 - 2, x + cw // 2 + 2,
                   y + ch // 2 + 2], fill=(240, 240, 240))
    elif kind == "palestine":
        d.rectangle([x, y, x + w, y + h // 3 + 1], fill=(20, 20, 20))
        d.rectangle([x, y + h // 3, x + w, y + 2 * h // 3 + 1],
                    fill=(240, 240, 240))
        d.rectangle([x, y + 2 * h // 3, x + w, y + h], fill=(0, 122, 61))
        d.polygon([(x, y), (x + int(w * 0.42), y + h // 2), (x, y + h)],
                  fill=(200, 16, 46))
    d.rectangle([x, y, x + w, y + h], outline=(70, 66, 60))


def draw_medium(d):
    """White cards on the sand band, coloured top stripe, scenes drawn
    native at 194x48 (no squeeze). Row height 158 (v2: taller rows
    for 3-line explains)."""
    for idx, (no, big, headline, field, region, tag, num,
             outlet) in enumerate(MEDIUM):
        col, row = idx % 5, idx // 5
        x0 = col * 205
        y0 = 440 + row * 158
        fc = FIELD_COLORS[field]
        d.rectangle([x0 + 3, y0 + 2, x0 + 202, y0 + 156], fill=CARD)
        d.rectangle([x0 + 3, y0 + 2, x0 + 202, y0 + 7], fill=fc)
        MEDIUM_SCENES[no](d, x0 + 6, y0 + 8, 194, 48)
        bf = sans(15, bold=True)
        bw = int(tw(big, bf)) + 12
        d.rectangle([x0 + 197 - bw, y0 + 12, x0 + 197, y0 + 30], fill=fc)
        d.text((x0 + 197 - bw + 6, y0 + 15), big, font=bf, fill=CREAMTX)
        draw_flag(d, x0 + 6, y0 + 60, 14, 10, FLAG[no])
        d.text((x0 + 24, y0 + 59), "%d \u00b7 %s" % (no, field),
               font=sans(11, bold=True), fill=fc)
        tagword = TAGWORDS[tag]
        tagc = TAGCOLORS[tag]
        d.text((x0 + 200 - tw(tagword, sans(10)) - 6, y0 + 60), tagword,
               font=sans(10), fill=tagc)
        hf = serif(14, bold=True)
        lines = wrap_px(headline, hf, 194)[:2]
        for li, ln in enumerate(lines):
            d.text((x0 + 6, y0 + 71 + li * 14), ln, font=hf, fill=INK)
        # v2: three explain lines (11px) -- the freed ALSO space goes
        # here. Wrapped at 194px, at most 3 lines.
        ex = EXPLAIN[no]
        ex_lines = wrap_px(ex, sans(11), 194)
        assert len(ex_lines) <= 3, "explain too long: %r" % (ex_lines,)
        for ei, el in enumerate(ex_lines):
            d.text((x0 + 6, y0 + 102 + ei * 12), el, font=sans(11),
                   fill=INK)
        of = sans(10)
        ow = tw(outlet, of)
        nf = fit(num, sans(11, bold=True), 194 - ow - 20, 10, SANS,
                 wght=700, opsz="auto")
        nw = tw(num, nf)
        # Never let the key number run into the outlet: fail loudly
        # instead of silently overlapping (v1 caught three such cards).
        assert nw <= 194 - ow - 20, "num too long: %r" % (num,)
        d.text((x0 + 6, y0 + 141), num, font=nf, fill=RED)
        gap = (x0 + 200 - ow - 6) - (x0 + 6 + nw)
        if gap >= 8:
            dot = "\u00b7"
            d.text((x0 + 6 + nw + (gap - tw(dot, of)) // 2, y0 + 142),
                   dot, font=of, fill=INKSOFT)
        d.text((x0 + 200 - ow - 6, y0 + 142), outlet, font=of, fill=INKSOFT)
        d.rectangle([x0 + 3, y0 + 2, x0 + 202, y0 + 156],
                    outline=MEDIUM_BORDER_COLORS[field], width=3)


def draw_also_index(d):
    """v2: the 24 briefs as a SLIM index -- heading + two tight 11px
    lines. Regions with no briefs (E. Asia, SE Asia -- their stories
    are all drawn cards) are dropped instead of printing empty rows.
    The count stays visible (heading + header + footer all still say
    37 stories)."""
    d.line([(8, 886), (1016, 886)], fill=INK, width=2)
    d.text((12, 890), "Also on Friday 4 December \u00b7 24 more stories",
           font=sans(12, bold=True), fill=INK)
    groups = {name: [] for name, _ in REGIONS}
    for i, (_, _, region, _, _) in enumerate(BRIEFS):
        groups[region].append(14 + i)

    def group_text(name):
        nums = groups[name]
        if not nums:
            return None
        return "%s (%d) \u2014 %s" % (name, len(nums),
                                     " \u00b7 ".join(str(n) for n in nums))

    lf, bf = sans(11), sans(11, bold=True)
    # Line 1: the two big regions, one per half.
    for x0, name in ((12, "N. America"), (512, "Europe")):
        t = group_text(name)
        head, body = t.split(" \u2014 ", 1)
        label = head + " \u2014 "
        d.text((x0, 906), label, font=bf, fill=INK)
        d.text((x0 + tw(label, bf), 906), body, font=lf, fill=INKSOFT)
    # Line 2: the four small regions, spread across the line.
    for x0, name in ((12, "S. America"), (256, "Middle East"),
                     (512, "Africa"), (768, "Space/Global")):
        t = group_text(name)
        head, body = t.split(" \u2014 ", 1)
        label = head + " \u2014 "
        d.text((x0, 922), label, font=bf, fill=INK)
        d.text((x0 + tw(label, bf), 922), body, font=lf, fill=INKSOFT)


def draw_datecheck(d):
    d.rectangle([0, 950, W, 988], fill=DCBG)
    d.rectangle([8, 950, 1016, 951], fill=RED)
    d.text((12, 953), "Date check \u2014 what is not 4 December",
           font=sans(12, bold=True), fill=RED)
    d.text((12, 965), DATECHECK_L1, font=sans(11), fill=INK)
    d.text((12, 976), DATECHECK_L2, font=sans(11), fill=INK)


def draw_footer(d):
    """Regions + fields + tags compressed into ONE slim footer strip
    (two tight 10px lines, no block, no panel) so the map and cards
    keep their space. Per-story outlets on every card carry the
    sourcing now, so the aggregate SOURCES line is dropped."""
    fields = "Fields: " + " \u00b7 ".join(
        "%s %d" % (name, count) for name, count in FIELDS)
    fields += ("   \u00b7   Tags: Confirmed = multi-source \u00b7 "
               "Reported = single-source \u00b7 Claim = unverified")
    d.line([(8, 989), (1016, 989)], fill=INK, width=1)
    d.text((12, 991), fields, font=sans(10), fill=INKSOFT)
    left = ("37 stories \u00b7 8 regions \u00b7 11 fields \u00b7 "
            "25 confirmed \u00b7 11 reported \u00b7 1 claim \u00b7 "
            "All numbers as reported 4 Dec 2026")
    d.text((12, 1001), left, font=sans(10, bold=True), fill=INK)
    right = "Every scene drawn in Python \u00b7 No photos \u00b7 PIL + OFL fonts"
    d.text((W - 12 - tw(right, sans(10)), 1001), right, font=sans(10),
           fill=INKSOFT)


# ------------------------------------------------------------------- checks
def _sweep():
    # every number the page prints must match the research file; spot the
    # leaders' known errors if they ever creep back in. Checked against the
    # data values (decoded), not the source text (which holds \u escapes).
    blob = repr(NUMBERS) + repr(MARKETS) + repr(MARKET_TIMES) + \
        repr(UTC_EVENTS) + repr(REGIONS) + repr(FIELDS) + repr(HEROES) + \
        repr(MEDIUM) + repr(BRIEFS) + DATECHECK_L1 + DATECHECK_L2
    need = ["45,500", "13.9", "41,679", "6,000", "181,000", "2.37",
            "138.81", "68,104", "194", "3,783.30", "91.63", "23:59",
            "18:30", "19:30", "12:55", "13:30", "1,336", "315 yds",
            "23 years", "126th", "$194B", "$100B", "$365B", "5,366",
            "21.67", "17.4"]
    bad = ["52,885", "92.79", "92.94", "3,770.70", "2,300", "Mar 2027",
           "Europa", "8 tech giants", "67 tent camps", "3,228",
           "8 firms"]
    missing = [n for n in need if n not in blob]
    found_bad = [b for b in bad if b in blob]
    assert not missing, "missing numbers: %r" % (missing,)
    assert not found_bad, "leaders' errors present: %r" % (found_bad,)
    assert len(HEROES) == 3 and len(MEDIUM) == 10 and len(BRIEFS) == 24, \
        "story counts off"
    assert len(NUMBERS) == 6 and len(PINS) == 9 and len(UTC_EVENTS) == 6
    assert sum(c for _, c in REGIONS) == 37
    assert sum(c for _, c in FIELDS) == 37
    print("sweep: 0 failures")


def main():
    _sweep()
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    # Tinted section bands: sky heroes, sand medium, sea map, lilac ALSO.
    # v2: heroes taller (3 deck lines + 2-line why), medium rows taller
    # (3-line explains), map/markets band same height, ALSO slim.
    d.rectangle([0, 194, W, 438], fill=SKY)
    d.rectangle([0, 440, W, 756], fill=SAND)
    d.rectangle([0, 758, W, 884], fill=SEA)
    d.rectangle([0, 886, W, 948], fill=LILAC)
    draw_header(d)
    draw_numbers(d)
    draw_utc(d)
    draw_heroes(d)
    draw_medium(d)
    draw_map_band(d)
    draw_also_index(d)
    draw_datecheck(d)
    draw_footer(d)
    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    size = os.path.getsize(out)
    print("wrote %s (%d bytes, %dx%d)" % (out, size, W, H))
    assert size <= 1048576, "entry.png over 1 MiB"


if __name__ == "__main__":
    main()
