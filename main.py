#!/usr/bin/env python3
"""The world's worst alarm clock vs. an impossibly sleepy cat.

Draws one original cartoon PNG programmatically with Pillow: an
exhausted little alarm clock ringing its bells, shouting through a
megaphone and waving coffee at a huge orange cat that is sleeping
straight through all of it. No text or captions in the picture.

Writes /output/entry.png by default (mode 0644); use --output to
choose another path. Requires Pillow; everything else is stdlib.
"""

import argparse
import math
import os
import sys

from PIL import Image, ImageDraw

# Canvas is designed at 1600x1200 and drawn at 2x, then downscaled
# with LANCZOS for smooth, polished edges.
W, H, SS = 1600, 1200, 2

INK = (29, 33, 56)          # outlines
WALL_TOP = (34, 40, 76)
WALL_BOT = (62, 70, 116)
FLOOR = (96, 70, 52)
FLOOR_DARK = (80, 57, 42)
CREAM = (255, 244, 214)
RED = (232, 84, 84)
RED_DARK = (196, 58, 66)
ORANGE = (245, 160, 76)
ORANGE_DARK = (222, 122, 48)
ORANGE_LIGHT = (255, 196, 128)
PINK = (244, 150, 160)
TEAL = (72, 168, 168)
TEAL_DARK = (52, 134, 140)
PURPLE = (122, 102, 178)
YELLOW = (252, 205, 92)
SKY = (168, 205, 245)


def s(v):
    return v * SS


def box(x0, y0, x1, y1):
    return [s(x0), s(y0), s(x1), s(y1)]


def ellipse(d, cx, cy, rx, ry, fill, outline=INK, width=5):
    d.ellipse(box(cx - rx, cy - ry, cx + rx, cy + ry),
              fill=fill, outline=outline, width=s(width) if outline else 1)


def circle(d, cx, cy, r, fill, outline=INK, width=5):
    ellipse(d, cx, cy, r, r, fill, outline, width)


def line(d, pts, fill=INK, width=6):
    d.line([(s(x), s(y)) for x, y in pts], fill=fill, width=s(width),
           joint="curve")
    for x, y in (pts[0], pts[-1]):  # round caps
        r = width / 2
        d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)


def poly(d, pts, fill, outline=INK, width=5):
    d.polygon([(s(x), s(y)) for x, y in pts], fill=fill)
    if outline:
        line(d, list(pts) + [pts[0]], fill=outline, width=width)


def arc(d, cx, cy, rx, ry, start, end, fill=INK, width=6):
    d.arc(box(cx - rx, cy - ry, cx + rx, cy + ry), start, end,
          fill=fill, width=s(width))


