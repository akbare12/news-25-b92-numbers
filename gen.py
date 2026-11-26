#!/usr/bin/env python3
"""Render the 25 November 2026 world-news front page (1024x1024 PNG).

Dense NUMBERS variant: 50 stories, 10 regions, 3 heroes + 10 cards + 37 ALSO.
All facts are from 25 Nov 2026 as reported by Reuters/AP/BBC/Xinhua/KRX.
Drawn entirely with Pillow at build time; stdlib-only main.py copies the PNG.
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")

PAPER = (245, 240, 230)
INK = (22, 22, 26)
NAVY = (20, 38, 74)
NAVY2 = (31, 78, 121)
RED = (192, 0, 32)
RED_LT = (226, 232, 240)
GREEN = (30, 125, 50)
ORANGE = (180, 83, 9)
MUTED = (90, 90, 92)
LINE = (180, 172, 155)
SKY = (196, 222, 235)
SEA = (64, 110, 150)

FD = "/usr/share/fonts/truetype/dejavu/"


def fb(sz):
    return ImageFont.truetype(FD + "DejaVuSans-Bold.ttf", sz)


def fr(sz):
    return ImageFont.truetype(FD + "DejaVuSans.ttf", sz)


def fsb(sz):
    return ImageFont.truetype(FD + "DejaVuSerif-Bold.ttf", sz)


def fi(sz):
    try:
        return ImageFont.truetype(FD + "DejaVuSans-Oblique.ttf", sz)
    except OSError:
        return ImageFont.truetype(FD + "DejaVuSans.ttf", sz)


def wrap(d, text, font, width):
    """Greedy word wrap; returns list of lines fitting width px."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = (cur + " " + word).strip()
        if d.textlength(trial, font=font) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(d, x, y, text, font, fill, width, leading=None, max_lines=None):
    """Draw wrapped text; returns y just below the last line."""
    if leading is None:
        leading = font.size + 2
    lines = wrap(d, text, font, width)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def rrect(d, box, rad, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=width)


def num_badge(d, x, y, n, dia=26, fill=NAVY, fg=(255, 255, 255), fsize=13):
    d.ellipse([x, y, x + dia, y + dia], fill=fill, outline=(255, 255, 255), width=2)
    f = fb(fsize)
    tw = d.textlength(str(n), font=f)
    th = f.size
    d.text((x + (dia - tw) / 2, y + (dia - th) / 2 - 1), str(n), font=f, fill=fg)


CERT_FILL = {"C": GREEN, "R": NAVY2, "CL": ORANGE}
CERT_WORD = {"C": "CONFIRMED", "R": "REPORTED", "CL": "CLAIM"}


def cert_chip(d, x, y, cert, h=18, fsize=11):
    """Literal certainty letter chip: C / R / CL."""
    w = 22 if cert != "CL" else 30
    rrect(d, [x, y, x + w, y + h], 4, fill=CERT_FILL[cert])
    f = fb(fsize)
    tw = d.textlength(cert, font=f)
    d.text((x + (w - tw) / 2, y + (h - f.size) / 2 - 1), cert, font=f, fill=(255, 255, 255))
    return w


def kicker(d, x, y, text, color=RED, size=11):
    d.text((x, y), text, font=fb(size), fill=color)


def source_line(d, x, y, text, size=10):
    d.text((x, y), text, font=fr(size), fill=MUTED)

# ---------------- scenes (flat vector drawings, one per panel) ----------------

def scene_tariffs(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=SEA)
    d.rectangle([x + w * 0.08, y + h * 0.30, x + w * 0.92, y + h * 0.62],
                fill=(40, 48, 64))
    for i, c in enumerate([(192, 0, 32), (240, 160, 20), (31, 78, 121)]):
        cx = x + w * (0.12 + i * 0.26)
        d.rectangle([cx, y + h * 0.10, cx + w * 0.22, y + h * 0.30], fill=c)
    d.text((x + w * 0.68, y + h * 0.02), "20%", font=fb(30), fill=RED)
    d.rectangle([x, y + h * 0.62, x + w, y + h * 0.66], fill=(255, 255, 255))


def scene_kospi(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 28, 44))
    for i in range(5):
        gx = x + w * (0.15 + i * 0.17)
        d.line([gx, y + 6, gx, y + h - 6], fill=(70, 76, 100), width=1)
    pts = [(x + w * 0.08, y + h * 0.18), (x + w * 0.30, y + h * 0.30),
           (x + w * 0.48, y + h * 0.26), (x + w * 0.66, y + h * 0.62),
           (x + w * 0.90, y + h * 0.86)]
    d.line(pts, fill=(255, 70, 70), width=4, joint="curve")
    d.ellipse([pts[-1][0] - 4, pts[-1][1] - 4, pts[-1][0] + 4, pts[-1][1] + 4],
              fill=(255, 70, 70))
    d.text((x + 6, y + 4), "-6.16%", font=fb(20), fill=(255, 120, 120))


