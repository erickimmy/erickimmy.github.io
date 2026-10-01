"""Vector drawing toolkit for the fishing coloring book.

Every component is drawn in its own local unit space (roughly 100 units
across) and placed with the T() transform. In line-art mode all fills are
white so overlapping shapes hide what is behind them; in colour mode (used
for the cover) the same shapes are filled with their palette colour.
"""
import math
from contextlib import contextmanager
from reportlab.lib.colors import HexColor, white, black


class G:
    c = None        # active reportlab canvas
    color = False   # colour fills (cover) vs. pure line art (interior)
    s = 1.0         # cumulative scale, used to keep stroke width constant
    lw = 3.6        # base stroke width in points


# Palette (only used in colour mode)
SKY = '#9fdcf7'; WATER = '#3b9de1'; DEEP = '#2a7fc4'; SAND = '#f5d98e'
GRASS = '#7ccb5a'; DGRASS = '#4fa83d'; ORANGE = '#f7923a'; YELLOW = '#ffd43b'
RED = '#ec4d3d'; GREEN = '#4cb04f'; BROWN = '#a5653b'; DBROWN = '#7a4523'
SKIN = '#f7c9a0'; PINK = '#f7a3b8'; PURPLE = '#9a6bd6'; TEAL = '#2ec4b6'
GRAY = '#a3adb5'; LGRAY = '#dfe5ea'; WOOD = '#cf9358'; NAVY = '#24406b'
BLUE = '#4f8ff7'; LBLUE = '#bfe6ff'; CREAM = '#fff4d6'; LIME = '#b6e35a'


def F(col):
    if col is None:
        return None
    if col == 'K':
        return black
    if col == 'w':
        return white
    if not G.color:
        return white
    return HexColor(col) if isinstance(col, str) else col


@contextmanager
def T(x=0, y=0, s=1.0, flip=False, rot=0):
    c = G.c
    c.saveState()
    c.translate(x, y)
    if rot:
        c.rotate(rot)
    c.scale(-s if flip else s, s)
    old = G.s
    G.s = old * s
    c.setLineWidth(G.lw / G.s)
    try:
        yield
    finally:
        G.s = old
        c.restoreState()


def lw(m=1.0):
    G.c.setLineWidth(G.lw * m / G.s)


def gpt(x, y, s, flip, pt):
    """Local point of a component placed with T(x, y, s, flip) -> page point."""
    return (x + (-pt[0] if flip else pt[0]) * s, y + pt[1] * s)


# ---------------------------------------------------------------- primitives

def P():
    return G.c.beginPath()


def draw(p, fill='w', stroke=True):
    f = F(fill)
    if f is None:
        G.c.drawPath(p, stroke=1, fill=0)
    else:
        G.c.setFillColor(f)
        G.c.drawPath(p, stroke=1 if stroke else 0, fill=1)


def circle(x, y, r, fill='w', stroke=True):
    f = F(fill)
    if f is not None:
        G.c.setFillColor(f)
    G.c.circle(x, y, r, stroke=1 if stroke else 0, fill=0 if f is None else 1)


def ellipse(x, y, rx, ry, fill='w', stroke=True):
    f = F(fill)
    if f is not None:
        G.c.setFillColor(f)
    G.c.ellipse(x - rx, y - ry, x + rx, y + ry, stroke=1 if stroke else 0,
                fill=0 if f is None else 1)


def rrect(x, y, w, h, r, fill='w', stroke=True):
    f = F(fill)
    if f is not None:
        G.c.setFillColor(f)
    G.c.roundRect(x, y, w, h, r, stroke=1 if stroke else 0,
                  fill=0 if f is None else 1)


def line(*pts):
    p = P()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    G.c.drawPath(p, stroke=1, fill=0)


def poly(pts, fill='w', closed=True):
    p = P()
    p.moveTo(*pts[0])
    for q in pts[1:]:
        p.lineTo(*q)
    if closed:
        p.close()
        draw(p, fill)
    else:
        G.c.drawPath(p, stroke=1, fill=0)
    return p


def curve(x0, y0, x1, y1, x2, y2, x3, y3):
    p = P()
    p.moveTo(x0, y0)
    p.curveTo(x1, y1, x2, y2, x3, y3)
    G.c.drawPath(p, stroke=1, fill=0)


def cr(pts, closed=False, n=10):
    """Catmull-Rom sample of tuples (any dimension)."""
    out = []
    N = len(pts)
    segs = N if closed else N - 1
    d = len(pts[0])
    for i in range(segs):
        p0 = pts[(i - 1) % N] if (closed or i > 0) else pts[0]
        p1 = pts[i % N]
        p2 = pts[(i + 1) % N]
        p3 = pts[(i + 2) % N] if (closed or i + 2 < N) else pts[-1]
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(tuple(
                0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t
                       + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t2
                       + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t3)
                for j in range(d)))
    if not closed:
        out.append(tuple(pts[-1]))
    return out


def polyp(pts, closed=True):
    p = P()
    p.moveTo(*pts[0][:2])
    for q in pts[1:]:
        p.lineTo(*q[:2])
    if closed:
        p.close()
    return p


def smooth(pts, fill='w', closed=True):
    p = polyp(cr(pts, closed), closed)
    if closed:
        draw(p, fill)
    else:
        G.c.drawPath(p, stroke=1, fill=0)
    return p


def smooth_path(pts):
    return polyp(cr(pts, True), True)


def tube_pts(pts):
    """pts: (x, y, width). Returns a closed outline with round caps."""
    s = cr(pts, False, 10)
    L, R = [], []
    n = len(s)
    for i in range(n):
        a = s[max(i - 1, 0)]
        b = s[min(i + 1, n - 1)]
        tx, ty = b[0] - a[0], b[1] - a[1]
        d = math.hypot(tx, ty) or 1
        nx, ny = -ty / d, tx / d
        w = s[i][2] / 2
        L.append((s[i][0] + nx * w, s[i][1] + ny * w))
        R.append((s[i][0] - nx * w, s[i][1] - ny * w))

    def cap(pt, nrm_ang, w, start):
        out = []
        for k in range(1, 8):
            a = nrm_ang + (math.pi if start else 0) - k * math.pi / 8
            out.append((pt[0] + w * math.cos(a), pt[1] + w * math.sin(a)))
        return out

    def ang(i):
        a = s[max(i - 1, 0)]
        b = s[min(i + 1, n - 1)]
        return math.atan2(b[0] - a[0], -(b[1] - a[1]))  # normal angle

    out = L + cap(s[-1], ang(n - 1), s[-1][2] / 2, False) + R[::-1] \
        + cap(s[0], ang(0), s[0][2] / 2, True)
    return out


def tube(pts, fill='w'):
    p = polyp(tube_pts(pts))
    draw(p, fill)
    return p


def bumpy(cx, cy, rx, ry, n=9, b=0.3, a0=0.0, fill='w', draw_it=True):
    p = P()
    angs = [a0 + 2 * math.pi * i / n for i in range(n + 1)]
    E = lambda a, k=1.0: (cx + rx * k * math.cos(a), cy + ry * k * math.sin(a))
    p.moveTo(*E(angs[0]))
    for i in range(n):
        P0, P3 = E(angs[i]), E(angs[i + 1])
        B = E((angs[i] + angs[i + 1]) / 2, 1 + b)
        Q = (2 * B[0] - (P0[0] + P3[0]) / 2, 2 * B[1] - (P0[1] + P3[1]) / 2)
        C1 = (P0[0] + 2 / 3 * (Q[0] - P0[0]), P0[1] + 2 / 3 * (Q[1] - P0[1]))
        C2 = (P3[0] + 2 / 3 * (Q[0] - P3[0]), P3[1] + 2 / 3 * (Q[1] - P3[1]))
        p.curveTo(*C1, *C2, *P3)
    p.close()
    if draw_it:
        draw(p, fill)
    return p


@contextmanager
def clip(p):
    G.c.saveState()
    G.c.clipPath(p, stroke=0, fill=0)
    try:
        yield
    finally:
        G.c.restoreState()


def eye(x, y, r=6, look=(0.25, 0.1)):
    circle(x, y, r, 'w')
    circle(x + r * look[0], y + r * look[1], r * 0.55, 'K', stroke=False)
    circle(x + r * look[0] + r * 0.2, y + r * look[1] + r * 0.22, r * 0.18,
           'w', stroke=False)


def dot_eye(x, y, rx=3.5, ry=5):
    ellipse(x, y, rx, ry, 'K', stroke=False)
    circle(x + rx * 0.3, y + ry * 0.35, rx * 0.35, 'w', stroke=False)


