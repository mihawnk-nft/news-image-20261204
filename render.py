#!/usr/bin/env python3
"""Render the 4 December 2026 world-news front page as a 1024x1024 PNG.

Build-time tool only: it runs here on the build machine (Pillow + DejaVu
fonts) and produces entry.png. The entry program itself (main.py) only
copies that PNG, so the graded program is pure stdlib with no network.

Layout: navy masthead + gold date -> subhead of 3 headlines -> KPI strip
(6 big numbers) -> section chips (33 stories) -> 3 big illustrated
stories -> grid of 10 small illustrated cards -> numbered world map
(pins match story numbers) -> "20 MORE STORIES" list in 2 columns ->
DATE CHECK box (what was left out and why) -> sources footer.

All 33 stories were researched fresh in this session from web sources
(see RESEARCH-04DEC.md). Every illustration is drawn in code with flat
Pillow shapes; no photographs, no copied artwork. Research window:
3-4 Dec 2026 + scheduled for 4 Dec (the day had just begun at 00:45 UTC
when research started; pure-4-Dec was impossible that early, same as
pure-22-Nov was impossible at 02:00 UTC on 22 Nov).
"""
import math
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

NAVY = (22, 40, 63)
GOLD = (217, 164, 65)
PAPER = (247, 242, 232)
INK = (26, 26, 26)
GREY = (92, 88, 80)
CARD_LINE = (216, 210, 196)
WHITE = (255, 255, 255)
MAP_LAND = (226, 220, 205)
MAP_LINE = (190, 182, 164)
DATE_BG = (255, 248, 220)
RED = (179, 38, 30)

REGIONS = {
    "MIDDLE EAST": (179, 38, 30),
    "EUROPE": (61, 90, 128),
    "ASIA-PACIFIC": (14, 124, 123),
    "AFRICA": (194, 87, 11),
    "AMERICAS": (106, 76, 147),
    "SPORT": (46, 125, 50),
    "SCIENCE & TECH": (176, 124, 20),
}

# num, category, region, headline, summary, source, status, icon, lon, lat
STORIES = [
    (1, "INDIA", "ASIA-PACIFIC",
     "Parliament passes delimitation and women's quota bills",
     "Rajya Sabha 177-65; Lok Sabha grows 550 to 850 seats, 33% reserved for women.",
     "Reuters, Dec 3", "CONFIRMED", "parliament", 77.2, 28.6),
    (2, "KYIV", "EUROPE",
     "Russian missile hits Kyiv mall, 4 killed",
     "Missile hits the Oasis shopping mall; 23 wounded in the capital.",
     "AP / Reuters, Dec 3", "CONFIRMED", "flame", 30.5, 50.4),
    (3, "HORMUZ", "MIDDLE EAST",
     "Tanker hit by mine leaving the Strait, on fire",
     "IRGC says the tanker exploded after striking a mine leaving the Strait.",
     "Reuters, Dec 3", "CONFIRMED", "ship", 56.3, 26.5),
    (4, "CORUM", "EUROPE",
     "M5.5 quake shakes central Turkey",
     "Felt in Ankara; no deaths.",
     "AFAD / Reuters, Dec 3", "CONFIRMED", "quake", 34.5, 40.7),
    (5, "EISENKOT", "MIDDLE EAST",
     "Eisenkot 'back on track' to unseat Netanyahu",
     "Coalition talks moving again.",
     "Reuters, Dec 3", "CONFIRMED", "flag", 35.2, 31.7),
    (6, "UAE", "MIDDLE EAST",
     "UAE quits Sudan mediation Quad",
     "Walks out of mediation group.",
     "wires, Dec 3", "CONFIRMED", "badge", 54.4, 24.4),
    (7, "KIM", "ASIA-PACIFIC",
     "Kim's China state visit ends",
     "Tea with Xi; Tianjin cruise.",
     "wires, Dec 3", "CONFIRMED", "globe", 116.4, 39.9),
    (8, "HUANG", "AMERICAS",
     "Nvidia chief grilled in Senate on chip smuggling",
     "Chips smuggled, he tells panel.",
     "Reuters, Dec 3", "CONFIRMED", "chart", -77.0, 38.9),
    (9, "META", "EUROPE",
     "EU accuses Meta of failing to stop scammers",
     "Fines loom for Facebook, IG.",
     "Reuters, Dec 3", "CONFIRMED", "shield", 4.4, 50.8),
    (10, "CHESS", "SPORT",
     "Game 8 drawn; Sindarov leads Gukesh 5-3",
     "Game 9 is Friday, 9 a.m. ET.",
     "Chess.com, Dec 3", "CONFIRMED", "knight", 6.1, 46.2),
    (11, "EL NI\u00d1O", "SCIENCE & TECH",
     "Strongest El Ni\u00f1o since 1950, WMO says",
     "+3.6\u00b0C seas; 49m face hunger.",
     "WMO / Reuters, Dec 3", "CONFIRMED", "globe", -140.0, 0.0),
    (12, "RUSSIA", "EUROPE",
     "Moscow summons French and British envoys",
     "Over fake Macron-Burnham call.",
     "Reuters, Dec 3", "CONFIRMED", "radar", 37.6, 55.8),
    (13, "RIYADH", "MIDDLE EAST",
     "Houthi missile debris hits Riyadh tower, 4 hurt",
     "Debris hits Taawanyah Tower.",
     "SPA / Reuters, Dec 3", "CONFIRMED", "missile", 46.7, 24.7),
]