def scene_shenzhou(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(10, 14, 34))
    for sx, sy in [(0.12, 0.2), (0.3, 0.12), (0.55, 0.3), (0.8, 0.15),
                   (0.9, 0.45), (0.2, 0.5), (0.45, 0.55), (0.68, 0.6)]:
        d.ellipse([x + w * sx, y + h * sy, x + w * sx + 3, y + h * sy + 3],
                  fill=(255, 255, 255))
    d.ellipse([x - w * 0.3, y + h * 0.72, x + w * 0.5, y + h * 1.35],
              fill=(58, 110, 180))
    d.ellipse([x + w * 0.05, y + h * 0.78, x + w * 0.28, y + h * 1.05],
              fill=(96, 150, 200))
    # rocket
    rx = x + w * 0.62
    d.polygon([(rx, y + h * 0.08), (rx + 12, y + h * 0.28),
               (rx + 8, y + h * 0.52), (rx - 8, y + h * 0.52),
               (rx - 12, y + h * 0.28)], fill=(235, 235, 235))
    d.polygon([(rx - 8, y + h * 0.52), (rx, y + h * 0.72), (rx + 8, y + h * 0.52)],
              fill=(255, 160, 40))
    # station modules
    sx = x + w * 0.78
    d.rectangle([sx, y + h * 0.30, sx + 34, y + h * 0.42], fill=(200, 200, 210))
    d.rectangle([sx + 8, y + h * 0.22, sx + 26, y + h * 0.30], fill=(160, 160, 175))


def scene_mine(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(226, 200, 150))
    d.polygon([(x, y + h), (x + w * 0.5, y + h * 0.15), (x + w, y + h)],
              fill=(122, 84, 52))
    d.rectangle([x + w * 0.44, y + h * 0.15, x + w * 0.56, y + h * 0.75],
                fill=(30, 22, 16))
    d.rectangle([x, y + h * 0.78, x + w, y + h], fill=(64, 130, 180))
    d.ellipse([x + w * 0.12, y + h * 0.55, x + w * 0.26, y + h * 0.68],
              fill=(255, 210, 40))
    d.rectangle([x + w * 0.12, y + h * 0.62, x + w * 0.26, y + h * 0.66],
              fill=(240, 160, 20))


def scene_cairo(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(240, 200, 130))
    d.rectangle([x, y + h * 0.68, x + w, y + h], fill=(90, 90, 96))
    d.rectangle([x + w * 0.10, y + h * 0.34, x + w * 0.72, y + h * 0.66],
                fill=(220, 220, 225))
    d.ellipse([x + w * 0.16, y + h * 0.60, x + w * 0.28, y + h * 0.74],
              fill=(20, 20, 24))
    d.ellipse([x + w * 0.56, y + h * 0.60, x + w * 0.68, y + h * 0.74],
              fill=(20, 20, 24))
    for fx, fh in [(0.78, 0.55), (0.86, 0.42), (0.93, 0.60)]:
        d.polygon([(x + w * fx, y + h * 0.66), (x + w * fx + 7, y + h * fh),
                   (x + w * fx + 14, y + h * 0.66)], fill=(255, 110, 20))


def scene_cartagena(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 235, 200))
    d.rectangle([x, y + h * 0.42, x + w, y + h], fill=(250, 250, 245))
    for i in range(6):
        c = (192, 0, 32) if i % 2 == 0 else (255, 255, 255)
        d.polygon([(x + w * i / 6, y + h * 0.18), (x + w * (i + 1) / 6, y + h * 0.18),
                   (x + w * (i + 1) / 6, y + h * 0.42), (x + w * i / 6, y + h * 0.42)],
                  fill=c)
    d.rectangle([x + w * 0.38, y + h * 0.52, x + w * 0.62, y + h], fill=(31, 78, 121))
    d.text((x + w * 0.06, y + h * 0.05), "EXIT", font=fb(13), fill=NAVY)