def smile(x, y, w=10, d=6):
    curve(x - w, y, x - w / 2, y - d, x + w / 2, y - d, x + w, y)


def star_pts(cx, cy, R, r, n=5, a0=90):
    pts = []
    for i in range(2 * n):
        rad = R if i % 2 == 0 else r
        a = math.radians(a0 + i * 180 / n)
        pts.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
    return pts


# -------------------------------------------------------------------- sky

def sun(x, y, s=1.0, face=True, fill=YELLOW):
    with T(x, y, s):
        for i in range(12):
            a = math.radians(i * 30)
            b = math.radians(i * 30 + 9)
            b2 = math.radians(i * 30 - 9)
            poly([(52 * math.cos(b2), 52 * math.sin(b2)),
                  (72 * math.cos(a), 72 * math.sin(a)),
                  (52 * math.cos(b), 52 * math.sin(b))], ORANGE)
        circle(0, 0, 44, fill)
        if face:
            dot_eye(-14, 8, 4, 6)
            dot_eye(14, 8, 4, 6)
            smile(0, -8, 16, 10)
            lw(0.6)
            circle(-26, -6, 6, None)
            circle(26, -6, 6, None)


def cloud(x, y, s=1.0, n=8):
    with T(x, y, s):
        bumpy(0, 0, 55, 22, n, 0.45, 0.2, 'w')


def bird(x, y, s=1.0):
    with T(x, y, s):
        p = P()
        p.moveTo(-14, 4)
        p.curveTo(-10, 10, -4, 8, 0, 0)
        p.curveTo(4, 8, 10, 10, 14, 4)
        G.c.drawPath(p, stroke=1, fill=0)


def moon(x, y, R=40, d=24, fill=YELLOW):
    h0 = math.acos(d / (2 * R))
    pts = []
    for k in range(41):
        a = h0 + (2 * math.pi - 2 * h0) * k / 40
        pts.append((x + R * math.cos(a), y + R * math.sin(a)))
    for k in range(41):
        a = math.pi + h0 - (2 * h0) * k / 40
        a = (math.pi + h0) - (2 * h0) * k / 40
        pts.append((x + d + R * math.cos(a), y + R * math.sin(a)))
    p = polyp(pts)
    draw(p, fill)


def star(x, y, R=12, fill=YELLOW):
    poly(star_pts(x, y, R, R * 0.45), fill)


def rain(x, y, s=1.0):
    with T(x, y, s):
        p = P()
        p.moveTo(0, 10)
        p.curveTo(4, 2, 6, -2, 6, -5)
        p.curveTo(6, -12, -6, -12, -6, -5)
        p.curveTo(-6, -2, -4, 2, 0, 10)
        p.close()
        draw(p, LBLUE)


def snowflake(x, y, r=10):
    with T(x, y, 1):
        lw(0.6)
        for i in range(6):
            a = math.radians(i * 60)
            ex, ey = r * math.cos(a), r * math.sin(a)
            line((0, 0), (ex, ey))
            mx, my = 0.6 * ex, 0.6 * ey
            for sgn in (1, -1):
                b = a + sgn * math.radians(40)
                line((mx, my), (mx + 0.35 * r * math.cos(b), my + 0.35 * r * math.sin(b)))


# ---------------------------------------------------------------- land/water

def water(x0, x1, y, bottom, amp=6, wl=60, fill=WATER, phase=0):
    pts = []
    n = int((x1 - x0) / wl * 8) + 2
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        pts.append((x, y + amp * math.sin(2 * math.pi * (x - x0) / wl + phase)))
    pts += [(x1, bottom), (x0, bottom)]
    p = polyp(pts)
    draw(p, fill)
    return p


def ground(x0, x1, pts_y, bottom, fill=GRASS):
    """pts_y: list of (x, y) for the top edge, smoothed."""
    top = cr(pts_y, False, 12)
    p = polyp(top + [(x1, bottom), (x0, bottom)])
    draw(p, fill)
    return p


def ripple(x, y, w=30):
    lw(0.7)
    p = P()
    p.moveTo(x - w, y)
    p.curveTo(x - w / 2, y + 5, x - w / 4, y + 5, x, y)
    p.curveTo(x + w / 4, y - 5, x + w / 2, y - 5, x + w, y)
    G.c.drawPath(p, stroke=1, fill=0)
    lw(1)


def wave_curl(x, y, s=1.0):
    with T(x, y, s):
        lw(0.8)
        p = P()
        p.moveTo(-20, 0)
        p.curveTo(-10, 12, 8, 14, 12, 4)
        p.curveTo(14, -2, 6, -4, 4, 2)
        G.c.drawPath(p, stroke=1, fill=0)


def bubbles(x, y, s=1.0, sizes=((0, 0, 6), (8, 16, 4), (2, 30, 3))):
    with T(x, y, s):
        for bx, by, r in sizes:
            circle(bx, by, r, LBLUE)
            lw(0.5)
            p = P()
            p.arc(bx - r * 0.6, by - r * 0.6, bx + r * 0.6, by + r * 0.6, 100, 60)
            G.c.drawPath(p, stroke=1, fill=0)
            lw(1)


def seaweed(x, y, h=120, s=1.0, sway=14, fill=GREEN, w=16):
    with T(x, y, s):
        n = 5
        pts = []
        for i in range(n + 1):
            t = i / n
            pts.append((sway * math.sin(t * 3.2) * (1 if i % 2 else -1) * 0.6,
                        h * t, w * (1 - 0.8 * t)))
        tube(pts, fill)


def kelp(x, y, h=140, s=1.0, fill=GREEN):
    with T(x, y, s):
        pts = [(0, 0, 10), (8, h * .25, 9), (-6, h * .5, 8), (8, h * .75, 6), (0, h, 3)]
        tube(pts, fill)
        for i, t in enumerate((0.3, 0.55, 0.8)):
            sgn = 1 if i % 2 else -1
            with T(sgn * 4, h * t, 1, rot=sgn * -40):
                ellipse(sgn * 14, 0, 16, 6, LIME)


def coral(x, y, s=1.0, fill=PINK):
    with T(x, y, s):
        tube([(0, 0, 18), (0, 30, 14), (-6, 55, 11), (-14, 80, 8)], fill)
        tube([(0, 28, 12), (16, 48, 10), (22, 72, 8)], fill)
        tube([(-4, 52, 9), (8, 66, 7), (6, 84, 6)], fill)
        tube([(0, 10, 12), (-22, 30, 10), (-30, 52, 7)], fill)


def rock(x, y, w=60, h=30, fill=GRAY, seed=0):
    k = [0.9, 1.0, 0.85, 1.05, 0.95, 1.0][seed % 6]
    pts = [(x - w / 2, y), (x - w * .45, y + h * .55 * k), (x - w * .15, y + h),
           (x + w * .25, y + h * .9), (x + w * .48, y + h * .45), (x + w / 2, y)]
    p = polyp(cr(pts, False, 8) + [(x - w / 2, y)])
    draw(p, fill)


def pebbles(x0, x1, y, n=8, seed=1):
    import random
    rnd = random.Random(seed)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n + rnd.uniform(-6, 6)
        ellipse(x, y + rnd.uniform(-2, 4), rnd.uniform(6, 11), rnd.uniform(4, 7), GRAY)


def grass(x, y, s=1.0, fill=DGRASS):
    with T(x, y, s):
        for dx, h, lean in ((-10, 26, -8), (-3, 36, -3), (4, 30, 6), (11, 22, 10)):
            poly([(dx - 3, 0), (dx + lean, h), (dx + 3, 0)], fill)


def flower(x, y, s=1.0, fill=PINK, stem=30):
    with T(x, y, s):
        line((0, 0), (0, stem))
        ellipse(-7, stem * 0.45, 7, 3, GREEN)
        for i in range(5):
            a = math.radians(90 + i * 72)
            circle(9 * math.cos(a), stem + 9 * math.sin(a), 7, fill)
        circle(0, stem, 5, YELLOW)


def pine(x, y, s=1.0, fill=DGRASS):
    with T(x, y, s):
        rrect(-7, 0, 14, 22, 2, BROWN)
        for i, (w, y0, h) in enumerate(((40, 18, 40), (32, 42, 36), (22, 66, 32))):
            p = P()
            p.moveTo(-w, y0)
            p.curveTo(-w / 2, y0 - 6, w / 2, y0 - 6, w, y0)
            p.lineTo(0, y0 + h)
            p.close()
            draw(p, fill)


