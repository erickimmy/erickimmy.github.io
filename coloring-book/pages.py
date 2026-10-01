"""The 50 coloring-page scenes. Each draws inside the page frame."""
from lib import *

L, R, B, TOP = 36, 576, 108, 756
CX = (L + R) / 2


def surface(y, amp=5, wl=70, fill=WATER, phase=0):
    return water(L - 30, R + 30, y, B - 30, amp, wl, fill, phase)


def sky_bits(sun_xy=(120, 660), clouds=((330, 690, 1.0), (490, 640, 0.8)), birds=()):
    if sun_xy:
        sun(*sun_xy, 0.85)
    for cx, cy, cs in clouds:
        cloud(cx, cy, cs)
    for bx, by in birds:
        bird(bx, by, 1.2)


def sea_floor(y=150, seed=2):
    ground(L - 30, R + 30, [(L - 30, y), (150, y + 14), (300, y - 6), (450, y + 12), (R + 30, y)],
           B - 30, SAND)


# ------------------------------------------------------------------ 1-10

def p_gone_fishing():
    sky_bits(birds=((250, 640), (285, 660)))
    surface(380)
    fish(135, 470, 0.8, rot=40, kind='scales', fill=ORANGE)
    ripple(120, 384, 34)
    tip = kid(330, 400, 1.15, pose='boat', rod_tip=(150, 190))
    rowboat(320, 380, 1.35)
    bob = (500, 386)
    fishing_line(*tip, bob[0], bob[1] + 28, 20)
    bobber(*bob, 0.9)
    ripple(500, 376, 30)
    fish(170, 240, 0.9, kind='stripes', fill=ORANGE, fill2='w')
    fish(450, 200, 0.8, flip=True, kind='spots', fill=GREEN, fill2=LIME)
    bubbles(260, 250, 1.2)
    seaweed(70, B, 140, 1.2)
    seaweed(540, B, 120, 1.2)
    seaweed(560, B, 80, 1)


def p_hello_fishy():
    fish(CX + 20, 450, 3.2, kind='scales', fill=ORANGE, fill2=YELLOW)
    bubbles(500, 560, 2.2)
    bubbles(110, 600, 1.6, ((0, 0, 6), (14, 18, 4)))
    seaweed(80, B, 200, 1.4)
    seaweed(130, B, 140, 1.2)
    seaweed(520, B, 170, 1.3)
    pebbles(L, R, B + 10, 12, 4)


def p_my_gear():
    net(110, 520, 1.0, rot=12)
    with T(0, 0, 1):
        rod(520, 130, 380, 720, reel=True)
    fishing_line(380, 720, 300, 548, -20)
    bobber(300, 520, 2.2)
    lw(0.45)
    line((300, 467), (300, 452))
    lw(1)
    hook(300, 360, 2.6)
    worm(150, 330, 1.1)
    tackle_box(180, 150, 0.85)


def p_wiggly_worm():
    bait_can(CX, 150, 2.6)
    flower(80, B, 1.4, PINK, 60)
    flower(530, B, 1.4, YELLOW, 50)
    grass(130, B, 1.6)
    grass(480, B, 1.6)
    sun(500, 670, 0.8)
    cloud(150, 680, 1.1)


def p_off_to_lake():
    sky_bits(sun_xy=(480, 670), clouds=((150, 690, 1.0),))
    mountains(L, R, 420, [(140, 170, 140), (330, 220, 150), (520, 160, 130)])
    surface(420, 3, 90)
    ground(L - 30, R + 30, [(L - 30, 360), (200, 380), (400, 350), (R + 30, 370)], B - 30, GRASS)
    pine(80, 340, 1.1)
    pine(540, 350, 1.2)
    kid(260, 160, 1.45, holding='rod', rod_tip=(110, 330), hat_style='cap', hatc=RED, shirt=YELLOW)
    bucket(450, 150, 1.0)
    flower(110, 140, 1.2, PINK, 30)
    flower(530, 130, 1.2, YELLOW, 30)
    grass(160, 130, 1.3)
    grass(360, 120, 1.3)


