#!/usr/bin/env python3
"""Render the front page for news-image-20261204.

Draws "THE WORLD IN ONE DAY — FRIDAY 4 DECEMBER 2026": 33 sourced
stories (3 big illustrated cards, 10 small cards, a numbered world map,
a 20-item list, KPI strip, region chips and a DATE CHECK box).

Everything is drawn in code with PIL from the story tables below — no
photos, no network, no clock. Same input always yields the same PNG.
Layout grid (all y in px): masthead 0-100, gold rule 100-105, KPIs
136-190, chips 197-220, big cards 228-392, small cards 400-480 and
484-564, map 590-700, list 706-880, date check 888-966, footer to 1018.

Usage: python3 render.py [output-path]   (default: entry.png)
"""

import hashlib
import sys

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 28
CW = W - 2 * MARGIN  # 968 content width

# ---------------------------------------------------------------- palette
CREAM = "#f7f2e8"
NAVY = "#16283f"
GOLD = "#d9a441"
INK = "#1a1a1a"
GRAY = "#55534b"
FAINT = "#8a8578"
CARD_LINE = "#d8d2c4"
MAP_BG = "#e2dccd"
MAP_LAND = "#9aa7b5"
MAP_LINE = "#beb6a4"
DATE_BG = "#fff8dc"
WHITE = "#ffffff"

REGION = {
    "MIDDLE EAST": "#b3261e",
    "EUROPE": "#3d5a80",
    "ASIA-PACIFIC": "#2e7d6b",
    "AMERICAS": "#6a4fa3",
    "SPORT": "#2e7d32",
    "SCIENCE & TECH": "#a67c00",
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(f"{FONT_DIR}/{name}", size)


F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)
F_SERIF = lambda s: font("DejaVuSerif.ttf", s)
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)
F_SANS = lambda s: font("DejaVuSans.ttf", s)
F_SANS_O = lambda s: ImageFont.truetype(
    "/usr/share/fonts/truetype/liberation/LiberationSans-Italic.ttf", s)

# ------------------------------------------------------------------- data
SUBLINE = ("India passes delimitation bills  \u2022  Kyiv mall hit, 4 killed"
           "  \u2022  Tanker burns off Hormuz")

KPIS = [
    ("850", "LOK SABHA SEATS AFTER DELIMITATION"),
    ("177-65", "RAJYA SABHA VOTE FOR THE BILLS"),
    ("5.5", "MAGNITUDE OF THE \u00c7ORUM QUAKE"),
    ("5,366", "NEPAL FLOOD TOLL AFTER MISSING DECLARED DEAD"),
    ("5-3", "SINDAROV LEADS GUKESH AFTER GAME 8"),
    ("$51.3K", "BITCOIN'S 2-YEAR LOW AFTER NSA WARNING"),
]

CHIPS = [
    ("MIDDLE EAST", 4),
    ("EUROPE", 8),
    ("ASIA-PACIFIC", 6),
    ("AMERICAS", 7),
    ("SPORT", 5),
    ("SCIENCE & TECH", 3),
]

# (number, place, region, headline, subtext, source, tint, icon)
BIG = [
    (1, "INDIA", "ASIA-PACIFIC", "Parliament passes delimitation, "
     "women's quota",
     "Rajya Sabha 177-65; Lok Sabha 550\u2192850, 33% women.",
     "(Reuters, Dec 3)", "#dcebe4", "parliament"),
    (2, "KYIV", "EUROPE", "Russian missile hits Kyiv mall, 4 killed",
     "Missile hits the Oasis shopping mall; 23 wounded in the capital.",
     "(AP / Reuters, Dec 3)", "#dde4ec", "flame"),
    (3, "HORMUZ", "MIDDLE EAST", "Tanker hit by mine leaving the Strait, "
     "on fire",
     "IRGC says the tanker exploded after striking a mine leaving "
     "the Strait.",
     "(Reuters, Dec 3)", "#f3ddd8", "tanker"),
]