def tree(x, y, s=1.0, fill=GREEN):
    with T(x, y, s):
        poly([(-9, 0), (-6, 60), (6, 60), (9, 0)], BROWN)
        bumpy(0, 80, 42, 34, 9, 0.25, 0.3, fill)
        lw(0.6)
        curve(-16, 76, -10, 70, -4, 70, 2, 76)
        curve(8, 92, 14, 86, 20, 86, 24, 92)
        lw(1)


def bush(x, y, s=1.0, fill=GREEN):
    with T(x, y, s):
        p = bumpy(0, 14, 34, 18, 7, 0.3, 0.2, fill, draw_it=False)
        with clip(polyp([(-80, 0), (80, 0), (80, 80), (-80, 80)])):
            draw(p, fill)
        line((-30, 0), (30, 0))


def mountains(x0, x1, base, peaks, fill='#b9c3cf', snow='w'):
    """peaks: list of (x, height, halfwidth)."""
    for px, h, hw in peaks:
        poly([(px - hw, base), (px, base + h), (px + hw, base)], fill)
        k = 0.28
        poly([(px - hw * k, base + h * (1 - k)), (px, base + h),
              (px + hw * k, base + h * (1 - k)), (px + hw * k * 0.4, base + h * (1 - k * 0.7)),
              (px, base + h * (1 - k * 1.1)), (px - hw * k * 0.4, base + h * (1 - k * 0.7))], snow)


def cattail(x, y, h=110, s=1.0, lean=6):
    with T(x, y, s):
        tube([(0, 0, 3), (lean * .5, h * .5, 3), (lean, h, 3)])
        ellipse(lean * .95, h - 18, 7, 18, BROWN)
        tube([(0, 0, 9), (-10, h * .35, 7), (-22, h * .6, 2)], GREEN)


def lily_pad(x, y, rx=40, ry=14, fill=GREEN, flower=False):
    p = P()
    p.moveTo(x, y)
    p.arcTo(x - rx, y - ry, x + rx, y + ry, startAng=20, extent=320)
    p.close()
    draw(p, fill)
    lw(0.6)
    for a in (70, 130, 200, 260):
        r = math.radians(a)
        line((x, y), (x + rx * .7 * math.cos(r), y + ry * .7 * math.sin(r)))
    lw(1)
    if flower:
        with T(x - rx * .2, y + 2, 1):
            for dx, rot in ((-10, 30), (10, -30), (0, 0)):
                with T(dx, 6, 1, rot=rot):
                    ellipse(0, 6, 7, 13, PINK)


# ---------------------------------------------------------------- fish & sea

def fish_body():
    p = P()
    p.moveTo(55, 0)
    p.curveTo(50, 30, 10, 38, -35, 10)
    p.curveTo(-38, 4, -38, -4, -35, -10)
    p.curveTo(10, -36, 50, -30, 55, 0)
    p.close()
    return p


def fish(x, y, s=1.0, flip=False, kind='scales', fill=ORANGE, fill2=YELLOW,
         rot=0, tail='plain', mood='happy'):
    with T(x, y, s, flip, rot):
        if kind == 'sword':
            poly([(48, 6), (120, 1), (48, -4)], fill2)
        # tail
        if tail == 'fancy':
            for ty, sc in ((18, 1.0), (-18, 1.0), (0, 0.8)):
                tube([(-30, ty * .2, 16), (-55, ty * .9, 26 * sc), (-80, ty * 1.6, 18 * sc),
                      (-92, ty * 1.9, 4)], fill2)
        else:
            p = P()
            p.moveTo(-30, 4)
            p.curveTo(-45, 15, -60, 30, -72, 34)
            p.curveTo(-62, 12, -62, -12, -72, -34)
            p.curveTo(-60, -30, -45, -15, -30, -4)
            p.close()
            draw(p, fill2)
            lw(0.6)
            line((-42, 2), (-62, 14))
            line((-42, -2), (-62, -14))
            lw(1)
        # fins behind body
        p = P()
        if kind == 'sword':
            p.moveTo(-22, 18); p.curveTo(-10, 70, 10, 60, 27, 20)
        else:
            p.moveTo(-20, 18); p.curveTo(-12, 52, 14, 54, 28, 20)
        p.close()
        draw(p, fill2)
        p = P()
        p.moveTo(-10, -18); p.curveTo(-12, -44, 6, -46, 16, -20); p.close()
        draw(p, fill2)
        body = fish_body()
        draw(body, fill)
        with clip(body):
            lw(0.6)
            if kind == 'scales':
                for sx in range(-28, 18, 11):
                    for sy in range(-22, 26, 11):
                        q = P()
                        q.moveTo(sx + 4, sy + 5)
                        q.curveTo(sx - 2, sy + 3, sx - 2, sy - 3, sx + 4, sy - 5)
                        G.c.drawPath(q, stroke=1, fill=0)
            elif kind == 'stripes':
                lw(1)
                for bx in (-20, 14):
                    q = P()
                    q.moveTo(bx - 6, 45)
                    q.curveTo(bx - 13, 15, bx - 13, -15, bx - 6, -45)
                    q.lineTo(bx + 6, -45)
                    q.curveTo(bx - 1, -15, bx - 1, 15, bx + 6, 45)
                    q.close()
                    draw(q, 'w')
            elif kind == 'spots':
                for sx, sy, r in ((-20, 6, 4), (-8, 16, 3.5), (-6, -4, 4), (6, 10, 3),
                                  (-22, -10, 3), (10, -12, 3.5), (-30, 2, 2.5)):
                    circle(sx, sy, r, 'w')
            elif kind == 'bass':
                q = P()
                q.moveTo(-34, 2)
                for i in range(8):
                    q.lineTo(-30 + i * 8, 6 if i % 2 else -2)
                G.c.drawPath(q, stroke=1, fill=0)
                q = P()
                q.moveTo(52, -8); q.curveTo(30, -26, 0, -30, -34, -8)
                G.c.drawPath(q, stroke=1, fill=0)
            elif kind in ('belly', 'cat', 'sword'):
                q = P()
                q.moveTo(56, -6); q.curveTo(30, -20, 0, -22, -36, -4)
                G.c.drawPath(q, stroke=1, fill=0)
            lw(1)
        # gill
        lw(0.8)
        curve(24, 22, 15, 10, 15, -10, 24, -22)
        lw(1)
        # pectoral fin
        p = P()
        p.moveTo(10, -4)
        p.curveTo(2, 8, -14, 2, -12, -14)
        p.curveTo(-4, -16, 6, -12, 10, -4)
        p.close()
        draw(p, fill2)
        eye(34, 8, 8.5)
        if mood == 'happy':
            curve(40, -9, 44, -15, 50, -14, 53, -8)
        elif mood == 'o':
            circle(50, -9, 3.5, 'w')
        if kind == 'cat':
            lw(0.9)
            curve(52, -2, 62, 4, 72, 8, 82, 6)
            curve(52, -6, 64, -12, 72, -22, 80, -30)
            curve(50, -10, 58, -22, 62, -34, 60, -44)
            lw(1)


def puffer(x, y, s=1.0, flip=False, fill=YELLOW):
    with T(x, y, s, flip):
        for i in range(16):
            a = math.radians(i * 22.5 + 8)
            poly([(44 * math.cos(a - .12), 44 * math.sin(a - .12)),
                  (60 * math.cos(a), 60 * math.sin(a)),
                  (44 * math.cos(a + .12), 44 * math.sin(a + .12))], ORANGE)
        p = P()
        p.moveTo(-40, 0); p.curveTo(-60, 22, -70, 18, -66, 0)
        p.curveTo(-70, -18, -60, -22, -40, 0); p.close()
        draw(p, ORANGE)
        circle(0, 0, 48, fill)
        lw(0.6)
        for sx, sy in ((-20, -20), (-6, -30), (10, -24), (-26, -6), (-14, 20), (0, 30)):
            circle(sx, sy, 3, None)
        lw(1)
        eye(16, 14, 10)
        eye(36, 12, 7, (0.3, 0.1))
        circle(40, -10, 6, 'w')
        p = P()
        p.moveTo(-4, -2); p.curveTo(-6, 12, -22, 10, -20, -2); p.curveTo(-14, -6, -6, -6, -4, -2)
        p.close()
        draw(p, ORANGE)


def angelfish(x, y, s=1.0, flip=False, fill=YELLOW, fill2=BLUE):
    with T(x, y, s, flip):
        tube([(-10, 30, 14), (-20, 70, 10), (-34, 100, 3)], fill2)
        tube([(-10, -30, 14), (-20, -70, 10), (-34, -100, 3)], fill2)
        poly([(-30, 0), (-60, 22), (-56, 0), (-60, -22)], fill2)
        body = smooth_path([(40, 0), (10, 40), (-30, 8), (-30, -8), (10, -40)])
        draw(body, fill)
        with clip(body):
            for bx in (-14, 8):
                q = P()
                q.moveTo(bx - 5, 50); q.curveTo(bx - 10, 15, bx - 10, -15, bx - 5, -50)
                q.lineTo(bx + 5, -50); q.curveTo(bx, -15, bx, 15, bx + 5, 50); q.close()
                draw(q, fill2)
        eye(22, 6, 6)
        curve(30, -6, 32, -9, 35, -9, 37, -6)


