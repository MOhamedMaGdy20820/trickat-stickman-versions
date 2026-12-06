"""Reusable sets. Each set draws its static background and returns an info dict:
floor (feet y for s=1 characters), lights (for night()), ambient, bulbs (add_light after night)."""
import math, random
import skia
from .kit import *

AMBIENT = dict(night='#4C5CA0', dusk='#9C7FA6', day='#F2EEE8')
_r = random.Random(7)
STARS = [(_r.uniform(-300, W + 300), _r.uniform(-200, 760), _r.choice((1.6, 2.0, 2.6, 3.2)), _r.uniform(0, 6)) for _ in range(130)]
SPECK = [(_r.uniform(-200, W + 200), _r.uniform(-100, H + 100), _r.uniform(1.5, 4.5), _r.uniform(40, 110)) for _ in range(300)]


def sky(c, time, h=860, x0=-2000, x1=W + 2000):
    top, bot = dict(night=('#0A1136', '#24338A'), dusk=('#3A2A6A', '#F09A6A'), day=('#5FB2EE', '#CDEBFA'))[time]
    c.drawRect(skia.Rect(x0, -1500, x1, H + 1500), sp(linear(0, 0, 0, h, [hx(top), hx(bot)])))


def stars(c):
    for (sx, sy, r, ph) in STARS: c.drawCircle(sx, sy, r, fp('#E8ECFF', 150 + 90 * math.sin(ph)))


def moon(c, x, y, r=50):
    for k, a in ((3.0, 16), (2.2, 22), (1.55, 30)): c.drawCircle(x, y, r * k, fp('#C9D4FF', a))
    c.drawCircle(x, y, r, fp('#F3EDD3')); c.drawCircle(x - r * .3, y - r * .25, r * .16, fp('#D9D2B4')); c.drawCircle(x + r * .25, y + r * .3, r * .22, fp('#DDD6B8'))


def sun(c, x, y, r=60):
    for k, a in ((3.2, 20), (2.2, 34), (1.5, 60)): c.drawCircle(x, y, r * k, fp('#FFF3B0', a))
    circ(c, x, y, r, '#FFE27A', LW * .8)


def cloud(c, x, y, s, v='#2C3B80', a=255):
    p = skia.Path()
    for dx, dy, r in ((-70, 8, 34), (-30, -14, 46), (22, -6, 40), (64, 10, 30)): p.addCircle(x + dx * s, y + dy * s, r * s)
    p.addRect(skia.Rect(x - 100 * s, y + 8 * s, x + 92 * s, y + 40 * s)); c.drawPath(p, fp(v, a))