def p_dock_day():
    sky_bits(sun_xy=(110, 670), clouds=((300, 680, 0.9), (480, 700, 0.8)))
    pine(470, 440, 1.0)
    pine(530, 440, 0.8)
    surface(430)
    dock(L - 20, 330, 470, 18, posts=[60, 180, 300], depth=120)
    tip = kid(170, 470, 1.25, pose='sit', hair='pigtails', hat_style='none', shirt=PURPLE,
              rod_tip=(140, 200))
    fishing_line(*tip, 470, 420, 30)
    bobber(470, 412, 0.9)
    ripple(470, 402, 28)
    fish(430, 270, 1.0, flip=True, kind='bass', fill=GREEN, fill2=LIME)
    fish(200, 200, 0.7, kind='spots')
    bubbles(360, 300)
    seaweed(540, B, 160, 1.2)
    pebbles(L, R, B + 6, 10)


def p_bear_fishing():
    sky_bits(sun_xy=None, clouds=((150, 690, 1.0), (430, 700, 1.1)))
    pine(470, 470, 1.4)
    pine(540, 480, 1.1)
    surface(460)
    rock(200, 380, 260, 140, GRAY)
    tip = critter(200, 430, 1.4, kind='bear', rod_tip=(150, 200), hatc=RED)
    fishing_line(*tip, 470, 440, 20)
    bobber(470, 432, 0.9)
    fish(430, 300, 1.0, flip=True, kind='scales', fill=ORANGE)
    fish(140, 220, 0.8, kind='stripes')
    fish(470, 170, 0.6, flip=True, kind='spots')
    seaweed(560, B, 150, 1.1)


def p_bubble_trouble():
    puffer(CX - 40, 470, 2.2)
    fish(470, 250, 1.2, flip=True, kind='belly', fill=PINK, fill2=PURPLE, mood='o')
    for bx, by, s in ((480, 400, 1.8), (520, 520, 1.3), (440, 640, 1.6), (120, 220, 1.3), (180, 640, 1.0)):
        bubbles(bx, by, s)
    seaweed(80, B, 160, 1.2)
    coral(250, B, 1.4)
    pebbles(L, R, B + 6, 12, 7)


def p_tackle_box():
    tackle_box(CX, 190, 2.4)
    bobber(110, 650, 1.8)
    bobber(220, 610, 1.3)
    hook(500, 600, 2.0, rot=-15)
    fish(360, 650, 0.8, kind='stripes', fill=RED)
    worm(480, 150, 0.8, flip=True)


def p_kitty_catch():
    sky_bits(sun_xy=(480, 670), clouds=((160, 690, 1.0),))
    surface(420)
    dock(L - 20, 360, 460, 18, posts=[70, 200, 330], depth=110)
    tip = critter(200, 460, 1.35, kind='cat', fill=ORANGE, rod_tip=(150, 150))
    fishing_line(*tip, 470, 330, -10)
    fish(470, 300, 0.9, rot=80, kind='spots', fill=GREEN)
    ripple(470, 412, 34)
    bucket(90, 460, 0.8)
    fish(200, 220, 0.8, kind='scales')
    seaweed(540, B, 130, 1.1)


# ------------------------------------------------------------------ 11-20

def p_clownfish():
    fish(220, 520, 1.9, kind='stripes', fill=ORANGE, fill2='w')
    fish(410, 320, 1.6, flip=True, kind='stripes', fill=ORANGE, fill2='w')
    for i, x in enumerate((70, 110, 150, 470, 520)):
        seaweed(x, B, 170 + (i % 2) * 50, 1.1)
    coral(300, B, 1.2, PINK)
    bubbles(320, 600, 1.3)
    bubbles(150, 330, 1.0)


def p_big_catch():
    sky_bits(sun_xy=(480, 670), clouds=((150, 690, 1.0), (330, 660, 0.7)))
    surface(230, 4, 80)
    ground(L - 30, R + 30, [(L - 30, 210), (CX, 240), (R + 30, 200)], B - 30, SAND)
    kid(220, 180, 1.5, holding='fish', hat_style='bucket', other_arm='up', shirt=BLUE, pants=RED)
    fish(390, 420, 2.3, rot=-80, kind='bass', fill=GREEN, fill2=LIME)
    for sx, sy in ((300, 600), (470, 600), (530, 450)):
        star(sx, sy, 14)
    grass(100, 200, 1.2)