def shark(x, y, s=1.0, flip=False, fill='#8fa5b8'):
    with T(x, y, s, flip):
        p = P()
        p.moveTo(-70, 2); p.curveTo(-90, 20, -100, 40, -104, 48)
        p.curveTo(-96, 20, -98, -10, -108, -30); p.curveTo(-92, -18, -82, -10, -70, -4); p.close()
        draw(p, fill)
        poly([(-10, 24), (6, 64), (26, 24)], fill)
        poly([(0, -22), (-12, -50), (18, -24)], fill)
        body = smooth_path([(80, 0), (60, 22), (0, 30), (-60, 12), (-76, 0), (-60, -8),
                            (0, -26), (60, -20)])
        draw(body, fill)
        with clip(body):
            q = P()
            q.moveTo(82, -4); q.curveTo(40, -12, 0, -10, -70, -2)
            q.lineTo(-70, -40); q.lineTo(82, -40); q.close()
            draw(q, 'w')
        lw(0.7)
        for gx in (26, 32, 38):
            curve(gx, 10, gx - 3, 4, gx - 3, -4, gx, -10)
        lw(1)
        eye(54, 8, 6.5)
        curve(52, -10, 60, -16, 70, -14, 76, -6)


def whale(x, y, s=1.0, flip=False, fill=BLUE):
    with T(x, y, s, flip):
        tube([(-60, 10, 26), (-90, 30, 16), (-104, 46, 8)], fill)
        p = P()
        p.moveTo(-104, 46); p.curveTo(-130, 70, -126, 40, -106, 44)
        p.curveTo(-100, 70, -80, 72, -104, 46); p.close()
        draw(p, fill)
        body = smooth_path([(70, 10), (40, 52), (-20, 50), (-70, 14), (-50, -20), (20, -34), (66, -18)])
        draw(body, fill)
        with clip(body):
            q = P()
            q.moveTo(76, -6); q.curveTo(30, -10, -20, -10, -70, 4)
            q.lineTo(-70, -60); q.lineTo(80, -60); q.close()
            draw(q, LBLUE)
            lw(0.6)
            for i in range(6):
                lx = 50 - i * 16
                line((lx, -40), (lx + 6, -12))
            lw(1)
        p = P()
        p.moveTo(10, -12); p.curveTo(4, -30, -12, -38, -22, -34); p.curveTo(-10, -26, -4, -18, 10, -12)
        p.close()
        draw(p, fill)
        dot_eye(44, 12, 4, 5.5)
        curve(48, -2, 56, -6, 62, -4, 68, 2)
        lw(0.7)
        circle(34, 0, 6, None)
        lw(1)
        # spout
        with T(20, 52, 1):
            tube([(0, 0, 8), (-2, 20, 6), (0, 34, 4)], LBLUE)
            for ang in (40, 140, 70, 110):
                a = math.radians(ang)
                rain(36 * math.cos(a) * 1.0, 36 + 12 * math.sin(a), 0.9)


def octopus(x, y, s=1.0, fill=PURPLE):
    with T(x, y, s):
        legs = [(-1, -60), (-1, -35), (-1, -12), (1, 12), (1, 35), (1, 60)]
        for k, (d, x0) in enumerate(legs):
            sgn = 1 if x0 > 0 else -1
            pts = [(x0 * .5, 10, 22), (x0 * .9, -30, 18), (x0 * 1.1 + sgn * 10, -60, 13),
                   (x0 * 1.2 - sgn * 10, -86, 8), (x0 * 1.15, -100, 4)]
            tube(pts, fill)
            lw(0.5)
            for t in (-36, -56, -76):
                cx = x0 * 1.0 + (sgn * 4 if t == -56 else 0)
            lw(1)
        p = P()
        p.moveTo(-50, 0)
        p.curveTo(-62, 70, -30, 100, 0, 100)
        p.curveTo(30, 100, 62, 70, 50, 0)
        p.curveTo(30, -12, -30, -12, -50, 0)
        p.close()
        draw(p, fill)
        eye(-18, 40, 11)
        eye(18, 40, 11)
        smile(0, 18, 14, 8)
        lw(0.6)
        circle(-34, 20, 6, None)
        circle(34, 20, 6, None)
        for sx, sy in ((-20, 74), (0, 84), (20, 74), (-30, 60), (30, 60)):
            circle(sx, sy, 4, None)
        lw(1)


def crab(x, y, s=1.0, fill=RED):
    with T(x, y, s):
        for sgn in (-1, 1):
            for k, (ly, lx) in enumerate(((10, 60), (-2, 64), (-14, 60))):
                tube([(sgn * 30, ly, 8), (sgn * lx, ly + 10, 7), (sgn * (lx + 12), ly - 14, 5)], fill)
            tube([(sgn * 30, 22, 10), (sgn * 50, 44, 9), (sgn * 54, 62, 8)], fill)
            with T(sgn * 56, 76, 1, sgn < 0):
                p = P()
                p.moveTo(0, -14)
                p.curveTo(-24, -12, -24, 26, 0, 26)
                p.curveTo(8, 26, 14, 20, 16, 12)
                p.lineTo(2, 6)
                p.lineTo(16, 0)
                p.curveTo(14, -8, 8, -14, 0, -14)
                p.close()
                draw(p, fill)
            tube([(sgn * 14, 24, 6), (sgn * 16, 44, 6)], fill)
            eye(sgn * 16, 50, 9)
        ellipse(0, 10, 46, 30, fill)
        smile(0, 6, 12, 7)
        lw(0.6)
        for sx in (-28, 28):
            circle(sx, 4, 5, None)
        lw(1)


def turtle(x, y, s=1.0, flip=False, fill=GREEN, shell=DGRASS):
    with T(x, y, s, flip):
        for fx, fy, rot in ((36, -18, -30), (-36, -18, 30), (40, 16, 30), (-36, 14, -40)):
            with T(fx, fy, 1, rot=rot):
                ellipse(0, 0, 22, 9, fill)
        poly([(-46, 0), (-62, 4), (-46, 8)], fill)
        tube([(40, 4, 22), (62, 10, 22)], fill)
        circle(70, 12, 18, fill)
        eye(76, 18, 6)
        smile(76, 6, 6, 4)
        p = P()
        p.moveTo(-50, -2)
        p.curveTo(-50, 50, 50, 50, 50, -2)
        p.close()
        draw(p, shell)
        rrect(-54, -8, 108, 10, 5, YELLOW)
        lw(0.7)
        hexes = [(0, 18, 12), (-26, 12, 9), (26, 12, 9), (-14, 34, 7), (14, 34, 7)]
        for hx, hy, r in hexes:
            pts = [(hx + r * math.cos(math.radians(a)), hy + r * math.sin(math.radians(a)))
                   for a in range(0, 360, 60)]
            poly(pts, None)
        lw(1)


def starfish(x, y, s=1.0, rot=0, fill=ORANGE, face=True):
    with T(x, y, s, rot=rot):
        pts = star_pts(0, 0, 40, 18)
        smooth(pts, fill)
        lw(0.5)
        for i in range(5):
            a = math.radians(90 + i * 72)
            for rr in (18, 28):
                circle(rr * math.cos(a), rr * math.sin(a), 2.2, None)
        lw(1)
        if face:
            dot_eye(-5, 4, 2, 3)
            dot_eye(5, 4, 2, 3)
            smile(0, -3, 5, 3)


def shell(x, y, s=1.0, rot=0, fill=PINK):
    with T(x, y, s, rot=rot):
        pts = [(-6, 0), (-26, 18), (-22, 34), (-10, 40), (0, 42), (10, 40), (22, 34), (26, 18), (6, 0)]
        p = polyp(cr(pts, False, 8))
        p.close()
        draw(p, fill)
        lw(0.6)
        for xx in (-16, -8, 0, 8, 16):
            line((xx * 0.2, 4), (xx, 38 - abs(xx) * 0.3))
        lw(1)
        poly([(-6, 0), (-12, -6), (12, -6), (6, 0)], fill)