def scene_gaza(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(210, 205, 190))
    for i, bh in enumerate([0.55, 0.75, 0.45]):
        bx = x + w * (0.10 + i * 0.28)
        d.rectangle([bx, y + h * (1 - bh), bx + w * 0.22, y + h], fill=(120, 110, 95))
        for wy in range(3):
            d.rectangle([bx + 5, y + h * (1 - bh) + 8 + wy * 12, bx + 14,
                         y + h * (1 - bh) + 16 + wy * 12], fill=(240, 220, 140))
    d.ellipse([x + w * 0.68, y + h * 0.05, x + w * 0.95, y + h * 0.42],
              fill=(150, 150, 150))
    d.ellipse([x + w * 0.74, y + h * 0.14, x + w * 0.90, y + h * 0.36],
              fill=(120, 120, 120))


def scene_solomon(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 235, 222))
    d.rectangle([x + w * 0.06, y + h * 0.30, x + w * 0.94, y + h * 0.82],
                fill=(255, 255, 255), outline=(150, 150, 150))
    d.line([x + w * 0.10, y + h * 0.42, x + w * 0.90, y + h * 0.42], fill=MUTED)
    d.line([x + w * 0.10, y + h * 0.56, x + w * 0.90, y + h * 0.56], fill=MUTED)
    d.line([x + w * 0.10, y + h * 0.70, x + w * 0.62, y + h * 0.70], fill=MUTED)
    d.polygon([(x + w * 0.68, y + h * 0.62), (x + w * 0.78, y + h * 0.52),
               (x + w * 0.88, y + h * 0.66), (x + w * 0.76, y + h * 0.78)],
              fill=RED)
    d.text((x + w * 0.08, y + h * 0.04), "$740m", font=fb(18), fill=GREEN)


def scene_iowa(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(250, 230, 180))
    d.rectangle([x, y + h * 0.80, x + w, y + h], fill=(110, 90, 60))
    cx, cy = x + w * 0.5, y + h * 0.48
    for r, c in [(34, (255, 90, 20)), (26, (255, 160, 40)), (17, (255, 220, 90))]:
        d.ellipse([cx - r, cy - r * 0.8, cx + r, cy + r * 0.8], fill=c)
    for dx in (-46, -30, 30, 46):
        d.ellipse([cx + dx - 8, cy - 26, cx + dx + 8, cy - 10], fill=(200, 200, 200))