def p_froggy():
    cattail(80, 300, 220, 1.0)
    cattail(110, 300, 180, 1.0, -4)
    cattail(540, 300, 200, 1.0, 4)
    surface(330, 3, 90)
    lily_pad(240, 330, 130, 34)
    tip = frog(240, 340, 1.6, rod_tip=(130, 180))
    fishing_line(*tip, 470, 290, -10)
    bobber(470, 300, 0.8)
    lily_pad(470, 200, 60, 16, flower=True)
    fish(320, 190, 0.8, kind='spots')
    dragonfly(140, 610, 1.0, rot=20)
    sun(500, 690, 0.6)


def p_sailing():
    sky_bits(sun_xy=(110, 670), clouds=((300, 700, 1.0),), birds=((420, 690), (460, 670)))
    surface(320, 7, 60)
    sailboat(CX, 330, 1.6)
    kid(CX - 90, 362, 0.75, pose='boat', holding='wave', hat_style='cap', hatc=BLUE)
    seagull(510, 560, 1.2)
    fish(130, 220, 0.8, kind='stripes')
    fish(470, 170, 0.8, flip=True, kind='scales', fill=YELLOW)
    for wx, wy in ((80, 290), (520, 280), (420, 250)):
        wave_curl(wx, wy, 1.4)


def p_under_sea():
    sea_floor(180)
    fish(160, 560, 1.1, kind='stripes')
    fish(420, 630, 1.0, flip=True, kind='scales', fill=YELLOW)
    angelfish(450, 420, 1.0)
    crab(170, 180, 0.9)
    starfish(400, 180, 1.0, rot=10)
    shell(520, 170, 1.1)
    shell(300, 160, 0.9, rot=-20)
    seaweed(60, 170, 200, 1.1)
    kelp(300, 190, 180, 1.0)
    bubbles(250, 400, 1.2)
    jellyfish(290, 640, 0.8)


def p_happy_crab():
    sea_floor(200)
    crab(CX, 260, 2.6)
    shell(90, 150, 1.5, rot=15)
    starfish(520, 180, 1.0, rot=-10)
    bubbles(500, 620, 1.6)
    bubbles(120, 600, 1.2)
    sun(470, 690, 0.0) if False else None


def p_turtle():
    turtle(CX - 30, 430, 2.6)
    fish(140, 640, 0.8, kind='stripes')
    fish(470, 650, 0.7, flip=True, kind='spots', fill=YELLOW)
    fish(480, 230, 0.8, flip=True, kind='scales', fill=PINK)
    sea_floor(160)
    seaweed(70, 160, 150, 1.1)
    coral(230, 160, 0.9)
    kelp(540, 160, 160, 1.0)
    bubbles(320, 640, 1.2)


def p_penguin_ice():
    mountains(L, R, 360, [(140, 200, 150), (360, 260, 170), (530, 180, 120)], fill='w')
    ground(L - 30, R + 30, [(L - 30, 360), (200, 370), (400, 350), (R + 30, 365)], B - 30, 'w')
    ellipse(420, 230, 90, 26, LBLUE)
    tip = penguin(220, 200, 1.5, rod_tip=(140, 180))
    fishing_line(*tip, 420, 230, 10)
    snowman(510, 260, 0.6)
    for sx, sy in ((90, 680), (200, 620), (300, 700), (430, 650), (530, 700), (80, 470), (520, 500)):
        snowflake(sx, sy, 12)


def p_camping():
    sky_bits(sun_xy=None, clouds=((150, 700, 0.9),), birds=((400, 690), (440, 700)))
    moon(500, 680, 34, 20)
    pine(70, 420, 1.3)
    pine(540, 420, 1.1)
    ground(L - 30, R + 30, [(L - 30, 420), (200, 430), (400, 420), (R + 30, 430)], B - 30, GRASS)
    surface(260, 3, 90)
    tent(170, 360, 1.2)
    campfire(380, 330, 0.9)
    tip = kid(500, 270, 0.9, rod_tip=(150, 160), hat_style='cap', hatc=ORANGE)
    fishing_line(*tip, 520, 190, -10)
    bobber(520, 196, 0.6)
    fish(200, 170, 0.7, kind='spots')