def seahorse(x, y, s=1.0, flip=False, fill=YELLOW):
    with T(x, y, s, flip):
        p = P()
        p.moveTo(-4, 16); p.curveTo(-24, 22, -26, 2, -10, -2); p.close()
        draw(p, ORANGE)
        tube([(12, 40, 22), (14, 20, 28), (8, 0, 24), (0, -20, 16), (-3, -40, 10),
              (4, -55, 8), (16, -55, 6), (18, -45, 5), (11, -42, 3)], fill)
        for i in range(4):
            poly([(-6 + i * 6, 64 - i), (-2 + i * 6, 74 - i), (2 + i * 6, 64 - i)], fill)
        smooth([(0, 48), (2, 62), (18, 66), (30, 61), (50, 62), (52, 55), (30, 52),
                (22, 42), (8, 38)], fill)
        eye(16, 56, 5.5)
        lw(0.6)
        for i in range(5):
            yy = 30 - i * 11
            curve(16 - i * 3, yy, 22 - i * 3, yy - 3, 26 - i * 3, yy - 6, 28 - i * 3, yy - 10)
        lw(1)


def jellyfish(x, y, s=1.0, fill=PINK):
    with T(x, y, s):
        for i, tx in enumerate((-24, -10, 6, 20)):
            pts = [(tx + 6 * math.sin(k + i), -k * 16, 8 - k * 1.2) for k in range(6)]
            tube(pts, fill)
        p = P()
        p.moveTo(-40, 0)
        p.curveTo(-40, 56, 40, 56, 40, 0)
        for i in range(5):
            x0 = 40 - i * 16
            p.curveTo(x0 - 2, -8, x0 - 14, -8, x0 - 16, 0)
        p.close()
        draw(p, fill)
        eye(-12, 20, 6)
        eye(12, 20, 6)
        smile(0, 10, 7, 5)


def eel(x, y, s=1.0, flip=False, fill=GREEN):
    with T(x, y, s, flip):
        tube([(-90, -10, 4), (-60, 10, 12), (-30, -10, 18), (0, 10, 22), (30, 0, 24), (50, 4, 22)], fill)
        eye(46, 10, 6)
        smile(54, 0, 5, 3)


# ---------------------------------------------------------------- gear

def bobber(x, y, s=1.0):
    with T(x, y, s):
        line((0, 16), (0, 28))
        circle(0, 0, 16, 'w')
        p = P()
        p.moveTo(16, 0)
        p.arc(-16, -16, 16, 16, startAng=0, extent=180)
        p.close()
        draw(p, RED)
        line((-16, 0), (16, 0))
        line((0, -16), (0, -24))


def hook(x, y, s=1.0, rot=0):
    with T(x, y, s, rot=rot):
        lw(0.9)
        p = P()
        p.moveTo(0, 30)
        p.lineTo(0, -2)
        p.curveTo(0, -18, 22, -18, 22, -2)
        p.lineTo(18, 4)
        G.c.drawPath(p, stroke=1, fill=0)
        lw(1)
        circle(0, 34, 4, 'w')


def worm(x, y, s=1.0, flip=False, fill=PINK, rot=0):
    with T(x, y, s, flip, rot):
        tube([(-50, 0, 12), (-30, 12, 14), (-10, -4, 16), (12, 10, 18), (30, 18, 20)], fill)
        lw(0.5)
        for bx, by in ((-30, 12), (-10, -4), (8, 8)):
            curve(bx - 2, by - 7, bx + 1, by - 2, bx + 1, by + 2, bx - 2, by + 7)
        lw(1)
        dot_eye(28, 22, 2.5, 3.5)
        dot_eye(36, 21, 2.5, 3.5)
        smile(33, 13, 4, 3)


def rod(x0, y0, x1, y1, reel=True):
    """Draws a rod from butt (x0,y0) to tip (x1,y1) in current space."""
    lw(1.4)
    line((x0, y0), (x0 + (x1 - x0) * .35, y0 + (y1 - y0) * .35))
    lw(0.8)
    line((x0 + (x1 - x0) * .35, y0 + (y1 - y0) * .35), (x1, y1))
    lw(1)
    if reel:
        rx, ry = x0 + (x1 - x0) * .12, y0 + (y1 - y0) * .12
        circle(rx, ry - 9, 8, GRAY)
        circle(rx, ry - 9, 2.5, 'w')


def fishing_line(x0, y0, x1, y1, sag=0):
    lw(0.45)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - sag
    curve(x0, y0, mx, my, mx, my, x1, y1)
    lw(1)


def bucket(x, y, s=1.0, fill=BLUE, fish_in=True, label=None):
    with T(x, y, s):
        p = P()
        p.moveTo(-40, 70)
        p.curveTo(-40, 120, 40, 120, 40, 70)
        lw(0.9)
        G.c.drawPath(p, stroke=1, fill=0)
        lw(1)
        if fish_in:
            fish(-12, 76, 0.42, rot=70, kind='spots', fill=ORANGE, fill2=YELLOW)
            fish(14, 74, 0.4, flip=True, rot=-65, kind='scales', fill=GREEN, fill2=LIME)
        poly([(-44, 70), (-34, 0), (34, 0), (44, 70)], fill)
        ellipse(0, 70, 44, 8, 'w')
        lw(0.7)
        line((-41, 50), (41, 50))
        line((-37, 18), (37, 18))
        lw(1)
        circle(-42, 64, 3, 'w')
        circle(42, 64, 3, 'w')


def net(x, y, s=1.0, rot=0):
    with T(x, y, s, rot=rot):
        tube([(0, -10, 10), (0, -110, 12)], WOOD)
        bag = P()
        bag.moveTo(-36, 30)
        bag.curveTo(-40, -6, -10, -30, 4, -40)
        bag.curveTo(20, -20, 40, -6, 36, 30)
        bag.close()
        draw(bag, 'w')
        with clip(bag):
            lw(0.45)
            for i in range(-12, 13):
                line((i * 7 - 40, -50), (i * 7 + 40, 40))
                line((i * 7 + 40, -50), (i * 7 - 40, 40))
            lw(1)
        ellipse(0, 30, 38, 10, None)


def tackle_box(x, y, s=1.0):
    with T(x, y, s):
        poly([(-90, 70), (-100, 140), (100, 140), (90, 70)], GREEN)
        lw(0.7)
        line((-80, 100), (80, 100))
        lw(1)
        rrect(-95, 0, 190, 72, 8, GREEN)
        rrect(-88, 50, 176, 34, 4, 'w')
        for i in range(1, 4):
            line((-88 + i * 44, 50), (-88 + i * 44, 84))
        rrect(-20, 26, 40, 14, 4, GRAY)
        # lures
        fish(-66, 70, 0.25, kind='stripes', fill=RED, fill2=YELLOW)
        bobber(-22, 66, 0.55)
        hook(18, 56, 0.6)
        worm(66, 68, 0.32)
        hook(30, 62, 0.45, rot=-20)


def bait_can(x, y, s=1.0):
    with T(x, y, s):
        worm(-30, 110, 0.6, fill=PINK, rot=50)
        worm(26, 112, 0.55, flip=True, fill=PINK, rot=45)
        worm(-2, 100, 0.5, fill=PINK, rot=80)
        rrect(-46, 0, 92, 96, 6, RED)
        ellipse(0, 96, 46, 10, 'w')
        rrect(-46, 30, 92, 38, 0, 'w')
        G.c.setFont('Lucky', 22)
        G.c.setFillColor(F('w'))
        lw(0.35)
        G.c.drawCentredString(0, 41, 'WORMS', mode=2)
        lw(1)


def hat(x, y, s=1.0, fill=GREEN, band=YELLOW):
    with T(x, y, s):
        ellipse(0, 0, 120, 26, fill)
        p = P()
        p.moveTo(-70, 0)
        p.curveTo(-74, 110, 74, 110, 70, 0)
        p.curveTo(40, -10, -40, -10, -70, 0)
        p.close()
        draw(p, fill)
        p = P()
        p.moveTo(-72, 6); p.curveTo(-40, -6, 40, -6, 72, 6)
        p.lineTo(72, 30); p.curveTo(40, 18, -40, 18, -73, 30); p.close()
        draw(p, band)


# ---------------------------------------------------------------- boats etc

def rowboat(x, y, s=1.0, flip=False, fill=RED, oar=True):
    with T(x, y, s, flip):
        if oar:
            tube([(-40, 30, 6), (-110, -16, 6)], WOOD)
            with T(-112, -18, 1, rot=34):
                ellipse(0, 0, 18, 7, WOOD)
        p = P()
        p.moveTo(-84, 24)
        p.lineTo(90, 24)
        p.curveTo(80, -2, 60, -24, 40, -26)
        p.lineTo(-44, -26)
        p.curveTo(-64, -24, -80, -4, -84, 24)
        p.close()
        draw(p, fill)
        with clip(p):
            lw(0.7)
            curve(-90, 2, -40, -2, 40, -2, 90, 2)
            lw(1)
            rrect(-100, 14, 200, 10, 0, 'w')
        rrect(-90, 22, 184, 10, 5, 'w')
        if G.color:
            pass


