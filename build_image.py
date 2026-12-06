#!/usr/bin/env python3
"""Build the Dec 5 2026 world-news summary image (1024x1024 PNG).

Drawn with Pillow only: flat newspaper-style infographic, no external assets,
no network. Run: python3 build_image.py  -> writes entry.png next to this file.
"""
import math
import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)
INK = (26, 26, 46)
NAVY = (20, 33, 61)
RED = (192, 57, 43)
TEAL = (14, 124, 123)
GOLD = (217, 164, 65)
CARD = (255, 255, 255)
GREY = (90, 90, 105)

FB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_icon(d, kind, x, y, s, color):
    if kind == "fire":  # flame
        d.polygon([(x + s * .5, y), (x + s * .85, y + s * .45), (x + s * .95, y + s * .8),
                   (x + s * .5, y + s), (x + s * .05, y + s * .8), (x + s * .15, y + s * .45)],
                  fill=color)
        d.ellipse([x + s * .35, y + s * .55, x + s * .65, y + s * .85], fill=(255, 210, 63))
    elif kind == "atom":  # explosion starburst
        cx, cy, r = x + s * .5, y + s * .5, s * .48
        pts = []
        for i in range(16):
            ang = 3.14159 * i / 8
            rr = r if i % 2 == 0 else r * .45
            pts.append((cx + rr * math.cos(ang),
                        cy + rr * math.sin(ang)))
        d.polygon(pts, fill=color)
        d.ellipse([cx - s * .12, cy - s * .12, cx + s * .12, cy + s * .12], fill=(255, 210, 63))
    elif kind == "jet":
        d.polygon([(x, y + s * .55), (x + s * .7, y + s * .3), (x + s, y + s * .45),
                   (x + s * .7, y + s * .6), (x + s * .55, y + s * .95), (x + s * .35, y + s * .7)],
                  fill=color)
    elif kind == "building":
        d.rectangle([x + s * .1, y + s * .3, x + s * .9, y + s], fill=color)
        d.rectangle([x + s * .3, y, x + s * .7, y + s * .3], fill=color)
        for r in range(2):
            for c in range(3):
                d.rectangle([x + s * (.18 + c * .26), y + s * (.42 + r * .24),
                             x + s * (.32 + c * .26), y + s * (.56 + r * .24)], fill=PAPER)
    elif kind == "flag":
        d.rectangle([x + s * .15, y, x + s * .22, y + s], fill=color)
        d.polygon([(x + s * .22, y), (x + s * .95, y + s * .18), (x + s * .22, y + s * .36)], fill=RED)
    elif kind == "rocket":
        d.ellipse([x + s * .3, y, x + s * .7, y + s * .7], fill=color)
        d.polygon([(x + s * .3, y + s * .55), (x + s * .05, y + s), (x + s * .38, y + s * .8)], fill=RED)
        d.polygon([(x + s * .7, y + s * .55), (x + s * .95, y + s), (x + s * .62, y + s * .8)], fill=RED)
        d.ellipse([x + s * .42, y + s * .22, x + s * .58, y + s * .38], fill=PAPER)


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

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

# Header
d.rectangle([0, 0, W, 158], fill=NAVY)
d.text((48, 22), "THE WORLD IN ONE PAGE", font=font(FB, 26), fill=GOLD)
d.text((48, 52), "5 DECEMBER 2026", font=font(FB, 62), fill=(255, 255, 255))
d.text((48, 122), "Saturday  •  World news at a glance", font=font(FR, 22), fill=(200, 205, 220))
d.line([48, 158, W - 48, 158], fill=RED, width=6)

# Cards: 2 cols x 3 rows
mx, my, gap = 40, 178, 24
cw = (W - 2 * mx - gap) // 2
ch = 232
for i, (tag, head, sub, icon, color) in enumerate(STORIES):
    x = mx + (i % 2) * (cw + gap)
    y = my + (i // 2) * (ch + gap)
    d.rounded_rectangle([x, y, x + cw, y + ch], radius=14, fill=CARD, outline=(210, 205, 190), width=2)
    d.rectangle([x + 14, y + 14, x + 24, y + ch - 14], fill=color)
    d.text((x + 40, y + 18), tag, font=font(FB, 18), fill=color)
    draw_icon(d, icon, x + cw - 64, y + 14, 44, color)
    lines = wrap(d, head, font(FB, 27), cw - 80)
    yy = y + 52
    for ln in lines[:3]:
        d.text((x + 40, yy), ln, font=font(FB, 27), fill=INK)
        yy += 34
    slines = wrap(d, sub, font(FR, 19), cw - 80)
    for ln in slines[:3]:
        d.text((x + 40, yy + 4), ln, font=font(FR, 19), fill=GREY)
        yy += 26

# Footer
fy = 178 + 3 * ch + 2 * gap + 8
d.rectangle([0, fy, W, H], fill=NAVY)
d.text((48, fy + 12), "Markets:  S&P 500 -1.5%   •   Nasdaq -2.4%   •   Gold $3,783   •   Brent $91.63",
       font=font(FB, 19), fill=(255, 255, 255))
d.text((48, fy + 42), "Also: HIV prevention drug reaches Zambia  •  Bolton jailed for 6 months",
       font=font(FR, 17), fill=(200, 205, 220))
d.text((48, fy + 68), "Sources: Reuters, AP, BBC  •  5 December 2026",
       font=font(FR, 15), fill=(150, 158, 175))

img.save("entry.png", optimize=True)
print("saved entry.png", img.size)