def block(c, x, w, h, base, seed, time, lit=.4, lw=LW, body=None, roof=None):
    r = random.Random(seed); top = base - h
    pal = dict(night=('#1C2658', '#131A42', '#263272'), dusk=('#5A4070', '#3E2C55', '#6E5288'), day=('#D9C6A5', '#9E6B4A', '#8FB5D0'))[time]
    body = body or [pal[0], '#C7B08F', '#B8C4CF', '#D7A98A'][seed % 4] if time == 'day' else body or pal[0]
    rect(c, x, top, x + w, base + 600, body, lw)
    poly(c, [(x - 8, top), (x + 16, top - 40), (x + w - 16, top - 40), (x + w + 8, top)], roof or pal[1], lw)
    cols = max(2, int((w - 30) // 46)); rows = int((h - 30) // 62); gap = (w - cols * 22) / (cols + 1)
    for j in range(rows):
        for i in range(cols):
            wx, wy = x + gap + i * (22 + gap), top + 26 + j * 62; on = r.random() < lit and time != 'day'
            rect(c, wx, wy, wx + 22, wy + 36, '#F2D88C' if on else pal[2], lw * .5)
            if on: c.drawRect(skia.Rect(wx - 8, wy - 8, wx + 30, wy + 44), fp('#FFD98A', 34, blur=7))


def far_city(c, base, time, seed=3):
    v = dict(night='#1A2560', dusk='#5C4A7E', day='#9DB8D2')[time]; r = random.Random(seed); x = -400
    while x < W + 400:
        w = r.uniform(90, 200); h = r.uniform(120, 260)
        c.drawRect(skia.Rect(x, base - h, x + w, base + 300), fp(v)); c.drawRect(skia.Rect(x + 10, base - h - 26, x + w - 10, base - h), fp(v))
        if time != 'day':
            for j in range(int(h // 50)):
                for i in range(int(w // 40)):
                    if r.random() < .3: c.drawRect(skia.Rect(x + 12 + i * 40, base - h + 16 + j * 50, x + 24 + i * 40, base - h + 36 + j * 50), fp('#E9CF86', 200))
        x += w + r.uniform(-6, 10)


def city_view(c, x0, y0, x1, y1, time, seed=5):
    c.save(); c.clipRect(skia.Rect(x0, y0, x1, y1))
    sky(c, time, y1, x0, x1)
    if time == 'night': stars(c); moon(c, x0 + 100, y0 + 84, 30)
    elif time == 'day': sun(c, x1 - 120, y0 + 100, 40); cloud(c, x0 + 230, y0 + 150, .7, '#FFFFFF', 230)
    blur_begin(c, 1.6); c.save(); c.translate(x0, y0 + 160); c.scale(.5, .5); far_city(c, 800, time, seed); c.restore(); c.restore()
    w = x1 - x0
    for k, (fx, fw, fh) in enumerate(((.0, .23, .28), (.26, .2, .4), (.62, .22, .33), (.86, .2, .46))):
        block(c, x0 + fx * w, fw * w, fh * (y1 - y0), y1, seed * 10 + k, time, lw=LW * .7)
    for k in (0, 1):
        px = x0 + 100 + k * 150
        c.drawPath(skia.Path.Polygon([(px, y0), (px + 60 - k * 30, y0), (px - 190 + 60 - k * 30, y1), (px - 190, y1)], True), fp('#FFFFFF', 15))
    c.restore()


def window(c, x0, y0, x1, y1, time, frame='#3B2416', seed=5, curtains='#93222B'):
    city_view(c, x0, y0, x1, y1, time, seed)
    for (a, b, cc, d) in ((x0 - 22, y0 - 22, x1 + 22, y0), (x0 - 22, y1, x1 + 22, y1 + 22), (x0 - 22, y0, x0, y1), (x1, y0, x1 + 22, y1)):
        rect(c, a, b, cc, d, frame, LW * .8)
    mx = (x0 + x1) / 2; my = y0 + (y1 - y0) * .38
    line(c, mx, y0, mx, y1, 14, INK); line(c, mx, y0, mx, y1, 7, frame); line(c, x0, my, x1, my, 14, INK); line(c, x0, my, x1, my, 7, frame)
    rect(c, x0 - 44, y1 + 22, x1 + 44, y1 + 48, shade(frame, 1.3), LW * .8)
    if curtains:
        line(c, x0 - 110, y0 - 36, x1 + 110, y0 - 36, 12, INK); line(c, x0 - 110, y0 - 36, x1 + 110, y0 - 36, 6, '#C9A04A')
        for (cx0, cx1) in ((x0 - 96, x0 - 14), (x1 + 14, x1 + 96)):
            poly(c, [(cx0, y0 - 36), (cx1, y0 - 36), (cx1 + 8, y1 + 60), (cx0 - 10, y1 + 60)], curtains, LW)
            for k in (1, 2, 3): c.drawLine(cx0 + k * (cx1 - cx0) / 4, y0 - 30, cx0 - 6 + k * (cx1 - cx0 + 14) / 4, y1 + 54, ink(4, shade(curtains, .75)))
    p = skia.Path(); p.addRect(skia.Rect(x0, y0, x1, y1)); return p


# ---------------------------------------------------------------- small set dressing
def wall_clock(c, x, y, r=62):
    circ(c, x, y, r, '#F4EFE2', LW); line(c, x, y, x, y - r * .68, LW * .8); line(c, x, y, x + r * .45, y + r * .2, LW * .8); c.drawCircle(x, y, 5, fp(INK))


def calendar(c, x, y, top='مايو', big='12'):
    rect(c, x, y, x + 140, y + 170, '#F7F3E8', LW); rect(c, x, y, x + 140, y + 48, '#C8242C', LW)
    label(c, top, x + 70, y + 38, fit_size(top, 38, 120), CREAM, align='center', skew=-0.1); label(c, big, x + 70, y + 130, fit_size(big, 64, 120), INK, align='center', skew=-0.1)


def frame_pic(c, x, y, w=170, h=210):
    rect(c, x, y, x + w, y + h, '#C39A45', LW); rect(c, x + 18, y + 18, x + w - 18, y + h - 18, '#EFE6CE', LW * .6)
    poly(c, [(x + 26, y + h - 28), (x + 60, y + h - 100), (x + 86, y + h - 60), (x + 114, y + h - 120), (x + w - 26, y + h - 28)], '#9DB7A6', LW * .5)
    c.drawCircle(x + w - 58, y + 54, 13, fp('#E9B44C'))


def banker_lamp(c, x, y):
    oval(c, x - 58, y - 16, x + 58, y + 6, '#D0A548', LW * .8); line(c, x, y - 8, x, y - 118, 12, INK); line(c, x, y - 8, x, y - 118, 6, '#E3BC5C')
    sh = skia.Path(); sh.moveTo(x - 116, y - 112); sh.cubicTo(x - 96, y - 196, x + 96, y - 196, x + 116, y - 112); sh.close(); shape(c, sh, '#2FA25E', LW)
    hl = skia.Path(); hl.moveTo(x - 82, y - 138); hl.quadTo(x - 50, y - 172, x - 4, y - 174); c.drawPath(hl, ink(7, '#8FE0AE'))
    oval(c, x - 104, y - 122, x + 104, y - 100, '#FFF3B8', LW * .7)
    for i in range(6):
        a = math.radians(60 + i * 12); c.drawLine(x + 70 * math.cos(a), y - 96, x + 150 * math.cos(a), y - 96 + 84 * math.sin(a), ink(2.4, '#FFF6D0', 110))


def old_phone(c, x, y):
    oval(c, x - 44, y - 16, x + 44, y + 6, '#1E1E26', LW * .8); line(c, x, y - 8, x, y - 110, 16, INK); line(c, x, y - 8, x, y - 110, 8, '#2C2C38')
    circ(c, x + 4, y - 122, 20, '#2C2C38', LW * .8); circ(c, x + 12, y - 122, 9, '#14141A', LW * .5)
    line(c, x - 6, y - 76, x - 38, y - 86, LW * .8); rect(c, x - 62, y - 128, x - 36, y - 50, '#2C2C38', LW * .8, r=10)


def monitor(c, x, y, glow='#7FD0FF'):
    rect(c, x - 20, y - 70, x + 20, y, '#3A3A46', LW * .8); rect(c, x - 70, y - 10, x + 70, y + 4, '#3A3A46', LW * .8)
    rect(c, x - 170, y - 260, x + 170, y - 60, '#2A2A34', LW, r=10); rect(c, x - 150, y - 244, x + 150, y - 78, glow, LW * .6, r=4)
    for i in range(5): c.drawRect(skia.Rect(x - 130, y - 220 + i * 28, x - 130 + (180 - i * 23) % 240 + 40, y - 208 + i * 28), fp('#FFFFFF', 150))


def plant(c, x, y, s=1.0):
    poly(c, [(x - 46 * s, y - 90 * s), (x + 46 * s, y - 90 * s), (x + 34 * s, y), (x - 34 * s, y)], '#B5653A', LW)
    for a_ in (-70, -35, 0, 30, 60):
        fr = skia.Path(); fr.moveTo(x, y - 90 * s); fr.quadTo(x + a_ * 1.2 * s, y - 250 * s, x + a_ * 2.6 * s, y - (280 - abs(a_)) * s)
        c.drawPath(fr, ink(24 * s, INK)); c.drawPath(fr, ink(13 * s, '#3E9A56'))


def rug(c, x0, y0, x1, y1, v='#7E2A30'):
    oval(c, x0, y0, x1, y1, v, LW * .8); c.drawOval(skia.Rect(x0 + 40, y0 + 14, x1 - 40, y1 - 14), ink(6, '#C39A45'))


def street_lamp(c, x, y_base, y_top):
    line(c, x, y_base, x, y_top, 22, INK); line(c, x, y_base, x, y_top, 11, '#2B2D3C'); rect(c, x - 22, y_base - 26, x + 22, y_base + 4, '#2B2D3C', LW * .8)
    poly(c, [(x - 40, y_top + 4), (x + 40, y_top + 4), (x + 26, y_top - 72), (x - 26, y_top - 72)], '#FFF0B4', LW)
    poly(c, [(x - 48, y_top - 72), (x + 48, y_top - 72), (x, y_top - 112)], '#2B2D3C', LW); line(c, x - 40, y_top + 4, x + 40, y_top + 4, LW)


# ---------------------------------------------------------------- sets
WALLS = dict(green=('#2F5449', '#2A4C42'), blue=('#2E3E66', '#283759'), plum=('#4A2F52', '#412948'), teal=('#22545A', '#1E4A50'),
             sand=('#C9A97A', '#B9986A'), grey=('#4A4E5A', '#41454F'), cream=('#E8DCC0', '#DACDAE'), brick=('#8A4A3A', '#7A3F31'))


def set_office(c, o):
    time = o.get('time', 'night'); wall, stripe = WALLS.get(o.get('wall', 'green'), WALLS['green'])
    c.drawRect(skia.Rect(-900, -600, W + 900, 820), fp(wall))
    for i in range(-14, 48): c.drawLine(i * 62, -600, i * 62, 650, ink(10, stripe))
    c.drawRect(skia.Rect(-900, 650, W + 900, 820), fp('#4E3020'))
    for i in range(-5, 16): rect(c, i * 190 + 24, 676, i * 190 + 170, 796, '#462A1B', LW * .6)
    line(c, -900, 650, W + 900, 650, LW); c.drawRect(skia.Rect(-900, 820, W + 900, H + 600), fp('#6A4429'))
    for i in range(1, 9): c.drawLine(-900, 820 + i * i * 6.5, W + 900, 820 + i * i * 6.5, ink(3, '#553520'))
    line(c, -900, 820, W + 900, 820, LW)
    win = window(c, 150, 96, 800, 640, time, seed=o.get('seed', 5))
    frame_pic(c, 990, 190); wall_clock(c, 1330, 250); calendar(c, 1500, 170, *(o.get('calendar', 'مايو 12').split(' ', 1) + ['12'])[:2])
    rect(c, 1430, 560, 1610, 800, '#7A2228', LW, r=26)
    c.drawOval(skia.Rect(1160, 1030, 1900, 1090), fp((0, 0, 0), 70, blur=14)); rect(c, 1230, 800, 1850, 1062, '#6E4426', LW)
    for (dx0, dx1) in ((1262, 1520), (1560, 1818)):
        rect(c, dx0, 836, dx1, 930, '#7C4E2C', LW * .7); circ(c, (dx0 + dx1) / 2, 883, 9, '#D0A548', LW * .6)
        rect(c, dx0, 956, dx1, 1040, '#7C4E2C', LW * .7); circ(c, (dx0 + dx1) / 2, 998, 9, '#D0A548', LW * .6)
    rect(c, 1196, 770, 1884, 802, '#8E5C36', LW); c.drawRect(skia.Rect(1250, 773, 1830, 782), fp('#2F6B45'))
    banker_lamp(c, 1740, 770)
    if o.get('era', 'modern') == 'old': old_phone(c, 1320, 770)
    else: monitor(c, 1440, 770)
    for k in range(3): rect(c, 1260 + k * 5, 752 - k * 6, 1380 + k * 5, 764 - k * 6, '#F7F3E8', LW * .6)
    plant(c, 60, 1000, .9); rug(c, 560, 930, 1360, 1070)
    spill = skia.Path.Polygon([(190, 700), (760, 700), (1040, 1090), (330, 1090)], True)
    return dict(floor=1024, ambient=AMBIENT[time],
                lights=[('pool', 1740, 720, 600, .95), ('pool', 1000, 560, 430, .92), ('oval', 1000, 1000, 380, 110, .7), ('path', win, .82, 10), ('path', spill, .36, 34)],
                bulbs=[(1740, 690, 430, '#FFD98A', 70), (1740, 664, 120, '#FFF3C8', 150)], spots=[(520, 1024), (1000, 1024), (1300, 1024)])


def set_home(c, o):
    time = o.get('time', 'night'); wall, stripe = WALLS.get(o.get('wall', 'plum'), WALLS['plum'])
    c.drawRect(skia.Rect(-900, -600, W + 900, 840), fp(wall))
    for i in range(-14, 48):
        for j in range(-6, 14): c.drawCircle(i * 70 + (j % 2) * 35, j * 70, 7, fp(stripe))
    c.drawRect(skia.Rect(-900, 760, W + 900, 840), fp(shade(wall, .7))); line(c, -900, 760, W + 900, 760, LW)
    c.drawRect(skia.Rect(-900, 840, W + 900, H + 600), fp('#8A5A36'))
    for i in range(-10, 40): c.drawLine(i * 120, 840, i * 120 - 260, H + 300, ink(3, '#764C2C'))
    line(c, -900, 840, W + 900, 840, LW)
    win = window(c, 1180, 130, 1700, 600, time, frame='#E8E0D0', seed=o.get('seed', 8), curtains='#3F7A8C')
    # bookshelf
    rect(c, 120, 200, 520, 820, '#6A4428', LW)
    r = random.Random(3)
    for k in range(4):
        y = 230 + k * 150; rect(c, 140, y + 128, 500, y + 142, '#5A3824', LW * .6); x = 152
        while x < 480:
            w = r.uniform(22, 40); h = r.uniform(80, 120); rect(c, x, y + 128 - h, x + w, y + 128, r.choice(['#C8242C', '#2F6B9A', '#D0A548', '#3E9A56', '#E8E0D0', '#7A4A8A']), LW * .5); x += w + 4
    # sofa
    c.drawOval(skia.Rect(620, 1020, 1300, 1080), fp((0, 0, 0), 70, blur=14))
    rect(c, 640, 760, 1280, 900, '#C2563A', LW, r=30); rect(c, 610, 840, 700, 1040, '#C2563A', LW, r=26); rect(c, 1220, 840, 1310, 1040, '#C2563A', LW, r=26)
    rect(c, 690, 880, 1230, 1000, '#D8694A', LW, r=20); line(c, 960, 885, 960, 995, LW * .7)
    # floor lamp
    line(c, 1500, 1040, 1500, 640, 14, INK); line(c, 1500, 1040, 1500, 640, 7, '#D0A548'); oval(c, 1440, 1030, 1560, 1052, '#2B2D3C', LW * .7)
    poly(c, [(1430, 640), (1570, 640), (1540, 540), (1460, 540)], '#FFF0C8', LW)
    plant(c, 1800, 1010, 1.0); rug(c, 520, 980, 1420, 1120, '#3F6E8C')
    return dict(floor=1030, ambient=AMBIENT[time],
                lights=[('pool', 1500, 640, 640, .95), ('pool', 960, 640, 520, .8), ('path', win, .8, 10), ('oval', 960, 1030, 520, 120, .6)],
                bulbs=[(1500, 600, 360, '#FFD98A', 80)], spots=[(800, 1030), (1120, 1030), (1450, 1030)])


def set_street(c, o):
    time = o.get('time', 'night'); sky(c, time, 760)
    if time == 'night': stars(c); moon(c, 1500, 150, 36); cloud(c, 700, 220, 1.0)
    elif time == 'day': sun(c, 1560, 160); cloud(c, 500, 210, 1.2, '#FFFFFF', 235); cloud(c, 1200, 300, .9, '#FFFFFF', 220)
    else: cloud(c, 700, 260, 1.1, '#E58A7A')
    blur_begin(c, 2.0); far_city(c, 660, time, 8); c.restore()
    for (x, w, h, sd) in ((-90, 300, 500, 21), (210, 240, 410, 22), (1660, 250, 400, 24), (1900, 260, 470, 25)):
        block(c, x, w, h, 760, sd, time, lit=.34)
    shop = o.get('shop', 'كافيه'); awn = o.get('awning', '#C8242C')
    rect(c, 1090, 470, 1660, 760, '#4A3550' if time != 'day' else '#B9876A', LW)
    rect(c, 1140, 560, 1380, 720, '#F6DE96' if time != 'day' else '#BFE3F2', LW); line(c, 1260, 560, 1260, 720, LW * .7)
    rect(c, 1440, 540, 1580, 760, '#6A4428', LW); circ(c, 1558, 660, 7, '#D0A548', LW * .5)
    aw = poly(c, [(1070, 470), (1680, 470), (1710, 540), (1040, 540)], awn, LW)
    c.save(); c.clipPath(aw, doAntiAlias=True)
    for i in range(0, 14, 2): c.drawPath(skia.Path.Polygon([(1070 + i * 46, 470), (1116 + i * 46, 470), (1092 + i * 48, 540), (1044 + i * 48, 540)], True), fp('#F4EFE2'))
    c.restore(); c.drawPath(aw, ink(LW)); label(c, shop, 1375, 452, fit_size(shop, 60, 520), '#F6DE96', align='center', stroke=8, skew=-0.1)
    pav, road = ('#444B70', '#30365A') if time != 'day' else ('#B8B2A8', '#8C8A90')
    c.drawRect(skia.Rect(-900, 760, W + 900, 840), fp(pav)); line(c, -900, 760, W + 900, 760, LW); line(c, -900, 840, W + 900, 840, LW)
    c.drawRect(skia.Rect(-900, 840, W + 900, H + 600), fp(road)); r = random.Random(4)
    for row in range(7):
        yy = 856 + row * 36 + row * row * 1.5; wd = 84 + row * 8
        for kx in range(-6, 32):
            xx = kx * (wd + 10) + (row % 2) * wd / 2 - 100
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xx, yy, xx + wd, yy + 24 + row * 2), 10, 10), fp(shade(road, 1.12) if r.random() < .7 else shade(road, 1.25)))
    street_lamp(c, 560, 842, 330); cone = cone_path(560, 300, 80, 760, 780, lean=110)
    return dict(floor=1000, ambient=dict(night='#5A69B6', dusk=AMBIENT['dusk'], day=AMBIENT['day'])[time],
                lights=[('path', cone, .92, 24), ('oval', 690, 1000, 520, 120, .85), ('pool', 1260, 640, 380, .9), ('pool', 960, 560, 420, .5)],
                bulbs=[(560, 290, 130, '#FFF0B4', 170), (1260, 640, 360, '#FFD98A', 44)], cone=cone, spots=[(400, 1000), (860, 1000), (1300, 1000)])


def set_skyline(c, o):
    time = o.get('time', 'night'); sky(c, time, 900)
    if time == 'night': stars(c); moon(c, 1570, 190)
    elif time == 'day': sun(c, 1560, 180, 70)
    for (x, y, s_) in ((380, 250, 1.5), (1250, 360, 1.1), (1760, 470, .9)):
        cloud(c, x, y, s_, dict(night='#2C3B80', dusk='#E58A7A', day='#FFFFFF')[time], 230)
    blur_begin(c, 2.2); far_city(c, 800, time, o.get('seed', 3)); c.restore()
    for (x, w, h, sd) in ((-60, 250, 300, 1), (190, 210, 380, 2), (400, 250, 250, 3), (650, 170, 460, 9), (840, 230, 560, 6), (1090, 190, 420, 7),
                          (1330, 190, 260, 8), (1500, 240, 330, 4), (1740, 230, 400, 5)):
        block(c, x, w, h, 866, sd, time)
    water = dict(night=('#16215A', '#0A1034'), dusk=('#6A4A7A', '#3A2A55'), day=('#7FB8DA', '#4F8FB8'))[time]
    c.drawRect(skia.Rect(-900, 866, W + 900, H + 500), sp(linear(0, 866, 0, 1080, [hx(water[0]), hx(water[1])]))); c.drawLine(-900, 866, W + 900, 866, ink(LW))
    for i in range(30):
        yy = 884 + i * 7.5 + (i % 3) * 2; xx = (i * 211) % (W + 500) - 250
        c.drawLine(xx, yy, xx + 50 + (i % 4) * 26, yy, ink(3.5, '#F2D88C' if time != 'day' else '#FFFFFF', 120 - i * 2))
    return dict(floor=1000, ambient=AMBIENT[time] if time != 'night' else '#6A78C0',
                lights=[('pool', 960, 600, 900, .55)], bulbs=[], spots=[(960, 1000)])


def set_board(c, o):
    time = o.get('time', 'day'); wall, stripe = WALLS.get(o.get('wall', 'cream'), WALLS['cream'])
    c.drawRect(skia.Rect(-900, -600, W + 900, 900), fp(wall))
    for i in range(-14, 48): c.drawLine(i * 62, -600, i * 62, 900, ink(8, stripe))
    c.drawRect(skia.Rect(-900, 900, W + 900, H + 600), fp('#7A5236')); line(c, -900, 900, W + 900, 900, LW)
    kind = o.get('board', 'chalk'); bc = '#2F5A46' if kind == 'chalk' else '#F8F8F2'
    rect(c, 240, 110, 1680, 800, '#8E5C36', LW, r=8); rect(c, 270, 140, 1650, 770, bc, LW * .7)
    if kind == 'chalk':
        r = random.Random(2)
        for _ in range(40): c.drawCircle(r.uniform(290, 1630), r.uniform(160, 750), r.uniform(20, 70), fp('#FFFFFF', 6))
    rect(c, 300, 800, 1620, 824, '#A87A50', LW * .7)
    return dict(floor=1060, ambient=AMBIENT[time], lights=[('pool', 960, 460, 1100, .9)], bulbs=[], board=(270, 140, 1650, 770),
                chalk=(kind == 'chalk'), spots=[(160, 1060), (1780, 1060)])


def set_table(c, o):
    paper = o.get('paper', '#F6EED4'); felt = o.get('felt', '#2F6B45')
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), sp(radial(960, 520, 1300, [hx(paper), hx(shade(paper, .94)), hx(shade(paper, .84))], [0, .6, 1])))
    for (sx, sy, r, a) in SPECK: c.drawCircle(sx, sy, r, fp('#9A8F6E', a))
    for (ya, yb) in ((-700, 64), (1016, H + 700)): c.drawRect(skia.Rect(-900, ya, W + 900, yb), fp(felt))
    for yy in (64, 1016): line(c, -900, yy, W + 900, yy, LW)
    return dict(floor=None, ambient=None, lights=[], bulbs=[])


def set_void(c, o):
    v = o.get('color', '#F3E6C8'); c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), sp(radial(960, 520, 1400, [hx(shade(v, 1.08)), hx(v), hx(shade(v, .8))], [0, .55, 1])))
    for (sx, sy, r, a) in SPECK[::2]: c.drawCircle(sx, sy, r, fp(shade(v, .7), a * .6))
    if o.get('floor', True):
        c.drawRect(skia.Rect(-900, 1010, W + 900, H + 700), fp(shade(v, .82))); line(c, -900, 1010, W + 900, 1010, LW)
    return dict(floor=1010, ambient=None, lights=[], bulbs=[], spots=[(560, 1010), (960, 1010), (1360, 1010)])