# (number, place, region, headline, subtext, icon)
SMALL = [
    (4, "CORUM", "EUROPE", "M5.5 quake shakes central Turkey",
     "Felt in Ankara; no deaths.", "quake"),
    (5, "EISENKOT", "EUROPE", "Eisenkot 'back on track' to unseat Netanyahu",
     "Coalition talks moving again.", "flag"),
    (6, "UAE", "MIDDLE EAST", "UAE quits Sudan mediation Quad",
     "Walks out of mediation group.", "star"),
    (7, "KIM", "ASIA-PACIFIC", "Kim's China state visit ends",
     "Tea with Xi; Tianjin cruise.", "globe"),
    (8, "HUANG", "SCIENCE & TECH", "Nvidia chief grilled in Senate on chip",
     "Chips smuggled, he tells panel.", "chip"),
    (9, "META", "EUROPE", "EU accuses Meta of failing to stop scammers",
     "Fines loom for Facebook, IG.", "shield"),
    (10, "CHESS", "SPORT", "Game 8 drawn; Sindarov leads Gukesh 5-3",
     "Game 9 is Friday, 9 a.m. ET.", "pawn"),
    (11, "EL NI\u00d1O", "SCIENCE & TECH",
     "Strongest El Ni\u00f1o since 1950, WMO says",
     "+3.6\u00b0C seas; 49m face hunger.", "wave"),
    (12, "RUSSIA", "EUROPE", "Moscow summons French and British envoys",
     "Over fake Macron-Burnham call.", "embassy"),
    (13, "RIYADH", "MIDDLE EAST",
     "Houthi missile debris hits Riyadh tower, 4 hurt",
     "Debris hits Taawanyah Tower.", "missile"),
]

# (number, place, region, headline, source)
MORE = [
    (14, "NEPAL", "ASIA-PACIFIC",
     "Flood toll 5,366 as 3,915 missing declared dead", "AFP"),
    (15, "NORWAY", "EUROPE",
     "Labour drops Nobel Peace Prize committee chief", "wires"),
    (16, "KINGS", "SPORT",
     "Kings fire coach Doug Christie after 2-19 start", "AP"),
    (17, "FOOTBALL", "SPORT",
     "Friday night: Alav\u00e9s-Espanyol; Bayern-Paderborn",
     "fixtures"),
    (18, "CANADA", "AMERICAS",
     "Anand: 'fatigue is not an option' on Ukraine", "Reuters"),
    (19, "ARMY", "MIDDLE EAST",
     "Review: radars missed drone in attack that killed 6", "AP"),
    (20, "SATELLITE", "SCIENCE & TECH",
     "Nvidia chips trained satellite AI aimed at US", "CNBC"),
    (21, "HASAN", "AMERICAS",
     "Fort Hood gunman seeks stay of Dec 3 execution", "AP"),
    (22, "BITCOIN", "AMERICAS",
     "Bitcoin hits 2-year low after NSA quantum warning", "Argus"),
    (23, "YEN", "ASIA-PACIFIC",
     "Yen slides to 161.47, a four-month low", "Argus"),
    (24, "KOSPI", "ASIA-PACIFIC", "KOSPI jumps 3.17% to 5,518", "Argus"),
    (25, "OIL", "AMERICAS", "Oil eases: Brent $92.94, WTI $84.36", "Argus"),
    (26, "NARANG", "SPORT",
     "Gagan Narang elected unopposed IOA president", "PTI"),
    (27, "SPURS", "SPORT",
     "Tottenham 1-1 Fulham; Bergvall cancels Muniz", "AP"),
    (28, "GERMANY", "EUROPE", "Berlin summons Russian envoy", "Reuters"),
    (29, "WALL ST", "AMERICAS",
     "Wall St flat; S&P 7,406, Nasdaq 24,773", "Argus"),
    (30, "POLAND", "EUROPE",
     "14-year-old held over alleged bomb plot", "Reuters"),
    (31, "ECUADOR", "AMERICAS",
     "Journalist Beltr\u00e1n murdered; IACHR condemns", "wires"),
    (32, "PAKISTAN", "ASIA-PACIFIC",
     "Pakistan condemns Houthi attack, backs Saudi", "Argus"),
    (33, "YIELD", "AMERICAS",
     "US 10-year yield holds above 5% (5.09%)", "Argus"),
]

DATECHECK_BODY = (
    "Left out \u2014 not today's news: Warren Buffett dies (1 Dec) \u2022 "
    "Mexico M6.8 quake (30 Nov) \u2022 Guterres famine warning (2 Dec) \u2022 "
    "Trump pardons Joe Louis (2 Dec) \u2022 Venezuela pardons (1 Dec) \u2022 "
    "Nvidia safeguards (30 Nov) \u2022 US drug-boat strike (30 Nov) \u2022 "
    "Gukesh\u2013Sindarov Game 7 (2 Dec) \u2022 OPEC+ holds targets "
    "(30 Nov) \u2022 Spain PP+Vox majority (30 Nov) \u2022 Syria aid "
    "eligibility (2 Dec) \u2022 Supreme Court AR-15 arguments (2 Dec) \u2022 "
    "Falklands ITLOS ruling (28 Nov).")