def rotated_ellipse(img, cx, cy, rx, ry, angle, fill, outline=INK, width=5):
    layer = Image.new("RGBA", (s(rx * 2 + 24), s(ry * 2 + 24)), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.ellipse(box(12, 12, rx * 2 + 12, ry * 2 + 12), fill=fill + (255,),
               outline=outline + (255,), width=s(width))
    layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
    img.paste(layer, (int(s(cx) - layer.width / 2),
                      int(s(cy) - layer.height / 2)), layer)


def star(d, cx, cy, r, fill=YELLOW):
    pts = []
    for i in range(8):
        ang = math.pi / 4 * i - math.pi / 2
        rad = r if i % 2 == 0 else r * 0.38
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    d.polygon([(s(x), s(y)) for x, y in pts], fill=fill)


def zzz(d, cx, cy, size, fill=SKY):
    """A floating sleep-Z drawn as a thick polyline shape."""
    w, h = size * 0.72, size
    pts = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
           (cx - w / 2, cy + h / 2), (cx + w / 2, cy + h / 2)]
    line(d, pts, fill=fill, width=max(5, size // 6))


def draw_background(img, d):
    # Wall gradient.
    for y in range(H):
        t = y / H
        color = tuple(int(WALL_TOP[i] + (WALL_BOT[i] - WALL_TOP[i]) * t)
                      for i in range(3))
        d.line([(0, s(y)), (s(W), s(y))], fill=color)
    # Floor with planks.
    d.rectangle(box(0, 940, W, H), fill=FLOOR)
    line(d, [(0, 940), (W, 940)], fill=INK, width=5)
    for x in range(120, W, 240):
        line(d, [(x, 952), (x - 60, H)], fill=FLOOR_DARK, width=4)
    line(d, [(0, 1055), (W, 1055)], fill=FLOOR_DARK, width=4)
    # Window with moon and stars, top-left.
    d.rounded_rectangle(box(84, 84, 404, 424), radius=s(26),
                        fill=(24, 30, 64), outline=INK, width=s(7))
    circle(d, 316, 176, 46, YELLOW, outline=None)
    circle(d, 292, 162, 42, (24, 30, 64), outline=None)  # crescent bite
    for x, y, r in [(150, 150, 13), (210, 250, 10), (140, 330, 11),
                    (330, 320, 12), (255, 130, 8)]:
        star(d, x, y, r)
    line(d, [(244, 84), (244, 424)], fill=INK, width=6)
    line(d, [(84, 254), (404, 254)], fill=INK, width=6)
    # Curtains.
    poly(d, [(84, 84), (158, 84), (140, 300), (168, 424), (84, 424)],
         PURPLE, width=5)
    poly(d, [(404, 84), (330, 84), (348, 300), (320, 424), (404, 424)],
         PURPLE, width=5)
    # A few sleepy sparkles in the room.
    for x, y, r in [(560, 180, 12), (700, 110, 9), (1470, 160, 12),
                    (1330, 90, 9)]:
        star(d, x, y, r, fill=(210, 220, 250))
    # Pale moonlight spilling from the window across the floor,
    # pooling toward the cat so the eye lands on the sleeper.
    poly(d, [(120, 424), (372, 424), (760, 1010), (300, 1010)],
         (190, 210, 250, 34), outline=None)
    ellipse(d, 560, 1006, 300, 52, (220, 230, 255, 30), outline=None)
    # Rug: concentric rings under the cat.
    ellipse(d, 1140, 1012, 470, 128, PURPLE, width=6)
    ellipse(d, 1140, 1012, 392, 100, TEAL, outline=None)
    ellipse(d, 1140, 1012, 312, 74, (140, 122, 196), outline=None)
    # Soft shadow under the clock.
    ellipse(d, 405, 1032, 210, 34, (20, 16, 34, 120), outline=None)


def draw_cat(img, d):
    # Big curled body.
    ellipse(d, 1175, 745, 345, 248, ORANGE, width=7)
    ellipse(d, 1080, 630, 200, 120, (255, 214, 160, 42), outline=None)
    # Back stripes.
    for cx, cy in [(1240, 545), (1345, 575), (1425, 645)]:
        arc(d, cx, cy, 58, 34, 200, 335, fill=ORANGE_DARK, width=15)
    # Blanket draped over the lower body: an ellipse clipped to the
    # body silhouette, so its top edge curves like real fabric.
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse(box(1175 - 345, 745 - 248,
                                     1175 + 345, 745 + 248), fill=255)
    blanket = Image.new("RGBA", img.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(blanket)
    bd.ellipse(box(1175 - 380, 962 - 172, 1175 + 380, 962 + 172),
               fill=TEAL + (255,))
    bd.arc(box(1175 - 380, 962 - 172, 1175 + 380, 962 + 172),
           180, 360, fill=TEAL_DARK + (255,), width=s(15))
    for x, y in [(1085, 905), (1235, 935), (1385, 900), (1310, 845),
                 (1150, 855), (1450, 825)]:
        bd.ellipse(box(x - 15, y - 15, x + 15, y + 15),
                   fill=(190, 232, 228, 255))
    img.paste(blanket, (0, 0), Image.composite(
        blanket.split()[3], Image.new("L", img.size, 0), mask))
    arc(d, 1175, 962, 380, 172, 218, 322, fill=INK, width=5)
    ellipse(d, 1175, 745, 345, 248, (0, 0, 0, 0), width=7)
    # Tail curling around the front of the blanket, striped.
    arc(d, 1175, 862, 348, 116, 20, 160, fill=ORANGE, width=46)
    arc(d, 1175, 862, 348, 116, 20, 160, fill=INK, width=5)
    arc(d, 1175, 862, 324, 92, 20, 160, fill=INK, width=5)
    for ang in (55, 85, 115, 145):
        x = 1175 + 348 * math.cos(math.radians(ang))
        y = 862 + 116 * math.sin(math.radians(ang))
        ellipse(d, x, y, 7, 13, ORANGE_DARK, outline=None)
    # Ears (behind head), one flopped with effort of ignoring.
    poly(d, [(838, 585), (862, 462), (952, 540)], ORANGE, width=6)
    poly(d, [(862, 555), (876, 492), (922, 536)], PINK, outline=None)
    poly(d, [(1052, 545), (1148, 470), (1152, 600)], ORANGE, width=6)
    poly(d, [(1078, 548), (1124, 502), (1126, 572)], PINK, outline=None)
    # Head resting toward the clock, utterly unbothered.
    circle(d, 965, 665, 172, ORANGE, width=7)
    ellipse(d, 905, 590, 100, 62, (255, 214, 160, 80), outline=None)
    for cx in (905, 965, 1025):  # forehead stripes
        line(d, [(cx, 512), (cx, 552)], fill=ORANGE_DARK, width=13)
    # Closed, blissful eyes; tiny nose; contented mouth.
    arc(d, 888, 655, 40, 30, 15, 165, fill=INK, width=9)
    arc(d, 1042, 655, 40, 30, 15, 165, fill=INK, width=9)
    poly(d, [(950, 700), (982, 700), (966, 720)], PINK, width=4)
    arc(d, 942, 712, 26, 20, 10, 130, fill=INK, width=6)
    arc(d, 990, 712, 26, 20, 50, 170, fill=INK, width=6)
    # Rosy cheeks and whiskers.
    ellipse(d, 838, 718, 34, 20, PINK, outline=None)
    ellipse(d, 1092, 718, 34, 20, PINK, outline=None)
    for dy in (-16, 4, 24):
        line(d, [(845, 700 + dy), (742, 688 + dy * 2)], fill=CREAM, width=5)
        line(d, [(1085, 700 + dy), (1188, 688 + dy * 2)], fill=CREAM, width=5)
    # One paw pressed over the near ear: peak not-listening.
    rotated_ellipse(img, 828, 612, 44, 76, 18, ORANGE, width=6)
    for dy in (-42, -14, 14, 42):
        ellipse(d, 820, 612 + dy, 10, 13, PINK, outline=None)
    # Front paw tucked under the chin, toe beans showing.
    rotated_ellipse(img, 985, 838, 92, 44, 8, ORANGE_LIGHT, width=6)
    for dx in (-46, -15, 16, 47):
        ellipse(d, 985 + dx, 852, 13, 10, PINK, outline=None)
    # A translucent sleep bubble swelling from one nostril: deep
    # sleep, timed to the snore the megaphone cannot interrupt.
    circle(d, 1002, 714, 27, (190, 225, 250, 110), outline=SKY, width=4)
    ellipse(d, 992, 702, 9, 6, (255, 255, 255, 190), outline=None)
    # Sleep-Zs drifting up, growing as they rise.
    zzz(d, 1095, 430, 46)
    zzz(d, 1185, 345, 66)
    zzz(d, 1300, 238, 92)


def draw_clock(img, d):
    cx, cy, r = 405, 690, 188
    # Legs mid-scamper, shoes pointing at the cat.
    line(d, [(345, 845), (300, 935), (330, 1000)], fill=INK, width=17)
    line(d, [(470, 845), (540, 920), (520, 1000)], fill=INK, width=17)
    rotated_ellipse(img, 352, 1012, 52, 24, 0, RED, width=6)
    rotated_ellipse(img, 545, 1012, 52, 24, 0, RED, width=6)
    ellipse(d, 352, 1028, 52, 10, CREAM, outline=None)
    ellipse(d, 545, 1028, 52, 10, CREAM, outline=None)
    # Left arm waving a steaming coffee at the cat.
    line(d, [(248, 745), (165, 800), (150, 705)], fill=INK, width=17)
    circle(d, 150, 700, 24, CREAM, width=6)
    poly(d, [(112, 618), (192, 618), (182, 692), (122, 692)], TEAL, width=6)
    d.rectangle(box(112, 618, 192, 640), fill=CREAM, outline=INK, width=s(5))
    arc(d, 196, 655, 24, 26, 270, 90, fill=INK, width=8)  # handle
    for x in (135, 158):  # steam curls
        arc(d, x, 578, 13, 24, 270, 90, fill=SKY, width=7)
        arc(d, x, 532, 13, 24, 90, 270, fill=SKY, width=7)
    # Right arm thrusting a megaphone at the cat's ear.
    line(d, [(560, 730), (640, 712)], fill=INK, width=17)
    poly(d, [(628, 682), (742, 612), (742, 742), (628, 730)], RED, width=6)
    ellipse(d, 742, 677, 30, 66, RED_DARK, width=6)
    ellipse(d, 742, 677, 17, 46, (120, 34, 44), outline=None)
    line(d, [(652, 728), (652, 782)], fill=INK, width=13)  # handle
    circle(d, 648, 716, 24, CREAM, width=6)
    # Sound arcs blasting out — and dying against the cat.
    for rad, wdt in [(42, 10), (76, 10), (108, 9)]:
        arc(d, 758, 677, rad, rad, -52, 52, fill=YELLOW, width=wdt)
    star(d, 798, 548, 18)
    star(d, 806, 808, 15)
    # Bells on top, ringing hard, with motion arcs.
    line(d, [(320, 545), (282, 478)], fill=INK, width=13)
    line(d, [(492, 545), (532, 478)], fill=INK, width=13)
    d.pieslice(box(196, 392, 372, 548), 180, 360, fill=YELLOW,
               outline=INK, width=s(6))
    d.pieslice(box(444, 392, 620, 548), 180, 360, fill=YELLOW,
               outline=INK, width=s(6))
    line(d, [(196, 470), (372, 470)], fill=INK, width=6)
    line(d, [(444, 470), (620, 470)], fill=INK, width=6)
    circle(d, 407, 492, 21, RED, width=6)  # hammer
    line(d, [(407, 512), (407, 545)], fill=INK, width=10)
    for bx in (284, 532):
        arc(d, bx, 462, 118, 96, 195, 265, fill=SKY, width=8)
        arc(d, bx, 462, 118, 96, 275, 345, fill=SKY, width=8)
        arc(d, bx, 462, 152, 126, 205, 255, fill=SKY, width=7)
        arc(d, bx, 462, 152, 126, 285, 335, fill=SKY, width=7)
    # Body: red rim, cream face.
    circle(d, cx, cy, r, RED, width=7)
    circle(d, cx, cy, r - 34, CREAM, width=5)
    ellipse(d, cx - 56, cy - 82, 50, 32, (255, 255, 255, 70), outline=None)
    # Hour ticks.
    for i in range(12):
        ang = math.radians(i * 30)
        x1, y1 = cx + 128 * math.sin(ang), cy - 128 * math.cos(ang)
        x2, y2 = cx + 142 * math.sin(ang), cy - 142 * math.cos(ang)
        line(d, [(x1, y1), (x2, y2)], fill=INK, width=7 if i % 3 == 0 else 4)
    # Hands at seven o'clock sharp — and still nobody is awake.
    line(d, [(cx, cy), (cx - 66, cy + 76)], fill=INK, width=15)
    line(d, [(cx, cy), (cx, cy - 118)], fill=INK, width=11)
    # Frustrated face: squeezed eyes, angled brows, shouting mouth.
    line(d, [(318, 640), (356, 662), (318, 684)], fill=INK, width=10)
    line(d, [(492, 640), (454, 662), (492, 684)], fill=INK, width=10)
    line(d, [(306, 606), (362, 630)], fill=INK, width=11)
    line(d, [(504, 606), (448, 630)], fill=INK, width=11)
    ellipse(d, cx, 792, 40, 50, (120, 34, 44), width=6)
    ellipse(d, cx, 818, 26, 20, PINK, outline=None)  # tongue
    ellipse(d, 300, 738, 30, 18, PINK, outline=None)  # flushed cheeks
    ellipse(d, 510, 738, 30, 18, PINK, outline=None)
    circle(d, cx, cy, 15, RED, width=5)
    # Sweat drops flying off from the effort.
    for x, y, ang in [(222, 560, -30), (596, 552, 30), (640, 640, 55)]:
        pts = [(x, y - 30), (x + 17, y + 12), (x, y + 24), (x - 17, y + 12)]
        poly(d, pts, SKY, width=4)


def draw_props(d):
    # Two spent coffee cups tipped over on the floor: this has been
    # going on for a while.
    poly(d, [(600, 1058), (664, 1042), (672, 1086), (608, 1100)], TEAL, width=5)
    line(d, [(664, 1042), (672, 1086)], fill=CREAM, width=9)  # cup rim
    ellipse(d, 690, 1098, 42, 11, (92, 58, 40), outline=None)  # spill
    poly(d, [(150, 1092), (208, 1108), (198, 1146), (142, 1132)], RED, width=5)
    line(d, [(208, 1108), (198, 1146)], fill=CREAM, width=9)


def render():
    img = Image.new("RGB", (s(W), s(H)), WALL_TOP)
    d = ImageDraw.Draw(img, "RGBA")
    draw_background(img, d)
    draw_cat(img, d)
    draw_clock(img, d)
    draw_props(d)
    return img.resize((W, H), Image.LANCZOS)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output",
        default="/output/entry.png",
        help="where to write the PNG (default: /output/entry.png)",
    )
    args = parser.parse_args()

    directory = os.path.dirname(os.path.abspath(args.output))
    os.makedirs(directory, exist_ok=True)
    render().save(args.output, format="PNG")
    os.chmod(args.output, 0o644)
    print(f"wrote {args.output} ({W}x{H})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