def set_black(c, o):
    c.drawRect(skia.Rect(-W, -H, 2 * W, 2 * H), fp(o.get('color', '#000000'))); return dict(floor=None, ambient=None, lights=[], bulbs=[])


def set_map(c, o):
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), fp('#0E1840'))
    for i in range(-8, 30): c.drawLine(i * 120, -700, i * 120, H + 700, ink(2, '#1A2658')); c.drawLine(-900, i * 120, W + 900, i * 120, ink(2, '#1A2658'))
    r = random.Random(o.get('seed', 1))

    def blob(cx, cy, rx, ry, n=14, jag=.22):
        p = skia.Path(); pts = []
        for i in range(n):
            a = i * 2 * math.pi / n; k = 1 + r.uniform(-jag, jag); pts.append((cx + rx * k * math.cos(a), cy + ry * k * math.sin(a)))
        p.moveTo((pts[0][0] + pts[-1][0]) / 2, (pts[0][1] + pts[-1][1]) / 2)
        for i in range(n):
            a, b = pts[i], pts[(i + 1) % n]; p.quadTo(a[0], a[1], (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        p.close(); return p
    for (cx, cy, rx, ry) in ((380, 640, 620, 520), (1560, 560, 560, 480), (1000, 120, 300, 140)):
        land = blob(cx, cy, rx, ry); c.drawPath(land, fp('#2A3A80')); c.drawPath(land, ink(LW))
        c.save(); c.clipPath(land, doAntiAlias=True)
        for i in range(-6, 26): c.drawLine(i * 120, -700, i * 120, H + 700, ink(2, '#34468E'))
        c.restore()
    for _ in range(4):
        x, y = r.uniform(700, 1250), r.uniform(700, 1000); isl = blob(x, y, r.uniform(30, 70), r.uniform(20, 45), 8); shape(c, isl, '#2A3A80', LW * .7)
    for k in range(18):  # waves
        x, y = r.uniform(820, 1150), r.uniform(250, 1000); w = skia.Path(); w.moveTo(x, y); w.quadTo(x + 14, y - 10, x + 28, y); w.quadTo(x + 42, y + 10, x + 56, y); c.drawPath(w, ink(3, '#2C3C86'))
    return dict(floor=None, ambient=None, lights=[], bulbs=[])


# ================================================================ NOT-LATE SERIES
# A second, deliberately separate visual family for the social-comparison film.
# New sets use these constants; nothing here recolours the original sets.
NL = dict(
    ink=INK, navy='#0B1236', navy2='#172357', blue='#33468F', blue2='#4C61B8', haze='#8995CE',
    neon='#79E7DC', neon2='#B9FBFF', feedpink='#FF6F9F', feedlime='#C7F36B', phone='#A9EDFF',
    toy_yellow='#F6C945', toy_red='#E85D55', toy_teal='#3FC6B8', toy_purple='#8A6DE0', toy_blue='#57A8F2',
    toy_cream='#FFF2CF', toy_green='#5DBB77', wood='#8B5A3C', wood_d='#5B3826', cream='#F4E7C5',
    paper='#FBF4E4', dust='#C9B189', grey1='#BFC0C2', grey2='#8D9096', grey3='#5E626A', slate='#383C46',
    warm='#F2B35E', amber='#D98A3E', leaf='#5DAE6B', leaf_d='#377A4F', soil='#896043',
    dawn='#FFD27A', morning='#FFF2C9', salmon='#F09A7A', plum='#6B426E', red='#C95454')


def _tm(time): return {'evening': 'dusk', 'morning': 'day'}.get(time, time)


def _ambnl(time):
    return {'night': '#5665B0', 'dusk': '#9C7FA6', 'day': '#F2EEE8',
            'evening': '#777482', 'morning': '#F3E4C4'}.get(time, AMBIENT.get(time, '#F2EEE8'))


def _fg(c, time, night, dusk, day, evening=None, morning=None):
    return dict(night=night, dusk=dusk, day=day, evening=evening or night, morning=morning or day).get(time, day)


def feed_logo(c, x, y, r=25, v=None):
    """Invented feed app mark: a soft pulse inside an outlined circle. No real-platform shapes."""
    v = v or NL['neon']
    circ(c, x, y, r, '#111A42', max(2.5, r * .12), v)
    p = skia.Path(); p.moveTo(x - r * .55, y + r * .04); p.lineTo(x - r * .2, y + r * .04)
    p.lineTo(x - r * .06, y - r * .38); p.lineTo(x + r * .12, y + r * .38); p.lineTo(x + r * .25, y + r * .04); p.lineTo(x + r * .55, y + r * .04)
    c.drawPath(p, ink(max(2.5, r * .13), v))


def feed_card(c, x, y, w, h, caption='', icon=None, look=None, t=0.0, rot=0.0, time='night', v=None):
    """A generic invented social card (~340 x 470 at scale 1). Used by feed_sky and the feed shot."""
    night = time == 'night'; cardcol = '#F8F3E6' if not night else '#1A2352'
    edge = '#E6DCC6' if not night else '#34468F'; av = look or make_look({'skin': 'olive', 'outfit': 'hoodie', 'color': '#5D7BD6', 'hair': 'curly'})
    c.save(); c.translate(x, y); c.rotate(rot)
    for g, a in ((14, 25), (7, 26), (0, 28)): c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-w / 2 - g, -h / 2 - g, w / 2 + g, h / 2 + g), 28 + g, 28 + g), fp((0, 0, 0), a))
    rect(c, -w / 2, -h / 2, w / 2, h / 2, cardcol, LW * .75, r=28)
    c.drawCircle(-w / 2 + 58, -h / 2 + 58, 26, fp(av.get('skin', '#C99C6E'))); c.drawCircle(-w / 2 + 58, -h / 2 + 58, 26, ink(LW * .55))
    c.drawCircle(-w / 2 + 58, -h / 2 + 62, 31, fp(av.get('hair_col', '#1C1B22'), 170))
    for k in (0, 1): c.drawLine(-w / 2 + 98, -h / 2 + 48 + k * 22, w / 2 - 72 + k * 20, -h / 2 + 48 + k * 22, ink(5, NL['haze'] if night else '#8F8B80'))
    feed_logo(c, w / 2 - 45, -h / 2 + 50, 18, v or NL['neon'])
    px0, py0, px1, py1 = -w / 2 + 20, -h / 2 + 108, w / 2 - 20, h / 2 - 84
    rect(c, px0, py0, px1, py1, v or (NL['toy_teal'] if night else '#BFD8C2'), LW * .55, r=14)
    if icon:
        c.save(); c.translate(0, (py0 + py1) / 2); c.scale(.52 if h < 440 else .6, .52 if h < 440 else .6)
        from .props import draw_prop; draw_prop(c, icon, 0, 0, 1.0, t)
        c.restore()
    else:
        for k in range(5): c.drawCircle(-w / 2 + 44 + k * 54, py0 + 72 + (k % 2) * 30, 18, fp('#FFFFFF', 60))
    if caption:
        cap = caption; lines = wrap(cap, 36, w - 44)
        for i, ln in enumerate(lines[:2]):
            r_ = is_rtl(ln); label(c, ln, w / 2 - 18 if r_ else -w / 2 + 18, h / 2 - 34 - (len(lines[:2]) - 1 - i) * 42, 36,
                         CREAM if night else INK, align='right' if r_ else 'left', skew=0)
    hx_ = w / 2 - 44; c.drawPath(skia.Path.Polygon([(hx_, h / 2 - 22), (hx_ - 16, h / 2 - 36), (hx_ - 30, h / 2 - 22),
                                                     (hx_ - 16, h / 2 - 8), (hx_, h / 2 - 22)], True), fp(NL['feedpink'], 210))
    c.restore()