def p_puffer():
    puffer(CX, 450, 3.2)
    bubbles(90, 620, 1.6)
    bubbles(520, 680, 1.2)
    seaweed(70, B, 120, 1.1)
    seaweed(540, B, 140, 1.1)
    pebbles(L, R, B + 8, 12, 9)


# ------------------------------------------------------------------ 21-30

def p_duck_pond():
    sky_bits(sun_xy=(480, 680), clouds=((180, 690, 1.0),))
    tree(90, 430, 1.4)
    surface(430, 3, 90)
    duck(250, 410, 1.6)
    for i, dx in enumerate((380, 450, 515)):
        duck(dx, 420 - i * 6, 0.7)
    cattail(560, 400, 160)
    lily_pad(130, 300, 60, 16, flower=True)
    fish(380, 230, 1.0, flip=True, kind='spots')
    pebbles(L, R, B + 6, 10, 2)


def p_buddies():
    sky_bits(sun_xy=(110, 680), clouds=((320, 690, 1.0), (500, 650, 0.8)))
    surface(420)
    dock(L - 20, 400, 470, 18, posts=[70, 200, 330], depth=110)
    tip = kid(230, 470, 1.2, pose='sit', rod_tip=(140, 190), shirt=GREEN, hatc=YELLOW)
    critter(100, 470, 1.0, kind='dog', fill=WOOD, holding=None)
    fishing_line(*tip, 490, 400, 10)
    bobber(490, 408, 0.8)
    fish(450, 260, 1.0, flip=True, kind='scales')
    seaweed(540, B, 140, 1.1)


def p_octopus():
    octopus(CX, 380, 2.2)
    fish(110, 640, 0.8, kind='stripes')
    fish(500, 650, 0.8, flip=True, kind='spots', fill=YELLOW)
    bubbles(500, 420, 1.4)
    bubbles(110, 400, 1.2)
    shell(80, 140, 1.1, rot=20)
    starfish(530, 150, 0.8)


def p_lighthouse():
    sky_bits(sun_xy=None, clouds=((150, 690, 1.0), (300, 650, 0.6)), birds=((260, 710), (300, 690)))
    rock(460, 330, 240, 80)
    lighthouse(460, 380, 1.5)
    surface(340, 7, 60)
    rowboat(190, 330, 1.0)
    tip = kid(190, 350, 0.75, pose='boat', rod_tip=(150, 170))
    fishing_line(*tip, 80, 300, 10)
    for wx, wy in ((330, 260), (480, 220), (120, 210)):
        wave_curl(wx, wy, 1.4)
    fish(260, 170, 0.8, kind='scales')


def p_fish_bucket():
    bucket(CX, 150, 3.3)
    grass(80, B, 1.6)
    grass(530, B, 1.6)
    flower(130, B, 1.3, PINK, 50)
    sun(500, 680, 0.6)


def p_count_fish():
    G.c.setFont('Lucky', 30)
    G.c.setFillColor(F('w'))
    lw(0.4)
    G.c.drawCentredString(CX, 700, 'HOW MANY FISH?', mode=2)
    lw(1)
    pos = [(140, 590), (350, 610), (500, 520), (230, 440), (420, 360)]
    kinds = ['scales', 'stripes', 'spots', 'bass', 'belly']
    for i, (fx, fy) in enumerate(pos):
        fish(fx, fy, 0.95, flip=i % 2 == 1, kind=kinds[i])
    for i in range(6):
        x = 76 + i * 92
        rrect(x - 34, 150, 68, 68, 12, 'w')
        G.c.setFont('Lucky', 44)
        G.c.setFillColor(F('w'))
        lw(0.4)
        G.c.drawCentredString(x, 168, str(i + 1), mode=2)
        lw(1)
    bubbles(110, 300, 1.2)


def p_night():
    moon(140, 660, 44, 26)
    for sx, sy, r in ((260, 700, 12), (360, 650, 9), (470, 700, 14), (540, 620, 9), (300, 590, 8), (90, 560, 9)):
        star(sx, sy, r)
    surface(370, 4, 80, NAVY)
    rowboat(CX + 30, 370, 1.3)
    tip = critter(CX + 50, 390, 0.8, kind='raccoon', fill=GRAY, rod_tip=(140, 160))
    fishing_line(*tip, 500, 330, -10)
    bobber(500, 340, 0.7)
    fish(160, 230, 0.9, kind='spots', fill=GREEN)
    fish(440, 190, 0.7, flip=True, kind='scales')
    ripple(500, 330, 26)