def scene_abrego(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    d.ellipse([x + w * 0.78, y + h * 0.06, x + w * 0.92, y + h * 0.28],
              fill=(255, 210, 90))
    px = x + w * 0.10
    d.polygon([(px, y + h * 0.45), (px + w * 0.55, y + h * 0.45),
               (px + w * 0.62, y + h * 0.52), (px + w * 0.10, y + h * 0.52)],
              fill=(240, 240, 240))
    d.polygon([(px + w * 0.52, y + h * 0.45), (px + w * 0.62, y + h * 0.28),
               (px + w * 0.68, y + h * 0.45)], fill=(200, 200, 210))
    d.polygon([(px + w * 0.18, y + h * 0.52), (px + w * 0.24, y + h * 0.68),
               (px + w * 0.30, y + h * 0.52)], fill=(200, 200, 210))
    d.rectangle([x, y + h * 0.82, x + w, y + h], fill=(120, 120, 125))


def scene_gdp(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(222, 238, 222))
    bars = [0.25, 0.38, 0.32, 0.55, 0.72]
    for i, bh in enumerate(bars):
        bx = x + w * (0.10 + i * 0.17)
        d.rectangle([bx, y + h * (0.88 - bh), bx + w * 0.12, y + h * 0.88],
                    fill=GREEN)
    d.line([(x + w * 0.08, y + h * 0.62), (x + w * 0.92, y + h * 0.12)],
           fill=RED, width=3)
    d.polygon([(x + w * 0.92, y + h * 0.12), (x + w * 0.84, y + h * 0.12),
               (x + w * 0.92, y + h * 0.24)], fill=RED)
    d.text((x + 5, y + 3), "+4.3%", font=fb(17), fill=GREEN)


def scene_macy(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(198, 224, 240))
    for i, c in enumerate([(192, 0, 32), (240, 160, 20), (31, 78, 121)]):
        bx = x + w * (0.14 + i * 0.30)
        d.ellipse([bx, y + h * 0.08, bx + w * 0.20, y + h * 0.48], fill=c)
        d.line([bx + w * 0.10, y + h * 0.48, bx + w * 0.10, y + h * 0.62],
               fill=(90, 90, 90), width=2)
    d.rectangle([x, y + h * 0.72, x + w, y + h], fill=(150, 140, 125))
    for i in range(4):
        bx = x + w * (0.06 + i * 0.24)
        d.rectangle([bx, y + h * 0.52, bx + w * 0.16, y + h * 0.72],
                    fill=(90, 85, 75))


def scene_sudan(d, x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(238, 226, 200))
    d.polygon([(x + w * 0.15, y + h * 0.20), (x + w * 0.55, y + h * 0.12),
               (x + w * 0.85, y + h * 0.35), (x + w * 0.70, y + h * 0.80),
               (x + w * 0.30, y + h * 0.88), (x + w * 0.12, y + h * 0.55)],
              fill=(200, 180, 140), outline=(120, 100, 70))
    cx, cy = x + w * 0.52, y + h * 0.42
    d.rectangle([cx - 16, cy - 3, cx + 16, cy + 3], fill=(40, 40, 44))
    d.rectangle([cx - 3, cy - 16, cx + 3, cy + 16], fill=(40, 40, 44))
    for dx, dy in [(-16, -16), (16, -16), (-16, 16), (16, 16)]:
        d.ellipse([cx + dx - 6, cy + dy - 6, cx + dx + 6, cy + dy + 6],
                  fill=(90, 90, 96))

# ---------------- world map (rough equirectangular continents) ----------------
# Each polygon is a list of (lon, lat). Drawn from memory of world geography;
# pins below use real lat/lon of the story locations.

CONTINENTS = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-75, 73), (-60, 60),
     (-55, 47), (-70, 42), (-80, 32), (-85, 30), (-97, 26), (-105, 20),
     (-95, 16), (-83, 9), (-79, 9), (-90, 14), (-105, 20), (-115, 28),
     (-125, 40), (-125, 49), (-140, 60), (-165, 60)],
    [(-79, 9), (-72, 12), (-60, 8), (-50, 0), (-35, -8), (-40, -20),
     (-48, -28), (-58, -38), (-65, -45), (-68, -52), (-70, -54), (-73, -37),
     (-70, -20), (-77, -12), (-80, -5), (-81, 0)],
    [(-10, 36), (-9, 43), (-2, 48), (0, 50), (5, 53), (8, 57), (10, 59),
     (18, 56), (21, 55), (24, 58), (28, 60), (30, 62), (32, 70), (40, 68),
     (45, 68), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40), (22, 37),
     (19, 40), (12, 44), (8, 44), (3, 43), (-2, 37), (-9, 37)],
    [(-6, 35), (-10, 31), (-15, 27), (-17, 15), (-15, 11), (-8, 5), (0, 6),
     (9, 4), (12, -2), (13, -10), (12, -18), (15, -27), (20, -35), (28, -33),
     (33, -26), (36, -18), (40, -10), (41, -2), (46, 11), (51, 12), (44, 15),
     (40, 20), (37, 22), (35, 28), (32, 31), (25, 32), (19, 30), (10, 37)],
    [(32, 70), (40, 68), (50, 69), (60, 69), (70, 72), (80, 73), (90, 75),
     (100, 77), (110, 74), (120, 73), (130, 72), (140, 72), (150, 70),
     (158, 66), (162, 60), (158, 52), (150, 59), (142, 55), (140, 45),
     (135, 43), (130, 38), (127, 35), (122, 38), (120, 32), (122, 28),
     (118, 25), (110, 20), (108, 12), (105, 9), (103, 2), (100, 7), (98, 10),
     (95, 16), (92, 21), (89, 22), (86, 20), (80, 13), (77, 8), (75, 12),
     (72, 20), (68, 23), (62, 25), (57, 26), (52, 26), (50, 29), (48, 30),
     (44, 29), (40, 30), (36, 36), (36, 42), (33, 42), (30, 41), (28, 41),
     (26, 40), (23, 36), (26, 38), (30, 36)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -32), (130, -32),
     (132, -12), (136, -12), (140, -17), (142, -11), (146, -19), (150, -22),
     (153, -27), (153, -32), (150, -37), (146, -39), (140, -38), (135, -35),
     (130, -32), (124, -33), (118, -35), (114, -30)],
    [(-45, 60), (-40, 65), (-32, 68), (-25, 70), (-20, 74), (-30, 76),
     (-45, 76), (-55, 74), (-58, 70), (-55, 64), (-50, 60)],
    [(-5, 50), (-3, 53), (-5, 56), (-3, 58), (-1, 57), (0, 53), (1, 51)],
    [(167, -45), (170, -42), (173, -40), (176, -38), (178, -38), (175, -41),
     (172, -43), (168, -47), (167, -45)],
]