def milestone_glyph(c, kind, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    if kind == 'cap':
        poly(c, [(-36, -6), (0, -28), (36, -6), (0, 14)], '#2D3568', LW * .6); rect(c, -20, 8, 20, 26, '#2D3568', LW * .5)
        line(c, 28, -4, 36, 22, LW * .6, GOLD)
    elif kind == 'desk':
        rect(c, -40, -4, 40, 10, '#9B6A44', LW * .55); line(c, -28, 10, -32, 32, LW * .6); line(c, 28, 10, 32, 32, LW * .6)
        rect(c, -28, -28, 8, -4, '#F4EFE2', LW * .45)
    elif kind == 'key':
        circ(c, -16, -2, 15, '#F2C14E', LW * .55); rect(c, 0, -7, 38, 5, '#F2C14E', LW * .5); rect(c, 25, 0, 30, 15, '#F2C14E', LW * .45)
    elif kind == 'car':
        rect(c, -42, -2, 42, 22, '#E85D55', LW * .55, r=8); rect(c, -22, -20, 20, 2, '#E85D55', LW * .55, r=8)
        for dx in (-24, 24): circ(c, dx, 22, 9, '#2A2A34', LW * .45)
    elif kind == 'ring':
        circ(c, 0, 6, 20, '#F2C14E', LW * .6); poly(c, [(-8, -12), (0, -32), (8, -12)], '#BFE3F2', LW * .5)
    elif kind == 'plane':
        poly(c, [(-38, 12), (36, -20), (14, 2), (28, 26), (8, 20), (0, 32), (-6, 8)], '#E8E8F0', LW * .55)
    elif kind == 'trophy':
        poly(c, [(-22, -26), (22, -26), (16, 6), (-16, 6)], '#F2C14E', LW * .6); rect(c, -5, 6, 5, 26, '#D9A53A', LW * .5); rect(c, -20, 26, 20, 34, '#8B5A3C', LW * .5)
    elif kind == 'star':
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5; rr = 30 if i % 2 == 0 else 12; pts.append((rr * math.cos(a), rr * math.sin(a)))
        poly(c, pts, NL['toy_yellow'], LW * .55)
    else:
        rect(c, -34, -22, 34, 28, '#F4EFE2', LW * .55, r=6); line(c, 0, -22, 0, 28, LW * .45)
    c.restore()


def toy_pawn(c, x, y, v, s=1.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    oval(c, -38, 2, 38, 26, shade(v, .76), LW * .7); poly(c, [(-24, 4), (24, 4), (34, -56), (-34, -56)], v, LW * .7)
    circ(c, 0, -78, 28, shade(v, 1.08), LW * .7)
    c.drawCircle(-8, -88, 6, fp('#FFFFFF', 110)); c.restore()


def toy_die(c, x, y, s=1.0, rot=-8):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    rect(c, -34, -34, 34, 34, '#FFF8E8', LW * .8, r=10)
    for dx, dy in ((-16, -16), (16, -16), (0, 0), (-16, 16), (16, 16)): circ(c, dx, dy, 5, NL['toy_red'], 0)
    c.restore()


def set_bedroom_2am(c, o):
    time = o.get('time', 'night'); dr = _tm(time); tidy = int(o.get('tidy', 0)); night = time == 'night'
    wall = _fg(c, time, '#151C3E', '#655A69', '#E6D8BB', '#585660', '#F1E2C5'); floor = _fg(c, time, '#3A2A33', '#6E4F50', '#A97B52', '#5E494A', '#B98758')
    c.drawRect(skia.Rect(-900, -600, W + 900, 840), fp(wall))
    for i in range(-16, 52): c.drawLine(i * 54, -600, i * 54, 840, ink(4, shade(wall, .9), 100))
    c.drawRect(skia.Rect(-900, 760, W + 900, 840), fp(shade(wall, .78))); line(c, -900, 760, W + 900, 760, LW)
    c.drawRect(skia.Rect(-900, 840, W + 900, H + 600), fp(floor)); line(c, -900, 840, W + 900, 840, LW)
    for i in range(-8, 30): c.drawLine(i * 120, 840, i * 120 - 260, H + 300, ink(3, shade(floor, .82)))
    win = window(c, 1350, 150, 1770, 550, dr, frame='#30261F', seed=o.get('seed', 14), curtains='#394A73')
    # bed edge
    rect(c, 40, 390, 250, 900, '#4D3152', LW, r=24); rect(c, 70, 420, 220, 870, '#5D3C63', LW * .6, r=18)
    rect(c, 120, 640, 880, 850, '#D9C6A8' if time != 'night' else '#6D6485', LW, r=22)
    rect(c, 145, 672, 850, 835, '#F4E8CF' if time != 'night' else '#8C84A8', LW * .6, r=18)
    if tidy:
        rect(c, 160, 690, 835, 812, '#6688A8' if night else '#7FA9C2', LW * .6, r=14); rect(c, 170, 606, 360, 704, '#F7F0DF', LW * .6, r=18)
    else:
        p = skia.Path(); p.moveTo(150, 700); p.quadTo(350, 630, 560, 700); p.quadTo(720, 760, 850, 690); p.lineTo(842, 830); p.lineTo(160, 830); p.close()
        shape(c, p, '#6688A8' if night else '#7FA9C2', LW * .7)
        rect(c, 180, 600, 380, 692, '#F7F0DF', LW * .6, r=22); line(c, 205, 650, 350, 636, 4, '#D9D0BE')
        poly(c, [(90, 1000), (190, 940), (240, 1000), (150, 1022)], '#8B3A4A', LW * .6)
    # bedside table + phone glow
    rect(c, 910, 760, 1130, 1010, '#7A5238', LW); rect(c, 936, 790, 1104, 808, '#A97850', LW * .6)
    oval(c, 990, 806, 1072, 838, '#2A2A38', LW * .6); rect(c, 1002, 798, 1060, 822, NL['phone'] if night else '#8BA7B8', LW * .5, r=5)
    if not tidy: rect(c, 900, 1012, 1030, 1024, '#C95454', LW * .5, r=4)
    wall_clock(c, 1050, 205, 58)
    plant(c, 1830, 1000, .72)
    pathw = skia.Path.Polygon([(1350, 550), (1770, 550), (1620, 1000), (1180, 1000)], True)
    glow = skia.Path.Polygon([(920, 840), (1110, 840), (1240, 1040), (760, 1040)], True)
    return dict(floor=1020, ambient=_ambnl(time),
                lights=[('path', pathw, .78, 18), ('pool', 990, 812, 310 if night else 160, .9), ('path', glow, .5 if night else .18, 34),
                        ('oval', 720, 1010, 520, 100, .38)],
                bulbs=[(990, 806, 180, NL['phone'], 120 if night else 35)] if night else [],
                spots=[(600, 1020), (960, 1020), (1320, 1020)])


def set_feed_sky(c, o):
    time = o.get('time', 'night')
    top, bot = {'night': ('#080E2C', '#26357E'), 'dusk': ('#35245D', '#D77F84'), 'day': ('#E9F2F3', '#B9DCE4'),
                'evening': ('#1B1C36', '#4D456C'), 'morning': ('#FAE8C5', '#CBE5E5')}.get(time, ('#080E2C', '#26357E'))
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), sp(linear(0, -500, 0, 1080, [hx(top), hx(bot)])))
    if time in ('night', 'dusk', 'evening'): stars(c)
    if time == 'night': moon(c, 1580, 150, 34)
    elif time in ('day', 'morning'): sun(c, 1510, 160, 44)
    r = random.Random(o.get('seed', 31)); cols = [NL['toy_teal'], NL['toy_purple'], NL['toy_red'], NL['toy_yellow'], NL['feedpink']]
    # scroll river: a broad dotted stream feeding cards into the sky
    p = skia.Path(); p.moveTo(240, 1040); p.cubicTo(420, 850, 1260, 940, 1500, 310); p.cubicTo(1590, 130, 1690, 80, 1760, 60)
    c.drawPath(p, ink(58, '#0B1236' if time in ('night', 'evening') else '#FFFFFF', 70))
    c.drawPath(p, ink(34, NL['neon'] if time in ('night', 'evening') else '#FFFFFF', 75))
    for k in range(18):
        a = k / 17; x = lerp(270, 1710, a) + 90 * math.sin(a * 9); y = lerp(1010, 90, a) + 30 * math.sin(a * 7)
        c.drawCircle(x, y, 7 + (k % 3) * 3, fp(NL['neon2'] if time in ('night', 'evening') else '#FFFFFF', 160))
    cards = [(270, 770, -.13), (555, 610, .1), (865, 430, -.08), (1210, 710, .12), (1430, 320, -.1), (1630, 560, .09)]
    for i, (x, y, rot) in enumerate(cards):
        feed_card(c, x, y, 300, 414, ['', '', '', '', '', ''][i], ['house', 'car', 'plane', 'ring', 'trophy', 'star'][i],
                  make_look({'skin': r.choice(list(SKINS)), 'outfit': r.choice(['suit', 'hoodie', 'dress', 'tshirt']),
                             'color': r.choice(cols), 'hair': r.choice(['short', 'curly', 'bun', 'long', 'slick'])}),
                  0.0, rot, time, cols[i % len(cols)])
    floor = o.get('floor', True)
    y0 = 1010
    c.drawRect(skia.Rect(-900, y0, W + 900, H + 500), fp('#0A1234' if time in ('night', 'evening') else '#DDE7E4')); line(c, -900, y0, W + 900, y0, LW, '#0B1236' if time in ('night', 'evening') else INK)
    for i in range(28):
        xx = (i * 197) % (W + 400) - 200; yy = y0 + 26 + (i % 5) * 13; c.drawLine(xx, yy, xx + 100, yy, ink(3, NL['neon'] if time in ('night', 'evening') else '#FFFFFF', 60))
    return dict(floor=1000, ambient=_ambnl(time), lights=[('pool', 960, 440, 1100, .65)] if time in ('night', 'evening') else [],
                bulbs=[(1540, 210, 380, NL['phone'], 36)] if time in ('night', 'evening') else [],
                spots=[(500, 1000), (960, 1000), (1420, 1000)])


