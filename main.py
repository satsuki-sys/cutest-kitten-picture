#!/usr/bin/env python3
"""Cutest Kitten Picture Showdown — entry generator (v2).

One endearing ginger kitten peeking out of a teacup in warm window light.
Pure Pillow, no external assets, fully deterministic. Writes /output/entry.png
(1024x1024, PNG, under 1 MiB).

v2 fixes over v1: softer light rays (blurred layer), bigger ears set wider,
whiskers that start at the muzzle and never cross the eyes, a clear cat-mouth
smile above the chest fur, steam curls flanking the head, a better-attached
cup handle, and a larger butterfly with antennae.
"""
import math
import os
from PIL import Image, ImageDraw, ImageFilter

S = 2  # supersample factor; draw at 2048, downscale to 1024
W = H = 1024 * S
OUT = "/output/entry.png"


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(d, box, top, bottom):
    x0, y0, x1, y1 = box
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0)
        d.line([(x0, y), (x1, y)], fill=lerp(top, bottom, t))


def soft_circle(img, cx, cy, r, color, blur):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (255,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer)


def main():
    img = Image.new("RGBA", (W, H), (255, 244, 224, 255))
    d = ImageDraw.Draw(img)

    # --- warm background: cream -> peach, sun glow upper left ---
    vgrad(d, (0, 0, W, H), (255, 246, 228), (255, 212, 176))
    soft_circle(img, int(W * 0.22), int(H * 0.16), int(W * 0.42),
                (255, 236, 180), int(W * 0.10))
    d = ImageDraw.Draw(img)

    # --- soft window-light rays (blurred so edges never band) ---
    rays = Image.new("RGBA", img.size, (0, 0, 0, 0))
    dr = ImageDraw.Draw(rays)
    for i, alpha in enumerate((26, 18, 14)):
        x0 = int(W * (0.04 + i * 0.07))
        dr.polygon([(x0, 0), (x0 + int(W * 0.11), 0),
                    (x0 + int(W * 0.36), H), (x0 + int(W * 0.19), H)],
                   fill=(255, 250, 225, alpha))
    rays = rays.filter(ImageFilter.GaussianBlur(int(W * 0.02)))
    img.alpha_composite(rays)
    d = ImageDraw.Draw(img)

    # --- table ---
    d.rectangle([0, int(H * 0.80), W, H], fill=(212, 162, 108, 255))
    d.rectangle([0, int(H * 0.80), W, int(H * 0.80) + 6 * S],
                fill=(188, 136, 86, 255))
    d.ellipse([int(W * 0.10), int(H * 0.815), int(W * 0.90), int(H * 0.86)],
              fill=(230, 188, 136, 255))

    # --- saucer ---
    cx, cy = W // 2, int(H * 0.86)
    d.ellipse([cx - int(W * 0.34), cy - int(H * 0.035),
               cx + int(W * 0.34), cy + int(H * 0.035)],
              fill=(120, 156, 146, 255))
    d.ellipse([cx - int(W * 0.34), cy - int(H * 0.035),
               cx + int(W * 0.34), cy + int(H * 0.012)],
              fill=(146, 184, 172, 255))

    # --- teacup body ---
    cup_top = int(H * 0.60)
    cup_bot = int(H * 0.88)
    cup_l = cx - int(W * 0.25)
    cup_r = cx + int(W * 0.25)
    # handle (right side, overlapping the cup body so it reads attached)
    d.ellipse([cup_r - int(W * 0.055), int(H * 0.665),
               cup_r + int(W * 0.105), int(H * 0.805)],
              outline=(110, 146, 136, 255), width=18 * S)
    d.pieslice([cup_l, cup_top - int(H * 0.06), cup_r, cup_top + int(H * 0.06)],
               180, 360, fill=(146, 184, 172, 255))
    d.polygon([(cup_l, cup_top), (cup_r, cup_top),
               (cup_r - int(W * 0.045), cup_bot),
               (cup_l + int(W * 0.045), cup_bot)],
              fill=(146, 184, 172, 255))
    d.pieslice([cup_l + int(W * 0.045), cup_bot - int(H * 0.05),
                cup_r - int(W * 0.045), cup_bot + int(H * 0.02)],
               0, 180, fill=(146, 184, 172, 255))
    # rim, tea surface, stripe
    d.ellipse([cup_l, cup_top - int(H * 0.028), cup_r, cup_top + int(H * 0.028)],
              fill=(214, 232, 226, 255))
    d.ellipse([cup_l + int(W * 0.012), cup_top - int(H * 0.016),
               cup_r - int(W * 0.012), cup_top + int(H * 0.016)],
              fill=(96, 84, 66, 255))
    d.rectangle([cup_l + int(W * 0.01), int(H * 0.70),
                 cup_r - int(W * 0.01), int(H * 0.715)],
                fill=(232, 214, 190, 255))

    # --- kitten head ---
    hx, hy = cx, int(H * 0.465)
    hr = int(W * 0.225)
    fur = (244, 178, 110, 255)
    fur_dark = (226, 148, 82, 255)
    cream = (255, 240, 214, 255)

    # ears: bigger, set wider and higher so the tips stay clear of the fur
    for sgn in (-1, 1):
        ex = hx + sgn * int(W * 0.175)
        ey = hy - int(H * 0.185)
        d.polygon([(ex - sgn * int(W * 0.085), ey + int(H * 0.075)),
                   (ex + sgn * int(W * 0.035), ey - int(H * 0.105)),
                   (ex + sgn * int(W * 0.105), ey + int(H * 0.055))],
                  fill=fur)
        d.polygon([(ex - sgn * int(W * 0.048), ey + int(H * 0.045)),
                   (ex + sgn * int(W * 0.022), ey - int(H * 0.062)),
                   (ex + sgn * int(W * 0.062), ey + int(H * 0.035))],
                  fill=(244, 158, 158, 255))

    # fluffy head outline: scallop circles, then the face disc
    for ang in range(0, 360, 12):
        a = math.radians(ang)
        tx = hx + int(math.cos(a) * hr * 0.97)
        ty = hy + int(math.sin(a) * hr * 0.97)
        d.ellipse([tx - int(hr * 0.16), ty - int(hr * 0.16),
                   tx + int(hr * 0.16), ty + int(hr * 0.16)], fill=fur)
    d.ellipse([hx - hr, hy - hr, hx + hr, hy + hr], fill=fur)

    # forehead tabby stripes
    for dx, wdt in ((-70, 26), (0, 30), (70, 26)):
        x = hx + dx * S
        d.arc([x - wdt * S, hy - int(H * 0.205), x + wdt * S, hy - int(H * 0.105)],
              200, 340, fill=fur_dark, width=9 * S)

    # cream muzzle / cheeks
    d.ellipse([hx - int(W * 0.115), hy + int(H * 0.015),
               hx + int(W * 0.115), hy + int(H * 0.115)], fill=cream)
    # blush
    for sgn in (-1, 1):
        bx = hx + sgn * int(W * 0.135)
        d.ellipse([bx - int(W * 0.028), hy + int(H * 0.055),
                   bx + int(W * 0.028), hy + int(H * 0.095)],
                  fill=(250, 170, 160, 140))

    # --- eyes: big, warm amber, highlights ---
    for sgn in (-1, 1):
        ex = hx + sgn * int(W * 0.088)
        ey = hy - int(H * 0.02)
        erx, ery = int(W * 0.052), int(H * 0.058)
        d.ellipse([ex - erx, ey - ery, ex + erx, ey + ery],
                  fill=(255, 255, 255, 255))
        ir = int(W * 0.040)
        d.ellipse([ex - ir, ey - ir, ex + ir, ey + ir], fill=(214, 132, 44, 255))
        pr = int(W * 0.021)
        d.ellipse([ex - pr, ey - pr - int(H * 0.004),
                   ex + pr, ey + pr - int(H * 0.004)], fill=(40, 26, 18, 255))
        d.ellipse([ex - int(W * 0.024), ey - int(H * 0.032),
                   ex - int(W * 0.004), ey - int(H * 0.012)],
                  fill=(255, 255, 255, 255))
        d.ellipse([ex + int(W * 0.010), ey + int(H * 0.018),
                   ex + int(W * 0.022), ey + int(H * 0.030)],
                  fill=(255, 255, 255, 220))
        d.arc([ex - erx, ey - ery, ex + erx, ey + ery], 195, 345,
              fill=(120, 70, 40, 255), width=6 * S)

    # --- nose + mouth: small pink nose, clear cat smile ---
    nx, ny = hx, hy + int(H * 0.05)
    d.polygon([(nx - int(W * 0.022), ny - int(H * 0.006)),
               (nx + int(W * 0.022), ny - int(H * 0.006)),
               (nx, ny + int(H * 0.020))], fill=(232, 120, 120, 255))
    d.line([(nx, ny + int(H * 0.020)), (nx, ny + int(H * 0.030))],
           fill=(150, 90, 60, 255), width=5 * S)
    d.arc([nx - int(W * 0.032), ny + int(H * 0.022),
           nx, ny + int(H * 0.058)], 0, 180, fill=(150, 90, 60, 255), width=5 * S)
    d.arc([nx, ny + int(H * 0.022),
           nx + int(W * 0.032), ny + int(H * 0.058)], 0, 180,
          fill=(150, 90, 60, 255), width=5 * S)

    # --- whiskers: from the muzzle edge, angled gently down, never near eyes ---
    for sgn in (-1, 1):
        for dy, tilt in ((0.045, 0.015), (0.07, 0.05)):
            y0 = hy + int(H * dy)
            x0 = hx + sgn * int(W * 0.105)
            x1 = hx + sgn * int(W * 0.225)
            y1 = y0 + int(H * tilt)
            d.line([(x0, y0), (x1, y1)], fill=(255, 255, 255, 210), width=4 * S)

    # --- chest fur spilling over the cup rim (kept below the mouth) ---
    for fx in (-0.16, -0.08, 0.0, 0.08, 0.16):
        fx0 = hx + int(W * fx)
        fy0 = int(H * 0.615)
        r = int(W * 0.045)
        d.ellipse([fx0 - r, fy0 - int(r * 0.5), fx0 + r, fy0 + int(r * 0.9)],
                  fill=fur)
    d.ellipse([hx - int(W * 0.16), int(H * 0.59),
               hx + int(W * 0.16), int(H * 0.685)], fill=fur)

    # --- one paw draped over the rim (right side) ---
    px, py = hx + int(W * 0.185), int(H * 0.63)
    d.ellipse([px - int(W * 0.048), py - int(H * 0.030),
               px + int(W * 0.048), py + int(H * 0.030)], fill=cream)
    for tx in (-0.028, 0.0, 0.028):
        d.ellipse([px + int(W * tx) - int(W * 0.011), py + int(H * 0.012),
                   px + int(W * tx) + int(W * 0.011), py + int(H * 0.030)],
                  fill=(244, 158, 158, 255))

    # --- steam curls flanking the head (drawn after the head, subtle) ---
    for sx, phase in ((hx - int(W * 0.27), 0.0), (hx + int(W * 0.27), 1.2)):
        pts = []
        for i in range(41):
            t = i / 40.0
            x = sx + int(math.sin(t * 5.0 + phase) * W * 0.014 * (1 - t * 0.4))
            y = int(H * 0.58) - int(t * H * 0.15)
            pts.append((x, y))
        d.line(pts, fill=(255, 255, 255, 120), width=7 * S, joint="curve")

    # --- butterfly, top right, with antennae ---
    bx, by = int(W * 0.82), int(H * 0.185)
    for sgn in (-1, 1):
        x0, x1 = bx + sgn * int(W * 0.014), bx + sgn * int(W * 0.052)
        x0, x1 = min(x0, x1), max(x0, x1)
        d.ellipse([x0, by - int(H * 0.028), x1, by + int(H * 0.004)],
                  fill=(255, 170, 90, 255))
        y0, y1 = bx + sgn * int(W * 0.010), bx + sgn * int(W * 0.038)
        y0, y1 = min(y0, y1), max(y0, y1)
        d.ellipse([y0, by + int(H * 0.008), y1, by + int(H * 0.034)],
                  fill=(255, 200, 120, 255))
    d.ellipse([bx - int(W * 0.007), by - int(H * 0.030),
               bx + int(W * 0.007), by + int(H * 0.036)], fill=(90, 60, 40, 255))
    for sgn in (-1, 1):
        d.line([(bx + sgn * int(W * 0.004), by - int(H * 0.030)),
                (bx + sgn * int(W * 0.016), by - int(H * 0.048))],
               fill=(90, 60, 40, 255), width=3 * S)

    # --- vignette ---
    vig = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(vig)
    dv.ellipse([-int(W * 0.18), -int(H * 0.18), int(W * 1.18), int(H * 1.18)],
               fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(int(W * 0.12)))
    dark = Image.new("RGBA", (W, H), (120, 70, 40, 255))
    img = Image.composite(img, dark, vig)
    img = img.convert("RGB").resize((1024, 1024), Image.LANCZOS)

    os.makedirs("/output", exist_ok=True)
    img.save(OUT, "PNG", optimize=True)
    print("wrote", OUT, img.size)


if __name__ == "__main__":
    main()