# story pins: (number, lat, lon, x-offset px). Pins 11 and 12 are nudged
# because the US GDP story and the Macy's parade both sit in the north-east
# US, a few pixels from the tariffs pin in Washington DC.
PINS = [
    (1, 38.9, -77.0, 0), (2, 37.5, 127.0, 0), (3, 39.7, 98.5, 0),
    (4, -6.6, 106.8, 0), (5, 30.0, 31.2, 0), (6, 10.4, -75.5, 0),
    (7, 31.5, 34.5, 0), (8, -35.3, 149.1, 0), (9, 40.8, -91.3, 0),
    (10, 40.4, -3.7, 0), (11, 38.9, -77.0, -10), (12, 40.7, -74.0, 12),
    (13, 11.8, 34.4, 0),
]

# ---------------- content: 50 stories, 10 regions ----------------

NUMBERS = [
    ("20%", "China tariff — highest of 14 partners"),
    ("-6.16%", "Kospi crash, worst day since January"),
    ("31", "killed in Cairo tanker fire"),
    ("76", "hostages freed in Cartagena"),
    ("9", "dead in Bogor gold-mine flood"),
    ("$740m", "Australia–Solomons pact, 10 years"),
]

UTC_MARKS = [
    ("00:18", "Shenzhou-24 up"),
    ("03:56", "Shenzhou-24 docks"),
    ("06:30", "Cartagena rescue"),
    ("15:00", "Iowa blast"),
    ("17:00", "Cairo fire"),
    ("21:00", "US markets close"),
]

# (label, count) — total must equal 50
REGIONS = [
    ("NORTH AMERICA", 11), ("EAST ASIA", 11), ("SOUTHEAST ASIA", 8),
    ("AFRICA", 5), ("LATIN AMERICA", 5), ("OCEANIA", 4), ("MIDDLE EAST", 2),
    ("EUROPE", 2), ("SOUTH ASIA", 1), ("GLOBAL", 1),
]

HEROES = [
    dict(n=1, cert="C", scene=scene_tariffs, kick="WASHINGTON · TRADE",
         head="TRUMP HITS 14 PARTNERS WITH NEW TARIFFS",
         deck="China 20%, EU 15%, Vietnam 20% after an 8-month probe; duties could start in January.",
         why="WHY IT MATTERS: The widest US tariff round of the year.",
         src="USTR · Reuters"),
    dict(n=2, cert="C", scene=scene_kospi, kick="SEOUL · MARKETS",
         head="KOSPI CRASHES 6.2% IN AI SELLOFF",
         deck="Kospi 4,697.51, down 308.52 pts; Samsung -9.9%, SK Hynix -11.1%; sidecar halted trading.",
         why="WHY IT MATTERS: Tuesday's 6% rebound gone in a day.",
         src="Korea Exchange · Reuters"),
    dict(n=3, cert="C", scene=scene_shenzhou, kick="JIUQUAN · SPACE",
         head="FIRST FOREIGNER ABOARD TIANGONG",
         deck="Shenzhou-24 docks in 3.5 hours; Pakistan's Zeeshan Ali, 40, joins Tang Hongbo and Wu Yi.",
         why="WHY IT MATTERS: China's station opens to the world.",
         src="Xinhua · BBC"),
]

CARDS = [
    dict(n=4, cert="R", scene=scene_mine, kick="BOGOR · INDONESIA",
         head="9 DEAD, 17 TRAPPED IN BOGOR MINE",
         deck="26 miners caught since Monday in a 100-m shaft; 11 escaped.",
         src="AP · Reuters"),
    dict(n=5, cert="R", scene=scene_cairo, kick="CAIRO · EGYPT",
         head="FUEL TANKER FIRE KILLS 31",
         deck="Tanker overturns on the Ring Road; 21 hurt, 27 vehicles burn.",
         src="AP · CNN"),
    dict(n=6, cert="R", scene=scene_cartagena, kick="CARTAGENA · COLOMBIA",
         head="76 HOSTAGES FREED IN CARTAGENA",
         deck="Troops storm an Éxito supermarket; 1 captor killed, 4 arrested.",
         src="Reuters · BBC"),
    dict(n=7, cert="R", scene=scene_gaza, kick="GAZA CITY · GAZA",
         head="HAMAS SECURITY CHIEF KILLED",
         deck="Col. Abuelouf, 47, his wife and two daughters die in Shati strike.",
         src="Reuters · Xinhua"),
    dict(n=8, cert="C", scene=scene_solomon, kick="CANBERRA · PACIFIC",
         head="AUSTRALIA SIGNS SOLOMONS PACT",
         deck="$740m over 10 years; Canberra now the 'primary security partner'.",
         src="pm.gov.au · Reuters"),
    dict(n=9, cert="C", scene=scene_iowa, kick="IOWA · USA",
         head="ARMY BLOWS UP 5 TONS OF EXPLOSIVE",
         deck="Entire 9,500-lb lead azide stockpile blown up; EPA finds zero lead.",
         src="AP · WSJ"),
    dict(n=10, cert="R", scene=scene_abrego, kick="MADRID · SPAIN",
         head="ABREGO GARCIA LANDS IN SPAIN",
         deck="Wrongly deported Salvadoran arrives with his wife on a 90-day visa.",
         src="Reuters · CNN"),
    dict(n=11, cert="C", scene=scene_gdp, kick="WASHINGTON · ECONOMY",
         head="US ECONOMY GREW 4.3% IN Q3",
         deck="Growth revised up sharply; core inflation 3.3%, confidence 2-yr high.",
         src="Reuters"),
    dict(n=12, cert="C", scene=scene_macy, kick="NEW YORK · USA",
         head="MACY'S PARADE DELAYED 100 YRS",
         deck="Nor'easter grounds the balloons; 65 mph gusts force a Saturday move.",
         src="Reuters · AP"),
    dict(n=13, cert="R", scene=scene_sudan, kick="BLUE NILE · SUDAN",
         head="RSF DRONE STRIKES KILL 19 CIVILIANS",
         deck="Reported Wednesday: homes hit in Damazin and Roseires; 6 women dead.",
         src="Reuters · Al Jazeera"),
]