def set_life_board(c, o):
    time = o.get('time', 'day'); night = time == 'night'
    bg = _fg(c, time, '#101838', '#4B3C68', '#F3E3B8', '#2A294A', '#FFF2CE')
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), fp(bg))
    # toy table felt
    c.drawRect(skia.Rect(-900, 80, W + 900, H + 500), fp('#3D8C7B' if not night else '#245D66')); line(c, -900, 80, W + 900, 80, LW)
    for i in range(-9, 30): c.drawLine(i * 100, 80, i * 100, H + 400, ink(4, '#56A490' if not night else '#2F7378', 55))
    # winding life path
    pts = []
    for i in range(29):
        a = i / 28; x = 245 + a * 1390 + 92 * math.sin(a * math.pi * 3.1); y = 960 - a * 690 + 54 * math.sin(a * math.pi * 5.2)
        pts.append((x, y))
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    c.drawPath(p, ink(110, '#2B2545')); c.drawPath(p, ink(92, NL['toy_cream']))
    glyphs = ['cap', 'desk', 'key', 'car', 'ring', 'plane', 'trophy', 'star', 'cap', 'desk', 'key', 'car', 'ring', 'plane', 'trophy', 'star']
    for i, (x, y) in enumerate(pts[::2][:16]):
        v = [NL['toy_red'], NL['toy_blue'], NL['toy_yellow'], NL['toy_teal'], NL['toy_purple']][i % 5]
        c.drawCircle(x, y, 47, fp(v)); c.drawCircle(x, y, 47, ink(LW * .8))
        milestone_glyph(c, glyphs[i], x, y, .85)
    # start tile
    x0, y0 = pts[0]; rect(c, x0 - 68, y0 - 54, x0 + 68, y0 + 54, NL['toy_yellow'], LW); label(c, 'البداية', x0, y0 + 16, 38, INK, align='center', skew=0)
    for x, y, v, s in ((430, 874, NL['toy_yellow'], 1.05), (1060, 680, NL['toy_red'], .95), (1490, 390, NL['toy_teal'], .9)):
        toy_pawn(c, x, y, v, s, -8 if v == NL['toy_teal'] else 4)
    toy_die(c, 1660, 250, 1.05, -12); toy_die(c, 1740, 320, .72, 14)
    for (x, y, r_) in ((170, 300, 26), (1740, 150, 18), (1500, 920, 20)): c.drawCircle(x, y, r_, fp(NL['toy_purple'], 90))
    return dict(floor=1040, ambient=_ambnl(time), lights=[('pool', 960, 520, 1150, .9)] if night else [], bulbs=[],
                spots=[(420, 1040), (960, 1040), (1500, 1040)])


def set_empty_committee(c, o):
    time = o.get('time', 'night'); night = time == 'night'
    wall = _fg(c, time, '#28302F', '#5A5450', '#D8CFBD', '#3E3B40', '#E7DECA')
    c.drawRect(skia.Rect(-900, -700, W + 900, 900), fp(wall))
    for i in range(-12, 40): c.drawLine(i * 74, -700, i * 74, 900, ink(5, shade(wall, .88), 90))
    c.drawRect(skia.Rect(-900, 850, W + 900, H + 500), fp(_fg(c, time, '#2E2525', '#684D44', '#B79570', '#4B3A36', '#C2A07C'))); line(c, -900, 850, W + 900, 850, LW)
    wall_clock(c, 960, 150, 62)
    # empty judge chairs
    for i in range(5):
        x = 320 + i * 320; rect(c, x - 88, 390, x + 88, 560, '#4F3A2C' if not night else '#2E2938', LW, r=14)
        rect(c, x - 96, 530, x + 96, 630, '#5B4332' if not night else '#393146', LW * .7, r=10)
        line(c, x - 70, 628, x - 70, 720, LW * .8); line(c, x + 70, 628, x + 70, 720, LW * .8)
    # long table
    rect(c, 70, 650, 1850, 860, '#6F4B30' if not night else '#443449', LW); rect(c, 100, 672, 1820, 840, '#8D6343' if not night else '#57405C', LW * .6)
    for i in range(5):
        x = 300 + i * 325; rect(c, x - 100, 704, x + 100, 742, '#F4E7C5' if not night else '#AAA1B4', LW * .6, r=6)
        line(c, x - 60, 724, x + 60, 724, 5, '#A89C80' if not night else '#807590')
        rect(c, x - 34, 760, x + 34, 812, '#E9DFC8' if not night else '#8B829E', LW * .5, r=3)
    # dust
    r = random.Random(11)
    for _ in range(40):
        x, y = r.uniform(100, 1800), r.uniform(140, 800); c.drawCircle(x, y, r.uniform(1.5, 4), fp('#F0E3C6', r.randint(25, 70)))
    return dict(floor=1040, ambient=_ambnl(time), lights=[('pool', 960, 360, 700, .6), ('oval', 960, 1040, 650, 120, .5)] if night else [],
                bulbs=[(960, 160, 180, '#FFE4A8', 25)] if night else [], spots=[(520, 1040), (960, 1040), (1400, 1040)])


def set_race_track(c, o):
    time = o.get('time', 'night'); night = time == 'night'; sky(c, _tm(time), 660)
    if time in ('night', 'evening'): stars(c); moon(c, 1550, 150, 34)
    elif time in ('day', 'morning'): sun(c, 1520, 150, 54); cloud(c, 500, 180, .8, '#FFFFFF', 210)
    blur_begin(c, 1.6); far_city(c, 650, _tm(time), 18); c.restore()
    # grandstands
    for x0, x1 in ((-100, 460), (1460, 2020)):
        rect(c, x0, 380, x1, 720, '#4C4B60' if night else '#D2C6AD', LW)
        for row in range(5):
            yy = 420 + row * 62; line(c, x0 + 18, yy, x1 - 18, yy, 6, '#333344' if night else '#A69B86')
            for k in range(6): c.drawCircle(x0 + 46 + k * 60, yy - 16, 9, fp('#F2C14E' if not night else '#E8C984', 170))
    # track
    track = skia.Path.Polygon([(-100, 1040), (2020, 1040), (1240, 660), (760, 660)], True)
    shape(c, track, '#A94B48' if night else '#D86C5E', LW)
    for k in range(1, 8):
        x_b, x_t = -100 + k * 260, 760 + k * 66; line(c, x_b, 1040, x_t, 660, 5, '#F6E7D4' if not night else '#E2B7AF', 160)
    for k in range(4):
        y = 1040 - k * 96; line(c, -100, y, 2020, y, 3, '#F6E7D4' if not night else '#E2B7AF', 80)
    # finish gate
    rect(c, 890, 400, 930, 760, '#F4EFE2', LW); rect(c, 1030, 400, 1070, 760, '#F4EFE2', LW)
    rect(c, 870, 380, 1090, 450, '#F8F3E6', LW)
    for i in range(6):
        for j in range(2): rect(c, 878 + i * 34, 388 + j * 24, 912 + i * 34, 412 + j * 24, '#2B2D3C' if (i + j) % 2 else '#FFFFFF', 0)
    label(c, 'النهاية', 980, 490, 48, RED, align='center', stroke=8)
    # lane flags + dust
    for i in range(5):
        x = 200 + i * 390; line(c, x, 760, x, 680, LW * .7); poly(c, [(x, 680), (x + 42, 692), (x, 706)], NL['toy_teal'], LW * .5)
    r = random.Random(8)
    for _ in range(24): c.drawCircle(r.uniform(100, 1800), r.uniform(720, 1000), r.uniform(2, 5), fp('#F4E7C5', 55))
    return dict(floor=1000, ambient=_ambnl(time), lights=[('pool', 960, 620, 1000, .55)] if night else [],
                bulbs=[(980, 430, 280, '#FFF0C0', 40)] if night else [], spots=[(400, 1000), (960, 1000), (1500, 1000)])


def set_family_gathering(c, o):
    time = o.get('time', 'night'); night = time == 'night'; wall = _fg(c, time, '#563A45', '#73545D', '#E8D4B4', '#5B424A', '#F1DDBA')
    c.drawRect(skia.Rect(-900, -600, W + 900, 850), fp(wall))
    for i in range(-10, 38):
        for j in range(-4, 14): c.drawCircle(i * 76 + (j % 2) * 38, j * 78, 5, fp(shade(wall, .86), 120))
    c.drawRect(skia.Rect(-900, 780, W + 900, 850), fp(shade(wall, .72))); line(c, -900, 780, W + 900, 780, LW)
    c.drawRect(skia.Rect(-900, 850, W + 900, H + 500), fp(_fg(c, time, '#4A3030', '#765246', '#B9895A', '#5B3F39', '#C99966'))); line(c, -900, 850, W + 900, 850, LW)
    for i in range(-6, 30): c.drawLine(i * 110, 850, i * 110 - 160, H + 300, ink(3, shade('#B9895A', .8)))
    win = window(c, 1350, 140, 1770, 560, _tm(time), frame='#E6D6BC', seed=22, curtains='#8D3C4C')
    # two sofas and a tea table; layout deliberately different from set_home
    rect(c, 90, 730, 720, 880, '#B65D45' if not night else '#7C4050', LW, r=24); rect(c, 110, 820, 700, 990, '#C96C52' if not night else '#8D4E5B', LW, r=20)
    rect(c, 180, 850, 650, 960, '#D77A5E' if not night else '#9B5B67', LW * .6, r=16)
    rect(c, 1110, 730, 1740, 880, '#B65D45' if not night else '#7C4050', LW, r=24); rect(c, 1130, 820, 1720, 990, '#C96C52' if not night else '#8D4E5B', LW, r=20)
    oval(c, 780, 900, 1080, 1050, '#7E5338' if not night else '#493344', LW); oval(c, 812, 926, 1048, 1022, '#E7C98F' if not night else '#B99775', LW * .6)
    # tea + sweets
    oval(c, 850, 890, 930, 934, '#F6EED4', LW * .6); circ(c, 900, 866, 11, GOLD, LW * .5); c.drawArc(skia.Rect(918, 854, 948, 884), -90, 180, False, ink(5))
    for i, (x, y, v) in enumerate(((980, 938, '#C57A48'), (1010, 926, '#D89B60'), (952, 946, '#B96A42'))): oval(c, x - 18, y - 10, x + 18, y + 10, v, LW * .4)
    # relative silhouettes behind the sofas
    r = random.Random(42); loks = []
    for i in range(5):
        loks.append(make_look({'skin': r.choice(list(SKINS)), 'outfit': r.choice(['dress', 'suit', 'sweater', 'tshirt']),
                               'color': r.choice(['#7A3C4A', '#355E6A', '#6D5A84', '#9A6748', '#4D6A4A']),
                               'hair': r.choice(['bun', 'short', 'curly', 'long']), 'hair_col': r.choice(['#1C1B22', '#6B4A2A', '#8A8A92'])}))
    for x, s, lk, f in ((260, .70, loks[0], .4), (480, .66, loks[1], -.3), (1530, .7, loks[2], .3), (1750, .66, loks[3], -.4)):
        draw_char(c, x, 1020, s, lk, face=f, eyes='dot', mouth='smile', brow=.1, tilt=1.2 * math.sin(x))
    # the cousin corner
    rect(c, 1510, 240, 1800, 480, '#C39A45', LW); rect(c, 1530, 260, 1780, 460, '#F4E7C5', LW * .6)
    c.drawCircle(1655, 330, 58, fp('#E6BE8E')); c.drawCircle(1655, 300, 64, fp('#2A2422', 180)); label(c, 'البطل', 1655, 438, 30, INK, align='center', skew=0)
    plant(c, 70, 1020, .8); rug(c, 360, 950, 1400, 1080, '#7A3D50' if not night else '#56334B')
    return dict(floor=1030, ambient=_ambnl(time), lights=[('pool', 1500, 620, 520, .88), ('path', win, .62, 20), ('oval', 900, 1030, 540, 100, .52)],
                bulbs=[(1450, 580, 340, '#FFD98A', 48)] if night else [], spots=[(480, 1030), (900, 1030), (1440, 1030)])


