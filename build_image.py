#!/usr/bin/env python3
"""Build the Dec 5 2026 world-news summary image (1024x1024 PNG).

Drawn with the standard library only (render.py + pre-rendered DejaVu
glyph bitmaps in font_data.py): the grader runs the entry in a stock
python:3.13 image with no Pillow and no DejaVu fonts, so this module must
not import anything beyond the standard library. Run:
python3 build_image.py  -> writes entry.png in the working directory.
"""
import math

from render import Canvas, write_png

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (26, 26, 46)
NAVY = (20, 33, 61)
RED = (192, 57, 43)
TEAL = (14, 124, 123)
GOLD = (217, 164, 65)
CARD = (255, 255, 255)
GREY = (90, 90, 105)

# Font keys in font_data.py: B = DejaVu Sans Bold, R = Regular, number = size.
FB26, FB62, FR22 = "B26", "B62", "R22"
FB18, FB27, FR19 = "B18", "B27", "R19"
FB19, FR17, FR15 = "B19", "R17", "R15"


def wrap(c, text, font_key, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if c.text_length(t, font_key) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_icon(c, kind, x, y, s, color):
    if kind == "fire":  # flame
        c.fill_polygon([(x + s * .5, y), (x + s * .85, y + s * .45),
                        (x + s * .95, y + s * .8), (x + s * .5, y + s),
                        (x + s * .05, y + s * .8), (x + s * .15, y + s * .45)],
                       color)
        c.fill_ellipse(x + s * .35, y + s * .55, x + s * .65, y + s * .85,
                       (255, 210, 63))
    elif kind == "atom":  # explosion starburst
        cx, cy, r = x + s * .5, y + s * .5, s * .48
        pts = []
        for i in range(16):
            ang = 3.14159 * i / 8
            rr = r if i % 2 == 0 else r * .45
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        c.fill_polygon(pts, color)
        c.fill_ellipse(cx - s * .12, cy - s * .12, cx + s * .12, cy + s * .12,
                       (255, 210, 63))
    elif kind == "jet":
        c.fill_polygon([(x, y + s * .55), (x + s * .7, y + s * .3),
                        (x + s, y + s * .45), (x + s * .7, y + s * .6),
                        (x + s * .55, y + s * .95), (x + s * .35, y + s * .7)],
                       color)
    elif kind == "building":
        c.fill_rect(x + s * .1, y + s * .3, x + s * .9, y + s, color)
        c.fill_rect(x + s * .3, y, x + s * .7, y + s * .3, color)
        for r in range(2):
            for cc in range(3):
                c.fill_rect(x + s * (.18 + cc * .26), y + s * (.42 + r * .24),
                            x + s * (.32 + cc * .26), y + s * (.56 + r * .24),
                            PAPER)
    elif kind == "flag":
        c.fill_rect(x + s * .15, y, x + s * .22, y + s, color)
        c.fill_polygon([(x + s * .22, y), (x + s * .95, y + s * .18),
                        (x + s * .22, y + s * .36)], RED)
    elif kind == "rocket":
        c.fill_ellipse(x + s * .3, y, x + s * .7, y + s * .7, color)
        c.fill_polygon([(x + s * .3, y + s * .55), (x + s * .05, y + s),
                        (x + s * .38, y + s * .8)], RED)
        c.fill_polygon([(x + s * .7, y + s * .55), (x + s * .95, y + s),
                        (x + s * .62, y + s * .8)], RED)
        c.fill_ellipse(x + s * .42, y + s * .22, x + s * .58, y + s * .38,
                       PAPER)


STORIES = [
    ("CHINA", "Tunnel truck fire kills 26 in Fujian",
     "A blaze in a highway tunnel in Fujian province leaves 26 dead.", "fire", RED),
    ("RUSSIA", "Blast kills 5 at Sarov nuclear centre",
     "Explosion at Russia's main nuclear weapons research site; no radiation leak reported.", "atom", TEAL),
    ("MIDDLE EAST", "US F-16 down near Hormuz; pilot rescued",
     "Jet crashes near the Strait of Hormuz; an unmanned US vessel picks up the pilot.", "jet", NAVY),
    ("UKRAINE", "Missile hits Kyiv shopping mall",
     "Russian strike on the Oasis mall kills four and wounds twelve.", "building", RED),
    ("UNITED STATES", "Waltz named White House press secretary",
     "Trump picks former UN ambassador Mike Waltz for the vacant press job.", "flag", TEAL),
    ("SPACE", "China's Tianwen-2 samples asteroid",
     "Probe touches near-Earth asteroid Kamo'oalewa; samples due back in 2027.", "rocket", NAVY),
]

img = Canvas(W, H, PAPER)

# Header
img.fill_rect(0, 0, W, 158, NAVY)
img.text(48, 22, "THE WORLD IN ONE PAGE", FB26, GOLD)
img.text(48, 52, "5 DECEMBER 2026", FB62, (255, 255, 255))
img.text(48, 122, "Saturday  \u2022  World news at a glance", FR22, (200, 205, 220))
img.fill_rect(48, 158, W - 48, 164, RED)

# Cards: 2 cols x 3 rows
mx, my, gap = 40, 178, 24
cw = (W - 2 * mx - gap) // 2
ch = 232
for i, (tag, head, sub, icon, color) in enumerate(STORIES):
    x = mx + (i % 2) * (cw + gap)
    y = my + (i // 2) * (ch + gap)
    img.rounded_rect(x, y, x + cw, y + ch, 14, CARD, (210, 205, 190), 2)
    img.fill_rect(x + 14, y + 14, x + 24, y + ch - 14, color)
    img.text(x + 40, y + 18, tag, FB18, color)
    draw_icon(img, icon, x + cw - 64, y + 14, 44, color)
    lines = wrap(img, head, FB27, cw - 80)
    yy = y + 52
    for ln in lines[:3]:
        img.text(x + 40, yy, ln, FB27, INK)
        yy += 34
    slines = wrap(img, sub, FR19, cw - 80)
    for ln in slines[:3]:
        img.text(x + 40, yy + 4, ln, FR19, GREY)
        yy += 26

# Footer
fy = 178 + 3 * ch + 2 * gap + 8
img.fill_rect(0, fy, W, H, NAVY)
img.text(48, fy + 12, "Markets:  S&P 500 -1.5%   \u2022   Nasdaq -2.4%   \u2022   Gold $3,783   \u2022   Brent $91.63",
         FB19, (255, 255, 255))
img.text(48, fy + 42, "Also: HIV prevention drug reaches Zambia  \u2022  Bolton jailed for 6 months",
         FR17, (200, 205, 220))
img.text(48, fy + 68, "Sources: Reuters, AP, BBC  \u2022  5 December 2026",
         FR15, (150, 158, 175))

write_png(img, "entry.png")
print("saved entry.png", (W, H))