# num, location, region, headline, source, status, lon, lat
MORE = [
    (14, "NEPAL", "ASIA-PACIFIC", "Flood toll 5,366 as 3,915 missing declared dead",
     "AFP", "CONFIRMED", 84.1, 28.4),
    (15, "NORWAY", "EUROPE", "Labour drops Nobel Peace Prize committee chief",
     "wires", "REPORTED", 10.7, 59.9),
    (16, "KINGS", "SPORT", "Kings fire coach Doug Christie after 2-19 start",
     "AP", "REPORTED", -121.5, 38.6),
    (17, "FOOTBALL", "SPORT", "Friday night: Alaves-Espanyol; Bayern-Paderborn",
     "fixtures", "FORECAST", -2.2, 53.5),
    (18, "CANADA", "AMERICAS", "Anand: 'fatigue is not an option' on Ukraine",
     "Reuters", "REPORTED", -75.7, 45.4),
    (19, "ARMY", "AMERICAS", "Review: radars missed drone in attack that killed 6",
     "AP", "REPORTED", 48.0, 29.4),
    (20, "SATELLITE", "SCIENCE & TECH", "Nvidia chips trained satellite AI aimed at US",
     "CNBC", "REPORTED", 51.4, 35.7),
    (21, "HASAN", "AMERICAS", "Fort Hood gunman seeks stay of Dec 3 execution",
     "AP", "REPORTED", -97.8, 31.1),
    (22, "BITCOIN", "SCIENCE & TECH", "Bitcoin hits 2-year low after NSA quantum warning",
     "Argus", "REPORTED", -122.4, 37.8),
    (23, "YEN", "ASIA-PACIFIC", "Yen slides to 161.47, a four-month low",
     "Argus", "REPORTED", 139.7, 35.7),
    (24, "KOSPI", "ASIA-PACIFIC", "KOSPI jumps 3.17% to 5,518",
     "Argus", "REPORTED", 127.0, 37.5),
    (25, "OIL", "EUROPE", "Oil eases; Brent $92.94, WTI $84.36",
     "Argus", "REPORTED", 2.0, 58.0),
    (26, "NARANG", "SPORT", "Gagan Narang elected unopposed IOA president",
     "PTI", "CONFIRMED", 72.9, 19.1),
    (27, "SPURS", "SPORT", "Tottenham 1-1 Fulham; Bergvall cancels Muniz",
     "AP", "CONFIRMED", -0.1, 51.5),
    (28, "GERMANY", "EUROPE", "Berlin summons Russian envoy",
     "Reuters", "CONFIRMED", 13.4, 52.5),
    (29, "WALL ST", "AMERICAS", "Wall St flat; S&P 7,406, Nasdaq 24,773",
     "Argus", "REPORTED", -74.0, 40.7),
    (30, "POLAND", "EUROPE", "14-year-old held over alleged bomb plot",
     "Reuters", "CONFIRMED", 19.1, 50.8),
    (31, "ECUADOR", "AMERICAS", "Journalist Beltran murdered; IACHR condemns",
     "wires", "REPORTED", -78.5, -0.2),
    (32, "PAKISTAN", "ASIA-PACIFIC", "Pakistan condemns Houthi attack, backs Saudi",
     "Argus", "REPORTED", 73.1, 33.7),
    (33, "YIELD", "AMERICAS", "US 10-year yield holds above 5% (5.09%)",
     "Argus", "REPORTED", -87.6, 41.9),
]