def set_graduation_hall(c, o):
    time = o.get('time', 'night'); night = time == 'night'; wall = _fg(c, time, '#232A54', '#4E4266', '#DED3C2', '#34324D', '#EADFCB')
    c.drawRect(skia.Rect(-900, -700, W + 900, 660), fp(wall))
    for i in range(-12, 40): c.drawLine(i * 72, -700, i * 72, 660, ink(5, shade(wall, .88), 80))
    # stage + curtains
    rect(c, 220, 380, 1700, 700, '#5B3B4D' if not night else '#342C4B', LW); rect(c, 260, 420, 1660, 680, '#7A5362' if not night else '#48405F', LW * .6)
    for x0, x1 in ((120, 330), (1590, 1800)):
        p = skia.Path(); p.moveTo(x0, 360); p.lineTo(x1, 360); p.lineTo(x1 - 40, 760); p.quadTo((x0 + x1) / 2, 800, x0 + 30, 760); p.close()
        shape(c, p, '#8E3B4B' if not night else '#5A2F4D', LW)
        for k in range(1, 4): line(c, x0 + k * (x1 - x0) / 4, 370, x0 + k * (x1 - x0) / 4 - 14, 760, LW * .5, shade('#8E3B4B', .8))
    rect(c, 520, 270, 1400, 360, '#F4E7C5', LW); label(c, 'حفل التخرج', 960, 330, 58, '#6B3B52', align='center', stroke=5)
    # rows of chairs
    for row in range(4):
        y = 760 + row * 74; sw = 170 + row * 8
        for k in range(9):
            x = 190 + k * 190 - row * 20; rect(c, x, y, x + 88, y + 58, '#A24646' if not night else '#5D3A4D', LW * .6, r=8)
            line(c, x + 12, y + 58, x + 4, y + 100, LW * .6); line(c, x + 76, y + 58, x + 84, y + 100, LW * .6)
    # caps in the air
    r = random.Random(6)
    for i in range(15):
        x, y = r.uniform(250, 1670), r.uniform(100, 350); s = r.uniform(.25, .55); ang = r.uniform(-35, 35)
        c.save(); c.translate(x, y); c.rotate(ang); stage_cap(c, 0, 0, s); c.restore()
    return dict(floor=1060, ambient=_ambnl(time), lights=[('pool', 960, 440, 900, .78), ('oval', 960, 1060, 700, 130, .5)],
                bulbs=[(960, 300, 320, '#FFE3A2', 70)] if night else [], spots=[(380, 1060), (960, 1060), (1540, 1060)])


def stage_cap(c, x, y, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    poly(c, [(-70, 0), (0, -30), (70, 0), (0, 30)], '#252B50', LW * .8); rect(c, -30, 20, 30, 58, '#252B50', LW * .7)
    line(c, 54, 2, 72, 54, LW * .8, GOLD); circ(c, 72, 58, 8, GOLD, LW * .5); c.restore()


def set_grey_office(c, o):
    time = o.get('time', 'night'); night = time == 'night'
    base = _fg(c, time, '#353842', '#6B6768', '#D5D1C5', '#56545A', '#E0DACD')
    c.drawRect(skia.Rect(-900, -700, W + 900, 900), fp(base))
    for i in range(-14, 48): c.drawLine(i * 58, -700, i * 58, 900, ink(4, shade(base, .9), 80))
    c.drawRect(skia.Rect(-900, 900, W + 900, H + 500), fp(_fg(c, time, '#4B4D55', '#77716C', '#B6B0A2', '#636066', '#C6C0B2'))); line(c, -900, 900, W + 900, 900, LW)
    wall_clock(c, 960, 160, 54)
    for x0 in (80, 530, 980, 1430):
        rect(c, x0, 610, x0 + 410, 680, '#7E8188' if not night else '#4A4D59', LW * .7); rect(c, x0 + 20, 540, x0 + 150, 610, '#B8C0C4' if not night else '#6A6E7C', LW * .6)
        rect(c, x0 + 24, 552, x0 + 146, 602, '#A9D8E8' if not night else '#5A8CAC', LW * .5)
        line(c, x0 + 210, 615, x0 + 390, 615, LW * .5); line(c, x0 + 220, 642, x0 + 350, 642, LW * .5)
        rect(c, x0 + 190, 700, x0 + 380, 900, '#93969B' if not night else '#565966', LW * .7, r=6)
    # fluorescent bars
    for x in (400, 960, 1520):
        rect(c, x - 170, 60, x + 170, 92, '#E8E4D8' if not night else '#8E8A88', LW * .6, r=5)
        line(c, x - 140, 76, x + 140, 76, LW * .5, '#FFFFFF' if not night else '#D7D2B8')
    return dict(floor=1024, ambient=_ambnl(time), lights=[('pool', 420, 300, 520, .55), ('pool', 960, 300, 520, .55), ('pool', 1500, 300, 520, .55)] if night else [],
                bulbs=[(x, 80, 260, '#E9F3D8', 24) for x in (400, 960, 1520)] if night else [], spots=[(500, 1024), (1000, 1024), (1500, 1024)])


def set_startup_loft(c, o):
    time = o.get('time', 'night'); night = time == 'night'; wall = _fg(c, time, '#3B3542', '#655061', '#F1E5D0', '#514650', '#F3E8D3')
    c.drawRect(skia.Rect(-900, -700, W + 900, 890), fp(wall))
    for i in range(-10, 38): c.drawLine(i * 120, -700, i * 120, 890, ink(3, shade(wall, .94), 80))
    c.drawRect(skia.Rect(-900, 820, W + 900, 890), fp(shade(wall, .8))); line(c, -900, 820, W + 900, 820, LW)
    c.drawRect(skia.Rect(-900, 890, W + 900, H + 500), fp(_fg(c, time, '#6B4A34', '#7A5848', '#D9B184', '#5E4438', '#E0B88B'))); line(c, -900, 890, W + 900, 890, LW)
    # exposed beams + string lights
    for y in (80, 160): line(c, -900, y, W + 900, y, 16, INK); line(c, -900, y, W + 900, y, 8, '#70553D')
    sp = skia.Path(); sp.moveTo(-100, 170); sp.quadTo(400, 330, 960, 220); sp.quadTo(1500, 110, 2020, 270); c.drawPath(sp, ink(4, '#302A2C'))
    for k in range(14):
        x = -60 + k * 150; y = 170 + 70 * math.sin(k * .9) + (40 if 400 < x < 1200 else 0); c.drawLine(x, y, x, y + 24, ink(3, INK))
        c.drawCircle(x, y + 38, 12, fp('#FFE8A8' if night else '#FFF3C8')); c.drawCircle(x, y + 38, 32, fp('#FFE8A8', 45))
    # whiteboard + sticky notes
    rect(c, 210, 230, 920, 670, '#8E5C36', LW, r=10); rect(c, 238, 258, 892, 642, '#FBF9F0', LW * .7)
    for i, (x, y, v) in enumerate(((300, 320, '#F2C14E'), (370, 300, '#FF8E9D'), (300, 390, '#89D5C0'), (780, 330, '#B6A4ED'))):
        rect(c, x, y, x + 60, y + 54, v, LW * .5, r=3)
    for i in range(5): line(c, 480, 340 + i * 52, 720 + (i % 3) * 50, 340 + i * 52, LW * .6, '#4A8FA8')
    # long table + plants + bean bags
    rect(c, 710, 760, 1480, 920, '#A9754A', LW); line(c, 740, 772, 1450, 772, LW * .5, '#C99966')
    for x in (770, 930, 1090, 1250, 1410):
        rect(c, x - 44, 700, x + 44, 760, '#373B50', LW * .6, r=6)
    for x, v in ((1300, '#5DAE6B'), (1510, '#5DAE6B'), (1660, '#8ABF6A')): plant(c, x, 990, .8)
    oval(c, 300, 940, 560, 1050, '#8A6DE0' if not night else '#61558E', LW); oval(c, 560, 960, 780, 1050, '#3FC6B8' if not night else '#4A7D83', LW)
    return dict(floor=1030, ambient=_ambnl(time), lights=[('pool', 960, 360, 900, .75), ('oval', 960, 1030, 700, 120, .5)],
                bulbs=[(x, 250, 300, '#FFE8A8', 44) for x in (250, 800, 1500)] if night else [], spots=[(400, 1030), (1000, 1030), (1600, 1030)])


def set_passion_workshop(c, o):
    time = o.get('time', 'night'); night = time == 'night'; wall = _fg(c, time, '#4B322A', '#735041', '#E8D1AE', '#5C4034', '#F0D9B4')
    c.drawRect(skia.Rect(-900, -700, W + 900, 890), fp(wall))
    for y in range(-20, 50): c.drawLine(-900, y * 50 + 80, W + 900, y * 50, ink(4, shade(wall, .84), 70))
    c.drawRect(skia.Rect(-900, 850, W + 900, H + 500), fp(_fg(c, time, '#4D3027', '#795039', '#BE8B5E', '#5E3F33', '#C79563'))); line(c, -900, 850, W + 900, 850, LW)
    win = window(c, 1370, 170, 1770, 560, _tm(time), frame='#4E3122', seed=27, curtains='#9A5A3A')
    # pegboard + tools
    rect(c, 170, 220, 720, 610, '#74503A', LW, r=8); rect(c, 188, 238, 702, 592, '#B2875D', LW * .6)
    for i in range(8): c.drawCircle(210 + i * 66, 280, 5, fp('#4D3027', 120))
    line(c, 300, 300, 360, 430, LW * 1.4, '#4B4B55'); rect(c, 270, 290, 330, 315, '#7A7F8C', LW * .5)
    line(c, 510, 300, 510, 420, LW * .8, '#3C3F48'); c.drawCircle(510, 300, 28, fp('#3C3F48')); c.drawCircle(510, 300, 15, fp('#B2875D'))
    poly(c, [(620, 300), (660, 360), (620, 420), (600, 360)], '#A9B2B8', LW * .6)
    # workbench + work in progress
    rect(c, 660, 680, 1550, 850, '#8B5A3C', LW); rect(c, 690, 704, 1520, 830, '#A8754A', LW * .6)
    rect(c, 930, 620, 1240, 704, '#D9C39D', LW * .7, r=8); circ(c, 1070, 580, 42, '#E8C07A', LW); line(c, 1070, 538, 1070, 500, LW * .7, GOLD); circ(c, 1070, 492, 10, GOLD, LW * .5)
    for x, v in ((760, '#8A6DE0'), (1400, '#3FC6B8'), (1480, '#C95454')): rect(c, x - 22, 640, x + 22, 704, v, LW * .5, r=4)
    plant(c, 1640, 990, .9); plant(c, 1800, 1000, .6)
    rug(c, 700, 900, 1500, 1050, '#6B4A3A' if not night else '#46333A')
    return dict(floor=1030, ambient=_ambnl(time), lights=[('pool', 1070, 600, 520, .92), ('path', win, .6, 20), ('oval', 1080, 1030, 520, 100, .45)],
                bulbs=[(1070, 570, 260, '#FFE0A0', 70)] if night else [], spots=[(560, 1030), (1060, 1030), (1540, 1030)])


def set_regret_corridor(c, o):
    time = o.get('time', 'night'); night = time == 'night'; vp = (960, 510)
    bg = _fg(c, time, '#242538', '#4E4650', '#D8C7AE', '#3B3740', '#E5D5BC')
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 500), fp(bg))
    # perspective floor / walls
    poly(c, [(-900, H + 500), (W + 900, H + 500), (1050, vp[1] + 60), (870, vp[1] + 60)], _fg(c, time, '#1A1B2E', '#4C3C3C', '#B58C67', '#3A2F35', '#C39972'), LW)
    for side in (-1, 1):
        x_out = -250 if side < 0 else W + 250; x_in = vp[0] + side * 90
        poly(c, [(x_out, -700), (x_in, vp[1] - 80), (x_in, vp[1] + 80), (x_out, H + 500)], _fg(c, time, '#2E3046', '#5C4A4F', '#C7B49E', '#4A4047', '#D7C4AA'), LW)
        for k in range(4):
            t0 = k / 4; t1 = (k + .72) / 4
            xa = lerp(x_out, x_in, t0); xb = lerp(x_out, x_in, t1); ya = lerp(H + 500, vp[1] + 80, t0); yb = lerp(H + 500, vp[1] + 80, t1)
            rect(c, min(xa, xb), lerp(700, vp[1] - 50, t0), max(xa, xb), lerp(970, vp[1] + 10, t0), '#5A3E3D' if not night else '#2D2B41', LW * .6, r=4)
            # old calendar page
            cx = (xa + xb) / 2; cy = (ya + yb) / 2 - 40
            c.save(); c.translate(cx, cy); c.rotate(-8 if side < 0 else 8); rect(c, -52, -62, 52, 62, '#E9DDC2' if not night else '#A8A0AD', LW * .45); rect(c, -52, -62, 52, -34, '#A84545', 0); line(c, -34, -20, 34, -20, LW * .3, '#8C7F6C'); line(c, -30, 4, 28, 4, LW * .3, '#8C7F6C'); c.restore()
    # dust at the far end
    for i, a in ((90, 55), (150, 35), (230, 22)):
        c.drawCircle(vp[0], vp[1] + 50, i, fp('#F2E3C2', a))
    r = random.Random(5)
    for _ in range(34): c.drawCircle(r.uniform(300, 1620), r.uniform(200, 900), r.uniform(1.4, 4), fp('#EDD9B6', r.randint(30, 80)))
    for i in range(6):
        x, y = r.uniform(300, 1600), r.uniform(880, 1010); c.save(); c.translate(x, y); c.rotate(r.uniform(-20, 20)); rect(c, -38, -28, 38, 28, '#E9DDC2', LW * .4); c.restore()
    return dict(floor=1020, ambient=_ambnl(time), lights=[('pool', 960, 500, 500, .55)] if night else [], bulbs=[], spots=[(560, 1020), (960, 1020), (1360, 1020)])