def sailboat(x, y, s=1.0, flip=False, fill=RED, sail='w'):
    with T(x, y, s, flip):
        line((0, 20), (0, 190))
        poly([(6, 34), (6, 182), (86, 40)], sail)
        poly([(-6, 50), (-6, 170), (-62, 50)], sail)
        poly([(0, 190), (0, 206), (22, 198)], YELLOW)
        p = P()
        p.moveTo(-96, 32)
        p.lineTo(110, 32)
        p.curveTo(90, 4, 70, -18, 50, -20)
        p.lineTo(-56, -20)
        p.curveTo(-76, -18, -90, 0, -96, 32)
        p.close()
        draw(p, fill)
        with clip(p):
            rrect(-110, 6, 230, 10, 0, 'w')
        for cx in (-40, 0, 40):
            circle(cx, -3, 5, 'w')


def kayak(x, y, s=1.0, fill=YELLOW):
    with T(x, y, s):
        p = P()
        p.moveTo(-120, 10)
        p.curveTo(-60, 22, 60, 22, 120, 10)
        p.curveTo(60, -16, -60, -16, -120, 10)
        p.close()
        draw(p, fill)
        ellipse(0, 14, 30, 7, 'w')
        lw(0.6)
        line((-120, 10), (120, 10))
        lw(1)


def dock(x0, x1, y, h=16, posts=None, depth=60, fill=WOOD):
    posts = posts if posts is not None else [x0 + 20, (x0 + x1) / 2, x1 - 20]
    for px in posts:
        rrect(px - 7, y - depth, 14, depth, 3, DBROWN)
    rrect(x0, y - h, x1 - x0, h, 3, fill)
    lw(0.6)
    k = x0 + 30
    while k < x1:
        line((k, y - h), (k, y))
        k += 30
    lw(1)


def lighthouse(x, y, s=1.0):
    with T(x, y, s):
        body = polyp([(-34, 0), (34, 0), (20, 150), (-20, 150)])
        draw(body, 'w')
        with clip(body):
            for y0 in (20, 80):
                rrect(-50, y0, 100, 30, 0, RED)
        draw(body, None)
        rrect(-12, 2, 24, 34, 10, BROWN)
        circle(0, 110, 7, LBLUE)
        rrect(-30, 150, 60, 10, 3, NAVY)
        rrect(-18, 160, 36, 30, 3, YELLOW)
        lw(0.6)
        line((0, 160), (0, 190))
        lw(1)
        p = P()
        p.moveTo(-24, 190); p.curveTo(-20, 214, 20, 214, 24, 190); p.close()
        draw(p, RED)
        line((0, 210), (0, 222))
        lw(0.6)
        for a in (-12, 0, 12):
            line((-26, 175 + a * .3), (-70, 175 + a * 2.2))
            line((26, 175 + a * .3), (70, 175 + a * 2.2))
        lw(1)


def tent(x, y, s=1.0, fill=ORANGE):
    with T(x, y, s):
        poly([(-80, 0), (0, 100), (80, 0)], fill)
        poly([(0, 0), (0, 100), (-40, 0)], YELLOW)
        poly([(0, 100), (-8, 112), (8, 112)], fill)
        line((0, 100), (0, 116))
        line((-80, 0), (-96, -6))
        line((80, 0), (96, -6))


def campfire(x, y, s=1.0):
    with T(x, y, s):
        with T(0, 6, 1, rot=15):
            rrect(-40, -7, 80, 14, 7, BROWN)
        with T(0, 6, 1, rot=-15):
            rrect(-40, -7, 80, 14, 7, BROWN)
        p = P()
        p.moveTo(-26, 14)
        p.curveTo(-36, 40, -16, 50, -14, 70)
        p.curveTo(-6, 56, 0, 60, 2, 86)
        p.curveTo(12, 66, 22, 60, 20, 46)
        p.curveTo(30, 54, 28, 30, 26, 14)
        p.close()
        draw(p, ORANGE)
        p = P()
        p.moveTo(-12, 14)
        p.curveTo(-16, 30, -6, 34, 0, 50)
        p.curveTo(8, 36, 14, 30, 12, 14)
        p.close()
        draw(p, YELLOW)
        for i in range(-3, 4):
            ellipse(i * 15, 0, 9, 6, GRAY)


def sign(x, y, s=1.0, text="GONE FISHIN'", font='Lucky', size=34):
    with T(x, y, s):
        rrect(-12, 0, 24, 140, 3, WOOD)
        p = P()
        rrect(-170, 110, 340, 110, 14, WOOD)
        lw(0.6)
        curve(-150, 130, -100, 136, -60, 126, -20, 132)
        curve(60, 200, 100, 206, 130, 198, 150, 204)
        lw(1)
        G.c.setFont(font, size)
        G.c.setFillColor(F('w'))
        lw(0.5)
        G.c.drawCentredString(0, 148, text, mode=2)
        lw(1)
        for nx, ny in ((-155, 205), (155, 205), (-155, 125), (155, 125)):
            circle(nx, ny, 3, 'w')


def trophy(x, y, s=1.0, fill=YELLOW):
    with T(x, y, s):
        rrect(-70, 0, 140, 28, 6, BROWN)
        rrect(-50, 28, 100, 22, 4, BROWN)
        rrect(-14, 50, 28, 50, 4, fill)
        for sgn in (-1, 1):
            p = P()
            p.moveTo(sgn * 60, 210)
            p.curveTo(sgn * 120, 210, sgn * 110, 130, sgn * 46, 130)
            p.lineTo(sgn * 50, 146)
            p.curveTo(sgn * 92, 150, sgn * 92, 196, sgn * 60, 194)
            p.close()
            draw(p, fill)
        p = P()
        p.moveTo(-70, 220)
        p.lineTo(70, 220)
        p.curveTo(70, 140, 30, 100, 0, 100)
        p.curveTo(-30, 100, -70, 140, -70, 220)
        p.close()
        draw(p, fill)
        ellipse(0, 220, 70, 10, fill)
        star(0, 160, 26, 'w')


def umbrella(x, y, s=1.0, fill=RED):
    with T(x, y, s):
        p = P()
        p.moveTo(0, 0); p.lineTo(0, -70); p.curveTo(0, -84, 18, -84, 18, -70)
        lw(1.2)
        G.c.drawPath(p, stroke=1, fill=0)
        lw(1)
        p = P()
        p.moveTo(-80, 0)
        p.curveTo(-80, 70, 80, 70, 80, 0)
        for i in range(4):
            x0 = 80 - i * 40
            p.curveTo(x0 - 6, 10, x0 - 34, 10, x0 - 40, 0)
        p.close()
        draw(p, fill)
        lw(0.6)
        for xx in (-40, 0, 40):
            curve(0, 52, xx * .4, 40, xx * .9, 20, xx, 2)
        lw(1)
        line((0, 52), (0, 62))


def treasure(x, y, s=1.0):
    with T(x, y, s):
        for cx, cy in ((-40, 64), (-16, 72), (12, 70), (36, 64), (0, 62)):
            circle(cx, cy, 11, YELLOW)
        rrect(-70, 0, 140, 64, 6, BROWN)
        p = P()
        p.moveTo(-70, 64)
        p.curveTo(-70, 70, -68, 90, -84, 112)
        p.curveTo(-40, 140, 40, 140, 56, 112)
        p.curveTo(66, 92, 70, 70, 70, 64)
        p.close()
        p = P()
        with T(-70, 64, 1, rot=24):
            p = P()
            p.moveTo(0, 0)
            p.curveTo(0, 50, 140, 50, 140, 0)
            p.close()
            draw(p, BROWN)
            rrect(0, -4, 140, 10, 3, YELLOW)
        rrect(-70, 54, 140, 12, 3, YELLOW)
        rrect(-60, 0, 14, 64, 0, YELLOW)
        rrect(46, 0, 14, 64, 0, YELLOW)
        rrect(-12, 30, 24, 28, 4, YELLOW)
        circle(0, 44, 4, 'K')


def anchor(x, y, s=1.0, rot=0):
    with T(x, y, s, rot=rot):
        tube([(-60, 30, 12), (-50, 6, 14), (-26, -16, 14), (0, -24, 14), (26, -16, 14),
              (50, 6, 14), (60, 30, 12)], GRAY)
        poly([(-60, 22), (-74, 40), (-48, 40)], GRAY)
        poly([(60, 22), (74, 40), (48, 40)], GRAY)
        rrect(-8, -26, 16, 140, 6, GRAY)
        rrect(-36, 78, 72, 14, 7, GRAY)
        circle(0, 124, 13, GRAY)
        circle(0, 124, 6, 'w')


