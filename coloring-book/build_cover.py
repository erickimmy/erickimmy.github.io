"""Builds the KDP paperback full-wrap cover (back + spine + front) with bleed.

Cover size = bleed + back + spine + front + bleed wide, trim + 2 x bleed tall.
Spine width uses KDP's white-paper factor (0.002252 in per page).
"""
import os
import sys
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
pdfmetrics.registerFont(TTFont('Lucky', os.path.join(HERE, 'fonts', 'LuckiestGuy.ttf')))
pdfmetrics.registerFont(TTFont('Body', os.path.join(HERE, 'fonts', 'DejaVuSans.ttf')))
pdfmetrics.registerFont(TTFont('BodyB', os.path.join(HERE, 'fonts', 'DejaVuSans-Bold.ttf')))

from lib import *                     # noqa: E402
import pages as PG                    # noqa: E402

IN = 72
BLEED = 0.125 * IN
TRIM_W, TRIM_H = 8.5 * IN, 11 * IN
PAGE_COUNT = 104
SPINE = PAGE_COUNT * 0.002252 * IN
W = 2 * BLEED + 2 * TRIM_W + SPINE
H = 2 * BLEED + TRIM_H
BACK_X0 = 0
SPINE_X0 = BLEED + TRIM_W
FRONT_X0 = SPINE_X0 + SPINE          # left trim edge of the front cover
FRONT_CX = FRONT_X0 + TRIM_W / 2
BACK_CX = BLEED + TRIM_W / 2


def setup(c):
    G.c = c
    G.s = 1.0
    G.color = True
    c.setLineCap(1)
    c.setLineJoin(1)
    c.setLineWidth(G.lw)
    c.setStrokeColor(HexColor('#1b1b1b'))


def fancy_text(text, x, y, size, fill=YELLOW, stroke=NAVY, sw=5, shadow=True):
    c = G.c
    c.setFont('Lucky', size)
    if shadow:
        c.setFillColor(HexColor(stroke))
        c.setStrokeColor(HexColor(stroke))
        c.setLineWidth(sw)
        c.drawCentredString(x + size * 0.05, y - size * 0.06, text, mode=2)
    c.setFillColor(HexColor(fill))
    c.setStrokeColor(HexColor(stroke))
    c.setLineWidth(sw)
    c.drawCentredString(x, y, text, mode=2)
    c.drawCentredString(x, y, text, mode=0)
    c.setStrokeColor(HexColor('#1b1b1b'))
    c.setLineWidth(G.lw)


def badge(x, y, r, lines, fill=RED):
    G.c.setStrokeColor(HexColor(NAVY))
    poly(star_pts(x, y, r, r * 0.84, 16), fill)
    G.c.setStrokeColor(HexColor('#1b1b1b'))
    G.c.setFillColor(white)
    total = sum(sz for _, sz in lines) * 1.05
    yy = y + total / 2
    for t, sz in lines:
        yy -= sz
        G.c.setFont('Lucky', sz)
        G.c.drawCentredString(x, yy + sz * 0.12, t)
        yy -= sz * 0.05


def front(c):
    x0 = FRONT_X0
    # sky + sea with bleed
    c.setFillColor(HexColor(SKY))
    c.rect(x0, 0, TRIM_W + BLEED, H, stroke=0, fill=1)
    cloud(x0 + 470, 470, 0.8)
    cloud(x0 + 120, 450, 0.6)
    bird(x0 + 300, 455, 1.3)
    bird(x0 + 330, 470, 1.1)
    sun(x0 + 80, 600, 0.65)
    water(x0 - 10, x0 + TRIM_W + BLEED + 10, 250, -20, 7, 80, WATER)
    with clip(polyp([(x0, 0), (x0 + TRIM_W + BLEED, 0), (x0 + TRIM_W + BLEED, H), (x0, H)])):
        fish(x0 + 95, 320, 0.85, rot=40, kind='scales', fill=ORANGE, fill2=YELLOW)
        tip = kid(x0 + 330, 272, 1.2, pose='boat', rod_tip=(150, 150), shirt=RED, hatc=GREEN)
        rowboat(x0 + 320, 250, 1.45, fill=YELLOW)
        bob = (x0 + 525, 256)
        fishing_line(*tip, bob[0], bob[1] + 28, 16)
        bobber(*bob, 0.95)
        fish(x0 + 150, 150, 1.0, kind='stripes', fill=ORANGE, fill2='w')
        fish(x0 + 480, 135, 0.95, flip=True, kind='spots', fill=GREEN, fill2=LIME)
        puffer(x0 + 320, 75, 0.55)
        crab(x0 + 565, 22, 0.5)
        starfish(x0 + 55, 40, 0.7, rot=12)
        seaweed(x0 + 22, -10, 150, 1.1)
        seaweed(x0 + 610, -10, 140, 1.1)
        bubbles(x0 + 250, 160, 1.2)
    # title block
    fancy_text('FISHING', FRONT_CX, 678, 116, YELLOW, NAVY, 7)
    fancy_text('FUN', FRONT_CX - 20, 572, 116, ORANGE, NAVY, 7)
    badge(FRONT_CX + 200, 610, 62, [('AGES', 19), ('4-8', 38)], PURPLE)
    with T(FRONT_CX, 520, 1):
        G.c.setStrokeColor(HexColor(NAVY))
        for sgn in (-1, 1):
            poly([(sgn * 190, -16), (sgn * 232, -16), (sgn * 216, 6), (sgn * 232, 28), (sgn * 190, 28)], '#c73a2e')
        rrect(-200, -8, 400, 44, 8, RED)
        G.c.setFillColor(white)
        G.c.setFont('Lucky', 30)
        G.c.drawCentredString(0, 2, 'COLORING BOOK')
        G.c.setStrokeColor(HexColor('#1b1b1b'))
    G.c.setFillColor(HexColor(NAVY))
    G.c.setFont('Lucky', 22)
    G.c.drawCentredString(FRONT_CX, 482, '50 FUN FISHING PAGES TO COLOR!')