def set_road_milestones(c, o):
    time = o.get('time', 'night'); night = time == 'night'; sky(c, _tm(time), 720)
    if time in ('night', 'evening'): stars(c); moon(c, 1510, 160, 38)
    elif time in ('day', 'morning'): sun(c, 1530, 155, 48); cloud(c, 480, 180, 1.0, '#FFFFFF', 220)
    # layered hills
    for y, v in ((640, '#6D5A5E' if night else '#A78770'), (690, '#806752' if night else '#C5A078')):
        p = skia.Path(); p.moveTo(-200, H); p.lineTo(-200, y)
        for i in range(12): p.lineTo(i * 190, y - 70 * math.sin(i * 1.1) - 20)
        p.lineTo(W + 200, H); p.close(); shape(c, p, v, 0)
    # dusty road to horizon
    road = skia.Path.Polygon([(-200, 1080), (2120, 1080), (1110, 640), (830, 640)], True)
    shape(c, road, '#B78A5E' if not night else '#554453', LW)
    for k in range(1, 6):
        x0 = -200 + k * 380; x1 = 830 + k * 55; line(c, x0, 1080, x1, 640, 3, '#DDBD92' if not night else '#7A6878', 90)
    for i in range(8):
        y = 700 + i * 45; w = 30 + i * 10; c.drawRect(skia.Rect(950 - w, y, 950 + w, y + 16), fp('#9B724E' if not night else '#453747', 90))
    # milestones with blank engraved plaques (no numbers invented)
    for x, y, s in ((370, 960, 1.1), (1430, 900, 1.0), (510, 800, .78), (1290, 760, .7), (720, 700, .55)):
        rect(c, x - 26 * s, y - 128 * s, x + 26 * s, y, '#E5D6BC' if not night else '#A69AA8', LW * .7, r=12)
        rect(c, x - 18 * s, y - 100 * s, x + 18 * s, y - 64 * s, '#C9B68F' if not night else '#7B6A7D', LW * .4, r=4)
        c.drawLine(x - 12 * s, y - 88 * s, x + 12 * s, y - 88 * s, ink(3, '#8E7B64'))
    # signpost
    line(c, 1580, 980, 1580, 560, 16, INK); line(c, 1580, 980, 1580, 560, 8, '#7C5A3D')
    poly(c, [(1580, 620), (1800, 600), (1822, 640), (1800, 680), (1580, 660)], '#D9B97A', LW); label(c, 'طريقك', 1690, 648, 40, INK, align='center', skew=0)
    poly(c, [(1580, 730), (1380, 714), (1358, 750), (1380, 786), (1580, 770)], '#D9B97A', LW); label(c, 'مشوارك', 1480, 758, 34, INK, align='center', skew=0)
    for _ in range(20):
        r = random.Random(_ + 4); c.drawCircle(r.uniform(100, 1800), r.uniform(820, 1040), r.uniform(2, 5), fp('#F2E3C2', 45))
    return dict(floor=1000, ambient=_ambnl(time), lights=[('pool', 960, 620, 900, .5)] if night else [],
                bulbs=[(1510, 170, 230, '#FFF0C8', 25)] if night else [], spots=[(400, 1000), (960, 1000), (1520, 1000)])


def set_station_platform(c, o):
    time = o.get('time', 'night'); night = time == 'night'; sky(c, _tm(time), 610)
    if time in ('night', 'evening'): stars(c); moon(c, 1480, 140, 30)
    elif time in ('day', 'morning'): sun(c, 1530, 140, 40)
    blur_begin(c, 2.0); far_city(c, 600, _tm(time), 16); c.restore()
    # tracks + blurred trains
    c.drawRect(skia.Rect(-900, 620, W + 900, 800), fp('#3B3C4A' if not night else '#232536')); line(c, -900, 620, W + 900, 620, LW)
    for i in range(3):
        y = 670 + i * 40; c.drawRect(skia.Rect(-900, y, W + 900, y + 12), fp('#7C7A78' if not night else '#656470'))
    c.drawRect(skia.Rect(120, 520, 800, 620), fp('#8A8CA0', 180)); c.drawRect(skia.Rect(900, 540, 1470, 620), fp('#9A9CAC', 145))
    for i in range(9): c.drawRect(skia.Rect(150 + i * 72, 560, 210 + i * 72, 590), fp('#E8F0F5', 100))
    # platform and canopy
    c.drawRect(skia.Rect(-900, 800, W + 900, H + 500), fp('#B7AB96' if not night else '#554C5C')); line(c, -900, 800, W + 900, 800, LW)
    for i in range(-4, 20): c.drawLine(i * 140, 800, i * 140 - 180, H + 300, ink(3, '#8A7E6E' if not night else '#3E3747'))
    for x in (320, 1180):
        line(c, x, 800, x, 390, 18, INK); line(c, x, 800, x, 390, 9, '#6E5A4E'); line(c, x, 390, x + 240, 320, 18, INK); line(c, x, 390, x + 240, 320, 9, '#6E5A4E')
    # bench, clock, sign
    rect(c, 150, 780, 570, 840, '#8B5A3C', LW); rect(c, 180, 820, 540, 900, '#A8754A', LW * .7)
    line(c, 210, 900, 200, 990, LW * .8); line(c, 510, 900, 520, 990, LW * .8)
    wall_clock(c, 1180, 520, 44)
    rect(c, 1320, 290, 1740, 370, '#26345A', LW); label(c, 'الرصيف', 1530, 338, 44, CREAM, align='center', stroke=6)
    line(c, 330, 700, 330, 620, LW * .7); rect(c, 330, 610, 470, 660, '#F4E7C5', LW * .5); label(c, 'قطار', 400, 646, 26, INK, align='center', skew=0)
    return dict(floor=1000, ambient=_ambnl(time), lights=[('pool', 330, 380, 460, .85), ('pool', 1180, 380, 460, .78), ('oval', 900, 1000, 600, 100, .45)],
                bulbs=[(330, 360, 240, '#FFE8B8', 80), (1180, 360, 240, '#FFE8B8', 70)] if night else [], spots=[(400, 1000), (960, 1000), (1480, 1000)])


