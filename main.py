#!/usr/bin/env python3
"""Brewed to Perfection: a sleepy owl barista's first latte art.

Deterministic PIL-only illustration. Drawn at 2048x2048 supersample,
downscaled to exactly 1024x1024 PNG. No network, no randomness.
Usage: python3 main.py [output_path]   (default /output/entry.png)
"""
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

S = 2048  # supersample canvas; final is 1024


def font(size, bold=True):
    names = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
    ]
    for n in names:
        if os.path.exists(n):
            return ImageFont.truetype(n, size)
    return ImageFont.load_default()


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vgrad(size, top, bottom):
    """Vertical gradient image."""
    small = Image.new("RGB", (1, 256))
    px = small.load()
    for y in range(256):
        px[0, y] = lerp(top, bottom, y / 255)
    return small.resize(size)


def smooth_closed(pts, samples=14):
    """Catmull-Rom smoothing of a closed polygon."""
    out = []
    n = len(pts)
    for i in range(n):
        p0, p1, p2, p3 = pts[(i - 1) % n], pts[i], pts[(i + 1) % n], pts[(i + 2) % n]
        for j in range(samples):
            t = j / samples
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t
                       + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2
                       + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3)
                for k in (0, 1)))
    return out


def thick_line(d, pts, fill, width):
    d.line(pts, fill=fill, width=width, joint="curve")
    r = width // 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def build():
    img = vgrad((S, S), (247, 214, 160), (222, 160, 102)).convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")

    # ---------- cafe background (soft, low contrast) ----------
    # morning window, left
    d.rounded_rectangle([70, 130, 600, 1080], 260, fill=(255, 238, 190, 255),
                        outline=(146, 96, 58, 255), width=26)
    d.line([335, 150, 335, 1060], fill=(146, 96, 58, 255), width=20)
    d.line([90, 610, 580, 610], fill=(146, 96, 58, 255), width=20)
    # sun glow + soft hills through window
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([90, 170, 470, 550], fill=(255, 214, 110, 160))
    gd.ellipse([-100, 760, 420, 1150], fill=(196, 170, 110, 120))
    gd.ellipse([260, 820, 700, 1180], fill=(176, 152, 96, 110))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(45)))
    d = ImageDraw.Draw(img, "RGBA")

    # bokeh dots
    for (x, y, r, a) in [(700, 240, 46, 60), (1120, 150, 34, 50), (1900, 760, 52, 45),
                         (180, 1240, 40, 40), (1980, 300, 30, 55), (1300, 330, 26, 45)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 240, 205, a))

    # chalkboard, upper right (small)
    d.rounded_rectangle([1470, 140, 1990, 500], 28, fill=(52, 74, 66, 255),
                        outline=(120, 78, 44, 255), width=22)
    d.text((1730, 235), "FIRST", font=font(92), fill=(245, 240, 220, 255), anchor="mm")
    d.text((1730, 345), "SHIFT", font=font(92), fill=(245, 240, 220, 255), anchor="mm")
    d.line([1580, 425, 1880, 425], fill=(245, 240, 220, 180), width=7)
    # tiny chalk cup doodle
    d.rounded_rectangle([1692, 438, 1768, 478], 10, outline=(245, 240, 220, 200), width=6)

    # hanging lamps
    for (x, drop) in [(760, 210), (1180, 150)]:
        d.line([x, 0, x, drop], fill=(90, 58, 34, 255), width=10)
        d.polygon([(x - 105, drop + 105), (x + 105, drop + 105), (x + 42, drop),
                   (x - 42, drop)], fill=(64, 92, 84, 255))
        d.ellipse([x - 34, drop + 92, x + 34, drop + 150], fill=(255, 224, 140, 255))

    # shelf with soft jars, right
    d.rectangle([1520, 880, 2010, 912], fill=(128, 84, 48, 255))
    for (x, w, h, c) in [(1560, 90, 150, (198, 140, 96)), (1690, 74, 118, (170, 120, 84)),
                         (1800, 96, 164, (210, 156, 104)), (1930, 66, 104, (184, 130, 90))]:
        d.rounded_rectangle([x, 880 - h, x + w, 880], 18, fill=c + (210,))

    # ---------- counter ----------
    d.rectangle([0, 1460, S, S], fill=(104, 62, 36, 255))
    d.rectangle([0, 1436, S, 1492], fill=(140, 90, 52, 255))
    for i, y in enumerate(range(1560, 2048, 118)):
        d.line([0, y, S, y + 14], fill=(88, 50, 28, 160), width=8)
    for x in range(120, 2048, 340):
        d.line([x, 1500, x - 60, 2048], fill=(92, 54, 30, 110), width=7)

    # soft shadow under owl/mug area
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([330, 1360, 1960, 1620], fill=(60, 32, 16, 120))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(38)))
    d = ImageDraw.Draw(img, "RGBA")

    # ---------- owl body ----------
    BROWN = (128, 84, 50, 255)
    DARK = (92, 56, 32, 255)
    CREAM = (250, 232, 196, 255)
    # ruffled ear tufts (asymmetric, one flopped)
    d.polygon([(520, 520), (430, 250), (640, 400), (700, 470)], fill=DARK)
    d.polygon([(560, 470), (520, 300), (660, 420)], fill=BROWN)
    d.polygon([(1120, 470), (1300, 300), (1330, 520), (1200, 560)], fill=DARK)  # flopped
    d.polygon([(1150, 480), (1268, 368), (1278, 520)], fill=BROWN)
    # stray ruffled feathers on crown
    for pts in [[(820, 420), (790, 300), (880, 390)], [(930, 410), (960, 290), (1010, 400)],
                [(720, 440), (660, 340), (790, 410)]]:
        d.polygon(pts, fill=DARK)

    # body
    d.ellipse([400, 400, 1280, 1500], fill=BROWN)
    d.ellipse([400, 400, 1280, 1500], outline=DARK, width=14)
    # feather texture strokes on body sides
    for row in range(6):
        for col in range(3):
            x = 470 + col * 62
            y = 980 + row * 78
            d.arc([x, y, x + 76, y + 60], 15, 165, fill=(104, 66, 38, 200), width=9)
            x2 = 1108 + col * 62
            d.arc([x2, y, x2 + 76, y + 60], 15, 165, fill=(104, 66, 38, 200), width=9)
    # belly
    d.ellipse([560, 900, 1120, 1520], fill=CREAM)
    for row in range(4):
        for col in range(4):
            x = 640 + col * 96 + (row % 2) * 44
            y = 1010 + row * 92
            d.arc([x, y, x + 80, y + 58], 15, 165, fill=(226, 198, 150, 255), width=9)

    # face disc (heart-ish cream)
    face = smooth_closed([(840, 500), (1080, 540), (1160, 760), (1020, 1010),
                          (840, 1080), (660, 1010), (520, 760), (600, 540)])
    d.polygon(face, fill=CREAM)
    d.line(face + [face[0]], fill=(214, 180, 128, 255), width=10, joint="curve")

    # cheeks
    d.ellipse([560, 860, 700, 950], fill=(244, 168, 130, 150))
    d.ellipse([990, 860, 1130, 950], fill=(244, 168, 130, 150))

    # --- sleepy eyes: left nearly shut, right half-open, both droopy ---
    def eye(cx, cy, lid_frac, pupil_dx, pupil_dy):
        r = 128
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 252, 244, 255),
                  outline=DARK, width=12)
        d.ellipse([cx - 88, cy - 88, cx + 88, cy + 88], fill=(232, 158, 44, 255))
        px, py = cx + pupil_dx, cy + pupil_dy
        d.ellipse([px - 46, py - 46, px + 46, py + 46], fill=(38, 24, 16, 255))
        d.ellipse([px - 34, py - 40, px - 6, py - 12], fill=(255, 255, 255, 255))
        # droopy upper lid (brown) covering lid_frac of the eye
        lid_y = cy - r + int(2 * r * lid_frac)
        lid = Image.new("RGBA", (S, S), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lid)
        ld.ellipse([cx - r, cy - r, cx + r, cy + r], fill=BROWN)
        ld.rectangle([cx - r - 4, lid_y, cx + r + 4, cy + r + 4], fill=(0, 0, 0, 0))
        # erase below lid line via mask trick: redraw face-cream is wrong, so
        # composite only the lid band using a clipped copy
        mask = Image.new("L", (S, S), 0)
        md = ImageDraw.Draw(mask)
        md.ellipse([cx - r, cy - r, cx + r, cy + r], fill=255)
        md.rectangle([cx - r - 4, lid_y, cx + r + 4, cy + r + 4], fill=0)
        img.paste(Image.new("RGBA", (S, S), BROWN), (0, 0), mask)
        dd = ImageDraw.Draw(img, "RGBA")
        # heavy lid line, sagging curve + lashes
        dd.arc([cx - r, cy - r + int(2 * r * lid_frac) - 46,
                cx + r, cy - r + int(2 * r * lid_frac) + 74],
               8, 172, fill=DARK, width=17)
        for dx in (-78, -30, 24, 74):
            dd.line([cx + dx, lid_y + 26 - abs(dx) // 6,
                     cx + dx - 8, lid_y + 58 - abs(dx) // 6], fill=DARK, width=11)
        return dd

    d = eye(690, 740, 0.72, 18, 52)    # left eye: nearly shut
    d = eye(1000, 740, 0.46, 30, 44)   # right eye: struggling half-open
    # raised-then-sagging brows
    thick_line(d, [(570, 585), (690, 548), (812, 592)], DARK, 26)
    thick_line(d, [(888, 600), (1004, 566), (1118, 606)], DARK, 26)

    # beak: small, slightly open yawn
    d.polygon([(782, 880), (900, 880), (841, 962)], fill=(240, 140, 44, 255),
              outline=(196, 104, 28, 255), width=8)
    d.ellipse([812, 912, 870, 952], fill=(150, 66, 30, 255))

    # Zzz drifting up-left
    for (x, y, s, a) in [(430, 330, 92, 235), (330, 218, 70, 195), (248, 128, 52, 155)]:
        d.text((x, y), "Z", font=font(s), fill=(96, 74, 130, a), anchor="mm")

    # ---------- apron ----------
    APRON = (52, 116, 104, 255)
    APRON_D = (38, 90, 80, 255)
    # neck strap
    thick_line(d, [(706, 1090), (772, 972)], APRON_D, 38)
    thick_line(d, [(974, 1090), (908, 972)], APRON_D, 38)
    # apron body over belly (mug will cover its lower part)
    apron = smooth_closed([(620, 1080), (1060, 1080), (1130, 1420), (1100, 1560),
                           (580, 1560), (550, 1420)])
    d.polygon(apron, fill=APRON)
    d.line(apron + [apron[0]], fill=APRON_D, width=12, joint="curve")
    d.line([(620, 1080), (1060, 1080)], fill=APRON_D, width=14)
    # pocket + coffee-bean emblem
    d.rounded_rectangle([742, 1160, 938, 1310], 26, fill=APRON_D,
                        outline=(240, 226, 190, 255), width=8)
    d.ellipse([800, 1192, 880, 1280], fill=(240, 226, 190, 255))
    d.arc([818, 1198, 862, 1274], 270, 90, fill=APRON_D, width=9)
    # side ties
    thick_line(d, [(566, 1300), (452, 1362)], APRON_D, 30)
    thick_line(d, [(1114, 1300), (1228, 1352)], APRON_D, 30)

    # left wing resting on counter
    wing_l = smooth_closed([(470, 1020), (340, 1180), (330, 1420), (470, 1480),
                            (560, 1300), (540, 1100)])
    d.polygon(wing_l, fill=DARK)
    for i in range(3):
        d.arc([372 + i * 8, 1180 + i * 86, 520, 1300 + i * 86], 300, 80,
              fill=(70, 42, 24, 255), width=10)

    # ---------- right wing reaching to pitcher ----------
    wing_r = smooth_closed([(1160, 1060), (1400, 940), (1560, 900), (1580, 1010),
                            (1380, 1120), (1200, 1200)])
    d.polygon(wing_r, fill=DARK)
    for i in range(3):
        d.arc([1240 + i * 90, 1010 - i * 26, 1400 + i * 90, 1140 - i * 26], 300, 90,
              fill=(70, 42, 24, 255), width=10)

    # ---------- oversized foreground mug ----------
    MUG = (196, 52, 44, 255)
    MUG_D = (150, 34, 32, 255)
    # saucer
    d.ellipse([640, 1880, 1960, 2040], fill=(244, 232, 210, 255),
              outline=(198, 172, 138, 255), width=10)
    d.ellipse([820, 1916, 1780, 2010], fill=(232, 214, 184, 255))
    # handle (right)
    d.arc([1660, 1560, 2030, 1900], 268, 92, fill=MUG_D, width=86)
    d.arc([1660, 1560, 2030, 1900], 268, 92, fill=MUG, width=58)
    # mug body: tapered
    body = smooth_closed([(700, 1480), (1820, 1480), (1760, 1900), (1620, 1980),
                          (900, 1980), (760, 1900)])
    d.polygon(body, fill=MUG)
    d.line(body + [body[0]], fill=MUG_D, width=12, joint="curve")
    # glossy highlight stripe
    hl = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    ImageDraw.Draw(hl).rounded_rectangle([830, 1560, 940, 1920], 55,
                                         fill=(255, 255, 255, 70))
    img.alpha_composite(hl.filter(ImageFilter.GaussianBlur(16)))
    d = ImageDraw.Draw(img, "RGBA")
    # little cream band near base
    d.line([(782, 1886), (1740, 1886)], fill=(250, 232, 196, 220), width=16)

    # latte surface: big ellipse
    d.ellipse([700, 1236, 1820, 1700], fill=MUG_D)
    d.ellipse([742, 1264, 1778, 1672], fill=(122, 72, 38, 255))       # coffee
    d.ellipse([790, 1292, 1730, 1644], fill=(146, 90, 48, 255))       # crema ring
    d.ellipse([850, 1318, 1670, 1618], fill=(128, 76, 40, 255))

    # ---- hilariously crooked heart: huge left lobe, tiny right, tilted ----
    cx, cy, sx, sy, tilt = 1230, 1468, 365, 208, math.radians(-9)
    ctrl = [(-0.02, -0.40), (-0.34, -0.92), (-0.86, -0.88), (-1.04, -0.28),
            (-0.78, 0.34), (-0.28, 0.78), (0.24, 1.04), (0.60, 0.36),
            (0.72, -0.06), (0.52, -0.42), (0.28, -0.48), (0.14, -0.34)]
    pts = []
    for (x, y) in smooth_closed(ctrl, 16):
        rx = x * math.cos(tilt) - y * math.sin(tilt)
        ry = x * math.sin(tilt) + y * math.cos(tilt)
        pts.append((cx + rx * sx, cy + ry * sy))
    d.polygon(pts, fill=(252, 240, 214, 255))
    d.line(pts + [pts[0]], fill=(214, 176, 120, 255), width=9, joint="curve")
    # inner swirl echo, also crooked
    pts2 = [(cx + (x - cx) * 0.55 + 20, cy + (y - cy) * 0.55 + 6) for (x, y) in pts]
    d.line(pts2 + [pts2[0]], fill=(226, 196, 148, 200), width=8, joint="curve")
    # carved notch so the heart dip reads at thumbnail size
    d.polygon([(1172, 1322), (1292, 1322), (1228, 1418)], fill=(140, 84, 44, 255))
    # stray milk blob + drip escaping over the rim, down the mug front
    d.ellipse([1594, 1608, 1654, 1668], fill=(252, 240, 214, 255))
    drip = smooth_closed([(1586, 1648), (1638, 1648), (1632, 1740), (1618, 1806),
                          (1596, 1806), (1588, 1736)])
    d.polygon(drip, fill=(252, 240, 214, 255))
    d.ellipse([1592, 1792, 1626, 1838], fill=(252, 240, 214, 255))

    # (steam omitted: it collided with the apron at thumbnail size)

    # ---------- milk pitcher, tilted, held by right wing ----------
    # stream first (behind pitcher lip, lands on latte near heart's tiny lobe)
    stream = [(1496, 1018), (1506, 1140), (1492, 1270), (1478, 1386), (1470, 1448)]
    thick_line(d, stream, (255, 250, 238, 255), 30)
    thick_line(d, [(x - 6, y) for (x, y) in stream], (255, 255, 255, 255), 12)
    d.ellipse([1418, 1430, 1526, 1478], fill=(252, 240, 214, 255))  # splash pool
    for (x, y, r) in [(1406, 1418, 15), (1540, 1426, 12), (1478, 1396, 10)]:
        d.ellipse([x - r, y - r, x + r, y + r], fill=(252, 240, 214, 255))

    # pitcher body (stainless, tilted toward mug)
    pitcher = smooth_closed([(1408, 872), (1668, 800), (1736, 1010), (1620, 1150),
                             (1440, 1120), (1388, 990)])
    d.polygon(pitcher, fill=(196, 204, 212, 255))
    d.line(pitcher + [pitcher[0]], fill=(128, 138, 148, 255), width=11, joint="curve")
    # spout lip pointing down-left toward stream
    d.polygon([(1408, 872), (1468, 958), (1506, 1030), (1436, 1010), (1396, 940)],
              fill=(176, 186, 196, 255), outline=(128, 138, 148, 255), width=8)
    # milk surface inside pitcher mouth
    d.ellipse([1428, 812, 1660, 902], fill=(255, 250, 238, 255),
              outline=(128, 138, 148, 255), width=9)
    # handle
    d.arc([1600, 830, 1846, 1090], 282, 84, fill=(128, 138, 148, 255), width=34)
    # sheen
    thick_line(d, [(1470, 940), (1496, 1086)], (255, 255, 255, 170), 34)

    # coffee beans scattered on counter
    for (x, y, a) in [(300, 1760, 0.5), (420, 1880, -0.4), (1900, 1700, 0.9),
                      (180, 1620, 0.2), (560, 1960, 1.2)]:
        bean = Image.new("RGBA", (150, 150), (0, 0, 0, 0))
        bd = ImageDraw.Draw(bean)
        bd.ellipse([25, 40, 125, 110], fill=(92, 52, 30, 255))
        bd.arc([55, 44, 95, 106], 270, 90, fill=(60, 32, 18, 255), width=8)
        bean = bean.rotate(math.degrees(a), expand=False, resample=Image.BICUBIC)
        img.alpha_composite(bean, (x - 75, y - 75))
    d = ImageDraw.Draw(img, "RGBA")

    # warm vignette
    vig = Image.new("L", (S, S), 0)
    ImageDraw.Draw(vig).ellipse([-420, -420, S + 420, S + 420], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(320))
    dark = Image.new("RGBA", (S, S), (70, 38, 18, 255))
    img = Image.composite(img, Image.blend(img, dark, 0.42), vig)

    return img.convert("RGB").resize((1024, 1024), Image.LANCZOS)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    build().save(out, "PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()