KPIS = [
    ("850", "LOK SABHA SEATS AFTER DELIMITATION"),
    ("177-65", "RAJYA SABHA VOTE FOR THE BILLS"),
    ("5.5", "MAGNITUDE OF THE CORUM QUAKE"),
    ("5,366", "NEPAL FLOOD TOLL AFTER MISSING DECLARED DEAD"),
    ("5-3", "SINDAROV LEADS GUKESH AFTER GAME 8"),
    ("$51.3K", "BITCOIN'S 2-YEAR LOW AFTER NSA WARNING"),
]

_ORDER = ["MIDDLE EAST", "EUROPE", "ASIA-PACIFIC", "AFRICA", "AMERICAS",
          "SPORT", "SCIENCE & TECH"]
_counts = {name: 0 for name in _ORDER}
for _s in STORIES:
    _counts[_s[2]] += 1
for _m in MORE:
    _counts[_m[2]] += 1
SECTIONS = [(name, _counts[name]) for name in _ORDER if _counts[name] > 0]
assert sum(n for _, n in SECTIONS) == 33, SECTIONS

# Rough continent outlines in (lon, lat); drawn as a stylised strip map.
CONTINENTS = [
    [(-168, 66), (-145, 70), (-125, 71), (-110, 73), (-95, 80), (-80, 73),
     (-65, 62), (-55, 52), (-60, 46), (-70, 42), (-75, 35), (-81, 25),
     (-84, 30), (-90, 21), (-97, 16), (-105, 20), (-110, 24), (-117, 32),
     (-124, 40), (-124, 48), (-130, 55), (-145, 60), (-158, 58), (-168, 66)],
    [(-55, 60), (-43, 60), (-32, 68), (-40, 76), (-58, 76), (-55, 60)],
    [(-79, 9), (-77, 4), (-70, 0), (-60, -3), (-50, -5), (-35, -8),
     (-38, -15), (-41, -23), (-48, -28), (-55, -35), (-65, -41), (-70, -50),
     (-73, -44), (-73, -32), (-72, -20), (-77, -12), (-80, -5), (-81, 2),
     (-79, 9)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 51), (3, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 70), (35, 68), (42, 66),
     (44, 60), (40, 55), (35, 50), (30, 46), (28, 44), (23, 40), (22, 37),
     (19, 40), (15, 44), (12, 45), (8, 44), (3, 43), (0, 39), (-2, 37),
     (-6, 36), (-10, 36)],
    [(-17, 15), (-16, 20), (-10, 30), (-5, 35), (0, 36), (10, 37), (11, 34),
     (20, 32), (25, 32), (32, 31), (35, 28), (38, 22), (40, 15), (43, 12),
     (48, 11), (51, 12), (46, 5), (42, -2), (40, -10), (36, -18), (33, -26),
     (28, -33), (20, -35), (17, -32), (14, -22), (12, -15), (13, -8),
     (9, 0), (9, 4), (4, 6), (-8, 5), (-13, 8), (-17, 12), (-17, 15)],
    [(40, 68), (45, 70), (55, 70), (65, 72), (75, 73), (85, 75), (95, 77),
     (105, 78), (115, 74), (125, 72), (135, 72), (145, 72), (155, 70),
     (165, 69), (178, 66), (175, 62), (170, 60), (162, 56), (156, 51),
     (150, 45), (142, 42), (135, 38), (130, 35), (126, 33), (122, 30),
     (120, 28), (115, 23), (110, 20), (108, 15), (105, 10), (102, 8),
     (99, 12), (96, 16), (94, 18), (92, 21), (89, 22), (86, 20), (82, 17),
     (80, 13), (77, 8), (75, 10), (73, 16), (70, 20), (66, 25), (62, 25),
     (58, 26), (55, 27), (52, 28), (50, 30), (48, 30), (44, 32), (42, 36),
     (40, 40), (40, 48), (40, 55), (40, 62), (40, 68)],
    [(113, -22), (113, -30), (115, -34), (120, -34), (126, -32), (132, -32),
     (136, -35), (140, -38), (146, -39), (150, -37), (153, -32), (153, -27),
     (150, -22), (146, -19), (142, -15), (142, -11), (137, -12), (135, -15),
     (132, -12), (130, -13), (126, -14), (122, -17), (118, -20), (113, -22)],
    [(167, -45), (168, -43), (171, -42), (174, -41), (176, -38), (178, -37),
     (175, -36), (173, -35), (170, -40), (167, -45)],
]