DATECHECK_LEGEND = (
    "CONFIRMED = 2+ outlets  \u2022  OFFICIAL = on the record  \u2022  "
    "REPORTED = one outlet  \u2022  CLAIM = one side  \u2022  FORECAST = "
    "scheduled today.")
DATECHECK_STANDARD = (
    "Standard: a story belongs here if it happened, or was first reported, "
    "on 3\u20134 Dec 2026, or is scheduled for 4 Dec.")

FOOTER_SOURCES = (
    "Sources: AP \u2022 Reuters \u2022 AFP \u2022 BBC \u2022 CNBC \u2022 "
    "Chess.com \u2022 WMO \u2022 AFAD \u2022 SPA \u2022 PTI \u2022 Argus "
    "\u2022 wires.")
FOOTER_NOTE = (
    "Illustrations drawn in code, no photographs. THE WORLD IN ONE DAY "
    "\u2022 FRIDAY 4 DECEMBER 2026 \u2022 33 STORIES.")


# ---------------------------------------------------------------- helpers
def wrap_text(text, fnt, max_w):
    """Greedy word wrap to a pixel width; returns a list of lines."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = f"{cur} {word}".strip()
        if fnt.getlength(trial) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_centered(d, cx, y, text, fnt, fill):
    w = fnt.getlength(text)
    d.text((cx - w / 2, y), text, font=fnt, fill=fill)


def number_badge(d, cx, cy, num, r, color):
    """Filled circle with a white number, e.g. the story pins."""
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color,
              outline=WHITE, width=1)
    label = str(num)
    fnt = F_SANS_B(9 if num < 10 else 8)
    w = fnt.getlength(label)
    d.text((cx - w / 2, cy - 5 if num < 10 else cy - 4), label,
           font=fnt, fill=WHITE)


def star_points(cx, cy, r_out, r_in, points=5):
    import math
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = -math.pi / 2 + i * math.pi / points
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_icon(d, kind, cx, cy, s, color):
    """Small flat pictogram centred on (cx, cy), roughly s pixels wide."""
    if kind == "parliament":
        d.polygon([(cx - s, cy + s * 0.1), (cx + s, cy + s * 0.1),
                   (cx, cy - s * 0.75)], fill=color)
        for dx in (-0.62, 0, 0.62):
            x = cx + dx * s
            d.rectangle([x - s * 0.13, cy + s * 0.18, x + s * 0.13,
                         cy + s * 0.85], fill=color)
        d.rectangle([cx - s, cy + s * 0.85, cx + s, cy + s], fill=color)
    elif kind == "flame":
        d.polygon([(cx, cy - s), (cx + s * 0.72, cy + s * 0.28),
                   (cx, cy + s * 0.85), (cx - s * 0.72, cy + s * 0.28)],
                  fill=color)
        d.ellipse([cx - s * 0.34, cy - s * 0.1, cx + s * 0.34,
                   cy + s * 0.58], fill="#e8821e")
    elif kind == "tanker":
        d.polygon([(cx - s, cy + s * 0.1), (cx + s, cy + s * 0.1),
                   (cx + s * 0.82, cy + s * 0.62),
                   (cx - s * 0.82, cy + s * 0.62)], fill=color)
        d.rectangle([cx - s * 0.72, cy - s * 0.55, cx - s * 0.28,
                     cy + s * 0.1], fill="#8a8578")
        d.rectangle([cx - s * 0.2, cy - s * 0.55, cx + s * 0.24,
                     cy + s * 0.1], fill=GOLD)
        d.rectangle([cx + s * 0.32, cy - s * 0.55, cx + s * 0.76,
                     cy + s * 0.1], fill="#8a8578")
        d.rectangle([cx - s * 0.92, cy + s * 0.62, cx + s * 0.92,
                     cy + s * 0.72], fill=color)
    elif kind == "quake":
        d.line([(cx - s, cy + s * 0.3), (cx - s * 0.45, cy - s * 0.5),
                (cx, cy + s * 0.4), (cx + s * 0.45, cy - s * 0.5),
                (cx + s, cy + s * 0.3)], fill=color, width=2)
    elif kind == "flag":
        d.line([(cx - s * 0.6, cy - s), (cx - s * 0.6, cy + s)],
               fill=color, width=2)
        d.polygon([(cx - s * 0.6, cy - s), (cx + s * 0.8, cy - s * 0.55),
                   (cx - s * 0.6, cy - s * 0.1)], fill=color)
    elif kind == "star":
        d.polygon(star_points(cx, cy, s, s * 0.45), fill=color)
    elif kind == "globe":
        d.ellipse([cx - s * 0.8, cy - s * 0.8, cx + s * 0.8,
                   cy + s * 0.8], outline=color, width=2)
        d.ellipse([cx - s * 0.32, cy - s * 0.8, cx + s * 0.32,
                   cy + s * 0.8], outline=color, width=1)
        d.line([(cx - s * 0.8, cy), (cx + s * 0.8, cy)], fill=color,
               width=1)
    elif kind == "chip":
        d.rectangle([cx - s * 0.55, cy - s * 0.55, cx + s * 0.55,
                     cy + s * 0.55], outline=color, width=2)
        d.rectangle([cx - s * 0.25, cy - s * 0.25, cx + s * 0.25,
                     cy + s * 0.25], fill=color)
        for dx in (-0.3, 0, 0.3):
            d.line([(cx + dx * s, cy - s * 0.55), (cx + dx * s, cy - s)],
                   fill=color, width=2)
            d.line([(cx + dx * s, cy + s * 0.55), (cx + dx * s, cy + s)],
                   fill=color, width=2)
    elif kind == "shield":
        d.polygon([(cx - s * 0.7, cy - s * 0.7), (cx + s * 0.7, cy - s * 0.7),
                   (cx + s * 0.7, cy), (cx, cy + s * 0.9),
                   (cx - s * 0.7, cy)], outline=color, width=2)
        d.line([(cx, cy - s * 0.35), (cx, cy + s * 0.2)], fill=color,
               width=2)
        d.point((cx, cy + s * 0.5), fill=color)
    elif kind == "pawn":
        d.ellipse([cx - s * 0.32, cy - s * 0.9, cx + s * 0.32,
                   cy - s * 0.26], fill=color)
        d.polygon([(cx - s * 0.28, cy - s * 0.2), (cx + s * 0.28, cy - s * 0.2),
                   (cx + s * 0.62, cy + s * 0.75),
                   (cx - s * 0.62, cy + s * 0.75)], fill=color)
        d.rectangle([cx - s * 0.7, cy + s * 0.75, cx + s * 0.7,
                     cy + s * 0.9], fill=color)
    elif kind == "wave":
        d.ellipse([cx - s * 0.3, cy - s, cx + s * 0.3, cy - s * 0.4],
                  fill=GOLD)
        for k, yy in enumerate((0.15, 0.45, 0.75)):
            d.line([(cx - s + k * 3, cy + yy * s),
                    (cx - s * 0.5 + k * 3, cy + (yy - 0.18) * s),
                    (cx + k * 3, cy + yy * s),
                    (cx + s * 0.5 + k * 3, cy + (yy - 0.18) * s),
                    (cx + s + k * 3, cy + yy * s)], fill=color, width=2)
    elif kind == "embassy":
        d.rectangle([cx - s * 0.7, cy - s * 0.2, cx + s * 0.7,
                     cy + s * 0.8], outline=color, width=2)
        d.polygon([(cx - s * 0.85, cy - s * 0.2), (cx + s * 0.85, cy - s * 0.2),
                   (cx, cy - s * 0.75)], fill=color)
        d.line([(cx, cy - s * 0.75), (cx, cy - s)], fill=color, width=1)
    elif kind == "missile":
        d.line([(cx - s * 0.7, cy + s * 0.7), (cx + s * 0.6, cy - s * 0.6)],
               fill=color, width=3)
        d.polygon([(cx + s * 0.6, cy - s * 0.6), (cx + s * 0.95, cy - s * 0.35),
                   (cx + s * 0.35, cy - s * 0.95)], fill=color)
        d.line([(cx - s * 0.7, cy + s * 0.7), (cx - s * 0.95, cy + s * 0.45)],
               fill=color, width=2)


# -------------------------------------------------------------------- map
# Coarse continent outlines in (lon, lat), drawn equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-158, 58), (-150, 60), (-140, 60), (-130, 54),
     (-125, 49), (-124, 42), (-120, 34), (-114, 29), (-110, 24),
     (-105, 20), (-97, 16), (-92, 15), (-86, 13), (-83, 9), (-79, 9),
     (-77, 7), (-80, 8), (-83, 10), (-87, 13), (-90, 14), (-91, 18),
     (-87, 21), (-90, 21), (-97, 26), (-93, 30), (-89, 30), (-84, 30),
     (-81, 25), (-80, 32), (-76, 35), (-74, 40), (-70, 42), (-68, 45),
     (-65, 44), (-60, 46), (-55, 47), (-60, 52), (-64, 58), (-68, 58),
     (-72, 62), (-78, 62), (-85, 66), (-92, 66), (-95, 69), (-110, 68),
     (-125, 70), (-140, 70), (-155, 71), (-165, 68)],
    # Greenland
    [(-58, 64), (-52, 60), (-43, 60), (-40, 64), (-32, 68), (-25, 70),
     (-20, 74), (-25, 76), (-35, 77), (-50, 76), (-58, 72)],
    # South America
    [(-79, 9), (-77, 4), (-80, -3), (-81, -6), (-77, -12), (-72, -18),
     (-70, -23), (-70, -30), (-73, -37), (-73, -44), (-70, -50),
     (-68, -55), (-66, -55), (-65, -45), (-62, -40), (-57, -38),
     (-52, -33), (-48, -28), (-41, -23), (-39, -17), (-35, -9),
     (-35, -6), (-40, -3), (-44, -2), (-50, 0), (-53, 4), (-58, 6),
     (-62, 9), (-68, 11), (-72, 12), (-76, 10)],
    # Africa
    [(-17, 15), (-16, 20), (-15, 25), (-10, 30), (-6, 33), (-2, 35),
     (10, 37), (11, 34), (20, 32), (30, 31), (33, 28), (35, 28),
     (38, 22), (40, 15), (43, 12), (48, 11), (51, 12), (46, 5), (41, 0),
     (40, -5), (38, -10), (35, -18), (33, -26), (28, -33), (20, -35),
     (16, -29), (13, -20), (12, -12), (13, -5), (9, 0), (9, 4), (4, 6),
     (-2, 5), (-8, 5), (-13, 8), (-17, 12)],
    # Eurasia
    [(-10, 36), (-9, 38), (-9, 43), (-2, 44), (-1, 46), (-4, 48),
     (-2, 49), (0, 51), (2, 51), (5, 53), (8, 55), (8, 57), (10, 59),
     (5, 60), (5, 62), (10, 64), (15, 68), (20, 70), (25, 71), (30, 70),
     (35, 68), (40, 67), (45, 68), (50, 69), (55, 68), (60, 69),
     (65, 72), (70, 72), (75, 73), (80, 73), (85, 74), (90, 75),
     (95, 76), (100, 77), (105, 77), (110, 76), (115, 76), (120, 73),
     (125, 72), (130, 72), (135, 71), (140, 72), (145, 72), (150, 70),
     (155, 70), (160, 69), (162, 66), (160, 62), (158, 58), (162, 60),
     (170, 66), (178, 65), (178, 62), (170, 60), (162, 58), (158, 52),
     (155, 50), (150, 45), (142, 42), (140, 40), (135, 38), (130, 35),
     (127, 35), (122, 38), (120, 32), (122, 28), (120, 25), (115, 22),
     (110, 20), (108, 15), (105, 10), (103, 8), (100, 8), (98, 10),
     (95, 15), (92, 20), (90, 22), (88, 22), (85, 20), (82, 17),
     (80, 13), (78, 8), (76, 10), (73, 15), (70, 20), (66, 25),
     (62, 25), (58, 26), (54, 26), (52, 28), (50, 29), (48, 30),
     (44, 29), (42, 27), (40, 25), (38, 22), (36, 20), (35, 18),
     (35, 15), (38, 12), (42, 12), (44, 13), (48, 14), (52, 15),
     (55, 17), (58, 22), (57, 25), (54, 26), (50, 26), (48, 26),
     (44, 24), (42, 20), (40, 18), (38, 15), (35, 12), (32, 10),
     (30, 12), (28, 15), (25, 18), (22, 20), (20, 22), (18, 25),
     (15, 28), (12, 30), (10, 32), (8, 34), (5, 35), (0, 36),
     (-5, 36), (-9, 37)],
    # Australia
    [(114, -22), (114, -30), (116, -35), (120, -34), (124, -33),
     (129, -32), (132, -32), (135, -35), (138, -35), (140, -38),
     (145, -38), (150, -37), (153, -32), (153, -27), (150, -23),
     (146, -19), (142, -15), (142, -11), (140, -17), (136, -15),
     (135, -12), (132, -11), (130, -13), (126, -14), (122, -17),
     (118, -20)],
    # United Kingdom
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51),
     (-2, 50)],
    # Japan
    [(130, 31), (132, 33), (134, 34), (136, 35), (138, 35), (140, 36),
     (141, 38), (141, 40), (142, 42), (143, 44), (145, 44), (143, 42),
     (141, 39), (139, 37), (137, 35), (135, 34), (133, 33), (131, 32)],
    # Indonesia
    [(95, 5), (98, 3), (100, 0), (102, -3), (105, -5), (108, -6),
     (110, -7), (113, -8), (115, -9), (118, -9), (120, -10), (122, -9),
     (124, -8), (126, -6), (128, -4), (130, -3), (132, -2), (134, -3),
     (136, -4), (138, -6), (140, -8), (141, -8), (138, -7), (136, -5),
     (134, -3), (131, -1), (128, 0), (126, 1), (124, 0), (122, 0),
     (120, -1), (118, -2), (116, -3), (114, -4), (112, -5), (110, -6),
     (108, -6), (106, -6), (104, -4), (102, -2), (100, 0), (98, 2)],
    # New Zealand
    [(167, -45), (169, -43), (172, -41), (174, -39), (176, -38),
     (178, -37), (176, -40), (174, -42), (172, -43), (170, -44),
     (168, -46)],
    # Madagascar
    [(44, -16), (47, -15), (50, -16), (49, -20), (47, -24), (44, -25),
     (43, -21), (43, -17)],
]

MAP_LABELS = [
    ("NORTH AMERICA", -108, 60), ("SOUTH AMERICA", -60, -14),
    ("AFRICA", 18, 6), ("ASIA", 92, 56), ("EUROPE", 16, 60),
    ("OCEANIA", 138, -32),
]

# (number, lon, lat, region, dx, dy) — pin positions, dx/dy untangle
# places that share a city (London, New York, Washington, Delhi).
PINS = [
    (1, 77.2, 28.6, "ASIA-PACIFIC", -8, -8),
    (2, 30.5, 50.5, "EUROPE", 10, -8),
    (3, 56.5, 26.5, "MIDDLE EAST", 0, 0),
    (4, 34.8, 40.6, "EUROPE", 0, 0),
    (5, 34.8, 32.1, "EUROPE", 0, 0),
    (6, 54.4, 24.5, "MIDDLE EAST", 0, 0),
    (7, 116.4, 39.9, "ASIA-PACIFIC", 0, 0),
    (8, -77.0, 38.9, "SCIENCE & TECH", -13, -9),
    (9, 4.4, 50.9, "EUROPE", -14, 10),
    (10, -0.1, 51.5, "SPORT", -18, -10),
    (11, -150.0, 0.0, "SCIENCE & TECH", 0, 0),
    (12, 37.6, 55.8, "EUROPE", 0, -10),
    (13, 46.7, 24.7, "MIDDLE EAST", 8, 8),
    (14, 85.3, 27.7, "ASIA-PACIFIC", 0, 0),
    (15, 10.8, 59.9, "EUROPE", 0, 0),
    (16, -121.5, 38.6, "SPORT", 0, 0),
    (17, 8.0, 49.0, "SPORT", -22, 12),
    (18, -75.7, 45.4, "AMERICAS", -10, -8),
    (19, 48.2, 29.0, "MIDDLE EAST", -8, -8),
    (20, 51.4, 35.7, "SCIENCE & TECH", 0, 0),
    (21, -97.8, 31.1, "AMERICAS", 0, 0),
    (22, -74.0, 40.7, "AMERICAS", -11, -9),
    (23, 139.7, 35.7, "ASIA-PACIFIC", 0, 0),
    (24, 127.0, 37.5, "ASIA-PACIFIC", 0, 0),
    (25, -0.1, 51.5, "AMERICAS", 16, -6),
    (26, 77.2, 28.6, "SPORT", 11, 9),
    (27, -0.1, 51.5, "SPORT", 6, 12),
    (28, 13.4, 52.5, "EUROPE", 14, -10),
    (29, -74.0, 40.7, "AMERICAS", 11, 7),
    (30, 19.1, 50.8, "EUROPE", 18, 8),
    (31, -78.5, -0.2, "AMERICAS", 0, 0),
    (32, 73.1, 33.7, "ASIA-PACIFIC", 0, 0),
    (33, -77.0, 38.9, "AMERICAS", 11, 7),
]


def project(lon, lat, x0, y0, w, h):
    """Equirectangular lon/lat -> panel pixels (lon -168..192, lat -58..84)."""
    x = x0 + (lon + 168) / 360.0 * w
    y = y0 + (84 - lat) / 142.0 * h
    return x, y


# ------------------------------------------------------------- sections
def section_masthead(d):
    d.rectangle([0, 0, W, 100], fill=NAVY)
    draw_centered(d, W // 2, 14, "THE WORLD IN ONE DAY", F_SERIF_B(44),
                  WHITE)
    draw_centered(d, W // 2, 64, "FRIDAY 4 DECEMBER 2026", F_SANS_B(23),
                  GOLD)
    d.rectangle([0, 100, W, 105], fill=GOLD)
    draw_centered(d, W // 2, 113, SUBLINE, F_SERIF(16), "#4a4a44")


def section_kpis(d, y0=136, y1=190):
    n = len(KPIS)
    gap = 8
    widths = [154] * n
    for i in range(CW - gap * (n - 1) - sum(widths)):
        widths[i % n] += 1
    x = MARGIN
    for (value, label), w in zip(KPIS, widths):
        d.rectangle([x, y0, x + w, y1], fill=WHITE, outline=CARD_LINE)
        d.rectangle([x, y0, x + w, y0 + 3], fill=GOLD)
        draw_centered(d, x + w // 2, y0 + 9, value, F_SANS_B(28), NAVY)
        for j, line in enumerate(wrap_text(label, F_SANS(9), w - 14)):
            draw_centered(d, x + w // 2, y0 + 41 + j * 11, line,
                          F_SANS(9), GRAY)
        x += w + gap


def section_chips(d, y=197):
    widths = []
    fnt = F_SANS_B(12)
    for name, count in CHIPS:
        widths.append(int(fnt.getlength(f"{name} {count}")) + 26)
    total = sum(widths) + 10 * (len(CHIPS) - 1)
    x = MARGIN + (CW - total) // 2
    for (name, count), w in zip(CHIPS, widths):
        d.rounded_rectangle([x, y, x + w, y + 23], radius=11,
                            fill=REGION[name])
        draw_centered(d, x + w // 2, y + 5, f"{name} {count}", fnt, WHITE)
        x += w + 10


def section_big(d, y0=228, y1=404):
    widths = [313, 313, 314]
    gap = 14
    x = MARGIN
    for (num, place, region, head, sub, src, tint, icon), w in zip(BIG,
                                                                    widths):
        accent = REGION[region]
        d.rectangle([x, y0, x + w, y1], fill=WHITE, outline=CARD_LINE)
        # tinted header zone with number, place, status and pictogram
        d.rectangle([x + 1, y0 + 1, x + w - 1, y0 + 70], fill=tint)
        number_badge(d, x + 24, y0 + 22, num, 13, accent)
        d.text((x + 44, y0 + 12), place, font=F_SANS_B(13), fill=accent)
        d.text((x + w - 82, y0 + 13), "CONFIRMED", font=F_SANS(10),
               fill=GRAY)
        draw_icon(d, icon, x + w // 2, y0 + 48, 15, accent)
        # headline, subtext and source on white
        inner = w - 28
        lines = wrap_text(head, F_SANS_B(18), inner)
        yy = y0 + 80
        for line in lines:
            d.text((x + 14, yy), line, font=F_SANS_B(18), fill=INK)
            yy += 21
        for line in wrap_text(sub, F_SANS(10), inner):
            d.text((x + 14, yy), line, font=F_SANS(10), fill="#333333")
            yy += 13
        d.text((x + 14, y1 - 14), src, font=F_SANS(10), fill=FAINT)
        x += w + gap


def section_small(d, y_rows=(412, 496), h=80):
    widths = [186, 186, 186, 185, 185]
    gap = 10
    for row, y0 in enumerate(y_rows):
        x = MARGIN
        for (num, place, region, head, sub, icon), w in zip(
                SMALL[row * 5:(row + 1) * 5], widths):
            accent = REGION[region]
            d.rectangle([x, y0, x + w, y0 + h], fill=WHITE,
                        outline=CARD_LINE)
            number_badge(d, x + 15, y0 + 14, num, 9, accent)
            d.text((x + 29, y0 + 7), place, font=F_SANS_B(11),
                   fill=accent)
            draw_icon(d, icon, x + w - 16, y0 + 14, 9, accent)
            inner = w - 20
            yy = y0 + 27
            for line in wrap_text(head, F_SANS_B(11), inner):
                d.text((x + 10, yy), line, font=F_SANS_B(11), fill=INK)
                yy += 13
            for line in wrap_text(sub, F_SANS(10), inner):
                d.text((x + 10, yy), line, font=F_SANS(10), fill=GRAY)
                yy += 12
            x += w + gap


def section_map(d, y0=600, y1=700):
    d.text((MARGIN, y0 - 18),
           "THE WORLD IN NUMBERS \u2014 EVERY PIN IS A STORY",
           font=F_SANS_B(13), fill=NAVY)
    note = "pins match the story numbers"
    fnt = F_SANS_O(11)
    d.text((MARGIN + CW - fnt.getlength(note), y0 - 17), note, font=fnt,
           fill=FAINT)
    d.rectangle([MARGIN, y0, MARGIN + CW, y1], fill=MAP_BG,
                outline=MAP_LINE)
    for poly in CONTINENTS:
        pts = [project(lon, lat, MARGIN, y0, CW, y1 - y0) for lon, lat in poly]
        d.polygon(pts, fill=MAP_LAND)
    fnt = F_SANS(9)
    for name, lon, lat in MAP_LABELS:
        px, py = project(lon, lat, MARGIN, y0, CW, y1 - y0)
        d.text((px - fnt.getlength(name) / 2, py - 5), name, font=fnt,
               fill="#6b655a")
    for num, lon, lat, region, dx, dy in PINS:
        px, py = project(lon, lat, MARGIN, y0, CW, y1 - y0)
        number_badge(d, px + dx, py + dy, num, 7, REGION[region])


def section_more(d, y0=708):
    d.text((MARGIN, y0), "20 MORE STORIES", font=F_SANS_B(15), fill=NAVY)
    d.rectangle([MARGIN, y0 + 21, MARGIN + CW, y0 + 23], fill=GOLD)
    col_w = (CW - 40) // 2
    f_num = F_SANS_B(12)
    f_place = F_SANS_B(12)
    f_text = F_SANS(12)
    f_src = F_SANS(11)
    for col in range(2):
        x = MARGIN + col * (col_w + 40)
        yy = y0 + 32
        for num, place, region, head, src in MORE[col * 10:(col + 1) * 10]:
            accent = REGION[region]
            d.text((x, yy), str(num), font=f_num, fill=accent)
            nx = x + 26
            d.text((nx, yy), place, font=f_place, fill=INK)
            tx = nx + f_place.getlength(place) + 7
            d.text((tx, yy), "\u2014", font=f_text, fill=INK)
            hx = tx + f_text.getlength("\u2014") + 7
            rest = col_w - (hx - x)
            line = head
            if f_text.getlength(line) > rest:
                while line and f_text.getlength(line + "\u2026") > rest:
                    line = line[:-1]
                line += "\u2026"
            d.text((hx, yy), line, font=f_text, fill=INK)
            sx = hx + f_text.getlength(line) + 5
            d.text((sx, yy + 1), f"({src})", font=f_src, fill=FAINT)
            yy += 14


def section_datecheck(d, y0=886, y1=978):
    d.rectangle([MARGIN, y0, MARGIN + CW, y1], fill=DATE_BG, outline=GOLD,
                width=2)
    d.text((MARGIN + 12, y0 + 7),
           "DATE CHECK \u2014 WHAT WE LEFT OUT (AND WHY)",
           font=F_SANS_B(13), fill=NAVY)
    yy = y0 + 25
    for line in wrap_text(DATECHECK_BODY, F_SANS(10), CW - 24):
        d.text((MARGIN + 12, yy), line, font=F_SANS(10), fill=INK)
        yy += 13
    yy += 2
    for line in wrap_text(DATECHECK_LEGEND, F_SANS_B(10), CW - 24):
        d.text((MARGIN + 12, yy), line, font=F_SANS_B(10), fill="#333333")
        yy += 12
    for line in wrap_text(DATECHECK_STANDARD, F_SANS(10), CW - 24):
        d.text((MARGIN + 12, yy), line, font=F_SANS(10), fill=GRAY)
        yy += 12


def section_footer(d):
    draw_centered(d, W // 2, 986, FOOTER_SOURCES, F_SANS(10), GRAY)
    draw_centered(d, W // 2, 1002, FOOTER_NOTE, F_SANS(10), GRAY)
    d.rectangle([0, 1018, W, H], fill=NAVY)


def render(path="entry.png"):
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    section_masthead(d)
    section_kpis(d)
    section_chips(d)
    section_big(d)
    section_small(d)
    section_map(d)
    section_more(d)
    section_datecheck(d)
    section_footer(d)
    img.save(path, "PNG")
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print(f"{path}: {img.size[0]}x{img.size[1]} sha256 {digest}")
    return digest


if __name__ == "__main__":
    render(sys.argv[1] if len(sys.argv) > 1 else "entry.png")