# ALSO items 14-50: (number, certainty, one-line text)
ALSO = [
    (14, "C", "EU: 15% tariff cap (Reuters)"),
    (15, "C", "Vietnam: 20% or 35% if talks fail (USTR)"),
    (16, "C", "India: 17% or 25% if talks fail (USTR)"),
    (17, "C", "Indonesia: 18% tariff (USTR)"),
    (18, "C", "Singapore: 10% tariff (USTR)"),
    (19, "C", "Brazil jets: 10% tariff (Reuters)"),
    (20, "C", "Tariff hearing set for 25 Jan (USTR)"),
    (21, "R", "S&P 500 -0.25% on tariff day (Reuters)"),
    (22, "R", "62% say tariffs hurt economy (Ipsos)"),
    (23, "C", "Mexico, Norway spared for now (Reuters)"),
    (24, "C", "Taiex -4.8% in chip rout (Reuters)"),
    (25, "C", "Nikkei -2.8% (Reuters)"),
    (26, "C", "Kospi sidecar halted trading 09:08 (KRX)"),
    (27, "C", "Foreigners sold ₩1.95tn of Kospi (KRX)"),
    (28, "R", "Kospi's Tue +6% gain wiped out (Reuters)"),
    (29, "C", "Tang Hongbo's 3rd Tiangong visit (Xinhua)"),
    (30, "C", "Wu Yi flies to space first time (Xinhua)"),
    (31, "C", "China's 18th crewed spaceflight (Xinhua)"),
    (32, "C", "Ali returns on Shenzhou-23 soon (BBC)"),
    (33, "R", "26 miners trapped since Mon night (AP)"),
    (34, "R", "100-m shaft at Pongkor, Bogor (Reuters)"),
    (35, "R", "11 miners escaped the flood (AP)"),
    (36, "R", "Ciseureuh river overflowed (AP)"),
    (37, "R", "27 vehicles burned in Cairo fire (AP)"),
    (38, "R", "39 ambulances sent to crash (AP)"),
    (39, "R", "21 injured in Cairo tanker fire (AP)"),
    (40, "R", "1 captor killed, 4 arrested (Reuters)"),
    (41, "R", "10 hostages freed on Tuesday (BBC)"),
    (42, "R", "Cartagena airport flights stopped (Reuters)"),
    (43, "R", "1 killed in Gaza's Karama strike (Reuters)"),
    (44, "C", "$670m grants + $70m loans (DFAT)"),
    (45, "C", "No foreign base in Solomons (Treaty)"),
    (46, "R", "2022 China pact not renewed (Reuters)"),
    (47, "C", "EPA: 0.0 lead after Iowa blast (EPA)"),
    (48, "C", "68 barrels of lead azide destroyed (AP)"),
    (49, "C", "20-mile shelter zone in Iowa (AP)"),
    (50, "R", "Abrego Garcia: 90-day visa (Reuters)"),
]

# ---------------- layout ----------------