def spine(c):
    c.setFillColor(HexColor(NAVY))
    c.rect(SPINE_X0, 0, SPINE, H, stroke=0, fill=1)
    c.saveState()
    c.translate(SPINE_X0 + SPINE / 2, H / 2)
    c.rotate(-90)
    c.setFillColor(HexColor(YELLOW))
    c.setFont('Lucky', 8)
    c.drawCentredString(0, -3, 'FISHING FUN  •  COLORING BOOK FOR KIDS AGES 4-8')
    c.restoreState()


def thumb(c, x, y, s, fn, rot=0):
    """Line-art preview of an interior page (frame area only)."""
    G.color = False
    with T(x, y, 1, rot=rot):
        c.setFillColor(white)
        fw, fh = (PG.R - PG.L) * s, (PG.TOP - PG.B) * s
        c.setLineWidth(3)
        c.setStrokeColor(HexColor(NAVY))
        c.roundRect(-fw / 2 - 8, -fh / 2 - 8, fw + 16, fh + 16, 10, stroke=1, fill=1)
        c.setStrokeColor(black)
        with T(-fw / 2 - PG.L * s, -fh / 2 - PG.B * s, s):
            p = c.beginPath()
            p.roundRect(PG.L, PG.B, PG.R - PG.L, PG.TOP - PG.B, 22)
            with clip(p):
                fn()
            c.setLineWidth(3 / G.s)
            c.roundRect(PG.L, PG.B, PG.R - PG.L, PG.TOP - PG.B, 22, stroke=1, fill=0)
    G.color = True
    c.setLineWidth(G.lw)
    c.setStrokeColor(HexColor('#1b1b1b'))


def back(c):
    c.setFillColor(HexColor(SKY))
    c.rect(0, 0, SPINE_X0, H, stroke=0, fill=1)
    water(-10, SPINE_X0 + 10, 250, -20, 6, 80, WATER)
    cloud(80, 760, 0.8)
    cloud(520, 740, 0.9)
    fancy_text('READY, SET, FISH!', BACK_CX, 712, 46, YELLOW, NAVY, 4)
    # blurb
    rrect(BLEED + 54, 556, TRIM_W - 108, 128, 18, 'w')
    c.setFillColor(HexColor(NAVY))
    blurb = [
        'Grab your crayons and cast your line! Little anglers will love',
        'coloring happy fish, friendly crabs, bears in bucket hats, sailboats,',
        'lighthouses and so much more in this fun fishing adventure.',
    ]
    c.setFont('Body', 12.5)
    for i, ln in enumerate(blurb):
        c.drawCentredString(BACK_CX, 650 - i * 18, ln)
    c.setFont('BodyB', 12.5)
    c.drawCentredString(BACK_CX, 584, '50 big, simple pictures  •  Thick, easy lines  •  One-sided pages')
    # previews
    names = dict((t, f) for t, f in PG.PAGES)
    sel = ['Bear Goes Fishing', 'Happy Crab', 'Gone Fishing!', 'Octopus Hugs']
    for (tx, ty, rot), name in zip(((BLEED + 130, 410, 5), (BLEED + 316, 420, -3),
                                    (BLEED + 500, 404, 4)), sel[:3]):
        thumb(c, tx, ty, 0.25, names[name], rot)
    fish(BLEED + 120, 150, 0.9, kind='stripes', fill=ORANGE, fill2='w')
    fish(BLEED + 330, 110, 0.8, flip=True, kind='spots', fill=GREEN, fill2=LIME)
    bubbles(BLEED + 220, 180, 1.1)
    seaweed(BLEED + 30, -10, 140, 1.1)
    # barcode area (KDP prints the barcode here; keep it clear)
    bx = SPINE_X0 - 0.25 * IN - 2 * IN
    by = BLEED + 0.25 * IN
    c.setFillColor(white)
    c.rect(bx, by, 2 * IN, 1.2 * IN, stroke=0, fill=1)


def build(path):
    c = canvas.Canvas(path, pagesize=(W, H), initialFontName='Body', initialFontSize=10)
    c.setTitle('Fishing Fun: Coloring Book for Kids Ages 4-8 (cover)')
    setup(c)
    back(c)
    front(c)
    spine(c)
    c.showPage()
    c.save()


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'output', 'cover.pdf')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    build(out)
    print(f'cover: {W / IN:.4f} x {H / IN:.4f} in, spine {SPINE / IN:.4f} in')
