#!/usr/bin/env python3
"""NOODLEORBIT - a corgi astronaut slurping ramen in zero gravity.

Drawn entirely with Pillow primitives: no external assets, no network.
Writes one 1024x1024 PNG to /output/entry.png (fallback ./entry.png).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = 2                      # supersample factor, downscaled at the end
W = 1024


def X(v):
    return v * S


def box(x0, y0, x1, y1):
    return [X(x0), X(y0), X(x1), X(y1)]


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ):
        if os.path.exists(path):
            return ImageFont.truetype(path, int(size * S))
    try:
        return ImageFont.load_default(size=int(size * S))
    except TypeError:
        return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def bezier(p0, p1, p2, p3, n=60):
    pts = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        x = u**3 * p0[0] + 3 * u * u * t * p1[0] + 3 * u * t * t * p2[0] + t**3 * p3[0]
        y = u**3 * p0[1] + 3 * u * u * t * p1[1] + 3 * u * t * t * p2[1] + t**3 * p3[1]
        pts.append((X(x), X(y)))
    return pts


def thick_line(d, pts, fill, width):
    d.line(pts, fill=fill, width=int(X(width)), joint="curve")
    r = X(width) / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def circle(d, cx, cy, r, **kw):
    d.ellipse(box(cx - r, cy - r, cx + r, cy + r), **kw)


def ellipse(d, cx, cy, rx, ry, **kw):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry), **kw)


def sparkle(d, cx, cy, r, fill=(255, 240, 180)):
    pts = []
    for i in range(8):
        ang = i * math.pi / 4
        rad = r if i % 2 == 0 else r * 0.32
        pts.append((X(cx + rad * math.cos(ang)), X(cy + rad * math.sin(ang))))
    d.polygon(pts, fill=fill)


def main():
    rng = random.Random(20261223)
    img = Image.new("RGB", (W * S, W * S), (16, 22, 48))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- cabin wall: vertical gradient + panels ---------------------------
    top, bottom = (38, 52, 96), (13, 18, 44)
    for y in range(W):
        d.line([(0, X(y)), (X(W), X(y))], fill=lerp(top, bottom, y / W), width=S)
    for x in (86, 938):
        d.rounded_rectangle(box(x, 60, x + 14, 964), radius=X(7), fill=(70, 92, 140))
    for y in (120, 880):
        for x in range(140, 900, 95):
            circle(d, x, y, 6, fill=(120, 150, 200))
    # warm cabin glow, top-left
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    circle(gd, 240, 170, 420, fill=(255, 190, 110, 46))
    img.paste(Image.alpha_composite(img.convert("RGBA"), glow.filter(ImageFilter.GaussianBlur(90 * S))).convert("RGB"), (0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- big round window with Earth --------------------------------------
    wx, wy, wr = 716, 336, 292
    circle(d, wx, wy, wr + 34, fill=(196, 208, 226))            # rim
    circle(d, wx, wy, wr + 34, outline=(90, 108, 140), width=int(X(6)))
    circle(d, wx, wy, wr + 12, fill=(255, 150, 64))             # orange gasket
    # space inside, clipped to the window
    space = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(space)
    for y in range(wy - wr, wy + wr):
        t = (y - (wy - wr)) / (2 * wr)
        sd.line([(X(wx - wr), X(y)), (X(wx + wr), X(y))],
                fill=lerp((10, 18, 58), (30, 70, 140), t) + (255,), width=S)
    for _ in range(150):                                        # stars
        a, rr = rng.uniform(0, 6.283), wr * math.sqrt(rng.random()) * 0.98
        sx, sy = wx + rr * math.cos(a), wy + rr * math.sin(a)
        circle(sd, sx, sy, rng.uniform(1.2, 3.4), fill=(255, 255, 255, rng.randint(140, 255)))
    for sx, sy, sr in ((560, 180, 13), (880, 150, 10), (640, 520, 9)):
        sparkle(sd, sx, sy, sr, fill=(255, 244, 190, 255))
    # Earth, lower-right of the window
    ex, ey, er = 836, 566, 228
    circle(sd, ex, ey, er + 16, fill=(110, 190, 255, 90))       # atmosphere
    circle(sd, ex, ey, er, fill=(46, 128, 220, 255))
    for cx, cy, rx, ry in ((760, 470, 86, 52), (880, 430, 70, 44), (700, 580, 62, 40),
                           (930, 600, 80, 50), (820, 660, 96, 46)):   # continents
        ellipse(sd, cx, cy, rx, ry, fill=(74, 184, 110, 255))
        ellipse(sd, cx - rx * 0.3, cy - ry * 0.25, rx * 0.55, ry * 0.6, fill=(112, 208, 128, 255))
    for cx, cy, rx in ((735, 515, 52), (905, 505, 44), (805, 625, 58), (700, 445, 36), (875, 585, 40)):
        ellipse(sd, cx, cy, rx, rx * 0.30, fill=(255, 255, 255, 215))  # clouds
        ellipse(sd, cx + rx * 0.5, cy + 8, rx * 0.6, rx * 0.22, fill=(255, 255, 255, 180))
    ellipse(sd, ex - 110, ey - 130, 62, 30, fill=(255, 255, 255, 70))   # sheen
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse(box(wx - wr, wy - wr, wx + wr, wy + wr), fill=255)
    img.paste(space, (0, 0), mask)
    d = ImageDraw.Draw(img, "RGBA")
    for i in range(12):                                         # rim bolts
        a = i * math.pi / 6 + 0.26
        circle(d, wx + (wr + 23) * math.cos(a), wy + (wr + 23) * math.sin(a), 8,
               fill=(110, 128, 160), outline=(70, 86, 116), width=int(X(2)))

    # floating cabin props: tether, blinking panel light, drifting screw
    thick_line(d, bezier((120, 760), (220, 700), (180, 860), (300, 820)), (150, 170, 210), 7)
    d.rounded_rectangle(box(96, 300, 196, 392), radius=X(16), fill=(52, 70, 116),
                        outline=(130, 158, 205), width=int(X(4)))
    for i, c in enumerate(((255, 90, 90), (255, 200, 80), (110, 230, 150))):
        circle(d, 126 + i * 34, 332, 11, fill=c)
    d.rounded_rectangle(box(116, 356, 176, 374), radius=X(8), fill=(140, 220, 255))

    # ---- corgi body in a tiny spacesuit (floating, tilted) ----------------
    # backpack
    d.rounded_rectangle(box(150, 540, 268, 760), radius=X(42), fill=(214, 224, 238),
                        outline=(120, 138, 170), width=int(X(5)))
    d.rounded_rectangle(box(178, 576, 240, 640), radius=X(14), fill=(255, 150, 64))
    circle(d, 209, 692, 20, fill=(90, 190, 240), outline=(120, 138, 170), width=int(X(4)))
    # torso: chubby suit
    ellipse(d, 392, 676, 168, 156, fill=(246, 248, 252), outline=(150, 166, 196), width=int(X(6)))
    ellipse(d, 392, 716, 118, 104, fill=(255, 255, 255))        # belly
    d.arc(box(392 - 168, 676 - 156, 392 + 168, 676 + 156), 18, 162,
          fill=(255, 150, 64), width=int(X(16)))                # orange suit stripe
    # chest control pack
    d.rounded_rectangle(box(330, 596, 456, 676), radius=X(20), fill=(70, 92, 140),
                        outline=(40, 56, 92), width=int(X(4)))
    for i, c in enumerate(((255, 90, 90), (255, 200, 80), (110, 230, 150), (120, 200, 255))):
        circle(d, 356 + i * 28, 624, 10, fill=c)
    d.rounded_rectangle(box(348, 644, 438, 662), radius=X(8), fill=(170, 235, 255))
    # mission patch
    circle(d, 500, 606, 30, fill=(255, 196, 64), outline=(200, 120, 30), width=int(X(4)))
    sparkle(d, 500, 606, 17, fill=(255, 255, 255))
    # stubby legs kicking, orange boots
    for (lx, ly, ang) in ((300, 838, -18), (492, 852, 22)):
        leg = Image.new("RGBA", (int(X(150)), int(X(190))), (0, 0, 0, 0))
        ld = ImageDraw.Draw(leg)
        ld.rounded_rectangle(box(38, 0, 112, 118), radius=X(34), fill=(246, 248, 252),
                             outline=(150, 166, 196), width=int(X(5)))
        ld.rounded_rectangle(box(24, 104, 126, 162), radius=X(26), fill=(255, 140, 56),
                             outline=(196, 96, 28), width=int(X(5)))
        ld.rounded_rectangle(box(24, 140, 126, 162), radius=X(11), fill=(120, 70, 40))
        leg = leg.rotate(ang, resample=Image.BICUBIC, expand=True)
        img.paste(leg, (int(X(lx)) - leg.width // 2, int(X(ly)) - leg.height // 2), leg)
    d = ImageDraw.Draw(img, "RGBA")
    # fluffy tail nub peeking out
    circle(d, 238, 742, 44, fill=(255, 244, 226), outline=(214, 180, 140), width=int(X(4)))

    # left arm waving hello
    thick_line(d, bezier((262, 626), (176, 600), (150, 520), (176, 452)), (246, 248, 252), 62)
    thick_line(d, bezier((262, 626), (176, 600), (150, 520), (176, 452)), (150, 166, 196), 66)
    thick_line(d, bezier((262, 626), (176, 600), (150, 520), (176, 452)), (246, 248, 252), 54)
    circle(d, 178, 440, 40, fill=(255, 170, 84), outline=(196, 116, 44), width=int(X(4)))  # paw
    for dx in (-20, 0, 20):
        circle(d, 178 + dx, 408, 13, fill=(255, 170, 84), outline=(196, 116, 44), width=int(X(3)))
    ellipse(d, 178, 448, 17, 13, fill=(255, 214, 170))          # paw pad

    # ---- head inside the helmet bubble ------------------------------------
    hx, hy = 384, 362
    # ears first (they poke up inside the bubble)
    for sgn in (-1, 1):
        exx = hx + sgn * 108
        d.polygon([(X(exx - 62), X(hy - 66)), (X(exx + sgn * 26), X(hy - 196)),
                   (X(exx + 66), X(hy - 52))], fill=(240, 150, 64))
        d.polygon([(X(exx - 34), X(hy - 78)), (X(exx + sgn * 18), X(hy - 164)),
                   (X(exx + 40), X(hy - 70))], fill=(255, 178, 168))
    ellipse(d, hx, hy, 168, 150, fill=(248, 166, 76))           # head
    ellipse(d, hx, hy + 66, 128, 92, fill=(255, 246, 232))      # white muzzle blaze
    ellipse(d, hx, hy - 104, 26, 48, fill=(255, 246, 232))      # forehead blaze
    for sgn in (-1, 1):                                         # cheeks / blush
        ellipse(d, hx + sgn * 118, hy + 52, 34, 22, fill=(255, 150, 140, 170))
    # eyes: big, sparkling, glancing right toward the noodles
    for sgn in (-1, 1):
        exx = hx + sgn * 72
        ellipse(d, exx, hy - 18, 27, 34, fill=(52, 34, 28))
        circle(d, exx + 11, hy - 32, 10, fill=(255, 255, 255))
        circle(d, exx - 7, hy - 2, 5, fill=(255, 255, 255))
        d.arc(box(exx - 34, hy - 88, exx + 34, hy - 34), 200, 335,
              fill=(150, 84, 36), width=int(X(9)))              # raised brow
    ellipse(d, hx + 6, hy + 34, 30, 21, fill=(64, 40, 36))      # nose
    ellipse(d, hx - 4, hy + 27, 11, 6, fill=(255, 255, 255, 200))
    # open slurping mouth with tongue
    d.pieslice(box(hx - 56, hy + 44, hx + 76, hy + 152), 8, 172, fill=(122, 44, 48))
    ellipse(d, hx + 10, hy + 112, 36, 20, fill=(255, 130, 150))
    d.arc(box(hx - 56, hy + 44, hx + 76, hy + 152), 8, 172, fill=(150, 84, 36), width=int(X(7)))
    # helmet bubble: glass, rim, collar, highlight
    circle(d, hx, hy - 8, 216, fill=(170, 220, 255, 44))
    circle(d, hx, hy - 8, 216, outline=(225, 236, 248), width=int(X(13)))
    circle(d, hx, hy - 8, 216, outline=(120, 140, 175), width=int(X(3)))
    d.arc(box(hx - 178, hy - 196, hx + 60, hy + 40), 128, 218,
          fill=(255, 255, 255, 235), width=int(X(17)))          # glass shine
    circle(d, hx - 148, hy - 128, 13, fill=(255, 255, 255, 220))
    d.rounded_rectangle(box(hx - 118, hy + 176, hx + 118, hy + 222), radius=X(22),
                        fill=(255, 150, 64), outline=(196, 96, 28), width=int(X(5)))  # collar
    circle(d, hx - 196, hy + 96, 17, fill=(255, 200, 80), outline=(160, 110, 30), width=int(X(4)))

    # ---- ramen cup, floating ----------------------------------------------
    cx, cy = 736, 706
    # chopstick arm reaching from the suit to the cup
    thick_line(d, bezier((520, 656), (596, 612), (622, 640), (646, 618)), (150, 166, 196), 66)
    thick_line(d, bezier((520, 656), (596, 612), (622, 640), (646, 618)), (246, 248, 252), 54)
    # cup body
    d.polygon([(X(cx - 118), X(cy - 58)), (X(cx + 118), X(cy - 58)),
               (X(cx + 88), X(cy + 128)), (X(cx - 88), X(cy + 128))],
              fill=(255, 244, 222), outline=(190, 70, 50))
    d.polygon([(X(cx - 118), X(cy - 58)), (X(cx + 118), X(cy - 58)),
               (X(cx + 110), X(cy - 6)), (X(cx - 110), X(cy - 6))], fill=(226, 64, 52))
    d.polygon([(X(cx - 98), X(cy + 74)), (X(cx + 98), X(cy + 74)),
               (X(cx + 88), X(cy + 128)), (X(cx - 88), X(cy + 128))], fill=(255, 176, 64))
    for sgn in (-1, 1):                                         # cup outline strokes
        thick_line(d, [(X(cx + sgn * 118), X(cy - 58)), (X(cx + sgn * 88), X(cy + 128))],
                   (170, 60, 44), 6)
    thick_line(d, [(X(cx - 88), X(cy + 128)), (X(cx + 88), X(cy + 128))], (170, 60, 44), 6)
    # label
    d.rounded_rectangle(box(cx - 78, cy + 2, cx + 78, cy + 66), radius=X(14),
                        fill=(255, 255, 255), outline=(226, 64, 52), width=int(X(4)))
    d.text((X(cx), X(cy + 34)), "RAMEN", font=font(40), fill=(214, 48, 40), anchor="mm")
    sparkle(d, cx - 58, cy - 32, 12, fill=(255, 240, 170))
    sparkle(d, cx + 60, cy - 32, 12, fill=(255, 240, 170))
    # noodle mound + toppings on top
    ellipse(d, cx, cy - 62, 118, 34, fill=(255, 214, 110), outline=(210, 150, 50), width=int(X(5)))
    for i in range(7):
        yy = cy - 84 + i * 8
        pts = [(X(cx - 96 + j * 24), X(yy + 7 * math.sin(j * 1.7 + i))) for j in range(9)]
        thick_line(d, pts, (255, 190, 74) if i % 2 else (255, 226, 140), 7)
    ellipse(d, cx - 58, cy - 84, 30, 22, fill=(255, 255, 255), outline=(220, 190, 150), width=int(X(3)))
    circle(d, cx - 58, cy - 86, 13, fill=(255, 176, 48))        # egg yolk
    circle(d, cx + 66, cy - 80, 20, fill=(255, 255, 255), outline=(230, 160, 170), width=int(X(3)))
    d.arc(box(cx + 54, cy - 92, cx + 78, cy - 68), 0, 300, fill=(240, 110, 150), width=int(X(6)))
    for dx, dy in ((-6, -96), (26, -88), (-96, -70), (96, -66)):   # spring onion
        circle(d, cx + dx, cy + dy, 7, fill=(92, 196, 96))

    # ---- the famous zero-g noodle: cup -> loop -> mouth --------------------
    mouth = (hx + 58, hy + 104)
    strand = (bezier((cx - 30, cy - 84), (668, 560), (700, 470), (612, 486))
              + bezier((612, 486), (528, 502), (560, 580), (624, 556))[1:]
              + bezier((624, 556), (676, 536), (640, 452), (548, 448))[1:]
              + bezier((548, 448), (486, 446), (472, 462), mouth)[1:])
    thick_line(d, strand, (214, 148, 44), 17)
    thick_line(d, strand, (255, 206, 96), 11)
    # a second, thinner strand swinging below
    strand2 = (bezier((cx - 66, cy - 76), (600, 620), (540, 560), (520, 500))
               + bezier((520, 500), (506, 458), (470, 452), (mouth[0] - 8, mouth[1] + 8))[1:])
    thick_line(d, strand2, (255, 220, 130), 7)
    # chopsticks from paw into the noodles
    paw = (646, 618)
    for tip in ((cx - 36, cy - 80), (cx + 6, cy - 94)):
        thick_line(d, [(X(paw[0] - 96), X(paw[1] - 84)), (X(tip[0]), X(tip[1]))], (110, 64, 30), 15)
        thick_line(d, [(X(paw[0] - 96), X(paw[1] - 84)), (X(tip[0]), X(tip[1]))], (205, 146, 82), 8)
    circle(d, paw[0], paw[1], 38, fill=(255, 170, 84), outline=(196, 116, 44), width=int(X(4)))
    for dx in (-18, 2, 20):
        circle(d, paw[0] + dx, paw[1] - 30, 12, fill=(255, 170, 84),
               outline=(196, 116, 44), width=int(X(3)))
    ellipse(d, paw[0], paw[1] + 8, 16, 12, fill=(255, 214, 170))

    # ---- zero-g comedy props: droplets, escaped toppings -------------------
    for (dx, dy, r) in ((560, 372, 15), (616, 408, 10), (512, 540, 12), (884, 742, 14),
                        (918, 668, 9), (300, 238, 10), (652, 792, 11), (452, 884, 9)):
        circle(d, dx, dy, r, fill=(150, 216, 255, 190), outline=(220, 245, 255), width=int(X(3)))
        circle(d, dx - r * 0.35, dy - r * 0.35, r * 0.32, fill=(255, 255, 255, 235))
    # escaped egg half drifting away, yolk first
    ellipse(d, 896, 852, 44, 32, fill=(255, 255, 255), outline=(220, 190, 150), width=int(X(4)))
    circle(d, 896, 850, 19, fill=(255, 176, 48))
    circle(d, 889, 843, 6, fill=(255, 230, 170))
    for (dx, dy) in ((848, 806), (940, 790), (806, 888), (566, 300)):
        circle(d, dx, dy, 8, fill=(92, 196, 96), outline=(56, 150, 64), width=int(X(2)))
    # motion arcs around the floating corgi
    for (ax, ay, r, a0, a1) in ((392, 600, 300, 96, 140), (736, 706, 168, 200, 248),
                                (384, 362, 252, 150, 196)):
        d.arc(box(ax - r, ay - r, ax + r, ay + r), a0, a1, fill=(170, 205, 255, 190), width=int(X(7)))
    for sx, sy, sr in ((128, 150, 16), (936, 120, 14), (120, 910, 13), (958, 936, 15)):
        sparkle(d, sx, sy, sr)

    # caption plate, like a mission name tag
    d.rounded_rectangle(box(212, 918, 812, 986), radius=X(34), fill=(255, 196, 64),
                        outline=(170, 104, 24), width=int(X(5)))
    d.text((X(512), X(953)), "ZERO-G LUNCH BREAK!", font=font(40),
           fill=(96, 48, 16), anchor="mm")

    out = img.resize((W, W), Image.LANCZOS)
    dest = "/output/entry.png" if os.path.isdir("/output") else "entry.png"
    out.save(dest, "PNG", optimize=True)
    print(f"wrote {dest}: {out.size[0]}x{out.size[1]}, {os.path.getsize(dest)} bytes")


if __name__ == "__main__":
    main()
