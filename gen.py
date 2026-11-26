#!/usr/bin/env python3
"""THE WORLD IN NUMBERS - one-page newspaper, 25 November 2026.
Renders entry.png (1024x1024, <1 MiB) with PIL at build time.
Every scene is drawn on its own layer exactly sized to its box and then
pasted, so no scene can bleed into a neighbouring panel. Badges live in
their own dedicated band / measured pill, never on top of a chart.
Run: python3 gen.py  (writes entry.png next to this file)
"""
import hashlib
import os
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")
W, H = 1024, 1024
M = 14                      # outer margin
CW = W - 2 * M              # 996 content width

PAPER = (247, 243, 234)
INK = (17, 17, 17)
MUTED = (90, 86, 76)
RULE = (17, 17, 17)
RED = (178, 28, 28)
NAVY = (24, 52, 92)
BLUE = (38, 90, 150)
TEAL = (14, 110, 110)
GOLD = (176, 124, 20)
LIGHT = (232, 226, 214)
SKY = (158, 196, 224)
SEA = (46, 110, 160)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def F(bold, size):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


VIOLATIONS = []


def check(cond, msg):
    if not cond:
        VIOLATIONS.append(msg)
        print("VIOLATION:", msg)


def text_w(draw, s, font):
    return draw.textlength(s, font=font)