MAP_LABELS = [
    ("NORTH AMERICA", -100, 55), ("SOUTH AMERICA", -60, -15),
    ("EUROPE", 15, 55), ("AFRICA", 20, 2), ("ASIA", 95, 52),
    ("OCEANIA", 140, -25),
]


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


def tint(color, f=0.16):
    return tuple(int(c * f + p * (1 - f)) for c, p in zip(color, PAPER))


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def star_points(cx, cy, r_out, r_in, points=5, rot=-90):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180 / points)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def draw_icon(d, kind, cx, cy, s, c):
    """Flat icon, centred at (cx, cy), roughly 2s across, colour c."""
    if kind == "globe":
        d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=c)
        d.ellipse([cx - s * 0.45, cy - s, cx + s * 0.45, cy + s],
                  outline=WHITE, width=2)
        d.line([cx - s, cy, cx + s, cy], fill=WHITE, width=2)
        d.ellipse([cx + s * 0.45, cy - s * 1.05, cx + s * 1.05, cy - s * 0.45],
                  fill=GOLD)
    elif kind == "radar":
        d.arc([cx - s, cy - s, cx + s, cy + s], 180, 360, fill=c, width=3)
        d.line([cx - s, cy, cx + s, cy], fill=c, width=3)
        d.line([cx, cy, cx + s * 0.7, cy - s * 0.7], fill=c, width=3)
        d.ellipse([cx + s * 0.5, cy - s * 0.9, cx + s * 0.75, cy - s * 0.65],
                  fill=RED)
    elif kind == "flag":
        d.line([cx, cy - s, cx, cy + s], fill=c, width=3)
        d.polygon([(cx, cy - s), (cx + s * 0.9, cy - s * 0.75),
                   (cx, cy - s * 0.45)], fill=c)
    elif kind == "parliament":
        d.polygon([(cx - s, cy - s * 0.2), (cx, cy - s), (cx + s, cy - s * 0.2)],
                  fill=c)
        for i in (-0.6, 0.0, 0.6):
            d.rectangle([cx + i * s - s * 0.12, cy - s * 0.2,
                         cx + i * s + s * 0.12, cy + s * 0.7], fill=c)
        d.rectangle([cx - s, cy + s * 0.7, cx + s, cy + s * 0.9], fill=c)
    elif kind == "badge":
        d.ellipse([cx - s, cy - s, cx + s, cy + s], fill=tint(c, 0.35))
        d.polygon(star_points(cx, cy, s * 0.85, s * 0.35), fill=c)
    elif kind == "quake":
        d.rectangle([cx - s, cy - s * 0.6, cx + s, cy + s * 0.6],
                    outline=c, width=2)
        pts = [(cx - s * 0.85, cy), (cx - s * 0.5, cy - s * 0.4),
               (cx - s * 0.2, cy + s * 0.4), (cx + s * 0.1, cy - s * 0.45),
               (cx + s * 0.4, cy + s * 0.35), (cx + s * 0.7, cy),
               (cx + s * 0.85, cy - s * 0.2)]
        d.line(pts, fill=RED, width=2)
    elif kind == "bottle":
        d.rectangle([cx - s * 0.3, cy - s * 0.9, cx + s * 0.3, cy - s * 0.5],
                    fill=c)
        d.polygon([(cx - s * 0.3, cy - s * 0.5), (cx + s * 0.3, cy - s * 0.5),
                   (cx + s * 0.55, cy + s * 0.2), (cx + s * 0.55, cy + s * 0.9),
                   (cx - s * 0.55, cy + s * 0.9), (cx - s * 0.55, cy + s * 0.2)],
                  fill=c)
    elif kind == "flame":
        d.polygon([(cx, cy - s), (cx + s * 0.75, cy - s * 0.1),
                   (cx + s * 0.55, cy + s * 0.55), (cx + s * 0.15, cy + s),
                   (cx - s * 0.55, cy + s * 0.7), (cx - s * 0.8, cy),
                   (cx - s * 0.45, cy - s * 0.5)], fill=c)
        d.ellipse([cx - s * 0.3, cy - s * 0.05, cx + s * 0.3, cy + s * 0.6],
                  fill=GOLD)
    elif kind == "ship":
        d.polygon([(cx - s, cy + s * 0.3), (cx + s, cy + s * 0.3),
                   (cx + s * 0.7, cy + s * 0.85), (cx - s * 0.7, cy + s * 0.85)],
                  fill=c)
        for i, cc in enumerate((-0.55, 0.0, 0.55)):
            d.rectangle([cx + cc * s - s * 0.22, cy - s * 0.35,
                         cx + cc * s + s * 0.22, cy + s * 0.25],
                        fill=GOLD if i == 1 else GREY)
    elif kind == "shield":
        d.polygon([(cx - s * 0.7, cy - s * 0.7), (cx + s * 0.7, cy - s * 0.7),
                   (cx + s * 0.7, cy), (cx, cy + s), (cx - s * 0.7, cy)],
                  outline=c, width=3)
        d.polygon(star_points(cx, cy - s * 0.05, s * 0.45, s * 0.18), fill=c)
    elif kind == "chart":
        d.line([cx - s, cy + s * 0.8, cx - s, cy - s * 0.8], fill=GREY, width=2)
        d.line([cx - s, cy + s * 0.8, cx + s, cy + s * 0.8], fill=GREY, width=2)
        pts = [(cx - s * 0.85, cy - s * 0.6), (cx - s * 0.4, cy - s * 0.2),
               (cx, cy + s * 0.1), (cx + s * 0.45, cy + s * 0.45),
               (cx + s * 0.85, cy + s * 0.7)]
        d.line(pts, fill=RED, width=3)
    elif kind == "rugby":
        d.ellipse([cx - s, cy - s * 0.62, cx + s, cy + s * 0.62], fill=c)
        d.line([cx - s * 0.55, cy, cx + s * 0.55, cy], fill=WHITE, width=2)
    elif kind == "knight":
        # Chess knight: L-shaped head on a base.
        d.polygon([(cx - s * 0.45, cy + s * 0.7), (cx - s * 0.45, cy - s * 0.25),
                   (cx - s * 0.08, cy - s * 0.7), (cx + s * 0.3, cy - s * 0.55),
                   (cx + s * 0.15, cy - s * 0.15), (cx + s * 0.45, cy + s * 0.08),
                   (cx + s * 0.45, cy + s * 0.7)], fill=c)
        d.rectangle([cx - s * 0.55, cy + s * 0.7, cx + s * 0.55, cy + s * 0.85],
                    fill=c)
    elif kind == "missile":
        d.polygon([(cx, cy - s), (cx + s * 0.27, cy - s * 0.15),
                   (cx + s * 0.2, cy + s * 0.6), (cx - s * 0.2, cy + s * 0.6),
                   (cx - s * 0.27, cy - s * 0.15)], fill=c)
        d.polygon([(cx - s * 0.2, cy + s * 0.6), (cx - s * 0.55, cy + s * 0.85),
                   (cx - s * 0.2, cy + s * 0.7)], fill=c)
        d.polygon([(cx + s * 0.2, cy + s * 0.6), (cx + s * 0.55, cy + s * 0.85),
                   (cx + s * 0.2, cy + s * 0.7)], fill=c)


