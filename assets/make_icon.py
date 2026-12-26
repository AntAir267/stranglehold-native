#!/usr/bin/env python3
"""Draws assets/icon.png: a white dove over a red sun (our own drawing; needs Pillow)."""
import os
from PIL import Image, ImageDraw
S = 1024


def curve(*p):                                                  # a chain of quadratic curves: point, (control, point)...
    out, a = [], p[0]
    for c, b in zip(p[1::2], p[2::2]):
        out += [((1 - t) ** 2 * a[0] + 2 * t * (1 - t) * c[0] + t * t * b[0],
                 (1 - t) ** 2 * a[1] + 2 * t * (1 - t) * c[1] + t * t * b[1]) for t in (i / 24 for i in range(25))]
        a = b
    return out


bg = Image.new('RGBA', (S, S), (22, 22, 28, 255))
d = ImageDraw.Draw(bg)
for y in range(S):
    k = y / S
    d.line([(0, y), (S, y)], (int(26 + 30 * k), int(24 + 6 * k), int(32 + 4 * k), 255))
d.ellipse([182, 172, 842, 832], (196, 30, 36, 255))
W, G = (248, 246, 240, 255), (206, 204, 202, 255)
d.polygon(curve((520, 520), (640, 300), (850, 180), (800, 380), (690, 560), (610, 600), (520, 520)), G)              # the far wing
d.polygon(curve((150, 700), (260, 600), (400, 560), (520, 480), (640, 500), (720, 470), (780, 520), (770, 590),
                (700, 640), (600, 740), (430, 700), (300, 700), (150, 700)), W)                                       # body, head
d.polygon(curve((175, 640), (250, 640), (330, 640), (240, 740), (130, 790), (150, 720), (175, 640)), W)               # tail
d.polygon(curve((560, 600), (420, 420), (330, 150), (270, 330), (320, 500), (380, 600), (560, 600)), W)               # the near wing
for k in range(3):
    d.line(curve((350 + 20 * k, 330 + 70 * k), (400 + 15 * k, 440 + 40 * k), (500 + 10 * k, 560 + 12 * k)), G, 9)
d.polygon([(776, 524), (826, 556), (770, 572)], (238, 160, 52, 255))                                                  # beak
d.ellipse([728, 522, 750, 544], (22, 22, 28, 255))
mask = Image.new('L', (S, S))
ImageDraw.Draw(mask).rounded_rectangle([24, 24, S - 24, S - 24], 190, 255)
im = Image.new('RGBA', (S, S))
im.paste(bg, (0, 0), mask)
im.resize((256, 256), Image.LANCZOS).save(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'icon.png'), optimize=True)