def p_seahorses():
    seahorse(200, 420, 2.4)
    seahorse(420, 380, 2.0, flip=True, fill=PINK)
    kelp(80, B, 260)
    kelp(540, B, 220)
    bubbles(310, 600, 1.4)
    pebbles(L, R, B + 6, 12, 3)
    shell(310, 140, 1.0)


def p_jellyfish():
    jellyfish(180, 520, 1.6)
    jellyfish(420, 590, 1.3, PURPLE)
    jellyfish(330, 320, 1.4, BLUE)
    fish(110, 250, 0.7, kind='stripes')
    bubbles(500, 300, 1.3)
    sea_floor(150)
    starfish(480, 150, 0.7)


def p_rainy():
    cloud(130, 690, 1.3)
    cloud(330, 700, 1.1)
    cloud(500, 680, 1.2)
    for i in range(14):
        rain(70 + (i * 83) % 480, 470 + (i * 47) % 160, 1.2)
    surface(230, 3, 90)
    ground(L - 30, R + 30, [(L - 30, 270), (CX, 280), (R + 30, 250)], B - 30, GRASS)
    with T(0, 0, 1):
        rod(330, 262, 440, 450, reel=True)
    fishing_line(440, 450, 480, 225, 10)
    bobber(480, 218, 0.7)
    kid(180, 250, 1.15, holding='umbrella', shirt=YELLOW, pants=BLUE,
        hat_style='none', other_arm='down')
    umbrella(180 + 48 * 1.15, 250 + 124 * 1.15 + 76, 1.0)
    bucket(300, 262, 0.6, fish_in=False)
    for rx in (100, 300, 460):
        ripple(rx, 170, 30)


def p_catfish():
    fish(CX + 30, 380, 2.8, flip=False, kind='cat', fill=GRAY, fill2=GRAY)
    sea_floor(180)
    rock(100, 170, 100, 50)
    rock(520, 170, 80, 40, seed=3)
    seaweed(60, 170, 180, 1.1)
    bubbles(500, 600, 1.4)
    hook(140, 600, 1.4)
    lw(0.45)
    line((140, 640), (140, TOP + 10))
    lw(1)
    worm(150, 560, 0.5, flip=True)


def p_swordfish():
    sky_bits(sun_xy=(480, 680), clouds=((150, 690, 1.0),))
    surface(260, 7, 60)
    fish(CX - 60, 430, 1.9, rot=25, kind='sword', fill=BLUE, fill2=LBLUE)
    for dx, dy in ((-130, 280), (-150, 300), (-110, 300)):
        rain(CX + dx, dy, 1.6)
    for wx, wy in ((90, 200), (300, 180), (480, 210)):
        wave_curl(wx, wy, 1.4)
    fish(450, 150, 0.6, flip=True)


def p_shark():
    shark(CX + 25, 470, 2.25)
    fish(110, 230, 0.8, kind='stripes')
    fish(480, 250, 0.7, flip=True, kind='spots')
    bubbles(520, 640, 1.3)
    sea_floor(150)
    coral(300, 150, 0.9)
    seaweed(80, 150, 120, 1.0)


def p_whale():
    sky_bits(sun_xy=(110, 690), clouds=((330, 710, 0.8),), birds=((480, 700), (520, 690)))
    surface(390, 6, 70)
    whale(CX - 50, 350, 2.0)
    kid(490, 412, 0.5, pose='boat', holding='wave', hat_style='cap', hatc=RED)
    rowboat(490, 400, 0.6, oar=False)
    fish(130, 180, 0.7, kind='scales')
    fish(470, 170, 0.7, flip=True, kind='stripes')


