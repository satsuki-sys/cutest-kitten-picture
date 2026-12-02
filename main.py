#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown -- deterministic kitten picture generator.

Draws one endearing ginger kitten peeking out of a teal teacup, using
Pillow only (stdlib + Pillow, no network, no external assets). Renders at
2x supersampling (2048) and downscales to 1024x1024, writing
/output/entry.png. Fully deterministic: no randomness, no time, no I/O
outside the repo.
"""

import math
import os

from PIL import Image, ImageDraw, ImageFilter

S = 2048          # supersampled canvas size
OUT = 1024        # final size
PATH = "/output/entry.png"

# ---------------------------------------------------------------- palette
CREAM_TOP = (255, 243, 214)
PEACH_BOT = (247, 201, 160)
WOOD_TOP = (198, 146, 92)
WOOD_BOT = (168, 116, 64)
FUR = (245, 178, 105)
FUR_DARK = (214, 138, 70)
CREAM = (255, 240, 214)
PINK = (244, 160, 175)
PINK_SOFT = (246, 178, 190)
TEAL = (126, 190, 178)
TEAL_DARK = (88, 150, 140)
TEAL_LIGHT = (162, 211, 198)
RIM_PALE = (233, 245, 241)
TEA = (74, 52, 36)
AMBER = (198, 122, 32)
PUPIL = (40, 26, 18)
BROWN_LINE = (122, 84, 52)
ORANGE = (244, 164, 80)
ORANGE_LIGHT = (250, 196, 120)
CHOCO = (92, 62, 40)


def vertical_gradient(size, top, bottom):
    """Smooth vertical gradient built from a 1x256 strip."""
    strip = Image.new("RGB", (1, 256))
    px = strip.load()
    for y in range(256):
        t = y / 255.0
        px[0, y] = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
    return strip.resize((size, size), Image.BICUBIC)


def main():
    img = vertical_gradient(S, CREAM_TOP, PEACH_BOT).convert("RGBA")

    # ---------------------------------------------------------- sun glow
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-500, -500, 1150, 1150), fill=(255, 240, 190, 110))
    glow = glow.filter(ImageFilter.GaussianBlur(260))
    img.alpha_composite(glow)

    # ------------------------------------------------- diagonal window light
    rays = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    rd.polygon([(120, 0), (520, 0), (1250, S), (850, S)], fill=(255, 255, 255, 26))
    rd.polygon([(700, 0), (950, 0), (1680, S), (1430, S)], fill=(255, 255, 255, 20))
    rd.polygon([(1350, 0), (1500, 0), (2048, S), (1900, S)], fill=(255, 255, 255, 16))
    rays = rays.filter(ImageFilter.GaussianBlur(90))
    img.alpha_composite(rays)

    # ------------------------------------------------------------ table band
    table = vertical_gradient(S, WOOD_TOP, WOOD_BOT).convert("RGBA")
    table_mask = Image.new("L", (S, S), 0)
    td = ImageDraw.Draw(table_mask)
    td.rectangle((0, 1640, S, S), fill=255)
    img.paste(table, (0, 0), table_mask)
    td = ImageDraw.Draw(img)
    td.line((0, 1820, S, 1820), fill=(150, 100, 55, 255), width=6)
    td.line((0, 1970, S, 1970), fill=(150, 100, 55, 255), width=6)

    # soft shadow under the saucer on the table
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse((430, 1760, 1618, 1930), fill=(90, 55, 25, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(40))
    img.alpha_composite(shadow)

    # ------------------------------------------------------- saucer (first)
    d = ImageDraw.Draw(img)
    d.ellipse((384, 1645, 1664, 1875), fill=TEAL_LIGHT + (255,))
    d.ellipse((384, 1645, 1664, 1875), outline=TEAL_DARK + (255,), width=8)
    # shallow inner dish line
    d.ellipse((520, 1670, 1528, 1850), outline=(255, 255, 255, 90), width=6)
    # shadow the cup casts onto the saucer
    cup_shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cup_shadow)
    cd.ellipse((760, 1660, 1288, 1780), fill=(70, 120, 112, 110))
    cup_shadow = cup_shadow.filter(ImageFilter.GaussianBlur(18))
    img.alpha_composite(cup_shadow)

    # ------------------------------------------------- handle (behind cup)
    d = ImageDraw.Draw(img)
    d.ellipse((1390, 1300, 1700, 1570), outline=TEAL_DARK + (255,), width=58)
    d.ellipse((1390, 1300, 1700, 1570), outline=TEAL + (255,), width=34)

    # ------------------------------------------------- cup body (narrower)
    d = ImageDraw.Draw(img)
    d.polygon(
        [(648, 1252), (1400, 1252), (1352, 1500), (1290, 1692),
         (1200, 1722), (848, 1722), (758, 1692), (696, 1500)],
        fill=TEAL + (255,),
    )
    # thin darker seam where the cup meets the saucer, so they read apart
    d.line((758, 1692, 848, 1722, 1200, 1722, 1290, 1692),
           fill=TEAL_DARK + (255,), width=12, joint="curve")
    # pale rim band and dark tea surface
    d.ellipse((648, 1178, 1400, 1322), fill=RIM_PALE + (255,))
    d.ellipse((706, 1198, 1342, 1302), fill=TEA + (255,))

    # ------------------------------------------------------------- steam
    steam = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    std = ImageDraw.Draw(steam)
    for base_x, phase in ((470, 0.0), (1578, 1.7)):
        pts = []
        for i in range(61):
            t = i / 60.0
            y = 470 + t * 460
            x = base_x + 42 * math.sin(t * math.pi * 2.2 + phase)
            pts.append((x, y))
        std.line(pts, fill=(255, 255, 255, 150), width=13, joint="curve")
    steam = steam.filter(ImageFilter.GaussianBlur(7))
    img.alpha_composite(steam)

    # ----------------------------------------------------------- kitten ears
    d = ImageDraw.Draw(img)
    # left ear (outer, then pink inner)
    d.polygon([(556, 640), (636, 316), (902, 572)], fill=FUR + (255,))
    d.polygon([(618, 586), (658, 402), (832, 544)], fill=PINK + (255,))
    # right ear
    d.polygon([(1492, 640), (1412, 316), (1146, 572)], fill=FUR + (255,))
    d.polygon([(1430, 586), (1390, 402), (1216, 544)], fill=PINK + (255,))

    # ------------------------------------------- head: scalloped fluffy edge
    d = ImageDraw.Draw(img)
    cx, cy, r = 1024, 862, 428
    for i in range(30):
        a = 2 * math.pi * i / 30
        bx = cx + int(408 * math.cos(a))
        by = cy + int(408 * math.sin(a))
        d.ellipse((bx - 62, by - 62, bx + 62, by + 62), fill=FUR + (255,))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=FUR + (255,))

    # forehead tabby stripes (three little cap arcs)
    d = ImageDraw.Draw(img)
    for sx in (884, 1024, 1164):
        d.arc((sx - 44, 556, sx + 44, 664), start=200, end=340,
              fill=FUR_DARK + (255,), width=13)
    # short darker fur strokes on the cheeks only: kept well clear of the
    # eyes so they read as fur texture, never as eyebrows
    for x0, y0, x1, y1 in (
        (700, 940, 742, 982), (692, 1004, 736, 1036), (706, 1072, 748, 1100),
        (1348, 940, 1306, 982), (1356, 1004, 1312, 1036), (1342, 1072, 1300, 1100),
    ):
        d.line((x0, y0, x1, y1), fill=FUR_DARK + (255,), width=10)

    # ------------------------------------------------------------ eyes (big)
    d = ImageDraw.Draw(img)
    for ex in (845, 1203):
        ey = 828
        d.ellipse((ex - 116, ey - 116, ex + 116, ey + 116), fill=(255, 255, 255, 255))
        d.ellipse((ex - 84, ey - 84, ex + 84, ey + 84), fill=AMBER + (255,))
        d.ellipse((ex - 47, ey - 47, ex + 47, ey + 47), fill=PUPIL + (255,))
        d.ellipse((ex - 58, ey - 62, ex - 2, ey - 6), fill=(255, 255, 255, 255))
        d.ellipse((ex + 26, ey + 30, ex + 54, ey + 58), fill=(255, 255, 255, 255))

    # --------------------------------------------------- muzzle, nose, mouth
    d = ImageDraw.Draw(img)
    d.ellipse((809, 927, 1239, 1163), fill=CREAM + (255,))
    d.polygon([(990, 982), (1058, 982), (1024, 1036)], fill=(240, 130, 150, 255))
    d.line((1024, 1036, 1024, 1058), fill=BROWN_LINE + (255,), width=9)
    d.arc((958, 1032, 1024, 1094), start=0, end=180, fill=BROWN_LINE + (255,), width=10)
    d.arc((1024, 1032, 1090, 1094), start=0, end=180, fill=BROWN_LINE + (255,), width=10)

    # blush cheeks (soft, on a translucent layer)
    blush = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bd = ImageDraw.Draw(blush)
    bd.ellipse((738, 1006, 872, 1092), fill=PINK_SOFT + (170,))
    bd.ellipse((1176, 1006, 1310, 1092), fill=PINK_SOFT + (170,))
    img.alpha_composite(blush)

    # ------------------------------------------- whiskers (muzzle edge, down)
    d = ImageDraw.Draw(img)
    for x0, y0, x1, y1 in (
        (838, 1002, 566, 1014), (836, 1052, 568, 1092), (846, 1098, 602, 1172),
        (1210, 1002, 1482, 1014), (1212, 1052, 1480, 1092), (1202, 1098, 1446, 1172),
    ):
        d.line((x0, y0, x1, y1), fill=(255, 255, 255, 235), width=7)

    # --------------------------------- fluffy chest spilling over the cup rim
    d = ImageDraw.Draw(img)
    for bx, by, br in ((812, 1300, 74), (936, 1336, 80), (1064, 1336, 80),
                       (1188, 1300, 74), (1024, 1352, 84)):
        d.ellipse((bx - br, by - br, bx + br, by + br), fill=FUR + (255,))
    d.ellipse((776, 1236, 1272, 1384), fill=FUR + (255,))

    # ------------------------------------------- paw draped over the rim
    d = ImageDraw.Draw(img)
    d.ellipse((1236, 1228, 1476, 1372), fill=CREAM + (255,))
    for tx in (1292, 1356, 1420):
        d.ellipse((tx - 24, 1318, tx + 24, 1366), fill=PINK + (255,))

    # ----------------------------------------------------------- butterfly
    d = ImageDraw.Draw(img)
    bx, by = 1700, 380
    d.ellipse((bx - 64, by - 84, bx - 10, by - 18), fill=ORANGE + (255,))
    d.ellipse((bx + 10, by - 84, bx + 64, by - 18), fill=ORANGE + (255,))
    d.ellipse((bx - 54, by - 12, bx - 8, by + 42), fill=ORANGE_LIGHT + (255,))
    d.ellipse((bx + 8, by - 12, bx + 54, by + 42), fill=ORANGE_LIGHT + (255,))
    d.ellipse((bx - 11, by - 78, bx + 11, by + 48), fill=CHOCO + (255,))
    d.line((bx - 4, by - 76, bx - 30, by - 122), fill=CHOCO + (255,), width=6)
    d.line((bx + 4, by - 76, bx + 30, by - 122), fill=CHOCO + (255,), width=6)

    # ------------------------------------------------------------- vignette
    mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse((-320, -320, S + 320, S + 320), fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(420))
    inv = mask.point(lambda p: int((255 - p) * 0.26))
    dark = Image.new("RGBA", (S, S), (60, 35, 15, 255))
    img.paste(dark, (0, 0), inv)

    # -------------------------------------------------- downscale and write
    out = img.convert("RGB").resize((OUT, OUT), Image.LANCZOS)
    os.makedirs(os.path.dirname(PATH), exist_ok=True)
    out.save(PATH, format="PNG", optimize=True)
    size = os.path.getsize(PATH)
    print("wrote %s (%dx%d, %d bytes)" % (PATH, OUT, OUT, size))


if __name__ == "__main__":
    main()