def fishbowl(x, y, s=1.0):
    with T(x, y, s):
        p = P()
        p.moveTo(-50, 150)
        p.curveTo(-150, 120, -130, 0, 0, 0)
        p.curveTo(130, 0, 150, 120, 50, 150)
        p.close()
        draw(p, 'w')
        with clip(p):
            water(-160, 160, 118, -10, 3, 40, LBLUE)
            pebbles(-90, 90, 14, 9, 3)
            castle(-50, 16, 0.55)
            seaweed(60, 14, 70, 1, 10, GREEN, 12)
            fish(20, 66, 0.55, kind='belly', fill=ORANGE, fill2=ORANGE, tail='fancy')
            bubbles(64, 86, 0.8)
        draw(p, None)
        ellipse(0, 150, 50, 8, 'w')
        rrect(-90, -14, 180, 18, 6, BROWN)


def castle(x, y, s=1.0, fill=GRAY):
    with T(x, y, s):
        rrect(-50, 0, 100, 70, 0, fill)
        for tx in (-56, 34):
            rrect(tx, 0, 22, 110, 0, fill)
            for k in range(3):
                rrect(tx + k * 8 - 1, 110, 6, 10, 0, fill)
        p = P()
        p.moveTo(-14, 0); p.lineTo(-14, 30); p.curveTo(-14, 46, 14, 46, 14, 30); p.lineTo(14, 0)
        p.close()
        draw(p, BROWN)
        rrect(-40, 46, 12, 14, 6, 'w')
        rrect(28, 46, 12, 14, 6, 'w')


def chair(x, y, s=1.0):
    pass


# ---------------------------------------------------------------- characters

def _arm(sh, el, hand, sleeve=None, skin=SKIN, w=12):
    tube([(*sh, w), (*el, w), (*hand, w * 0.9)], skin)
    circle(hand[0], hand[1], w * 0.62, skin)


def kid(x, y, s=1.0, flip=False, pose='stand', hat_style='bucket', hair='short',
        shirt=RED, pants=BLUE, hatc=GREEN, rod_tip=(150, 230), holding='rod',
        other_arm='down', face='happy'):
    """Returns page coords of rod tip (if any). Origin: feet (stand) or seat (sit)."""
    tip = None
    with T(x, y, s, flip):
        base = 0 if pose == 'stand' else -70
        with T(0, base, 1):
            if pose == 'stand':
                for sx in (-12, 12):
                    tube([(sx, 46, 13), (sx, 10, 13)], SKIN)
                    ellipse(sx + (4 if sx > 0 else -4), 5, 14, 8, BROWN)
                p = P()
                p.moveTo(-27, 76); p.lineTo(27, 76); p.lineTo(28, 38); p.lineTo(4, 38)
                p.lineTo(0, 52); p.lineTo(-4, 38); p.lineTo(-28, 38); p.close()
                draw(p, pants)
            elif pose == 'sit':
                for dx in (-8, 4):
                    tube([(dx + 52, 72, 13), (dx + 54, 34, 12)], SKIN)
                    ellipse(dx + 60, 28, 14, 8, BROWN)
                    tube([(dx, 80, 24), (dx + 50, 78, 22)], pants)
            # pigtails / ears behind head
            if hair == 'pigtails':
                for sx in (-1, 1):
                    ellipse(sx * 40, 150, 11, 16, BROWN)
                    circle(sx * 33, 162, 4, PINK)
            circle(-33, 158, 7, SKIN)
            circle(33, 158, 7, SKIN)
            # back arm
            if other_arm == 'down':
                _arm((-22, 118), (-32, 98), (-34, 78))
            elif other_arm == 'up':
                _arm((-22, 118), (-40, 132), (-52, 152))
            # torso
            rrect(-27, 70, 54, 56, 14, shirt)
            lw(0.6)
            line((-27, 100), (27, 100))
            lw(1)
            # head
            circle(0, 160, 34, SKIN)
            if hair in ('short', 'pigtails'):
                p = P()
                p.moveTo(-33, 166)
                p.curveTo(-34, 196, 34, 196, 33, 166)
                p.curveTo(20, 176, 6, 172, 0, 180)
                p.curveTo(-8, 172, -22, 176, -33, 166)
                p.close()
                draw(p, BROWN)
            if face == 'happy':
                dot_eye(-12, 162)
                dot_eye(12, 162)
                p = P()
                p.moveTo(-11, 147); p.curveTo(-6, 136, 6, 136, 11, 147); p.close()
                draw(p, 'w')
            else:
                dot_eye(-12, 162)
                dot_eye(12, 162)
                circle(0, 142, 6, 'w')
            lw(0.5)
            circle(-21, 150, 6, None)
            circle(21, 150, 6, None)
            lw(1)
            if hat_style == 'bucket':
                p = P()
                p.moveTo(-30, 176); p.curveTo(-30, 210, 30, 210, 30, 176); p.close()
                draw(p, hatc)
                ellipse(0, 177, 44, 8, hatc)
                lw(0.6)
                line((-29, 186), (29, 186))
                lw(1)
            elif hat_style == 'cap':
                p = P()
                p.moveTo(26, 176); p.curveTo(46, 178, 58, 176, 60, 170)
                p.curveTo(48, 166, 30, 168, 20, 172); p.close()
                draw(p, hatc)
                p = P()
                p.moveTo(-33, 172); p.curveTo(-32, 206, 32, 206, 33, 172)
                p.curveTo(10, 176, -10, 176, -33, 172); p.close()
                draw(p, hatc)
                circle(0, 198, 4, hatc)
            # front arm + rod
            if holding == 'rod':
                rod(28, 84, rod_tip[0], rod_tip[1])
                _arm((22, 118), (38, 104), (50, 108))
                tip = (rod_tip[0], rod_tip[1] + base)
            elif holding == 'fish':
                _arm((22, 118), (40, 120), (52, 140))
            elif holding == 'wave':
                _arm((22, 118), (40, 140), (48, 166))
            elif holding == 'bucket':
                bucket(40, 34, 0.45, fish_in=False)
                _arm((22, 118), (32, 96), (38, 72))
            elif holding == 'umbrella':
                _arm((22, 118), (38, 112), (48, 124))
            elif holding == 'paddle':
                pass
            else:
                _arm((22, 118), (32, 98), (34, 78))
    if tip:
        return gpt(x, y, s, flip, tip)
    return None


def critter(x, y, s=1.0, flip=False, kind='bear', fill=BROWN, rod_tip=(140, 210),
            holding='rod', hatc=None):
    """Sitting animal with an optional fishing rod. Origin = seat bottom."""
    light = {'bear': '#d9a571', 'cat': 'w', 'dog': 'w', 'raccoon': 'w'}[kind]
    with T(x, y, s, flip):
        if kind == 'cat':
            tube([(-34, 20, 12), (-62, 30, 11), (-70, 64, 10), (-58, 88, 8)], fill)
        elif kind == 'raccoon':
            tail = [(-30, 18, 26), (-62, 26, 28), (-80, 52, 24), (-76, 80, 14)]
            tp = polyp(tube_pts(tail))
            draw(tp, fill)
            with clip(tp):
                for k in range(4):
                    with T(-50 - k * 10, 20 + k * 18, 1, rot=-50):
                        rrect(-30, -4, 60, 8, 0, '#555555')
        elif kind == 'dog':
            tube([(-34, 26, 10), (-52, 48, 8), (-56, 66, 6)], fill)
        ellipse(0, 50, 40, 50, fill)
        ellipse(4, 42, 24, 32, light)
        for fx in (-20, 22):
            ellipse(fx, 6, 18, 10, fill)
        # head
        hy = 118
        if kind == 'bear':
            for ex in (-28, 28):
                circle(ex, hy + 30, 13, fill)
                circle(ex, hy + 30, 6, light)
        elif kind in ('cat', 'raccoon'):
            for sx in (-1, 1):
                poly([(sx * 34, hy + 10), (sx * 30, hy + 52), (sx * 8, hy + 32)], fill)
                if kind == 'cat':
                    poly([(sx * 28, hy + 18), (sx * 27, hy + 40), (sx * 16, hy + 30)], PINK)
        circle(0, hy, 36, fill)
        if kind == 'dog':
            for sx in (-1, 1):
                with T(sx * 34, hy + 8, 1, rot=sx * 18):
                    ellipse(0, 0, 12, 26, DBROWN)
        if kind == 'raccoon':
            p = P()
            p.moveTo(-34, hy + 8)
            p.curveTo(-30, hy + 22, -8, hy + 18, 0, hy + 8)
            p.curveTo(8, hy + 18, 30, hy + 22, 34, hy + 8)
            p.curveTo(30, hy - 8, 8, hy - 6, 0, hy - 2)
            p.curveTo(-8, hy - 6, -30, hy - 8, -34, hy + 8)
            p.close()
            draw(p, '#555555')
        ellipse(0, hy - 14, 18, 13, light)
        ellipse(0, hy - 7, 7, 5, 'K', stroke=False)
        smile(0, hy - 18, 6, 4)
        eye(-13, hy + 8, 6, (0.2, 0.1))
        eye(13, hy + 8, 6, (0.2, 0.1))
        if kind == 'cat':
            lw(0.5)
            for sgn in (-1, 1):
                line((sgn * 14, hy - 12), (sgn * 40, hy - 6))
                line((sgn * 14, hy - 16), (sgn * 40, hy - 18))
            lw(1)
        if hatc:
            p = P()
            p.moveTo(-30, hy + 22); p.curveTo(-30, hy + 54, 30, hy + 54, 30, hy + 22); p.close()
            draw(p, hatc)
            ellipse(0, hy + 23, 42, 7, hatc)
        tip = None
        if holding == 'rod':
            rod(14, 34, rod_tip[0], rod_tip[1])
            tube([(26, 80, 16), (38, 62, 15), (36, 50, 14)], fill)
            circle(36, 48, 9, fill)
            tip = rod_tip
        elif holding == 'fish':
            tube([(26, 80, 16), (44, 90, 15), (52, 110, 14)], fill)
            circle(52, 112, 9, fill)
    return gpt(x, y, s, flip, tip) if tip else None