def p_mountain_lake():
    sky_bits(sun_xy=(300, 640), clouds=((120, 700, 0.8), (480, 700, 0.9)))
    mountains(L, R, 380, [(100, 190, 140), (300, 240, 170), (490, 200, 150)])
    pine(60, 380, 1.0)
    pine(110, 380, 0.8)
    pine(500, 380, 0.9)
    pine(550, 380, 1.1)
    surface(380, 3, 90)
    rowboat(CX, 330, 1.2, flip=True)
    tip = kid(CX, 350, 0.9, pose='boat', flip=True, rod_tip=(150, 170), hair='pigtails',
              hat_style='none', shirt=PINK)
    fishing_line(*tip, 120, 300, 10)
    bobber(120, 306, 0.7)
    fish(440, 190, 0.9, flip=True, kind='spots', fill=GREEN)
    fish(170, 170, 0.6, kind='scales')


def p_gone_sign():
    sky_bits(sun_xy=(480, 680), clouds=((150, 690, 1.0),))
    ground(L - 30, R + 30, [(L - 30, 230), (CX, 250), (R + 30, 220)], B - 30, GRASS)
    sign(CX, 240, 1.35, size=40)
    with T(0, 0, 1):
        rod(90, 150, 400, 210, reel=True)
    fish(130, 300, 0.7, kind='spots', rot=-10)
    bucket(480, 140, 0.9)
    grass(80, 190, 1.3)
    flower(250, 120, 1.2, PINK, 30)


def p_fish_pattern():
    kinds = ['scales', 'stripes', 'spots', 'bass', 'belly']
    k = 0
    for row in range(6):
        xs = (125, 306, 487) if row % 2 == 0 else (215, 397)
        for x in xs:
            fish(x, 690 - row * 108, 0.75, flip=row % 2 == 1, kind=kinds[k % 5])
            k += 1
    for bx, by in ((60, 580), (550, 580), (60, 360), (550, 360), (60, 150), (550, 150)):
        bubbles(bx, by, 0.7)


def p_goldfish():
    fishbowl(CX, 170, 2.2)
    rrect(L + 10, B - 10, R - L - 20, 70, 0, None) if False else None
    flower(80, B, 1.2, PINK, 50)
    bubbles(520, 640, 1.2)


def p_raccoon():
    sky_bits(sun_xy=(480, 680), clouds=((150, 690, 1.0),))
    tree(500, 450, 1.3)
    ground(L - 30, R + 30, [(L - 30, 470), (200, 480), (R + 30, 460)], B - 30, GRASS)
    surface(400, 4, 60)
    rock(170, 360, 240, 110)
    tip = critter(170, 420, 1.3, kind='raccoon', fill=GRAY, rod_tip=(150, 150))
    fishing_line(*tip, 460, 350, 0)
    bobber(460, 358, 0.8)
    fish(310, 200, 0.9, kind='spots', fill=PINK)
    fish(500, 300, 0.7, flip=True, kind='scales')


def p_salmon():
    sky_bits(sun_xy=(110, 690), clouds=((330, 700, 0.9),))
    pine(470, 420, 1.2)
    pine(540, 420, 1.0)
    surface(400, 6, 60)
    rock(430, 330, 260, 110)
    critter(440, 400, 1.3, flip=True, kind='bear', holding='fish')
    fish(230, 520, 1.1, rot=-20, flip=True, kind='spots', fill=PINK)
    fish(110, 450, 0.8, rot=50, kind='spots', fill=PINK)
    ripple(140, 395, 30)
    fish(200, 250, 1.0, kind='spots', fill=PINK)
    fish(440, 180, 0.8, flip=True, kind='spots', fill=PINK)
    pebbles(L, R, B + 6, 10, 5)


def p_treasure():
    sea_floor(180)
    treasure(CX, 180, 1.6)
    anchor(110, 220, 1.0, rot=-20)
    fish(170, 600, 1.0, kind='stripes')
    fish(450, 520, 1.0, flip=True, kind='scales', fill=YELLOW)
    starfish(500, 190, 0.8)
    bubbles(310, 560, 1.4)
    seaweed(540, 190, 140, 1.0)