def draw_top(d):
    d.rectangle([0, 0, W, 22], fill=NAVY)
    d.text((10, 4), "THE WORLD IN ONE DAY", font=fb(11), fill=(255, 255, 255))
    right = "50 STORIES · 10 REGIONS · EVERY ONE DATED WEDNESDAY 25 NOVEMBER 2026"
    d.text((W - 10 - d.textlength(right, font=fb(11)), 4), right, font=fb(11),
           fill=(255, 255, 255))
    d.text((10, 24), "Wednesday, 25 November 2026", font=fsb(50), fill=INK)
    d.line([10, 86, W - 10, 86], fill=LINE, width=1)
    d.text((10, 92), "Trump tariffs hit 14 partners  ·  Kospi crashes 6.2%  ·  "
           "China's Tiangong welcomes its first foreign astronaut",
           font=fi(15), fill=RED)


def draw_numbers(d):
    y0, y1 = 112, 160
    d.rectangle([0, y0, W, y1], fill=(255, 255, 255), outline=LINE)
    colw = W / 6
    for i, (num, lab) in enumerate(NUMBERS):
        x = i * colw + 10
        if i:
            d.line([i * colw, y0 + 6, i * colw, y1 - 6], fill=LINE, width=1)
        d.text((x, y0 + 2), num, font=fb(23), fill=RED)
        text_block(d, x, y0 + 28, lab, fr(10), INK, colw - 16, leading=11,
                   max_lines=2)


def draw_utc(d):
    y0 = 164
    d.rectangle([0, y0, W, y0 + 16], fill=(238, 234, 224))
    d.rectangle([10, y0 + 1, 158, y0 + 15], fill=NAVY)
    d.text((16, y0 + 2), "WEDNESDAY IN UTC", font=fb(10), fill=(255, 255, 255))
    x = 170
    step = (W - 180) / 6
    for hh, ev in UTC_MARKS:
        d.text((x, y0 + 2), hh, font=fb(11), fill=NAVY)
        d.text((x + 42, y0 + 2), ev, font=fr(10), fill=INK)
        x += step


REGION_COLORS = [(192, 0, 32), (31, 78, 121), (30, 125, 50), (180, 83, 9),
                 (120, 60, 140), (0, 130, 130), (180, 130, 0), (90, 90, 140),
                 (140, 40, 80), (60, 60, 60)]


def draw_regions(d):
    y0 = 184
    total = sum(c for _, c in REGIONS)
    assert total == 50, total
    x = 8
    for (lab, cnt), col in zip(REGIONS, REGION_COLORS):
        wseg = (W - 16) * cnt / total
        d.rectangle([x, y0, x + wseg - 2, y0 + 18], fill=col)
        f = fb(10)
        tw = d.textlength(lab + " " + str(cnt), font=f)
        if wseg > tw + 8:
            d.text((x + (wseg - tw) / 2, y0 + 3), lab + " " + str(cnt), font=f,
                   fill=(255, 255, 255))
        x += wseg


def draw_hero(d, h, x, y, w, hh):
    d.rectangle([x, y, x + w, y + hh], fill=(255, 255, 255), outline=LINE)
    h["scene"](d, x + 1, y + 1, w - 2, 58)
    num_badge(d, x + 8, y + 8, h["n"], dia=26)
    cert_chip(d, x + w - 32, y + 8, h["cert"])
    yy = y + 64
    kicker(d, x + 8, yy, h["kick"], size=11)
    yy += 14
    yy = text_block(d, x + 8, yy, h["head"], fb(20), INK, w - 16, leading=22,
                    max_lines=2)
    yy += 2
    yy = text_block(d, x + 8, yy, h["deck"], fr(12), INK, w - 16, leading=14,
                    max_lines=2)
    yy += 2
    yy = text_block(d, x + 8, yy, h["why"], fi(11), NAVY, w - 16, leading=12,
                    max_lines=1)
    source_line(d, x + 8, y + hh - 11, h["src"], size=10)


def draw_card(d, c, x, y, w, hh):
    d.rectangle([x, y, x + w, y + hh], fill=(255, 255, 255), outline=LINE)
    c["scene"](d, x + 1, y + 1, w - 2, 32)
    num_badge(d, x + 5, y + 5, c["n"], dia=22, fsize=11)
    cert_chip(d, x + w - 30, y + 5, c["cert"], h=16, fsize=10)
    yy = y + 36
    kicker(d, x + 6, yy, c["kick"], size=10)
    yy += 13
    yy = text_block(d, x + 6, yy, c["head"], fb(14), INK, w - 12, leading=15,
                    max_lines=2)
    yy += 1
    yy = text_block(d, x + 6, yy, c["deck"], fr(9), INK, w - 12, leading=11,
                    max_lines=2)
    source_line(d, x + 6, y + hh - 11, c["src"], size=9)

