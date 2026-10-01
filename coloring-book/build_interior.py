"""Builds the KDP interior: 8.5 x 11 in, no bleed, black & white.

Layout: title page, copyright, "This book belongs to", blank, then each of
the 50 coloring pages on a right-hand page with a color-test page behind it
so markers never bleed through onto the next picture.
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

from lib import *          # noqa: E402
from pages import PAGES, L, R, B, TOP, CX   # noqa: E402

W, H = 612, 792            # 8.5 x 11 in
TITLE = 'Fishing Fun'
SUBTITLE = 'Coloring Book for Kids Ages 4-8'


def setup(c):
    G.c = c
    G.s = 1.0
    c.setLineCap(1)
    c.setLineJoin(1)
    c.setLineWidth(G.lw)
    c.setStrokeColor(black)


def outlined(text, x, y, size, stroke=1.6):
    c = G.c
    c.setFont('Lucky', size)
    c.setFillColor(white)
    c.setLineWidth(stroke)
    c.drawCentredString(x, y, text, mode=2)
    c.setLineWidth(G.lw)


def frame():
    G.c.setLineWidth(3)
    G.c.roundRect(L, B, R - L, TOP - B, 22, stroke=1, fill=0)
    G.c.setLineWidth(G.lw)


def coloring_page(c, title, fn):
    setup(c)
    c.saveState()
    p = c.beginPath()
    p.roundRect(L, B, R - L, TOP - B, 22)
    c.clipPath(p, stroke=0, fill=0)
    fn()
    c.restoreState()
    setup(c)
    frame()
    size = 40
    while pdfmetrics.stringWidth(title, 'Lucky', size) > 480:
        size -= 2
    outlined(title, CX, 52, size)
    c.showPage()


def test_page(c, n):
    setup(c)
    c.setFont('Body', 11)
    c.setFillColor(black)
    c.drawCentredString(CX, 110, 'Test your crayons and markers here!')
    for i in range(6):
        circle(96 + i * 84, 150, 26, 'w')
    c.setFont('Body', 9)
    c.drawCentredString(CX, 40, str(n))
    c.showPage()


def title_page(c):
    setup(c)
    sun(500, 650, 0.9)
    cloud(140, 680, 1.1)
    outlined('FISHING', CX, 560, 96, 2.4)
    outlined('FUN', CX, 470, 96, 2.4)
    c.setFont('Lucky', 24)
    c.setFillColor(black)
    c.drawCentredString(CX, 420, 'COLORING BOOK FOR KIDS AGES 4-8')
    water(-20, W + 20, 250, -20, 5, 70)
    tip = kid(200, 270, 1.0, pose='boat', rod_tip=(150, 150))
    rowboat(190, 250, 1.2)
    fishing_line(*tip, 470, 230, 0)
    bobber(470, 238, 0.7)
    fish(420, 130, 0.9, flip=True, kind='stripes')
    fish(140, 100, 0.7, kind='spots')
    c.showPage()


def copyright_page(c):
    setup(c)
    c.setFillColor(black)
    c.setFont('Body', 10)
    lines = [
        f'{TITLE}: {SUBTITLE}',
        '',
        'Copyright © 2026. All rights reserved.',
        '',
        'No part of this book may be reproduced or shared in any form',
        'without permission from the publisher, except that the owner',
        'may copy pages for their own family or classroom use.',
        '',
        'Tip: Place a sheet of paper behind the page you are coloring',
        'when using markers.',
    ]
    y = 220
    for ln in lines:
        c.drawCentredString(CX, y, ln)
        y -= 14
    c.showPage()


def belongs_page(c):
    setup(c)
    frame()
    outlined('THIS BOOK', CX, 600, 64, 2)
    outlined('BELONGS TO', CX, 530, 64, 2)
    rrect(110, 400, 392, 80, 18, 'w')
    fish(CX - 150, 230, 1.1, kind='scales')
    fish(CX + 150, 230, 1.1, flip=True, kind='stripes')
    bobber(CX, 250, 1.4)
    bubbles(CX - 40, 300, 1.0)
    c.showPage()


def blank(c):
    c.showPage()


def build(path):
    c = canvas.Canvas(path, pagesize=(W, H), initialFontName='Body', initialFontSize=10)
    c.setTitle(f'{TITLE}: {SUBTITLE}')
    c.setAuthor('')
    title_page(c)
    copyright_page(c)
    belongs_page(c)
    blank(c)
    n = 5
    for title, fn in PAGES:
        coloring_page(c, title, fn)
        test_page(c, n + 1)
        n += 2
    c.save()
    return n - 1


if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'output', 'interior.pdf')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    print('pages:', build(out))