def p_beach():
    sky_bits(sun_xy=(480, 680), clouds=((150, 690, 1.0),), birds=((300, 690), (340, 670)))
    surface(520, 5, 70)
    ground(L - 30, R + 30, [(L - 30, 480), (200, 450), (400, 470), (R + 30, 440)], B - 30, SAND)
    bucket(150, 250, 1.2, fill=RED, fish_in=False)
    starfish(400, 300, 1.4, rot=12)
    shell(300, 180, 1.4, rot=-15)
    shell(500, 160, 1.2, rot=20, fill=YELLOW)
    crab(470, 390, 0.6)
    with T(240, 220, 1, rot=-30):
        rrect(-6, 0, 12, 110, 5, YELLOW)
        p = P()
        p.moveTo(-24, 110); p.lineTo(24, 110); p.curveTo(24, 150, 0, 160, 0, 160)
        p.curveTo(0, 160, -24, 150, -24, 110); p.close()
        draw(p, YELLOW)


def p_pier():
    sky_bits(sun_xy=(470, 690), clouds=((140, 700, 0.9),))
    surface(330, 5, 70)
    for px in (100, 230, 360):
        rrect(px - 9, 200, 18, 260, 3, DBROWN)
    rrect(L - 30, 460, 420, 22, 4, WOOD)
    rrect(L - 30, 482, 420, 8, 2, WOOD)
    seagull(90, 490, 1.3)
    tip = kid(250, 490, 1.0, rod_tip=(150, 120), hat_style='bucket', hatc=BLUE, shirt=ORANGE)
    fishing_line(*tip, 500, 330, -40)
    bobber(500, 338, 0.7)
    fish(470, 200, 0.9, flip=True, kind='bass', fill=GREEN)


def p_fishing_hat():
    hat(CX, 300, 2.2)
    with T(CX, 300, 2.2):
        fish(-30, 64, 0.32, kind='stripes', fill=RED)
        hook(22, 50, 0.45, rot=-15)
        bobber(46, 62, 0.42)
    sun(500, 670, 0.7)
    cloud(150, 680, 1.1)
    for fx in (80, 520):
        grass(fx, B, 1.5)


def p_fish_parade():
    surface(700, 4, 80)
    for i, (fx, fy, s, k) in enumerate(((120, 580, 0.6, 'scales'), (300, 590, 0.8, 'stripes'),
                                       (480, 600, 1.0, 'spots'))):
        fish(fx, fy, s, kind=k)
    for i, (fx, fy, s, k) in enumerate(((470, 400, 1.2, 'bass'), (190, 380, 1.4, 'belly'))):
        fish(fx, fy, s, flip=True, kind=k)
    fish(CX, 200, 1.6, kind='scales', fill=YELLOW)
    bubbles(80, 260, 1.0)
    bubbles(540, 230, 1.0)


def p_dragonfly():
    sky_bits(sun_xy=(480, 690), clouds=((150, 700, 0.8),))
    dragonfly(320, 560, 1.8, rot=-15)
    surface(330, 3, 90)
    for i, cx in enumerate((70, 110, 520, 555)):
        cattail(cx, 300, 200 - (i % 2) * 40, 1.0, -6 if i < 2 else 6)
    lily_pad(250, 300, 100, 26, flower=True)
    frog(250, 310, 0.9, holding=None)
    lily_pad(440, 220, 70, 18)
    fish(380, 160, 0.7, kind='spots')


def p_kayak():
    sky_bits(sun_xy=(110, 690), clouds=((330, 700, 1.0), (500, 660, 0.8)))
    mountains(L, R, 420, [(200, 140, 160), (450, 180, 170)])
    pine(70, 420, 0.9)
    pine(540, 420, 1.0)
    surface(420, 3, 90)
    kid(CX, 330, 1.0, pose='boat', holding='none', hat_style='cap', hatc=GREEN, shirt=RED,
        other_arm='none')
    with T(CX, 330 + 30, 1, rot=-25):
        tube([(-120, 0, 8), (120, 0, 8)], WOOD)
        ellipse(-130, 0, 24, 11, YELLOW)
        ellipse(130, 0, 24, 11, YELLOW)
    kayak(CX, 320, 1.4)
    fish(150, 200, 0.8, kind='scales')
    fish(470, 180, 0.7, flip=True, kind='stripes')


def p_pelican():
    sky_bits(sun_xy=(470, 680), clouds=((150, 700, 0.9),), birds=((300, 690), (340, 700)))
    surface(300, 5, 70)
    rrect(200, B - 20, 50, 380, 6, DBROWN)
    pelican(205, 460, 1.7)
    fish(205 + 120 * 1.7 * 0.8, 460 + 132 * 1.7, 0.35, rot=0, kind='spots')
    fish(450, 200, 0.9, flip=True, kind='scales')
    fish(100, 170, 0.6)
    ripple(225, 290, 50)