# ---------------- map strip + ALSO + legend + date check ----------------

def draw_map(d):
    d.text((10, 636), "WHERE IT HAPPENED — pins carry story numbers 1–13",
           font=fb(12), fill=NAVY)
    mx0, my0, mw, mh = 8, 652, 1008, 96
    d.rectangle([mx0, my0, mx0 + mw, my0 + mh], fill=(222, 234, 240),
                outline=LINE)
    lon0, lon1, lat0, lat1 = -180.0, 180.0, 72.0, -58.0

    def proj(lon, lat):
        return (mx0 + (lon - lon0) / (lon1 - lon0) * mw,
                my0 + (lat0 - lat) / (lat0 - lat1) * mh)

    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        d.polygon(pts, fill=(168, 188, 204), outline=(110, 132, 152))
    for n, lat, lon, dx in PINS:
        px, py = proj(lon, lat)
        dy = 12 if n == 11 else (-10 if n == 12 else 0)
        px += dx
        py += dy
        r = 7
        d.ellipse([px - r, py - r, px + r, py + r], fill=RED,
                  outline=(255, 255, 255), width=1)
        f = fb(8)
        tw = d.textlength(str(n), font=f)
        d.text((px - tw / 2, py - 5), str(n), font=f, fill=(255, 255, 255))


def draw_also(d):
    d.text((10, 754), "ALSO ON WEDNESDAY 25 NOVEMBER — STORIES 14–50",
           font=fb(12), fill=NAVY)
    # 37 items split 13 / 12 / 12 across three columns; each row carries the
    # story number, the literal certainty letter (C / R / CL) and one line.
    cols = [ALSO[0:13], ALSO[13:25], ALSO[25:37]]
    xs = [10, 348, 686]
    for col, x0 in zip(cols, xs):
        y = 774
        for n, cert, txt in col:
            d.text((x0, y), str(n), font=fb(10), fill=NAVY)
            d.text((x0 + 20, y), cert, font=fb(10), fill=CERT_FILL[cert])
            d.text((x0 + 38, y), txt, font=fr(10), fill=INK)
            y += 14.5


def draw_legend(d):
    y = 964
    d.text((10, y), "HOW SURE:", font=fb(11), fill=INK)
    x = 78
    for cert, word in [("C", "CONFIRMED — on the record"),
                       ("R", "REPORTED — carried by wires or officials"),
                       ("CL", "CLAIM — one side's account, unverified")]:
        d.text((x, y), cert, font=fb(11), fill=CERT_FILL[cert])
        x += d.textlength(cert, font=fb(11)) + 5
        d.text((x, y), word, font=fr(11), fill=INK)
        x += d.textlength(word, font=fr(11)) + 22


def draw_datecheck(d):
    d.rectangle([8, 986, W - 8, 1023], outline=RED, width=2,
                fill=(255, 255, 255))
    d.rectangle([8, 986, 128, 1023], fill=RED)
    d.text((14, 998), "DATE", font=fb(11), fill=(255, 255, 255))
    d.text((14, 1010), "CHECK", font=fb(11), fill=(255, 255, 255))
    x = 136
    d.text((x, 988), "LEFT OUT: Tue 24 Nov: Huawei guilty 10/12 · PIF Tower "
           "strike, 11 hurt · Hamas chief Abu Nahel killed · Chen Jining "
           "probed", font=fr(11), fill=INK)
    d.text((x, 1000), "Mon 23 Nov: Huang reinstated as Nvidia CEO · 3 tankers "
           "hit mines off Hormuz · Sun 22 Nov: drone hits Russian warship "
           "off Libya", font=fr(11), fill=INK)
    d.text((x, 1012), "Compiled after Wednesday ended in UTC · Pictures drawn "
           "in code, not photos", font=fi(10), fill=MUTED)


def main():
    assert len(HEROES) + len(CARDS) + len(ALSO) == 50
    assert len(ALSO) == 37
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    draw_top(d)
    draw_numbers(d)
    draw_utc(d)
    draw_regions(d)
    hx = [12, 348, 684]
    for h, x in zip(HEROES, hx):
        draw_hero(d, h, x, 206, 328, 180)
    cx = [16, 216, 416, 616, 816]
    for c, x in zip(CARDS[0:5], cx):
        draw_card(d, c, x, 392, 192, 116)
    for c, x in zip(CARDS[5:10], cx):
        draw_card(d, c, x, 514, 192, 116)
    draw_map(d)
    draw_also(d)
    draw_legend(d)
    draw_datecheck(d)
    img.save(OUT, optimize=True)
    print("wrote", OUT, img.size, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