def penguin(x, y, s=1.0, flip=False, rod_tip=(130, 180), holding='rod', scarf=RED):
    with T(x, y, s, flip):
        for fx in (-16, 16):
            ellipse(fx, 4, 16, 7, ORANGE)
        p = smooth_path([(0, 150), (34, 128), (44, 60), (34, 10), (0, 2), (-34, 10), (-44, 60), (-34, 128)])
        draw(p, NAVY)
        p2 = smooth_path([(0, 112), (22, 100), (30, 56), (22, 16), (0, 8), (-22, 16), (-30, 56), (-22, 100)])
        draw(p2, 'w')
        with T(0, 0, 1):
            tube([(-30, 108, 18), (30, 108, 18)], scarf)
            tube([(18, 104, 12), (24, 80, 10)], scarf)
        eye(-10, 128, 5.5)
        eye(10, 128, 5.5)
        poly([(-8, 118), (0, 108), (8, 118)], ORANGE)
        tube([(-36, 90, 14), (-48, 60, 10), (-48, 46, 5)], NAVY)
        tip = None
        if holding == 'rod':
            rod(26, 54, *rod_tip)
            tube([(34, 92, 14), (44, 70, 11), (40, 60, 7)], NAVY)
            tip = rod_tip
        else:
            tube([(36, 90, 14), (48, 60, 10), (48, 46, 5)], NAVY)
    return gpt(x, y, s, flip, tip) if tip else None


def frog(x, y, s=1.0, flip=False, rod_tip=(120, 160), holding='rod', fill=GREEN):
    with T(x, y, s, flip):
        for sgn in (-1, 1):
            ellipse(sgn * 34, 16, 26, 16, fill)
            ellipse(sgn * 52, 2, 18, 6, fill)
        ellipse(0, 40, 44, 38, fill)
        ellipse(0, 34, 28, 24, LIME)
        ellipse(0, 86, 46, 28, fill)
        for sgn in (-1, 1):
            circle(sgn * 24, 110, 16, fill)
            eye(sgn * 24, 112, 10)
        p = P()
        p.moveTo(-30, 84); p.curveTo(-16, 64, 16, 64, 30, 84)
        G.c.drawPath(p, stroke=1, fill=0)
        lw(0.5)
        circle(-32, 74, 6, None)
        circle(32, 74, 6, None)
        lw(1)
        tip = None
        if holding == 'rod':
            rod(10, 22, *rod_tip)
            tube([(30, 52, 12), (40, 36, 11), (34, 30, 8)], fill)
            circle(32, 30, 8, fill)
            tip = rod_tip
        tube([(-30, 52, 12), (-40, 34, 11), (-32, 24, 8)], fill)
    return gpt(x, y, s, flip, tip) if tip else None


def duck(x, y, s=1.0, flip=False, fill=YELLOW, swim=True):
    with T(x, y, s, flip):
        smooth([(-58, 46), (-40, 18), (-10, 4), (30, 6), (50, 22), (42, 40), (10, 36), (-30, 32)], fill)
        tube([(26, 30, 20), (30, 56, 17)], fill)
        circle(32, 70, 20, fill)
        p = P()
        p.moveTo(46, 72); p.curveTo(60, 74, 70, 70, 72, 64); p.curveTo(62, 60, 52, 62, 46, 64); p.close()
        draw(p, ORANGE)
        eye(36, 76, 5)
        p = P()
        p.moveTo(-26, 30); p.curveTo(-14, 12, 14, 12, 20, 26); p.curveTo(4, 36, -12, 36, -26, 30); p.close()
        draw(p, fill)
        lw(0.5)
        curve(-14, 26, -4, 20, 4, 20, 12, 24)
        lw(1)


def pelican(x, y, s=1.0, flip=False, fill='w'):
    with T(x, y, s, flip):
        for fx in (-10, 10):
            line((fx, 0), (fx, 30))
            ellipse(fx + 6, 0, 12, 4, ORANGE)
        p = smooth_path([(-50, 60), (-20, 96), (30, 90), (40, 50), (10, 28), (-30, 30)])
        draw(p, fill)
        p = P()
        p.moveTo(-40, 60); p.curveTo(-20, 80, 10, 74, 24, 56); p.curveTo(0, 50, -26, 46, -40, 60); p.close()
        draw(p, fill)
        tube([(26, 80, 20), (34, 116, 16), (30, 140, 18)], fill)
        circle(32, 150, 20, fill)
        eye(38, 156, 5)
        p = P()
        p.moveTo(48, 152); p.lineTo(120, 136); p.lineTo(118, 130)
        p.curveTo(90, 100, 60, 110, 46, 140); p.close()
        draw(p, YELLOW)
        lw(0.5)
        line((48, 146), (118, 132))
        lw(1)


def seagull(x, y, s=1.0, flip=False):
    with T(x, y, s, flip):
        for fx in (-6, 6):
            line((fx, 0), (fx, 16))
        p = smooth_path([(-40, 30), (-10, 44), (24, 40), (26, 20), (0, 14), (-30, 22)])
        draw(p, 'w')
        p = P()
        p.moveTo(-36, 32); p.curveTo(-16, 42, 6, 38, 14, 28); p.curveTo(-4, 24, -24, 24, -36, 32); p.close()
        draw(p, LGRAY)
        circle(22, 50, 13, 'w')
        dot_eye(26, 53, 2.5, 3)
        poly([(33, 50), (48, 46), (33, 44)], YELLOW)


def dog(x, y, s=1.0, flip=False, fill=WOOD):
    return critter(x, y, s, flip, 'dog', fill, holding=None)


def dragonfly(x, y, s=1.0, rot=0):
    with T(x, y, s, rot=rot):
        for sgn in (-1, 1):
            with T(sgn * 4, 8, 1, rot=sgn * 10):
                ellipse(sgn * 32, 0, 32, 10, LBLUE)
            with T(sgn * 4, -4, 1, rot=-sgn * 14):
                ellipse(sgn * 28, 0, 28, 8, LBLUE)
        tube([(0, 10, 10), (0, -70, 5)], TEAL)
        circle(0, 18, 10, TEAL)
        eye(-5, 22, 4)
        eye(5, 22, 4)


def snowman(x, y, s=1.0):
    with T(x, y, s):
        circle(0, 40, 42, 'w')
        circle(0, 106, 30, 'w')
        circle(0, 156, 22, 'w')
        dot_eye(-8, 162, 3, 3)
        dot_eye(8, 162, 3, 3)
        poly([(0, 154), (24, 150), (0, 148)], ORANGE)
        for by in (96, 112):
            circle(0, by, 3.5, 'K')
        rrect(-24, 172, 48, 6, 2, NAVY)
        rrect(-16, 176, 32, 30, 3, NAVY)
        tube([(-24, 132, 10), (24, 132, 10)], RED)


def igloo(x, y, s=1.0):
    pass