def p_sunny_day():
    sun(CX, 640, 1.2)
    cloud(110, 680, 0.9)
    cloud(500, 690, 0.9)
    surface(370, 3, 90)
    ground(L - 30, R + 30, [(L - 30, 330), (200, 310), (CX, 280), (R + 30, 300)], B - 30, GRASS)
    tip = kid(170, 270, 1.15, rod_tip=(150, 200), hair='pigtails', hat_style='bucket', hatc=PINK,
              shirt=TEAL)
    fishing_line(*tip, 470, 350, 0)
    bobber(470, 358, 0.7)
    for fx in (80, 330, 380, 520):
        flower(fx, 180 + (fx % 3) * 20, 1.2, [PINK, YELLOW, PURPLE, RED][fx % 4], 30)
    grass(260, 160, 1.3)
    grass(460, 200, 1.3)


def p_super_fisher():
    trophy(CX, 150, 1.5)
    fish(CX, 530, 0.9, kind='scales', fill=YELLOW)
    for sx, sy, r in ((110, 600, 22), (500, 600, 26), (90, 320, 16), (520, 330, 18), (90, 710, 12), (520, 710, 12)):
        star(sx, sy, r)
    G.c.setFont('Lucky', 30)
    G.c.setFillColor(F('w'))
    lw(0.4)
    G.c.drawCentredString(CX, 690, 'YOU DID IT!', mode=2)
    lw(1)


PAGES = [
    ('Gone Fishing!', p_gone_fishing),
    ('Hello, Fishy!', p_hello_fishy),
    ('My Fishing Gear', p_my_gear),
    ('Wiggly Worms', p_wiggly_worm),
    ('Off to the Lake', p_off_to_lake),
    ('Dock Day', p_dock_day),
    ('Bear Goes Fishing', p_bear_fishing),
    ('Bubble Trouble', p_bubble_trouble),
    ('The Tackle Box', p_tackle_box),
    ("Kitty's Catch", p_kitty_catch),
    ('Clownfish Friends', p_clownfish),
    ('What a Big Catch!', p_big_catch),
    ('Froggy Fishing', p_froggy),
    ('Sailing Away', p_sailing),
    ('Under the Sea', p_under_sea),
    ('Happy Crab', p_happy_crab),
    ('Turtle Swim', p_turtle),
    ('Penguin Ice Fishing', p_penguin_ice),
    ('Camping by the Lake', p_camping),
    ('Puffer Fish Puff!', p_puffer),
    ('Duck Pond', p_duck_pond),
    ('Fishing Buddies', p_buddies),
    ('Octopus Hugs', p_octopus),
    ('Lighthouse Waters', p_lighthouse),
    ('A Bucket of Fish', p_fish_bucket),
    ('Count the Fish!', p_count_fish),
    ('Night Fishing', p_night),
    ('Seahorse Dance', p_seahorses),
    ('Jellyfish Jiggle', p_jellyfish),
    ('Rainy Day Fishing', p_rainy),
    ('Catfish Whiskers', p_catfish),
    ('Swordfish Splash', p_swordfish),
    ('Shark Says Hi!', p_shark),
    ('A Whale of a Time', p_whale),
    ('Mountain Lake', p_mountain_lake),
    ("Gone Fishin'", p_gone_sign),
    ('Fishy Pattern', p_fish_pattern),
    ('Goldfish Bowl', p_goldfish),
    ("Raccoon's River", p_raccoon),
    ('Salmon Jump', p_salmon),
    ('Sunken Treasure', p_treasure),
    ('Beach Day', p_beach),
    ('Pier Fishing', p_pier),
    ('My Fishing Hat', p_fishing_hat),
    ('Fish Parade', p_fish_parade),
    ('Dragonfly Pond', p_dragonfly),
    ('Kayak Adventure', p_kayak),
    ("Pelican's Lunch", p_pelican),
    ('Sunny Fishing Day', p_sunny_day),
    ('Super Fisher!', p_super_fisher),
]