def wrap(text, font, max_w, draw):
    """Greedy word wrap; returns list of lines, each <= max_w."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for wd in words[1:]:
            trial = cur + " " + wd
            if text_w(draw, trial, font) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = wd
        lines.append(cur)
    return lines


def fit_block(draw, text, font, max_w, max_lines, tag):
    """Wrap text; record a violation if it needs more lines than allowed
    or any line is too wide. Never truncates with '...'."""
    check("..." not in text, "ELLIPSIS in %s: %r" % (tag, text))
    lines = wrap(text, font, max_w, draw)
    for ln in lines:
        check(text_w(draw, ln, font) <= max_w + 0.5,
              "LINE TOO WIDE in %s: %r" % (tag, ln))
    check(len(lines) <= max_lines,
          "OVERFLOW %s: %d lines > %d max: %r" % (tag, len(lines), max_lines, text))
    return lines[:max_lines]


def draw_lines(draw, lines, x, y, font, fill, leading):
    for i, ln in enumerate(lines):
        draw.text((x, y + i * leading), ln, font=font, fill=fill)
    return y + len(lines) * leading


def badge_pill(draw, x_right, y, text, bg, font, h=17, pad=7):
    """Measured pill ending at x_right; returns its rect. Caller asserts
    the rect sits fully inside its card."""
    tw = text_w(draw, text, font)
    bw = int(tw) + 2 * pad
    x0 = int(x_right - bw)
    draw.rounded_rectangle([x0, y, x_right, y + h], radius=8, fill=bg)
    draw.text((x0 + pad, y + 2), text, font=font, fill=(255, 255, 255))
    return (x0, y, x_right, y + h)


def new_layer(w, h, bg):
    img = Image.new("RGB", (w, h), bg)
    return img, ImageDraw.Draw(img)


img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# ---------------------------------------------------------------- masthead
d.text((M, 10), "THE WORLD IN NUMBERS", font=F(True, 30), fill=INK)
d.text((W - M, 12), "WEDNESDAY, 25 NOVEMBER 2026",
       font=F(True, 13), fill=INK, anchor="ra")
d.text((W - M, 32), "50 STORIES  |  10 REGIONS  |  ONE PAGE",
       font=F(False, 9), fill=MUTED, anchor="ra")
d.line([(M, 54), (W - M, 54)], fill=RULE, width=2)

# ------------------------------------------------------- NUMBERS strip (6)
NUMBERS = [
    ("20%", "CHINA TARIFF RATE"),
    ("-6.16%", "KOSPI FALL"),
    ("-11.05%", "SK HYNIX FALL"),
    ("76", "HOSTAGES FREED, CARTAGENA"),
    ("31", "KILLED, CAIRO TANKER FIRE"),
    ("9", "DEAD, BOGOR GOLD MINE"),
]
strip_y, strip_h = 58, 48
cell_w = CW / 6.0
for i, (num, label) in enumerate(NUMBERS):
    cx = M + i * cell_w
    if i:
        d.line([(cx, strip_y + 4), (cx, strip_y + strip_h - 4)], fill=(200, 192, 176), width=1)
    d.text((cx + 8, strip_y + 2), num, font=F(True, 20), fill=RED if i < 3 else NAVY)
    lab = fit_block(d, label, F(True, 8), cell_w - 16, 2, "strip-%d" % i)
    draw_lines(d, lab, cx + 8, strip_y + 27, F(True, 8), MUTED, 9)
d.line([(M, strip_y + strip_h), (W - M, strip_y + strip_h)], fill=RULE, width=1)

# ------------------------------------------------------------------- heroes
HERO_Y, HERO_H = 110, 280
hero_xs = [M, M + 326 + 8, M + 326 + 8 + 328 + 8]   # 14, 348, 684
hero_ws = [326, 328, 326]


def hero_scene_tariffs(w, h):
    """Container port + tariff-rate bars. Drawn on its own layer.
    Bars stand on the quay (bottom 26px); containers sit at the far
    right so they never collide with the bars or their value labels."""
    im, dd = new_layer(w, h, (214, 228, 238))
    dd.rectangle([0, h - 26, w, h], fill=(120, 130, 140))          # quay
    rates = [("CHN", 20), ("VNM", 20), ("IND", 17), ("EU", 15), ("SGP", 10)]
    bw = 28
    x = 12
    for name, v in rates:
        bh = int(v * 2.0)
        top = h - 26 - bh
        dd.rectangle([x, top, x + bw, h - 26], fill=RED if v >= 20 else NAVY)
        dd.text((x + 1, top - 12), "%d%%" % v, font=F(True, 9), fill=INK)
        dd.text((x + 1, h - 24), name, font=F(True, 8), fill=(255, 255, 255))
        x += bw + 12
    for i, cx in enumerate(range(w - 84, w - 8, 40)):               # containers
        col = [(178, 60, 50), (38, 90, 150)][i % 2]
        dd.rectangle([cx, h - 52, cx + 34, h - 26], fill=col, outline=(255, 255, 255))
    dd.rectangle([w - 12, 8, w - 6, h - 26], fill=NAVY)             # crane mast
    dd.line([(w - 12, 12), (w - 96, 12)], fill=NAVY, width=4)
    return im


def hero_scene_kospi(w, h):
    """Falling market line + red bars, clipped to this layer only."""
    im, dd = new_layer(w, h, (238, 226, 220))
    for i in range(7):
        bx = 12 + i * 44
        bh = 14 + i * 11
        dd.rectangle([bx, h - 18 - bh, bx + 26, h - 18], fill=RED)
    pts = [(8, 14), (60, 26), (110, 22), (160, 48), (210, 62), (260, 84), (w - 10, 96)]
    dd.line(pts, fill=INK, width=4, joint="curve")
    for (px, py) in pts:
        dd.ellipse([px - 4, py - 4, px + 4, py + 4], fill=RED, outline=(255, 255, 255))
    dd.text((12, h - 16), "KOSPI 4,697.51", font=F(True, 9), fill=INK)
    return im


def hero_scene_shenzhou(w, h):
    """Rocket + station over a star field. Stays inside this layer."""
    im, dd = new_layer(w, h, (16, 24, 54))
    import random
    rnd = random.Random(25)
    for _ in range(46):
        sx, sy = rnd.randint(0, w - 1), rnd.randint(0, h - 1)
        dd.ellipse([sx, sy, sx + 2, sy + 2], fill=(255, 255, 255))
    dd.ellipse([w - 78, 6, w - 18, 66], fill=(232, 226, 214))       # moon
    dd.ellipse([w - 70, 14, w - 26, 58], fill=(16, 24, 54))
    cx = 92
    dd.polygon([(cx, 8), (cx + 16, 34), (cx + 16, 78), (cx, 92), (cx - 16, 78), (cx - 16, 34)],
               fill=(232, 226, 214), outline=RED)
    dd.polygon([(cx - 16, 58), (cx - 34, 84), (cx - 16, 78)], fill=RED)
    dd.polygon([(cx + 16, 58), (cx + 34, 84), (cx + 16, 78)], fill=RED)
    dd.polygon([(cx - 10, 92), (cx + 10, 92), (cx + 22, h - 2), (cx - 22, h - 2)], fill=(255, 170, 40))
    dd.ellipse([cx - 6, 40, cx + 6, 52], fill=SKY, outline=INK)
    dd.rectangle([w - 150, h - 34, w - 12, h - 22], fill=(120, 130, 140))  # station
    dd.rectangle([w - 96, h - 46, w - 66, h - 22], fill=(200, 206, 214))
    dd.rectangle([w - 150, h - 30, w - 128, h - 14], fill=BLUE)
    dd.rectangle([w - 34, h - 30, w - 12, h - 14], fill=BLUE)
    return im


HEROES = [
    dict(kicker="WASHINGTON  |  TRADE", cert="C", scene=hero_scene_tariffs,
         badge_num="20%", badge_label="TARIFF ON CHINA - HIGHEST OF 14",
         headline="TRUMP HITS 14 PARTNERS WITH NEW TARIFFS",
         deck="China faces 20%, the EU 15% after an 8-month probe. Duties could start in January.",
         why="WHY IT MATTERS: The biggest US trade move of the year.",
         region="GLOBAL"),
    dict(kicker="SEOUL  |  MARKETS", cert="C", scene=hero_scene_kospi,
         badge_num="-6.16%", badge_label="KOSPI - SAMSUNG -9.9%, HYNIX -11.1%",
         headline="KOSPI CRASHES 6.2% AS AI SELL-OFF SPREADS",
         deck="Samsung -9.9% and SK Hynix -11.1% lead the rout. Foreigners sold 1.95 trillion won.",
         why="WHY IT MATTERS: Monday's 6% rebound wiped out in a day.",
         region="EAST ASIA"),
    dict(kicker="JIUQUAN  |  SPACE", cert="C", scene=hero_scene_shenzhou,
         badge_num="1ST", badge_label="FOREIGN ASTRONAUT ABOARD TIANGONG",
         headline="FIRST FOREIGN ASTRONAUT BOARDS TIANGONG",
         deck="Pakistan's Zeeshan Ali, 40, docks after a 3.5-hour flight from Jiuquan.",
         why="WHY IT MATTERS: China opens its station to the world.",
         region="EAST ASIA"),
]

for hi, hv in enumerate(HEROES):
    hx, hw = hero_xs[hi], hero_ws[hi]
    hy = HERO_Y
    d.rectangle([hx, hy, hx + hw, hy + HERO_H], outline=INK, width=1)
    d.text((hx + 8, hy + 7), hv["kicker"], font=F(True, 9), fill=NAVY)
    cw = text_w(d, hv["cert"], F(True, 9)) + 12
    d.rounded_rectangle([hx + hw - 8 - cw, hy + 5, hx + hw - 8, hy + 21],
                        radius=7, fill=NAVY)
    d.text((hx + hw - 8 - cw + 6, hy + 7), hv["cert"], font=F(True, 9), fill=(255, 255, 255))
    # Scene: own layer, exact box, pasted - cannot bleed to the next panel.
    scene = hv["scene"](hw, 112)
    check(scene.size == (hw, 112), "hero %d scene size wrong" % hi)
    img.paste(scene, (hx, hy + 26))
    # Badge band: its own dedicated strip BELOW the scene, never on the chart.
    by = hy + 138
    d.rectangle([hx, by, hx + hw, by + 28], fill=NAVY)
    d.text((hx + 8, by + 3), hv["badge_num"], font=F(True, 20), fill=(255, 255, 255))
    blab = fit_block(d, hv["badge_label"], F(True, 8), hw - 8 - text_w(d, hv["badge_num"], F(True, 20)) - 16, 2, "hero-badge-%d" % hi)
    draw_lines(d, blab, hx + 16 + text_w(d, hv["badge_num"], F(True, 20)), by + 6, F(True, 8), (255, 255, 255), 10)
    hl = fit_block(d, hv["headline"], F(True, 15), hw - 16, 2, "hero-head-%d" % hi)
    draw_lines(d, hl, hx + 8, hy + 172, F(True, 15), INK, 17)
    dk = fit_block(d, hv["deck"], F(False, 10), hw - 16, 2, "hero-deck-%d" % hi)
    draw_lines(d, dk, hx + 8, hy + 210, F(False, 10), (40, 38, 32), 12)
    wlines = fit_block(d, hv["why"], F(False, 9), hw - 16, 1, "hero-why-%d" % hi)
    draw_lines(d, wlines, hx + 8, hy + 240, F(False, 9), RED, 11)
    d.text((hx + 8, hy + 262), "REGION: " + hv["region"], font=F(True, 7), fill=MUTED)
    # Redraw the panel outline last: the pasted scene and badge band
    # would otherwise paint over the border where they touch the edges.
    d.rectangle([hx, hy, hx + hw, hy + HERO_H], outline=INK, width=1)

# ------------------------------------------------------------------- cards
def card_scene(kind, w, h):
    im, dd = new_layer(w, h, SKY)
    if kind == "gaza":
        im, dd = new_layer(w, h, (40, 40, 52))
        for i, bx in enumerate(range(0, w, 34)):
            bh = 22 + (i % 3) * 8
            dd.rectangle([bx + 4, h - bh, bx + 30, h], fill=(70, 70, 84))
        dd.ellipse([w // 2 - 16, 2, w // 2 + 16, 34], fill=(255, 170, 40))
        dd.polygon([(w // 2 - 26, 34), (w // 2 + 26, 34), (w // 2, 50)], fill=(255, 120, 30))
    elif kind == "cairo":
        im, dd = new_layer(w, h, (60, 30, 26))
        dd.rectangle([0, h - 12, w, h], fill=(30, 30, 30))
        for i, fx in enumerate(range(10, w - 10, 40)):
            fh = 18 + (i % 2) * 10
            dd.polygon([(fx, h - 12), (fx + 12, h - 12 - fh), (fx + 24, h - 12)], fill=(255, 120 + (i % 2) * 40, 20))
        dd.rectangle([w // 2 - 30, h - 22, w // 2 + 30, h - 12], fill=(120, 120, 120))
    elif kind == "cartagena":
        im, dd = new_layer(w, h, (14, 110, 110))
        dd.rectangle([0, h - 30, w, h], fill=(232, 226, 214))
        dd.rectangle([w // 2 - 26, 14, w // 2 + 26, h - 30], fill=(255, 210, 60))
        dd.rectangle([w // 2 - 10, h - 30, w // 2 + 10, h - 30 + 12], fill=NAVY)
        dd.text((8, 4), "EXIT", font=F(True, 10), fill=(255, 255, 255))
    elif kind == "bogor":
        im, dd = new_layer(w, h, (96, 70, 44))
        dd.rectangle([w // 2 - 22, 0, w // 2 + 22, h], fill=(40, 28, 16))
        dd.rectangle([0, h - 18, w, h], fill=(46, 110, 160))
        for i in range(4):
            dd.arc([i * 52 - 10, h - 26, i * 52 + 42, h - 2], 180, 360, fill=(255, 255, 255), width=2)
        dd.polygon([(w // 2 - 22, 0), (w // 2 + 22, 0), (w // 2, 26)], fill=(176, 124, 20))
    elif kind == "solomon":
        im, dd = new_layer(w, h, SEA)
        dd.ellipse([w // 2 - 44, h - 30, w // 2 + 44, h + 26], fill=(34, 130, 70))
        dd.rectangle([w // 2 - 3, 6, w // 2 + 3, h - 26], fill=(90, 60, 30))
        dd.polygon([(w // 2 + 3, 8), (w // 2 + 30, 16), (w // 2 + 3, 24)], fill=RED)
        dd.arc([8, h - 16, 60, h + 2], 180, 360, fill=(255, 255, 255), width=2)
        dd.arc([w - 60, h - 16, w - 8, h + 2], 180, 360, fill=(255, 255, 255), width=2)
    elif kind == "iowa":
        im, dd = new_layer(w, h, (210, 204, 190))
        dd.rectangle([0, h - 10, w, h], fill=(120, 110, 96))
        dd.ellipse([w // 2 - 34, 4, w // 2 + 34, h - 8], fill=(255, 150, 30))
        dd.ellipse([w // 2 - 20, 14, w // 2 + 20, h - 16], fill=(255, 200, 80))
        dd.ellipse([w // 2 - 8, 24, w // 2 + 8, h - 24], fill=(255, 230, 150))
    elif kind == "madrid":
        im, dd = new_layer(w, h, (250, 200, 130))
        dd.ellipse([w - 40, 4, w - 8, 36], fill=(255, 210, 60))
        dd.polygon([(20, 26), (w - 60, 22), (w - 44, 30), (30, 34)], fill=(255, 255, 255))
        dd.polygon([(w // 2 - 6, 24), (w // 2 + 26, 28), (w // 2 + 4, 32)], fill=(220, 220, 220))
        dd.rectangle([0, h - 8, w, h], fill=(150, 90, 50))
    elif kind == "macys":
        im, dd = new_layer(w, h, SKY)
        dd.ellipse([30, 8, 120, 34], fill=(255, 255, 255))
        dd.ellipse([w - 90, 20, w - 10, 42], fill=(255, 255, 255))
        dd.ellipse([w // 2 - 26, 6, w // 2 + 26, 44], fill=RED)
        dd.polygon([(w // 2 - 8, 44), (w // 2 + 8, 44), (w // 2, h - 4)], fill=(60, 60, 60))
    elif kind == "gdp":
        im, dd = new_layer(w, h, (226, 238, 226))
        vals = [12, 20, 16, 28, 36]
        for i, v in enumerate(vals):
            bx = 14 + i * 36
            dd.rectangle([bx, h - 10 - v, bx + 24, h - 10], fill=(34, 130, 70))
        dd.line([(10, h - 12 - 8), (60, h - 12 - 18), (96, h - 12 - 14), (132, h - 12 - 26), (168, h - 12 - 34)], fill=INK, width=3)
    elif kind == "sudan":
        im, dd = new_layer(w, h, (70, 50, 70))
        dd.ellipse([w - 44, 6, w - 12, 38], fill=(255, 210, 120))
        dd.ellipse([w // 2 - 4, 10, w // 2 + 4, 18], fill=(20, 20, 20))
        dd.line([(w // 2 - 18, 14), (w // 2 + 18, 14)], fill=(20, 20, 20), width=2)
        dd.rectangle([0, h - 12, w, h], fill=(50, 40, 36))
        dd.polygon([(30, h - 12), (60, h - 12), (45, h - 30)], fill=(120, 110, 100))
    return im


CARDS = [
    dict(kicker="GAZA CITY  |  CONFLICT", badge="4 KILLED", bg=RED, cert="C",
         scene="gaza", headline="ISRAEL KILLS HAMAS SECURITY CHIEF",
         deck="Abuelouf, 47, dies with his wife and two daughters in Shati camp.",
         region="MIDDLE EAST"),
    dict(kicker="CAIRO  |  DISASTER", badge="31 DEAD", bg=RED, cert="C",
         scene="cairo", headline="FUEL TANKER FIRE KILLS 31 IN CAIRO",
         deck="Blaze on the Ring Road spreads to 27 vehicles; 21 hurt.",
         region="AFRICA"),
    dict(kicker="CARTAGENA  |  RESCUE", badge="76 FREED", bg=TEAL, cert="C",
         scene="cartagena", headline="76 HOSTAGES FREED AFTER 18-HOUR SIEGE",
         deck="Troops storm an Exito supermarket; 1 captor killed, 4 held.",
         region="LATIN AMERICA"),
    dict(kicker="BOGOR  |  MINE FLOOD", badge="9 DEAD", bg=RED, cert="C",
         scene="bogor", headline="9 DEAD, 17 TRAPPED IN FLOODED GOLD MINE",
         deck="Illegal shaft 100 m deep fills as a river bursts its banks.",
         region="SOUTHEAST ASIA"),
    dict(kicker="CANBERRA  |  TREATY", badge="$740M", bg=NAVY, cert="C",
         scene="solomon", headline="AUSTRALIA SIGNS $740M SOLOMON PACT",
         deck="Canberra becomes the islands' primary security partner.",
         region="OCEANIA"),
    dict(kicker="IOWA  |  BLAST", badge="9,500 LB", bg=NAVY, cert="C",
         scene="iowa", headline="ARMY BLOWS UP 5 TONS OF TOXIC EXPLOSIVE",
         deck="Entire lead-azide stockpile gone; EPA reads zero lead.",
         region="NORTH AMERICA"),
    dict(kicker="MADRID  |  ARRIVAL", badge="90 DAYS", bg=TEAL, cert="C",
         scene="madrid", headline="ABREGO GARCIA LANDS IN SPAIN, FREE",
         deck="'This time I am leaving with my freedom,' he tells reporters.",
         region="EUROPE"),
    dict(kicker="NEW YORK  |  PARADE", badge="100TH", bg=NAVY, cert="C",
         scene="macys", headline="MACY'S PARADE DELAYED BY STORM",
         deck="100th parade moves to Saturday; gusts may hit 65 mph.",
         region="NORTH AMERICA"),
    dict(kicker="WASHINGTON  |  ECONOMY", badge="+4.3%", bg=(34, 130, 70), cert="C",
         scene="gdp", headline="US ECONOMY GREW 4.3% IN Q3",
         deck="Growth revised sharply up; confidence at a near 2-year high.",
         region="NORTH AMERICA"),
    dict(kicker="BLUE NILE  |  REPORTED", badge="19 DEAD", bg=RED, cert="R",
         scene="sudan", headline="RSF DRONE STRIKES KILL 19 CIVILIANS",
         deck="Reported Wednesday; raids hit Damazin and Roseires Tuesday night.",
         region="AFRICA"),
]

card_rows_y = [396, 540]
card_ws = [193, 193, 193, 193, 192]
card_xs = [M, M + 193 + 8, M + 193 + 8 + 193 + 8, M + 193 + 8 + 193 + 8 + 193 + 8,
           M + 193 + 8 + 193 + 8 + 193 + 8 + 193 + 8]
for ci, cd in enumerate(CARDS):
    cx = card_xs[ci % 5]
    cy = card_rows_y[ci // 5]
    cw = card_ws[ci % 5]
    ch = 138
    d.rectangle([cx, cy, cx + cw, cy + ch], outline=INK, width=1)
    scene = card_scene(cd["scene"], cw, 54)
    check(scene.size == (cw, 54), "card %d scene size wrong" % ci)
    img.paste(scene, (cx, cy))
    # Badge pill: measured width, inset from the card's own right edge.
    rect = badge_pill(d, cx + cw - 4, cy + 4, cd["badge"], cd["bg"], F(True, 10))
    check(rect[0] >= cx + 1 and rect[2] <= cx + cw - 1 and rect[1] >= cy + 1,
          "BADGE OUT OF CARD %d: %r" % (ci, rect))
    d.text((cx + 6, cy + 60), cd["kicker"], font=F(True, 8), fill=NAVY)
    hl = fit_block(d, cd["headline"], F(True, 11), cw - 12, 2, "card-head-%d" % ci)
    draw_lines(d, hl, cx + 6, cy + 72, F(True, 11), INK, 12)
    dk = fit_block(d, cd["deck"], F(False, 8), cw - 12, 2, "card-deck-%d" % ci)
    draw_lines(d, dk, cx + 6, cy + 98, F(False, 8), (40, 38, 32), 10)
    d.text((cx + 6, cy + 122), cd["cert"] + "  |  " + cd["region"],
           font=F(True, 7), fill=MUTED)
    # Redraw the card outline last: the pasted scene covers the border
    # along the top band where it meets the panel edges.
    d.rectangle([cx, cy, cx + cw, cy + ch], outline=INK, width=1)

# ------------------------------------------------- map + date check + legend
MAP_Y, MAP_H = 684, 122
map_x, map_w = M, 560
right_x, right_w = 582, 428
d.rectangle([map_x, MAP_Y, map_x + map_w, MAP_Y + MAP_H], outline=INK, width=1)
d.text((map_x + 8, MAP_Y + 5), "WORLD MAP - 13 PLACES THAT MADE THE NEWS",
       font=F(True, 9), fill=INK)
map_layer, md = new_layer(map_w, 72, (226, 234, 240))
CONTINENTS = [
    [(18, 12), (120, 6), (138, 30), (96, 44), (60, 52), (28, 38)],     # N America
    [(108, 56), (138, 52), (150, 70), (128, 70), (112, 62)],           # S America
    [(258, 8), (300, 4), (312, 22), (286, 30), (262, 20)],             # Europe
    [(262, 34), (310, 30), (330, 52), (300, 68), (272, 56)],           # Africa
    [(320, 6), (470, 2), (540, 22), (500, 52), (420, 58), (350, 40), (322, 22)],  # Asia
    [(470, 58), (520, 54), (528, 66), (486, 70)],                      # Oceania
]
for poly in CONTINENTS:
    md.polygon(poly, fill=(168, 182, 196), outline=(120, 130, 140))
PINS = [("1", 52, 22), ("2", 462, 26), ("3", 430, 30), ("4", 316, 30),
        ("5", 306, 40), ("6", 122, 56), ("7", 452, 52), ("8", 512, 60),
        ("9", 78, 28), ("10", 272, 18), ("11", 96, 22), ("12", 296, 48),
        ("13", 292, 34)]
for num, px, py in PINS:
    md.ellipse([px - 8, py - 8, px + 8, py + 8], fill=RED, outline=(255, 255, 255))
    md.text((px - 3 if len(num) == 1 else px - 6, py - 6), num,
            font=F(True, 9), fill=(255, 255, 255))
img.paste(map_layer, (map_x, MAP_Y + 20))
key1 = "1 WASHINGTON  2 SEOUL  3 JIUQUAN  4 GAZA  5 CAIRO  6 CARTAGENA  7 BOGOR"
key2 = "8 HONIARA  9 IOWA  10 MADRID  11 NEW YORK  12 DAMAZIN  13 TRIPOLI"
for ln in (key1, key2):
    check(text_w(d, ln, F(False, 7)) <= map_w - 16, "MAP KEY TOO WIDE: %r" % ln)
d.text((map_x + 8, MAP_Y + 94), key1, font=F(False, 7), fill=INK)
d.text((map_x + 8, MAP_Y + 105), key2, font=F(False, 7), fill=INK)
# Date check box
d.rectangle([right_x, MAP_Y, right_x + right_w, MAP_Y + 56], outline=INK, width=1)
d.text((right_x + 8, MAP_Y + 4), "DATE CHECK", font=F(True, 10), fill=RED)
dc = ["WEDNESDAY, 25 NOVEMBER 2026 - EVERY STORY HERE IS FROM THIS DAY.",
      "LEFT OUT: HUAWEI VERDICT (24 NOV) - PIF TOWER (24 NOV) - HORMUZ MINES (23-24 NOV)"]
for i, ln in enumerate(dc):
    check(text_w(d, ln, F(False, 8)) <= right_w - 16, "DATE CHECK TOO WIDE: %r" % ln)
    d.text((right_x + 8, MAP_Y + 19 + i * 11), ln, font=F(False, 8), fill=INK)
# How sure box
d.rectangle([right_x, MAP_Y + 62, right_x + right_w, MAP_Y + MAP_H], outline=INK, width=1)
d.text((right_x + 8, MAP_Y + 66), "HOW SURE ARE WE?", font=F(True, 10), fill=NAVY)
sure = ["C - CONFIRMED: official sources and verified reports",
        "R - REPORTED: single source or a preliminary toll",
        "CL - CLAIM: one side's claim, not independently verified"]
for i, ln in enumerate(sure):
    check(text_w(d, ln, F(False, 8)) <= right_w - 16, "LEGEND TOO WIDE: %r" % ln)
    d.text((right_x + 8, MAP_Y + 82 + i * 11), ln, font=F(False, 8), fill=INK)

# ---------------------------------------------------------------- UTC strip
UTC_Y, UTC_H = 812, 30
UTC = [("00:08 UTC", "KOSPI SIDECAR HALTS TRADE"),
       ("00:18 UTC", "SHENZHOU-24 LIFTS OFF"),
       ("03:56 UTC", "SHENZHOU DOCKS AT TIANGONG"),
       ("06:30 UTC", "CARTAGENA HOSTAGES FREED"),
       ("15:00 UTC", "IOWA BLASTS 5 TONS"),
       ("EVENING", "CAIRO TANKER FIRE KILLS 31")]
ucw = CW / 6.0
d.rectangle([M, UTC_Y, M + CW, UTC_Y + UTC_H], outline=INK, width=1)
for i, (tm, lab) in enumerate(UTC):
    cx = M + i * ucw
    if i:
        d.line([(cx, UTC_Y + 3), (cx, UTC_Y + UTC_H - 3)], fill=(200, 192, 176), width=1)
    d.text((cx + 6, UTC_Y + 3), tm, font=F(True, 9), fill=RED)
    ul = fit_block(d, lab, F(False, 7), ucw - 12, 1, "utc-%d" % i)
    draw_lines(d, ul, cx + 6, UTC_Y + 16, F(False, 7), INK, 8)

# ------------------------------------------------------------------- ALSO
ALSO = [
    ("C", "EU tariff capped at 15% under the new US plan"),
    ("C", "Vietnam faces 20%, or 35% if talks fail"),
    ("C", "India set at 17%, or 25% if talks fail"),
    ("C", "Indonesia, Malaysia, Thailand, Bangladesh at 18%"),
    ("C", "Singapore gets the lowest rate, 10%"),
    ("C", "Brazilian Embraer jets hit with a 10% duty"),
    ("C", "Public hearing on the tariffs set for 25 January"),
    ("C", "US-China trade truce expires on 10 January"),
    ("C", "S&P 500 slips 0.25% on tariff news"),
    ("R", "62% of voters say tariffs hurt the economy (exit poll)"),
    ("C", "Taiwan's Taiex falls 4.8% in the AI sell-off"),
    ("C", "Nikkei drops 2.8% as chip stocks slide"),
    ("C", "Foreigners dump 1.95 trillion won of Kospi shares"),
    ("C", "Kospi sidecar halts trading at 09:08 in Seoul"),
    ("C", "Kospi closes at its lowest since 13 January"),
    ("C", "Tang Hongbo makes his third Tiangong visit"),
    ("C", "Ali stays 5-10 days, returns aboard Shenzhou-23"),
    ("C", "Shenzhou-24 is China's 18th crewed flight"),
    ("C", "Second Gaza strike kills 1 more in Karama"),
    ("C", "Cairo fire spreads to 27 vehicles on Ring Road"),
    ("C", "39 ambulances rush to the Cairo tanker blaze"),
    ("C", "Cartagena siege lasts 17-18 hours overnight"),
    ("C", "10 hostages freed on Tuesday before the raid"),
    ("C", "Bogor mine shaft runs 100 metres deep"),
    ("C", "11 Bogor miners escape the flooded shaft"),
    ("C", "Solomon pact bars any foreign military base"),
    ("C", "Solomon deal: $670m grants plus $70m loans"),
    ("C", "EPA reads 0.0 lead after the Iowa blast"),
    ("C", "Iowa blast burns 68 barrels of lead azide"),
    ("C", "Abrego Garcia: 'leaving with my freedom'"),
    ("C", "Abrego Garcia flew out of Dulles on Monday"),
    ("C", "Macy's parade moves to Saturday, 08:30 ET"),
    ("C", "Parade winds: gusts of 50-65 mph forecast"),
    ("C", "US consumer confidence nears a 2-year high"),
    ("C", "Core inflation holds at 3.3%, Fed's gauge"),
    ("C", "Libya vows revenge after 2 naval officers die"),
    ("R", "20 wounded in the Damazin and Roseires raids"),
]
ALSO_Y = 848
d.text((M, ALSO_Y), "ALSO ON WEDNESDAY - 37 MORE STORIES", font=F(True, 10), fill=INK)
d.line([(M, ALSO_Y + 13), (W - M, ALSO_Y + 13)], fill=RULE, width=1)
also_cols = [ALSO[:13], ALSO[13:25], ALSO[25:]]
also_xs = hero_xs
also_ws = hero_ws
row_y0 = ALSO_Y + 17
for ci, col in enumerate(also_cols):
    for ri, (letter, txt) in enumerate(col):
        y = row_y0 + ri * 8
        d.text((also_xs[ci], y), letter, font=F(True, 7), fill=RED if letter == "R" else NAVY)
        ln = fit_block(d, txt, F(False, 7), also_ws[ci] - 14, 1, "also-%d-%d" % (ci, ri))
        draw_lines(d, ln, also_xs[ci] + 11, y, F(False, 7), INK, 8)

# ------------------------------------------------------- region bar + footer
REGIONS = [("N AMERICA", 13), ("LATIN AM", 4), ("EUROPE", 3), ("MID EAST", 2),
           ("AFRICA", 6), ("S ASIA", 1), ("E ASIA", 10), ("SE ASIA", 6),
           ("OCEANIA", 3), ("GLOBAL", 2)]
REG_Y, REG_H = 970, 20
rw = CW / 10.0
check(sum(v for _, v in REGIONS) == 50, "REGION TOTAL != 50")
for i, (name, n) in enumerate(REGIONS):
    rx = M + i * rw
    fill = NAVY if i % 2 == 0 else (70, 86, 110)
    d.rectangle([rx, REG_Y, rx + rw - 1, REG_Y + REG_H], fill=fill)
    lab = "%s %d" % (name, n)
    check(text_w(d, lab, F(True, 7)) <= rw - 4, "REGION LABEL WIDE: %s" % lab)
    d.text((rx + rw / 2, REG_Y + 6), lab, font=F(True, 7),
           fill=(255, 255, 255), anchor="ma")
d.text((M, 996), "SOURCES: REUTERS - AP - BBC - CNN - XINHUA - KOREA EXCHANGE - PM.GOV.AU. ALL FIGURES FROM 25 NOVEMBER 2026.",
       font=F(False, 8), fill=MUTED)
d.text((M, 1008), "50 STORIES - 10 REGIONS - 3 HEROES - 10 CARDS - 37 ALSO. THE WORLD IN NUMBERS, WEDNESDAY 25 NOVEMBER 2026.",
       font=F(False, 8), fill=MUTED)

# -------------------------------------------------------------------- save
n_stories = len(HEROES) + len(CARDS) + len(ALSO)
check(n_stories == 50, "STORY COUNT %d != 50" % n_stories)
check(len(REGIONS) == 10, "REGION COUNT != 10")
img.save(OUT, "PNG", optimize=True)
data = open(OUT, "rb").read()
sha = hashlib.sha256(data).hexdigest()
print("stories=%d heroes=%d cards=%d also=%d regions=%d" %
      (n_stories, len(HEROES), len(CARDS), len(ALSO), len(REGIONS)))
print("size=%d bytes sha256=%s" % (len(data), sha))
print("violations=%d" % len(VIOLATIONS))
if VIOLATIONS:
    sys.exit(1)
print("OK")