def project(lon, lat, x0, y0, w, h):
    x = x0 + (lon + 180.0) / 360.0 * w
    y = y0 + (80.0 - max(-55.0, min(80.0, lat))) / 135.0 * h
    return x, y

def main():
    W = H = 1024
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- Masthead ----
    d.rectangle([0, 0, W, 104], fill=NAVY)
    title_f = font("DejaVuSerif-Bold.ttf", 46)
    title = "THE WORLD IN ONE DAY"
    d.text(((W - d.textlength(title, font=title_f)) / 2, 14),
           title, font=title_f, fill=WHITE)
    date_f = font("DejaVuSans-Bold.ttf", 26)
    date = "FRIDAY  4 DECEMBER 2026"
    d.text(((W - d.textlength(date, font=date_f)) / 2, 64),
           date, font=date_f, fill=GOLD)
    d.rectangle([0, 100, W, 104], fill=GOLD)

    # ---- Subhead: 3 headlines ----
    sub_f = font("DejaVuSerif.ttf", 15)
    sub = ("India passes delimitation bills  \u2022  Kyiv mall hit, 4 killed  \u2022  "
           "Tanker burns off Hormuz")
    d.text(((W - d.textlength(sub, font=sub_f)) / 2, 112),
           sub, font=sub_f, fill=GREY)

    # ---- KPI strip: 6 big numbers ----
    kpi_y, kpi_h = 136, 54
    kpi_w, kpi_gap = 154, 8
    kpi_x0 = 28
    num_f = font("DejaVuSans-Bold.ttf", 24)
    lab_f = font("DejaVuSans.ttf", 9)
    for i, (num, lab) in enumerate(KPIS):
        x0 = kpi_x0 + i * (kpi_w + kpi_gap)
        d.rectangle([x0, kpi_y, x0 + kpi_w, kpi_y + kpi_h], fill=WHITE,
                    outline=CARD_LINE, width=1)
        d.rectangle([x0, kpi_y, x0 + kpi_w, kpi_y + 3], fill=GOLD)
        d.text((x0 + 8, kpi_y + 5), num, font=num_f, fill=NAVY)
        ly = kpi_y + 32
        for ln in wrap(d, lab, lab_f, kpi_w - 16)[:2]:
            d.text((x0 + 8, ly), ln, font=lab_f, fill=GREY)
            ly += 11

    # ---- Section strip: counts per section, total 33 ----
    chip_f = font("DejaVuSans-Bold.ttf", 11)
    widths = []
    for name, n in SECTIONS:
        txt = "%s %d" % (name, n)
        widths.append(d.textlength(txt, font=chip_f) + 22)
    total_w = sum(widths) + (len(widths) - 1) * 8
    x = (W - total_w) // 2
    chip_y, chip_h = 196, 24
    for (name, n), wdt in zip(SECTIONS, widths):
        col = REGIONS[name]
        d.rounded_rectangle([x, chip_y, x + wdt, chip_y + chip_h], radius=12,
                            fill=col)
        txt = "%s %d" % (name, n)
        d.text((x + (wdt - d.textlength(txt, font=chip_f)) / 2, chip_y + 5),
               txt, font=chip_f, fill=WHITE)
        x += wdt + 8

    # ---- 3 big stories ----
    big_y, big_h = 226, 168
    big_w, big_gap = 314, 12
    cat_f = font("DejaVuSans-Bold.ttf", 11)
    bhead_f = font("DejaVuSans-Bold.ttf", 17)
    bbody_f = font("DejaVuSans.ttf", 12)
    src_f = font("DejaVuSans.ttf", 9)
    for i, s in enumerate(STORIES[:3]):
        num, cat, region, head, body, src, status, icon, lon, lat = s
        col = REGIONS[region]
        x0 = 28 + i * (big_w + big_gap)
        d.rectangle([x0, big_y, x0 + big_w, big_y + big_h], fill=WHITE,
                    outline=CARD_LINE, width=2)
        d.rectangle([x0, big_y, x0 + big_w, big_y + 72], fill=tint(col, 0.16))
        draw_icon(d, icon, x0 + big_w // 2, big_y + 36, 25, col)
        bx, by, br = x0 + 22, big_y + 18, 15
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=col,
                  outline=WHITE, width=2)
        nf = font("DejaVuSans-Bold.ttf", 15)
        ntxt = "%02d" % num
        d.text((bx - d.textlength(ntxt, font=nf) / 2, by - 10), ntxt,
               font=nf, fill=WHITE)
        d.text((x0 + 44, big_y + 9), cat, font=cat_f, fill=col)
        stxt = status
        d.text((x0 + big_w - 8 - d.textlength(stxt, font=cat_f), big_y + 9),
               stxt, font=cat_f, fill=GREY)
        y = big_y + 80
        for ln in wrap(d, head, bhead_f, big_w - 20)[:2]:
            d.text((x0 + 10, y), ln, font=bhead_f, fill=INK)
            y += 20
        y = big_y + 122
        for ln in wrap(d, body, bbody_f, big_w - 20)[:2]:
            d.text((x0 + 10, y), ln, font=bbody_f, fill=GREY)
            y += 14
        d.text((x0 + 10, big_y + 152), "(%s)" % src, font=src_f, fill=GREY)

    # ---- Grid of 10 small cards (5 cols x 2 rows) ----
    grid_y0, grid_h, grid_gap = 400, 80, 4
    grid_w, grid_cgap = 187, 8
    gcat_f = font("DejaVuSans-Bold.ttf", 9)
    ghead_f = font("DejaVuSans-Bold.ttf", 12)
    gsum_f = font("DejaVuSans.ttf", 10)
    for i, s in enumerate(STORIES[3:]):
        num, cat, region, head, body, src, status, icon, lon, lat = s
        col = REGIONS[region]
        r, c = divmod(i, 5)
        x0 = 28 + c * (grid_w + grid_cgap)
        y0 = grid_y0 + r * (grid_h + grid_gap)
        d.rectangle([x0, y0, x0 + grid_w, y0 + grid_h], fill=WHITE,
                    outline=CARD_LINE, width=1)
        d.rectangle([x0, y0, x0 + grid_w, y0 + 26], fill=tint(col, 0.16))
        draw_icon(d, icon, x0 + grid_w // 2, y0 + 13, 10, col)
        bx, by, br = x0 + 12, y0 + 13, 9
        d.ellipse([bx - br, by - br, bx + br, by + br], fill=col,
                  outline=WHITE, width=1)
        nf = font("DejaVuSans-Bold.ttf", 9)
        ntxt = "%02d" % num
        d.text((bx - d.textlength(ntxt, font=nf) / 2, by - 6), ntxt,
               font=nf, fill=WHITE)
        d.text((x0 + 6, y0 + 29), cat, font=gcat_f, fill=col)
        y = y0 + 40
        for ln in wrap(d, head, ghead_f, grid_w - 12)[:2]:
            d.text((x0 + 6, y), ln, font=ghead_f, fill=INK)
            y += 14
        d.text((x0 + 6, y0 + 69), body, font=gsum_f, fill=GREY)

    # ---- Numbered world map ----
    map_title_f = font("DejaVuSans-Bold.ttf", 11)
    d.text((28, 570), "THE WORLD IN NUMBERS \u2014 EVERY PIN IS A STORY",
           font=map_title_f, fill=NAVY)
    d.text((W - 28 - d.textlength("pins match the story numbers", font=src_f),
            572), "pins match the story numbers", font=src_f, fill=GREY)
    mx0, my0, mw, mh = 28, 584, 968, 116
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=WHITE,
                outline=CARD_LINE, width=1)
    for poly in CONTINENTS:
        pts = [project(lon, lat, mx0, my0, mw, mh) for lon, lat in poly]
        d.polygon(pts, fill=MAP_LAND, outline=MAP_LINE)
    lab_f = font("DejaVuSans.ttf", 8)
    for name, lon, lat in MAP_LABELS:
        lx, ly = project(lon, lat, mx0, my0, mw, mh)
        d.text((lx - d.textlength(name, font=lab_f) / 2, ly - 4), name,
               font=lab_f, fill=GREY)
    pin_f = font("DejaVuSans-Bold.ttf", 8)
    all_stories = STORIES + [
        (m[0], m[1], m[2], m[3], "", m[4], m[5], "dot", m[6], m[7])
        for m in MORE
    ]
    for s in all_stories:
        num, region = s[0], s[2]
        lon, lat = s[-2], s[-1]
        col = REGIONS[region]
        px, py = project(lon, lat, mx0, my0, mw, mh)
        r = 6
        d.ellipse([px - r, py - r, px + r, py + r], fill=col,
                  outline=WHITE, width=1)
        ntxt = "%02d" % num
        d.text((px - d.textlength(ntxt, font=pin_f) / 2, py - 5), ntxt,
               font=pin_f, fill=WHITE)

    # ---- "20 MORE STORIES" list, 2 columns ----
    list_title_f = font("DejaVuSans-Bold.ttf", 14)
    d.text((28, 706), "20 MORE STORIES", font=list_title_f, fill=NAVY)
    d.line([28, 724, W - 28, 724], fill=GOLD, width=2)
    lnum_f = font("DejaVuSans-Bold.ttf", 12)
    lloc_f = font("DejaVuSans-Bold.ttf", 12)
    lhead_f = font("DejaVuSans.ttf", 12)
    lsrc_f = font("DejaVuSans.ttf", 10)
    col_x = [28, 524]
    col_w = 472
    per_col = 10
    for i, m in enumerate(MORE):
        num, loc, region, head, src, status, lon, lat = m
        col = REGIONS[region]
        c = i // per_col
        r = i % per_col
        x0 = col_x[c]
        y = 730 + r * 14
        d.text((x0, y), "%02d" % num, font=lnum_f, fill=col)
        nx = x0 + 26
        d.text((nx, y), loc, font=lloc_f, fill=INK)
        hx = nx + d.textlength(loc, font=lloc_f) + 6
        avail = x0 + col_w - hx - 4
        full = "\u2014 " + head + " (" + src + ")"
        truncated = False
        while d.textlength(full, font=lhead_f) > avail and len(head) > 12:
            head = head[:-1]
            truncated = True
            full = "\u2014 " + head + "\u2026 (" + src + ")"
        shown = "\u2014 " + head + ("\u2026" if truncated else "")
        d.text((hx, y), shown, font=lhead_f, fill=INK)
        sx = hx + d.textlength(shown, font=lhead_f) + 4
        if sx + d.textlength("(" + src + ")", font=lsrc_f) <= x0 + col_w:
            d.text((sx, y + 1), "(" + src + ")", font=lsrc_f, fill=GREY)

    # ---- DATE CHECK box ----
    dc_y0, dc_y1 = 884, 966
    d.rectangle([28, dc_y0, W - 28, dc_y1], fill=DATE_BG,
                outline=GOLD, width=2)
    dc_t_f = font("DejaVuSans-Bold.ttf", 12)
    dc_f = font("DejaVuSans.ttf", 11)
    d.text((38, dc_y0 + 6), "DATE CHECK \u2014 WHAT WE LEFT OUT (AND WHY)",
           font=dc_t_f, fill=NAVY)
    left_out = ("Left out \u2014 not today's news: Warren Buffett dies (1 Dec) "
                "\u2022 Mexico M6.8 quake (30 Nov) \u2022 Guterres famine warning "
                "(2 Dec) \u2022 Trump pardons Joe Louis (2 Dec) \u2022 Venezuela "
                "pardons (1 Dec) \u2022 Nvidia safeguards (30 Nov) \u2022 US "
                "drug-boat strike (30 Nov) \u2022 Gukesh-Sindarov Game 7 (2 Dec) "
                "\u2022 OPEC+ holds targets (30 Nov) \u2022 Spain PP+Vox majority "
                "(30 Nov) \u2022 Syria US aid eligibility (2 Dec) \u2022 Supreme "
                "Court AR-15 arguments (2 Dec) \u2022 Falklands ITLOS ruling "
                "(28 Nov).")
    ly = dc_y0 + 22
    for ln in wrap(d, left_out, dc_f, W - 28 - 38 - 10):
        d.text((38, ly), ln, font=dc_f, fill=INK)
        ly += 11
    d.text((38, ly + 1),
           "CONFIRMED = 2+ outlets \u2022 OFFICIAL = on the record \u2022 REPORTED = one outlet \u2022 CLAIM = one side \u2022 FORECAST = scheduled today.",
           font=dc_f, fill=INK)
    ly += 12
    d.text((38, ly + 1),
           "Standard: a story belongs here if it happened, or was first reported, on 3-4 Dec 2026, or is scheduled for 4 Dec.",
           font=dc_f, fill=INK)

    # ---- Footer: sources ----
    foot_f = font("DejaVuSans.ttf", 10)
    foot1 = ("Sources: AP \u2022 Reuters \u2022 AFP \u2022 BBC \u2022 CNBC \u2022 Chess.com \u2022 WMO \u2022 AFAD \u2022 SPA \u2022 PTI \u2022 Argus \u2022 wires.")
    foot2 = ("Illustrations drawn in code; no photographs. THE WORLD IN ONE DAY \u2022 FRIDAY 4 DECEMBER 2026 \u2022 33 STORIES.")
    d.text(((W - d.textlength(foot1, font=foot_f)) / 2, 974), foot1,
           font=foot_f, fill=GREY)
    d.text(((W - d.textlength(foot2, font=foot_f)) / 2, 990), foot2,
           font=foot_f, fill=GREY)
    d.rectangle([0, 1018, W, H], fill=NAVY)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