def set_trail_uphill(c, o):
    time = o.get('time', 'night'); night = time == 'night'; sky(c, _tm(time), 700)
    if time in ('night', 'evening'): stars(c); moon(c, 1560, 150, 32)
    elif time in ('day', 'morning'): sun(c, 1500, 150, 46); cloud(c, 480, 170, 1.1, '#FFFFFF', 220)
    # layered mountains
    for y, v, h in ((610, '#4D5A66' if night else '#8FA5A0', 130), (690, '#5F6D62' if night else '#AAB58A', 170), (770, '#6A7558' if night else '#B9B47B', 210)):
        p = skia.Path(); p.moveTo(-300, H); p.lineTo(-300, y)
        for i in range(10): p.lineTo(i * 240, y - h * (.5 + .5 * math.sin(i * 1.4)))
        p.lineTo(W + 300, H); p.close(); shape(c, p, v, 0)
    # switchback trail
    pts = [(1000, 1040), (760, 940), (1120, 850), (840, 760), (1180, 680), (960, 610)]
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    c.drawPath(p, ink(80, '#5A4537' if night else '#8C6A4C')); c.drawPath(p, ink(62, '#D2B280' if night else '#E3C58F'))
    for i, (x, y) in enumerate(pts[1:]):
        line(c, x + 30, y, x + 30, y - 62, LW * .7); poly(c, [(x + 30, y - 62), (x + 88, y - 50), (x + 30, y - 36)], NL['toy_teal'] if not night else '#4E8A83', LW * .5)
    for x, y in ((300, 820), (1550, 850), (1720, 960), (450, 1000)):
        c.drawCircle(x, y, 20, fp('#6C7254' if not night else '#3E4552', 180)); c.drawCircle(x + 30, y + 16, 14, fp('#7E845E' if not night else '#444B58', 170))
    return dict(floor=1020, ambient=_ambnl(time), lights=[('pool', 960, 620, 700, .45)] if night else [], bulbs=[], spots=[(500, 1020), (960, 1020), (1450, 1020)])


def set_study_corner(c, o):
    time = o.get('time', 'day'); night = time == 'night'; wall = _fg(c, time, '#4A3E46', '#745C5A', '#F1E3C7', '#5A4B50', '#F8E9CC')
    c.drawRect(skia.Rect(-900, -700, W + 900, 890), fp(wall))
    for i in range(-14, 48): c.drawLine(i * 64, -700, i * 64, 890, ink(3, shade(wall, .93), 70))
    c.drawRect(skia.Rect(-900, 830, W + 900, 890), fp(shade(wall, .8))); line(c, -900, 830, W + 900, 830, LW)
    c.drawRect(skia.Rect(-900, 890, W + 900, H + 500), fp(_fg(c, time, '#5A3E35', '#775144', '#C49368', '#65483C', '#D3A274'))); line(c, -900, 890, W + 900, 890, LW)
    win = window(c, 1320, 150, 1770, 650, _tm(time), frame='#E8DDCA', seed=33, curtains='#6A9A98')
    # desk at the left, notebook, tea, plant, lamp
    rect(c, 80, 720, 850, 820, '#A8754A', LW); rect(c, 110, 744, 820, 806, '#C08C5A', LW * .6)
    line(c, 140, 820, 120, 1030, LW * .9); line(c, 790, 820, 810, 1030, LW * .9)
    rect(c, 260, 630, 560, 722, '#FFF9E9', LW * .6, r=6); line(c, 292, 670, 520, 670, LW * .4, '#C4B89D'); line(c, 292, 700, 470, 700, LW * .4, '#C4B89D')
    rect(c, 390, 710, 430, 724, '#E8485A', LW * .4, r=2)
    oval(c, 650, 744, 736, 790, '#F6EED4', LW * .6); line(c, 736, 756, 780, 744, LW * .5); c.drawArc(skia.Rect(742, 738, 792, 782), -60, 200, False, ink(5)); line(c, 680, 742, 680, 710, LW * .4, '#FFFFFF', 100)
    line(c, 960, 1030, 960, 700, 12, INK); line(c, 960, 1030, 960, 700, 6, '#C9A04A'); poly(c, [(910, 700), (1010, 700), (996, 630), (924, 630)], '#FFF2B8', LW)
    plant(c, 1180, 1010, 1.0); plant(c, 1800, 1020, .9)
    # low bookshelf under the window
    rect(c, 1180, 760, 1790, 900, '#8B5A3C', LW); rect(c, 1200, 780, 1770, 880, '#A8754A', LW * .5)
    for x, v in ((1220, '#C95454'), (1280, '#5D7BD6'), (1340, '#5DAE6B'), (1400, '#F2C14E'), (1460, '#8A6DE0')): rect(c, x, 796, x + 44, 866, v, LW * .4, r=3)
    rug(c, 500, 920, 1300, 1060, '#7FA9A0' if not night else '#4A5566')
    return dict(floor=1030, ambient=_ambnl(time), lights=[('pool', 960, 650, 760, .85), ('path', win, .7, 18), ('oval', 850, 1030, 520, 90, .5)],
                bulbs=[(960, 620, 260, '#FFE6B0', 65)] if night else [], spots=[(430, 1030), (960, 1030), (1490, 1030)])


def set_garden_patch(c, o):
    time = o.get('time', 'day'); night = time == 'night'; sky(c, _tm(time), 720)
    if time in ('night', 'evening'): stars(c); moon(c, 1530, 150, 34)
    elif time in ('day', 'morning'): sun(c, 1510, 150, 52); cloud(c, 420, 170, .9, '#FFFFFF', 220)
    # distant fence and small house
    c.drawRect(skia.Rect(0, 650, W, 760), fp('#8DAF72' if not night else '#4D6262')); line(c, 0, 650, W, 650, 4)
    for x in range(40, 1900, 90):
        line(c, x, 590, x, 760, 8, '#E8D8B4' if not night else '#8D7F7A'); poly(c, [(x, 590), (x + 14, 570), (x + 28, 590)], '#E8D8B4' if not night else '#8D7F7A', LW * .4)
    for y in (640, 700): line(c, 0, y, W, y, 7, '#D5C39C' if not night else '#786B6E')
    # soil patch
    oval(c, 360, 930, 1560, 1080, '#8B5A3C' if not night else '#513E43', LW); oval(c, 410, 950, 1510, 1054, NL['soil'] if not night else '#5D4446', LW * .6)
    for i in range(8):
        x = 520 + i * 125; y = 982 + (i % 2) * 24
        line(c, x, y, x + 2, y - 45, LW * .6, NL['leaf_d']); c.drawCircle(x - 14, y - 42, 12, fp(NL['leaf'])); c.drawCircle(x + 16, y - 36, 10, fp(NL['leaf']))
    watering = (1050, 930); line(c, 1020, 850, 1080, 780, 14, INK); line(c, 1020, 850, 1080, 780, 7, '#4C8E88'); poly(c, [(1030, 850), (1120, 840), (1160, 930), (1050, 950)], '#5DAE6B' if not night else '#427A70', LW); line(c, 1100, 840, 1170, 780, LW * .7); c.drawCircle(1170, 780, 13, fp('#9ED8E0'))
    # little garden stakes
    for i in range(5):
        x = 300 + i * 310; line(c, x, 900, x, 850, LW * .5); rect(c, x - 20, 830, x + 20, 866, '#F4E7C5' if not night else '#A79A9A', LW * .3, r=2)
    return dict(floor=1020, ambient=_ambnl(time), lights=[('oval', 960, 1030, 700, 110, .5)] if night else [],
                bulbs=[(1510, 170, 240, '#FFF1C8', 20)] if night else [], spots=[(520, 1020), (960, 1020), (1420, 1020)])


def set_dawn_path(c, o):
    time = o.get('time', 'dusk'); night = time == 'night'
    top, bot = {'night': ('#090E2C', '#303B74'), 'dusk': ('#4B3C78', '#FFC07A'), 'day': ('#79C9F0', '#FFF2CC'),
                'evening': ('#1A234A', '#9A6A73'), 'morning': ('#78BDE6', '#FFF0BE')}.get(time, ('#4B3C78', '#FFC07A'))
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 500), sp(linear(0, -500, 0, 1040, [hx(top), hx(bot)])))
    if time in ('night', 'evening'): stars(c); moon(c, 1500, 160, 34)
    else:
        sun(c, 960, 540, 90 if time != 'dusk' else 72)
        for k, a in ((3.4, 18), (2.4, 26), (1.6, 42)): c.drawCircle(960, 540, 90 * k, fp('#FFE0A0', a))
    # soft hills
    for y, v in ((600, '#6A7E72' if not night else '#39445F'), (690, '#7E946E' if not night else '#485468'), (780, '#95A56E' if not night else '#566072')):
        p = skia.Path(); p.moveTo(-300, H); p.lineTo(-300, y)
        for i in range(10): p.lineTo(i * 240, y - 70 * math.sin(i * .9) - 20)
        p.lineTo(W + 300, H); p.close(); shape(c, p, v, 0)
    # winding dirt path to horizon
    pts = [(960, 1080), (900, 970), (1080, 880), (860, 790), (1030, 700), (960, 600)]
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    c.drawPath(p, ink(104, '#7A5C45' if not night else '#4D4053')); c.drawPath(p, ink(86, '#D3B184' if not night else '#8B7481'))
    for i, (x, y) in enumerate(pts[1:-1]):
        c.drawCircle(x - 30, y + 8, 7, fp('#B08A62' if not night else '#6C5666'))
    # flowers and small tree at the far edge
    r = random.Random(19)
    for _ in range(26):
        x, y = r.uniform(70, 1850), r.uniform(820, 1040); c.drawCircle(x, y, r.uniform(2, 4), fp('#F7E6A8' if not night else '#A99A9A', 150))
    line(c, 260, 880, 260, 690, 14, INK); line(c, 260, 880, 260, 690, 7, '#6F4B36')
    for dx, dy, rr in ((-36, -36, 54), (26, -58, 62), (70, -26, 44)): c.drawCircle(260 + dx, 690 + dy, rr, fp('#5DAE6B' if not night else '#4C6E64'))
    return dict(floor=1000, ambient=_ambnl(time), lights=[('pool', 960, 560, 900, .35)] if night else [],
                bulbs=[(960, 540, 300, '#FFE2A0', 90)] if not night else [(1500, 160, 200, '#D8E0FF', 28)],
                spots=[(520, 1000), (960, 1000), (1420, 1000)])


FLOORS = dict(bedroom_2am=1020, feed_sky=1000, life_board=1040, empty_committee=1040, race_track=1000, family_gathering=1030,
              graduation_hall=1060, grey_office=1024, startup_loft=1030, passion_workshop=1030, regret_corridor=1020,
              road_milestones=1000, station_platform=1000, trail_uphill=1020, study_corner=1030, garden_patch=1020, dawn_path=1000)

SETS = dict(office=set_office, home=set_home, street=set_street, skyline=set_skyline, board=set_board, table=set_table,
            void=set_void, black=set_black, map=set_map,
            bedroom_2am=set_bedroom_2am, feed_sky=set_feed_sky, life_board=set_life_board, empty_committee=set_empty_committee,
            race_track=set_race_track, family_gathering=set_family_gathering, graduation_hall=set_graduation_hall,
            grey_office=set_grey_office, startup_loft=set_startup_loft, passion_workshop=set_passion_workshop,
            regret_corridor=set_regret_corridor, road_milestones=set_road_milestones, station_platform=set_station_platform,
            trail_uphill=set_trail_uphill, study_corner=set_study_corner, garden_patch=set_garden_patch, dawn_path=set_dawn_path)
