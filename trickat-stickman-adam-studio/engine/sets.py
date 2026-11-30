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


# ---------------------------------------------------------------- adam series palette + drawing helpers
# One palette for the whole series: cold navy work nights, pastel imagination, warm dawn endings.
ADAM_INK = '#18161B'
ADAM_PAPER = '#FFF6E4'


def _P(night, dusk, day, dawn=None):
    return dict(night=night, dusk=dusk, day=day, dawn=dawn or dusk)


SERIES_PAL = dict(
    studio=_P(dict(a='#232C42', b='#182033', floor='#342B3B', warm='#FFD98A', cool='#7FD0FF'),
              dict(a='#4B3D50', b='#332A40', floor='#59465A', warm='#FFC98A', cool='#A9C8F0'),
              dict(a='#DCE4E2', b='#BFCFCB', floor='#C7B89E', warm='#FFE9AE', cool='#8CC6D8'),
              dict(a='#E7C6A4', b='#C99A7A', floor='#B99B84', warm='#FFE0A0', cool='#F2BFA8')),
    dream=_P(dict(a='#5C4A9E', b='#8A6FC4', floor='#C7B6E8', warm='#FFE7A8', cool='#B8E8FF'),
             dict(a='#8A6BAA', b='#D39BAC', floor='#F2D3CF', warm='#FFE9B0', cool='#C9E6FF'),
             dict(a='#A8D6F2', b='#F5D3E2', floor='#FFF2DC', warm='#FFF1B8', cool='#FFFFFF'),
             dict(a='#D8B4D8', b='#F6D6BC', floor='#FFF0DE', warm='#FFEAC0', cool='#FFF6E8')),
    balcony=_P(dict(a='#0C1438', b='#263A78', floor='#1E2340', warm='#FFD98A', cool='#8FB8FF'),
               dict(a='#3B2A62', b='#C8748C', floor='#4A3A60', warm='#FFCF98', cool='#E3B4E8'),
               dict(a='#8FC8E8', b='#D6EAF4', floor='#A8B5AE', warm='#FFF0BE', cool='#FFFFFF'),
               dict(a='#B88EA8', b='#F4C2A8', floor='#A99594', warm='#FFE2A6', cool='#FFEFE0')),
    couch=_P(dict(a='#2C3046', b='#1C2033', floor='#4A3A42', warm='#FFD18A', cool='#8FD8F0'),
             dict(a='#564259', b='#382D45', floor='#6A5260', warm='#FFD3A0', cool='#C8C6F2'),
             dict(a='#E5DCCB', b='#CFC2AB', floor='#C7A98A', warm='#FFE7B2', cool='#B8DEEB'),
             dict(a='#E8CDB0', b='#C7A389', floor='#B99C86', warm='#FFE3AE', cool='#F4D4C4')),
    void=_P(dict(a='#0B1436', b='#14245A', floor='#101A42', warm='#FFE1A0', cool='#8FBFFF'),
            dict(a='#332452', b='#553B7A', floor='#3C2B5C', warm='#FFD8A8', cool='#CFB8FF'),
            dict(a='#E9E3D3', b='#CFC9B6', floor='#D8D2C0', warm='#FFF0BE', cool='#9FC8E8'),
            dict(a='#4B3752', b='#7C536E', floor='#5A4058', warm='#FFDCAA', cool='#EAC5DB')),
    gallery=_P(dict(a='#2A2C3B', b='#1E2030', floor='#3A3A44', warm='#FFE6B4', cool='#D8E6FF'),
               dict(a='#5B4A5F', b='#453A54', floor='#6B5765', warm='#FFE0AE', cool='#E8D6F5'),
               dict(a='#F4EFE4', b='#E2DACA', floor='#D9CEBA', warm='#FFF6D8', cool='#DCEBF2'),
               dict(a='#EEDAC2', b='#DCC2AC', floor='#CDB69E', warm='#FFF0C8', cool='#F0DCCE')),
    field=_P(dict(a='#1B3D52', b='#102A3A', floor='#2E6B4A', warm='#FFE3A0', cool='#A8DCE8'),
             dict(a='#7E5A84', b='#E29A7C', floor='#4E8A58', warm='#FFD49A', cool='#F6D2B0'),
             dict(a='#8FD4F2', b='#D9F0F8', floor='#66AA5C', warm='#FFF1C2', cool='#FFFFFF'),
             dict(a='#C08FA6', b='#F1BFA4', floor='#79A962', warm='#FFE4B0', cool='#FFEDDA')),
    klass=_P(dict(a='#31415A', b='#222E44', floor='#4C3E4A', warm='#FFE0A4', cool='#A8D8F0'),
             dict(a='#5A4860', b='#3E3350', floor='#6A5560', warm='#FFD9A4', cool='#D8C8F0'),
             dict(a='#E4E8DE', b='#CBD5C8', floor='#C6B79E', warm='#FFF0BE', cool='#BFE2E8'),
             dict(a='#E9CFB2', b='#C9A98E', floor='#BEA28C', warm='#FFE5B0', cool='#F4D6C6')),
    critique=_P(dict(a='#2B3142', b='#1B2131', floor='#463A45', warm='#FFD99E', cool='#9FC8E8'),
                dict(a='#54415A', b='#372D45', floor='#68545E', warm='#FFD6A4', cool='#D6C2E8'),
                dict(a='#E6DFD0', b='#CFC6B6', floor='#C6AA8B', warm='#FFEAB8', cool='#BBDCE8'),
                dict(a='#E8CCAE', b='#C7A48B', floor='#B99A84', warm='#FFE2AC', cool='#F2D2C0')),
    stage=_P(dict(a='#1B1B32', b='#101024', floor='#303048', warm='#FFE6AE', cool='#B8D8FF'),
             dict(a='#463058', b='#2E2242', floor='#5A4160', warm='#FFD6A8', cool='#E0C8F5'),
             dict(a='#E2DCCE', b='#C7BFB2', floor='#B9A88F', warm='#FFF1C4', cool='#D6E6F2'),
             dict(a='#EACFB4', b='#C9A994', floor='#BAA08C', warm='#FFE6B8', cool='#F4DACC')),
    cliff=_P(dict(a='#101B3A', b='#1A2A5A', floor='#3B4260', warm='#FFE2AC', cool='#9CC4F0'),
             dict(a='#4A3A62', b='#9B6E84', floor='#6A5A78', warm='#FFD4A4', cool='#E2C6E8'),
             dict(a='#B8D8E8', b='#DCECF2', floor='#8FA08E', warm='#FFF3C8', cool='#FFFFFF'),
             dict(a='#E2B9B2', b='#F3D6BE', floor='#B09B94', warm='#FFE6B4', cool='#FFF0E4')),
    theater=_P(dict(a='#1D1B2E', b='#121020', floor='#2D2A40', warm='#FFE0A8', cool='#AFC8F0'),
               dict(a='#4A3354', b='#31243F', floor='#5B435A', warm='#FFD6A4', cool='#DCC0E8'),
               dict(a='#E4DED0', b='#CFC5B4', floor='#BDAE98', warm='#FFF1BE', cool='#D8E8F0'),
               dict(a='#E8CEB2', b='#CDAE96', floor='#BBA18B', warm='#FFE4B0', cool='#F2D8C6')),
    kitchen=_P(dict(a='#203248', b='#14243A', floor='#4A3E46', warm='#FFDBA0', cool='#9FD0F0'),
               dict(a='#5B4A5C', b='#3B3048', floor='#6C5661', warm='#FFD8A4', cool='#D8CCEE'),
               dict(a='#FFF2D8', b='#D8E8E4', floor='#D3BEA0', warm='#FFEDAE', cool='#BFE4F2'),
               dict(a='#F2D7B6', b='#D8B99C', floor='#C6A98E', warm='#FFE3A4', cool='#F8DCC8')),
    wall=_P(dict(a='#293047', b='#1A2034', floor='#40384A', warm='#FFD99E', cool='#9FC8E8'),
            dict(a='#55425B', b='#382D48', floor='#69535F', warm='#FFD4A0', cool='#D8C4EC'),
            dict(a='#E8E1D2', b='#D0C8B8', floor='#C6B49A', warm='#FFEEB6', cool='#C4E0EC'),
            dict(a='#EAD0B4', b='#CDAE96', floor='#BCA28C', warm='#FFE3AE', cool='#F4DACD')),
    cafe=_P(dict(a='#283444', b='#19222F', floor='#443B42', warm='#FFD89A', cool='#A6D0E8'),
            dict(a='#574456', b='#392E43', floor='#685260', warm='#FFD4A2', cool='#D8C6EA'),
            dict(a='#EDE3D0', b='#D4CBB8', floor='#C3AE94', warm='#FFEAB4', cool='#C6E0EA'),
            dict(a='#E9CFB4', b='#CCAE96', floor='#BBA18B', warm='#FFE3AC', cool='#F4D8C6')),
    park=_P(dict(a='#112442', b='#1C3A5E', floor='#23344A', warm='#FFD98A', cool='#9FC8F0'),
            dict(a='#59406A', b='#D38D84', floor='#5B4A60', warm='#FFD2A0', cool='#EBBFDE'),
            dict(a='#A8DCEF', b='#DFF2F7', floor='#7CAF72', warm='#FFF1BE', cool='#FFFFFF'),
            dict(a='#E9BFAF', b='#F7DCC1', floor='#94B37B', warm='#FFE4AE', cool='#FFF0DE')),
)


def _series_time(o):
    t = o.get('time', 'night')
    return t if t in ('night', 'dusk', 'day', 'dawn') else 'night'


def _sp(t, family):
    return SERIES_PAL[family][t]


def _amb(t, night='#4C5CA0', dusk='#9C7FA6'):
    return None if t == 'day' else (night if t == 'night' else dusk)


def _info(floor, t, pools=(), bulbs=(), spots=(), ambient=None):
    return dict(floor=floor, ambient=ambient, lights=[] if t == 'day' else list(pools),
                bulbs=[] if t == 'day' else list(bulbs), spots=list(spots))


def _ground(c, o, y, fill, edge=None):
    if not o.get('floor', True): return
    c.drawRect(skia.Rect(-900, y, W + 900, H + 700), fp(fill))
    line(c, -900, y, W + 900, y, LW, edge or INK)


def _plaque(c, txt, x, y, w=250, h=76, fill='#F8F2E2', v=INK):
    rect(c, x, y, x + w, y + h, fill, LW * .8, r=10)
    label(c, txt, x + w / 2, y + h * .72, fit_size(txt, 48, w - 34), v, align='center', skew=0)


def _spark(c, x, y, r=16, v='#FFF3B0'):
    st = skia.Path()
    for i in range(8):
        q = (r if i % 2 == 0 else r * .27); a = i * math.pi / 4
        (st.moveTo if i == 0 else st.lineTo)(x + q * math.cos(a), y + q * math.sin(a))
    st.close(); c.drawPath(st, fp(v))


def _frame(c, x, y, w, h, fill='#C39A45', inner='#F3EBD8'):
    rect(c, x, y, x + w, y + h, fill, LW)
    rect(c, x + 16, y + 16, x + w - 16, y + h - 16, inner, LW * .5)


def _silhouette(c, x, y, s=1.0, v='#1A1A2A'):
    circ(c, x, y - 150 * s, 46 * s, v, 0)
    p = skia.Path(); p.moveTo(x - 70 * s, y); p.quadTo(x - 62 * s, y - 100 * s, x, y - 106 * s)
    p.quadTo(x + 62 * s, y - 100 * s, x + 70 * s, y); p.close(); c.drawPath(p, fp(v))


def _video_card(c, x, y, w=250, h=170, v='#7FD0FF', title=None):
    rect(c, x, y, x + w, y + h, '#F8F3E8', LW * .8, r=8)
    rect(c, x + 8, y + 8, x + w - 8, y + h * .66, v, LW * .5, r=4)
    cx, cy = x + w / 2, y + h * .34
    poly(c, [(cx - 17, cy - 25), (cx + 24, cy), (cx - 17, cy + 25)], '#FFF6E8', LW * .5)
    if title: label(c, title, x + w / 2, y + h * .88, fit_size(title, 34, w - 22), INK, align='center', skew=0)
    c.drawCircle(x + w - 26, y + h - 20, 7, fp(RED))


def _soft_line(c, x0, y0, x1, y1, v, a=90, w=8):
    c.drawLine(x0, y0, x1, y1, ink(w, v, a))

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


# ---------------------------------------------------------------- adam studio places
# Every set below accepts time=night|dusk|day (creator_studio also accepts dawn), floor=False,
# and returns dict(floor=, ambient=, lights=[], bulbs=[], spots=[]). Options are documented in
# references/story-format.md and series_pack_adam/ASSET_INDEX.md.
def set_creator_studio(c, o):
    t = _series_time(o); p = _sp(t, 'studio'); clutter = int(o.get('clutter', 0))
    c.drawRect(skia.Rect(-900, -600, W + 900, 1100), fp(p['a']))
    for i in range(0, 26):
        for j in range(0, 7):
            x, y = i * 82 - 40, 30 + j * 82
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x + 4, y + 4, x + 72, y + 72), 8, 8), fp(p['b'], 190))
            if (i + j) % 5 == 0: c.drawLine(x + 14, y + 58, x + 58, y + 14, ink(3, p['warm'], 70))
    c.drawRect(skia.Rect(90, 96, 210, 620), fp(p['b']))
    for k in range(4):
        rect(c, 104, 130 + k * 112, 196, 210 + k * 112, ['#E8C98A', '#7FBCD8', '#E59A9A', '#9DC4A0'][k], LW * .6, r=6)
        label(c, ['الفكرة', 'المشهد', 'الصوت', 'النهائي'][k], 150, 176 + k * 112, 30, INK, align='center', skew=0)
    monitor(c, 680, 770, p['cool']); monitor(c, 1120, 770, p['warm'])
    rect(c, 760, 746, 1040, 806, '#3A4252', LW, r=12)
    poly(c, [(790, 756), (1010, 756), (1050, 800), (750, 800)], '#59657A', LW * .7)
    line(c, 802, 778, 998, 778, LW * .8, '#D8E6F2'); c.drawCircle(928, 776, 8, fp(GOLD))
    line(c, 400, 700, 400, 610, 15, INK); oval(c, 356, 690, 444, 712, '#2A2E3C', LW * .7)
    for sx in (-1, 1):
        h = skia.Path(); h.addArc(skia.Rect(400 + sx * 56 - 38, 566, 400 + sx * 56 + 38, 642), 180, 180); c.drawPath(h, ink(LW * 1.7))
    rect(c, 372, 648, 428, 682, '#2A2E3C', LW * .7, r=10)
    c.drawRect(skia.Rect(-40, 58, W + 40, 84), fp(p['warm'], 215))
    _soft_line(c, -40, 70, W + 40, 70, p['warm'], 150, 12)
    _ground(c, o, 1040, p['floor'])
    rect(c, 300, 818, 1620, 1040, '#6B4A38', LW)
    rect(c, 330, 838, 1590, 1020, '#7C5740', LW * .6)
    c.drawRect(skia.Rect(340, 830, 1580, 842), fp((0, 0, 0), 55))
    rect(c, 1020, 860, 1240, 950, '#F5EFE0', LW * .6, r=12)
    label(c, 'مشروع الفيديو', 1130, 916, fit_size('مشروع الفيديو', 42, 200), '#6A6258', align='center', skew=0)
    if clutter >= 1:
        for k in range(3): rect(c, 500 + k * 14, 890 - k * 9, 700 + k * 14, 936 - k * 9, '#EFE7D4', LW * .6)
        rect(c, 1310, 900, 1480, 972, '#EED98F', LW * .6); label(c, 'بعدين', 1395, 950, 40, '#6A5A30', align='center', skew=-.1)
        pth = skia.Path(); pth.moveTo(430, 978); pth.quadTo(620, 890, 780, 1000); c.drawPath(pth, ink(5, '#D8D2C4'))
    if clutter >= 2:
        for k in range(5): rect(c, 1470 - k * 7, 990 - k * 22, 1580 - k * 7, 1012 - k * 22, ['#EAD9B8', '#D9C7E8', '#F0C8B8'][k % 3], LW * .5)
        for k in range(4): _plaque(c, ['تعديل', 'تعديل تاني', 'أخيرًا', 'فعلًا؟'][k], 380 + k * 190, 984, 150, 56, '#F6DE98', '#5E522F')
        for k in range(3): circ(c, 1500 + k * 34, 866 + (k % 2) * 26, 28, '#EFE7D4', LW * .6)
        pth = skia.Path(); pth.moveTo(900, 1010); pth.quadTo(1120, 930, 1340, 1014); pth.quadTo(1200, 962, 1000, 1030); c.drawPath(pth, ink(4, '#B9B2A4'))
    return _info(1024, t, [('pool', 700, 620, 470, .86), ('pool', 1140, 620, 470, .86), ('pool', 960, 920, 520, .9)],
                 [(700, 590, 260, p['cool'], 44), (1140, 590, 260, p['warm'], 44), (960, 72, 900, p['warm'], 38)],
                 [(560, 1024), (1000, 1024), (1400, 1024)], _amb(t, '#44548C', '#A5889E'))


def set_dream_stage(c, o):
    t = _series_time(o); p = _sp(t, 'dream')
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), sp(linear(0, 0, 0, H, [hx(p['a']), hx(p['b']), hx(p['floor'])])))
    for k in range(7):
        a = math.radians(-150 + k * 50); x, y = 960 + 700 * math.cos(a), 460 + 420 * math.sin(a)
        cone = cone_path(x, y, 40, 520, 760, lean=-x * .34 + 330)
        c.drawPath(cone, fp('#FFF6D8', 34))
        _spark(c, x, y, 24, '#FFF3B0')
    oval(c, 360, 780, 1560, 1010, '#F1D9E8', LW * .8)
    oval(c, 480, 800, 1440, 980, '#FFF0DC', LW * .6)
    for k, (x, y, w, h, col) in enumerate(((360, 250, 310, 220, '#F6C7B6'), (800, 160, 360, 260, '#C4E8F8'),
                                           (1290, 230, 300, 230, '#EBD6F6'), (620, 470, 250, 180, '#FFF0BE'))):
        _frame(c, x, y, w, h, '#FFFFFF', col)
        poly(c, [(x + 30, y + h - 30), (x + w * .4, y + h * .55), (x + w * .65, y + h * .75), (x + w - 28, y + h * .4), (x + w - 28, y + h - 28)], '#93BFA6', LW * .5)
        c.drawCircle(x + w - 62, y + 54, 16, fp(GOLD))
    for k in range(int(o.get('audience', 14))):
        x = 140 + k * (1640 / max(1, int(o.get('audience', 14)) - 1)); _silhouette(c, x, 1080, .8 + (k % 3) * .1, '#4B4270')
    for (x, y, r) in ((250, 190, 14), (1700, 300, 18), (1020, 90, 12), (1520, 520, 13), (110, 540, 11)): _spark(c, x, y, r)
    _ground(c, o, 1010, p['floor'])
    return _info(1010, t, [('pool', 960, 520, 950, .45)], [(960, 460, 1000, '#FFF1C0', 55), (1200, 300, 300, '#FFE3F0', 40)],
                 [(480, 1010), (960, 1010), (1440, 1010)], None)


def set_balcony(c, o):
    t = _series_time(o); p = _sp(t, 'balcony')
    sky(c, t, 820)
    if t in ('night', 'dawn'): stars(c); moon(c, 1510, 180, 34)
    elif t == 'day': sun(c, 1520, 170, 48); cloud(c, 520, 220, .9, '#FFFFFF', 230)
    else: cloud(c, 620, 260, 1.0, '#E9A08E')
    blur_begin(c, 2.2); far_city(c, 830, 'day' if t == 'day' else 'night', o.get('seed', 11)); c.restore()
    for k, (x, w, h) in enumerate(((120, 230, 420), (1660, 200, 360))):
        block(c, x, w, h, 830, 30 + k, t, lit=.45, lw=LW * .7)
    rect(c, 60, 844, 1860, 900, '#B8A48C', LW)
    for k in range(15): rect(c, 100 + k * 120, 700, 122 + k * 120, 900, '#D8CBB4', LW * .8)
    for y0 in (712, 828): line(c, 80, y0, 1840, y0, LW, '#E4D8C0')
    rect(c, 1420, 780, 1720, 900, '#6B4A32', LW)
    circ(c, 1550, 770, 42, '#F6EFDC', LW); circ(c, 1550, 770, 30, '#8A4A3A', 0)
    pth = skia.Path(); pth.addArc(skia.Rect(1580, 726, 1630, 776), 290, 200); c.drawPath(pth, ink(8, '#6B4A32'))
    plant(c, 240, 900, .8)
    for k in range(8): c.drawCircle(260 + k * 210, 250 + 40 * math.sin(k), 9, fp(p['warm'], 190))
    _ground(c, o, 1010, p['floor'])
    return _info(1030, t, [('pool', 1550, 760, 420, .85), ('oval', 900, 1030, 700, 110, .7)],
                 [(1550, 730, 220, p['warm'], 60), (900, 210, 760, p['warm'], 30)],
                 [(420, 1030), (1000, 1030), (1580, 1030)], _amb(t, '#3D4B8C', '#A180A0'))


def set_couch_corner(c, o):
    t = _series_time(o); p = _sp(t, 'couch')
    c.drawRect(skia.Rect(-900, -600, W + 900, 1100), fp(p['a']))
    for i in range(-4, 24): c.drawLine(i * 100, -600, i * 100, 780, ink(4, p['b']))
    rug(c, 520, 940, 1740, 1120, '#7E4A62')
    rect(c, 300, 700, 1480, 980, '#B45C4E', LW, r=40)
    rect(c, 360, 760, 1420, 920, '#CE7763', LW * .7, r=30)
    rect(c, 250, 760, 390, 1030, '#A64E45', LW, r=28); rect(c, 1390, 760, 1530, 1030, '#A64E45', LW, r=28)
    poly(c, [(560, 780), (940, 780), (1010, 940), (600, 950)], '#4C6E8E', LW * .7)
    for k in range(4): c.drawLine(640 + k * 80, 800, 670 + k * 80, 930, ink(5, '#9FC4DC', 170))
    rect(c, 1000, 812, 1400, 858, '#2C3140', LW, r=8)
    poly(c, [(1040, 812), (1360, 812), (1320, 690), (1080, 690)], '#2C3140', LW * .7)
    c.drawRect(skia.Rect(1090, 708, 1310, 800), fp(p['cool'], 190))
    line(c, 1640, 1040, 1640, 560, 14, INK); line(c, 1640, 1040, 1640, 560, 7, '#D0A548')
    poly(c, [(1540, 560), (1740, 560), (1700, 460), (1580, 460)], '#FFE7B0', LW)
    circ(c, 1640, 600, 40, fp(p['warm'], 120))
    _ground(c, o, 1030, p['floor'])
    return _info(1030, t, [('pool', 1220, 760, 520, .9), ('pool', 1640, 560, 430, .95)],
                 [(1220, 740, 260, p['cool'], 44), (1640, 520, 240, p['warm'], 90)],
                 [(520, 1030), (1000, 1030), (1500, 1030)], _amb(t, '#4453A0', '#A184A4'))


def set_internet_void(c, o):
    t = _series_time(o); p = _sp(t, 'void')
    c.drawRect(skia.Rect(-900, -700, W + 900, H + 700), fp(p['a']))
    for i in range(-8, 34): c.drawLine(i * 100, -700, i * 100, H + 700, ink(2.5, p['b'], 190))
    for j in range(-6, 16): c.drawLine(-900, j * 100, W + 900, j * 100, ink(2.5, p['b'], 190))
    river = skia.Path(); river.moveTo(860, -700)
    for k in range(1, 20): river.quadTo(860 + 170 * math.sin(k * .8), -700 + k * 100, 860 + 120 * math.sin(k * .7), -700 + k * 100)
    river.lineTo(1180, H + 700)
    for k in range(19, -1, -1): river.quadTo(1180 + 170 * math.sin(k * .8), -700 + k * 100, 860 + 120 * math.sin(k * .7), -700 + k * 100)
    river.close(); c.drawPath(river, fp(p['cool'], 26))
    titles = ['صناع', 'أفكار', 'تجارب', 'مشاهد', 'لحظات']
    card_count = o.get('set_cards', o.get('cards', 5))
    card_count = card_count if isinstance(card_count, (int, float)) else 5
    for k in range(int(card_count)):
        x = 180 + (k % 3) * 570 + (k // 3) * 90; y = 180 + (k % 3) * 250
        _video_card(c, x, y, 250, 170, ['#7FBCD8', '#E9B7C8', '#F2D89A', '#B9D6B0', '#CBB8E8'][k % 5], titles[k % 5])
    _ground(c, o, 1010, p['floor'])
    return _info(1010, t, [('pool', 960, 500, 850, .4)], [(960, 500, 900, p['cool'], 30)],
                 [(560, 1010), (960, 1010), (1360, 1010)], _amb(t, '#4C5AC0', '#9A7EB4'))


def set_gallery(c, o):
    t = _series_time(o); p = _sp(t, 'gallery')
    c.drawRect(skia.Rect(-900, -600, W + 900, 1100), fp(p['a']))
    for i in range(-6, 18): c.drawLine(i * 130, -600, i * 130, 900, ink(3, p['b']))
    left = o.get('left_label', 'بدون عنوان'); right = o.get('right_label', 'بدون عنوان')
    _frame(c, 380, 180, 400, 520); _frame(c, 1140, 180, 400, 520)
    for y in (740, 742): _plaque(c, left if y == 740 else right, 440 if y == 740 else 1200, y, 280, 64)
    for x in (580, 1340):
        c.drawPath(cone_path(x, -40, 40, 440, 900), fp(p['warm'], 32))
        circ(c, x, -20, 34, fp(p['warm'], 190))
    rect(c, 720, 830, 1200, 900, '#B08A5C', LW, r=10)
    for x in (740, 1180): line(c, x, 900, x, 1040, 13, INK)
    _ground(c, o, 1040, p['floor'])
    for k in range(9): c.drawLine(-900 + k * 300, 1040, -900 + k * 300, H + 700, ink(3, p['b'], 120))
    return _info(1040, t, [('pool', 580, 450, 580, .8), ('pool', 1340, 450, 580, .8)],
                 [(580, 40, 200, p['warm'], 90), (1340, 40, 200, p['warm'], 90)],
                 [(520, 1040), (960, 1040), (1400, 1040)], _amb(t, '#5260A4', '#B29CB6'))


def set_training_field(c, o):
    t = _series_time(o); p = _sp(t, 'field')
    sky(c, t, 660)
    if t == 'night': stars(c); moon(c, 1540, 130, 30)
    elif t == 'day': sun(c, 1550, 150, 54); cloud(c, 480, 190, 1.0, '#FFFFFF', 220)
    else: sun(c, 1540, 220, 60); cloud(c, 560, 250, .9, '#F2B9A0', 170)
    for k in range(14):
        x = 70 + k * 145; _silhouette(c, x, 690, .45 + (k % 3) * .07, p['b'] if t != 'day' else '#4C7A62')
    c.drawRect(skia.Rect(-900, 660, W + 900, H + 700), fp(p['floor']))
    for k in range(9): c.drawLine(-500 + k * 260, H + 600, 760 + k * 40, 660, ink(4, '#E8F2D8', 65))
    for y in (760, 900, 1040): c.drawLine(-900, y, W + 900, y, ink(5, '#E8F2D8', 110))
    c.drawRect(skia.Rect(760, 660, 1160, 850), fp(p['a'], 70))
    for k in range(7): c.drawLine(760 + k * 66, 660, 760 + k * 66, 850, ink(3, '#F4F6E8'))
    for k in range(4): c.drawLine(760, 660 + k * 63, 1160, 660 + k * 63, ink(3, '#F4F6E8'))
    for k, x in enumerate((260, 1620)):
        poly(c, [(x - 38, 880), (x + 38, 880), (x + 26, 800), (x - 26, 800)], '#F6D05E', LW * .7)
        rect(c, x - 44, 880, x + 44, 900, '#2A2E3C', LW * .6)
    circ(c, 1400, 960, 36, '#FFFFFF', LW * .8)
    for k in range(5): poly(c, [(1380 + k * 8, 936), (1392 + k * 8, 936), (1386 + k * 8, 984)], '#2A2E3C', 0)
    _ground(c, o, 1010, p['floor'] if not o.get('floor', True) else p['floor'])
    return _info(1010, t, [('pool', 960, 700, 900, .5)], [(1550, 230, 300, p['warm'], 60)],
                 [(420, 1010), (960, 1010), (1500, 1010)], _amb(t, '#5C70B0', '#B59AB2'))


def set_classroom(c, o):
    t = _series_time(o); p = _sp(t, 'klass')
    c.drawRect(skia.Rect(-900, -600, W + 900, 1100), fp(p['a']))
    rect(c, 460, 90, 1560, 650, '#8E5C36', LW, r=8); rect(c, 490, 120, 1530, 620, '#F8F7EC', LW * .6)
    label(c, o.get('board_title', 'اللي بنعمله اليوم'), 1010, 200, fit_size(o.get('board_title', 'اللي بنعمله اليوم'), 66, 900), INK, align='center', skew=0)
    for k in range(4):
        y = 290 + k * 82; c.drawLine(560, y, 980 - (k % 2) * 120, y, ink(6, '#98A6B8'))
        circ(c, 1120 + (k % 2) * 100, y, 22, fp(['#E8A0A8', '#8CC6D8', '#F2D07C'][k % 3]))
    wall_clock(c, 1700, 210, 66)
    for row in range(3):
        for col in range(4):
            x, y = 180 + col * 410, 700 + row * 120
            rect(c, x, y, x + 300, y + 70, '#B98858', LW * .7)
            poly(c, [(x + 30, y + 70), (x + 60, y + 150), (x + 250, y + 150), (x + 270, y + 70)], '#8E643F', LW * .6)
    line(c, 80, 520, 80, 900, 12, INK); line(c, 80, 900, 300, 900, 12, INK)
    rect(c, 120, 480, 300, 640, '#F0E8D6', LW * .7)
    _ground(c, o, 1060, p['floor'])
    return _info(1060, t, [('pool', 1010, 400, 850, .7)], [(1010, 380, 600, p['warm'], 40)],
                 [(300, 1060), (960, 1060), (1620, 1060)], _amb(t, '#4E5EA6', '#AC96B6'))


def set_critique_room(c, o):
    t = _series_time(o); p = _sp(t, 'critique')
    c.drawRect(skia.Rect(-900, -600, W + 900, 1100), fp(p['a']))
    rect(c, 180, 90, 1740, 620, '#B08A5A', LW, r=8); rect(c, 210, 120, 1710, 590, '#3D4A5C', LW * .6)
    for k in range(6):
        x, y = 270 + (k % 3) * 480, 180 + (k // 3) * 230
        _frame(c, x, y, 340, 180, '#EAD9AE', ['#C7DCE8', '#E8C6B8', '#D8D0EC'][k % 3])
        poly(c, [(x + 24, y + 150), (x + 110, y + 70), (x + 180, y + 120), (x + 310, y + 40), (x + 310, y + 150)], '#7FA48C', 0)
        rect(c, x + 136, y - 26, x + 208, y + 12, '#F2D88C', LW * .5)
        label(c, ['سؤال', 'لون', 'مشهد', 'صوت', 'بداية', 'نهاية'][k], x + 172, y + 6, 26, '#5E5030', align='center', skew=0)
    banker_lamp(c, 1560, 900)
    oval(c, 520, 900, 1400, 1120, '#7C5740', LW)
    oval(c, 640, 918, 1280, 1080, '#9A6E50', LW * .6)
    for k in range(4):
        x = 420 + k * 350; rect(c, x - 80, 760, x + 80, 900, '#5A4650', LW * .7, r=20)
    if o.get('floor', True): rect(c, 900, 930, 1080, 980, '#F4EFE2', LW * .6, r=8)
    _ground(c, o, 1030, p['floor'])
    return _info(1030, t, [('pool', 960, 480, 760, .8), ('pool', 1560, 780, 420, .9)],
                 [(1560, 740, 260, p['warm'], 80)], [(480, 1030), (1000, 1030), (1520, 1030)], _amb(t, '#45549A', '#A48CA8'))


def set_judge_stage(c, o):
    t = _series_time(o); p = _sp(t, 'stage')
    c.drawRect(skia.Rect(-900, -600, W + 900, 1100), fp(p['a']))
    for k in range(16):
        x = -80 + k * 130
        poly(c, [(x, -600), (x + 70, -600), (x + 30, 520), (x - 40, 520)], p['b'], 0)
    for x in (420, 960, 1500):
        c.drawPath(cone_path(x, -40, 40, 420, 940), fp(p['warm'], 36)); circ(c, x, -20, 32, fp(p['warm'], 200))
    oval(c, 300, 800, 1620, 1010, '#5A4A64', LW * .7)
    rect(c, 340, 830, 1580, 1020, '#7A5C86', LW)
    for k in range(3): _silhouette(c, 560 + k * 430, 830, 1.0, '#242033')
    rect(c, 300, 700, 1620, 830, '#3B3550', LW)
    for k in range(3):
        x = 560 + k * 430
        rect(c, x - 70, 730, x + 70, 820, '#F5EFE2', LW * .7, r=8)
        st = skia.Path()
        for i in range(10):
            q = (28 if i % 2 == 0 else 8); a = i * math.pi / 5
            (st.moveTo if i == 0 else st.lineTo)(x + q * math.cos(a), 776 + q * math.sin(a))
        st.close(); c.drawPath(st, ink(4, '#D0A548'))
    _ground(c, o, 1020, p['floor'])
    return _info(1020, t, [('pool', 960, 500, 900, .6)], [(420, 20, 180, p['warm'], 80), (960, 20, 180, p['warm'], 80), (1500, 20, 180, p['warm'], 80)],
                 [(520, 1020), (960, 1020), (1400, 1020)], _amb(t, '#3E4592', '#9A7CBA'))


def set_cliff_bridge(c, o):
    t = _series_time(o); p = _sp(t, 'cliff')
    sky(c, t, 820)
    if t == 'night': stars(c); moon(c, 1540, 140, 34)
    elif t == 'day': sun(c, 1550, 150, 52); cloud(c, 500, 220, 1.0, '#FFFFFF', 210)
    else: cloud(c, 620, 250, 1.1, '#EFB49C')
    for k in range(9): c.drawOval(skia.Rect(-200 + k * 270, 700 + (k % 3) * 46, 300 + k * 270, 790 + (k % 3) * 46), fp('#DCE6F2', 45 if t != 'day' else 90))
    poly(c, [(-500, 830), (620, 830), (760, 990), (540, H + 500), (-500, H + 500)], '#5B5260', LW)
    poly(c, [(1320, 830), (2400, 830), (2400, H + 500), (1460, H + 500), (1370, 1000)], '#5B5260', LW)
    for k in range(9):
        x = 700 + k * 76
        poly(c, [(x, 850), (x + 62, 850), (x + 62, 910), (x, 910)], '#A87A50' if k % 3 else '#8E6646', LW * .7)
    line(c, 700, 840, 1370, 840, LW * .7, INK)
    rect(c, 1620, 660, 1880, 830, p['b'], LW, r=12)
    line(c, 1750, 660, 1750, 470, 20, INK); circ(c, 1750, 460, 36, '#F2C14E', LW)
    label(c, 'نشر', 1750, 600, fit_size('نشر', 78, 220), CREAM, align='center', font=MARKER)
    _ground(c, o, 1010, p['floor'])
    return _info(1010, t, [('pool', 1750, 520, 480, .8)], [(1750, 470, 260, p['warm'], 70)],
                 [(420, 1010), (960, 1010), (1660, 1010)], _amb(t, '#4B5A9E', '#AC91B4'))


def set_theater(c, o):
    t = _series_time(o); p = _sp(t, 'theater'); filled = bool(o.get('filled', False))
    c.drawRect(skia.Rect(-900, -600, W + 900, 1100), fp(p['a']))
    for k in range(18):
        x = -100 + k * 120
        poly(c, [(x, -600), (x + 76, -600), (x + 26, 520), (x - 48, 520)], p['b'], 0)
    rect(c, 220, 90, 1700, 660, '#8E3A44', LW)
    poly(c, [(220, 90), (620, 90), (500, 660), (220, 660)], '#A84650', LW * .8)
    poly(c, [(1300, 90), (1700, 90), (1700, 660), (1420, 660)], '#A84650', LW * .8)
    oval(c, 420, 720, 1500, 890, '#4A3E58', LW * .7)
    for row in range(4):
        y = 760 + row * 80
        for col in range(9):
            x = 300 + col * 160 + (row % 2) * 30
            rect(c, x, y, x + 110, y + 54, '#6C5068', LW * .6, r=10)
            if filled and (row + col) % 3 != 0: _silhouette(c, x + 55, y + 50, .42, '#2B2536')
    _ground(c, o, 1010, p['floor'])
    return _info(1010, t, [('pool', 960, 400, 820, .7)], [(960, 360, 700, p['warm'], 45)],
                 [(500, 1010), (960, 1010), (1420, 1010)], _amb(t, '#444C98', '#A38AB2'))


def set_kitchen_morning(c, o):
    t = _series_time(o); p = _sp(t, 'kitchen')
    c.drawRect(skia.Rect(-900, -600, W + 900, 1100), fp(p['a']))
    for i in range(-4, 22):
        c.drawLine(i * 100, -600, i * 100, 760, ink(3, p['b'], 130))
        c.drawLine(-900, -600 + i * 100, W + 900, -600 + i * 100, ink(3, p['b'], 130))
    window(c, 1180, 80, 1760, 590, 'day' if t == 'day' else t, frame='#F6F1E2', seed=17, curtains='#B8D8C8')
    rect(c, 80, 640, 660, 900, '#C9A97C', LW)
    for k in range(3): rect(c, 110 + k * 180, 670, 260 + k * 180, 860, '#B48F68', LW * .6)
    rect(c, 760, 820, 1560, 900, '#E8D8B8', LW)
    rect(c, 800, 700, 1520, 820, '#F4EEDC', LW * .7, r=10)
    oval(c, 900, 720, 1100, 790, '#FFFFFF', LW * .7); oval(c, 930, 730, 1070, 780, '#E8B86A', 0)
    circ(c, 1230, 748, 54, '#F6EFDC', LW * .7); circ(c, 1230, 748, 38, '#C27A4A', 0)
    pth = skia.Path(); pth.addArc(skia.Rect(1280, 710, 1330, 760), 290, 200); c.drawPath(pth, ink(8, '#6B4A32'))
    rect(c, 1000, 842, 1280, 900, '#F8F2E2', LW * .6, r=8)
    label(c, 'ملاحظات', 1140, 884, 40, '#6A6258', align='center', skew=0)
    plant(c, 1680, 900, .7)
    _ground(c, o, 1030, p['floor'])
    return _info(1030, t, [('pool', 1470, 420, 700, .55)], [(1470, 360, 520, p['warm'], 50)],
                 [(420, 1030), (1000, 1030), (1500, 1030)], _amb(t, '#6478B0', '#B6A2B0'))


def set_planning_wall(c, o):
    t = _series_time(o); p = _sp(t, 'wall')
    c.drawRect(skia.Rect(-900, -600, W + 900, 1100), fp(p['a']))
    cols = ['جودة', 'تحسين', 'خوف']; cols_col = ['#EF9D8E', '#F2D07C', '#8FC6D8']
    for k, name in enumerate(cols):
        x = 220 + k * 540
        rect(c, x, 110, x + 460, 780, '#F4EFE2', LW, r=8)
        rect(c, x + 8, 118, x + 452, 200, cols_col[k], LW * .6)
        label(c, name, x + 230, 174, fit_size(name, 72, 390), INK, align='center', skew=0)
        for j in range(4):
            sx, sy = x + 40 + (j % 2) * 200, 250 + (j // 2) * 240
            rect(c, sx, sy, sx + 180, sy + 160, ['#F8E3A4', '#E7D9F2', '#D6EDF0', '#F6D4C6'][(j + k) % 4], LW * .6)
            c.drawCircle(sx + 90, sy + 16, 6, fp(RED))
            for q in range(3): c.drawLine(sx + 30, sy + 64 + q * 30, sx + 130 - q * 18, sy + 64 + q * 30, ink(4, '#9A9282'))
    banker_lamp(c, 1740, 920)
    rect(c, 380, 880, 1540, 1040, '#7A5840', LW)
    rect(c, 900, 830, 1200, 880, '#F4EFE2', LW * .6, r=8)
    _ground(c, o, 1030, p['floor'])
    return _info(1030, t, [('pool', 960, 500, 900, .7), ('pool', 1740, 780, 380, .9)],
                 [(1740, 740, 240, p['warm'], 80)], [(480, 1030), (1000, 1030), (1520, 1030)], _amb(t, '#43539A', '#A48BA8'))


def set_cafe(c, o):
    t = _series_time(o); p = _sp(t, 'cafe')
    c.drawRect(skia.Rect(-900, -600, W + 900, 1100), fp(p['a']))
    window(c, 1140, 100, 1780, 620, t, frame='#8E5C36', seed=13, curtains=None)
    rect(c, 60, 620, 940, 860, '#7A5238', LW)
    rect(c, 90, 650, 910, 820, '#9A6F4A', LW * .6)
    for k in range(5): circ(c, 200 + k * 150, 744, 34, fp(p['warm'], 80))
    for k in range(3):
        line(c, 300 + k * 560, -400, 300 + k * 560, 120, 8, INK)
        poly(c, [(220 + k * 560, 120), (380 + k * 560, 120), (350 + k * 560, 210), (250 + k * 560, 210)], '#E8C88A', LW)
        circ(c, 300 + k * 560, 230, 120, fp(p['warm'], 45))
    for k, (x, y) in enumerate(((420, 800), (1320, 860))):
        rect(c, x, y, x + 300, y + 40, '#A87C56', LW, r=8)
        line(c, x + 150, y + 40, x + 150, y + 200, 12, INK)
        oval(c, x + 70, y + 196, x + 230, y + 220, '#6B4A38', LW * .7)
        circ(c, x + 190, y + 14, 32, '#F6EFDC', LW * .6)
    plant(c, 180, 1000, .8)
    _ground(c, o, 1030, p['floor'])
    return _info(1030, t, [('pool', 460, 700, 300, .85), ('pool', 1400, 800, 340, .8)],
                 [(460, 660, 200, p['warm'], 70), (1400, 760, 200, p['warm'], 70)],
                 [(400, 1030), (960, 1030), (1520, 1030)], _amb(t, '#4A58A0', '#A78EAC'))


def set_park(c, o):
    t = _series_time(o); p = _sp(t, 'park')
    sky(c, t, 720)
    if t == 'night': stars(c); moon(c, 1560, 140, 32)
    elif t == 'day': sun(c, 1520, 150, 60); cloud(c, 520, 210, 1.1, '#FFFFFF', 230)
    else: sun(c, 1540, 300, 56); cloud(c, 620, 250, 1.0, '#F2B8A4', 180)
    for k in range(8):
        x = 80 + k * 250; _silhouette(c, x, 700, .5 + (k % 3) * .12, p['b'] if t != 'day' else '#5F9068')
    c.drawRect(skia.Rect(-900, 720, W + 900, H + 700), fp(p['floor']))
    path = skia.Path(); path.moveTo(720, 720); path.lineTo(1200, 720); path.lineTo(1700, H + 500); path.lineTo(220, H + 500); path.close()
    c.drawPath(path, fp('#D2BEA0' if t != 'day' else '#E3D2B4'))
    for k in range(9):
        x = 140 + k * 230; y = 760 + (k % 3) * 60
        line(c, x, y, x, y - 260, 20, INK); line(c, x, y - 260, x, y - 130, 10, '#7A5238')
        for a_ in (-70, -30, 20, 60):
            br = skia.Path(); br.moveTo(x, y - 260); br.quadTo(x + a_, y - 360, x + a_ * 1.5, y - 380)
            c.drawPath(br, ink(18, INK)); c.drawPath(br, ink(10, '#4E8C60'))
    rect(c, 1180, 820, 1640, 880, '#9A6F4A', LW, r=8)
    for y in (820, 880): rect(c, 1180, y, 1640, y + 12, '#7A5238', LW * .5)
    for x in (1220, 1600): rect(c, x, 880, x + 20, 1010, '#6B4A38', LW * .6)
    street_lamp(c, 880, 1000, 520)
    _ground(c, o, 1010, p['floor'])
    return _info(1010, t, [('pool', 880, 540, 600, .75)], [(880, 500, 220, p['warm'], 70)],
                 [(440, 1010), (1000, 1010), (1520, 1010)], _amb(t, '#4E60A8', '#B29BB4'))


SETS = dict(office=set_office, home=set_home, street=set_street, skyline=set_skyline, board=set_board, table=set_table,
            void=set_void, black=set_black, map=set_map,
            creator_studio=set_creator_studio, dream_stage=set_dream_stage, balcony=set_balcony,
            couch_corner=set_couch_corner, internet_void=set_internet_void, gallery=set_gallery,
            training_field=set_training_field, classroom=set_classroom, critique_room=set_critique_room,
            judge_stage=set_judge_stage, cliff_bridge=set_cliff_bridge, theater=set_theater,
            kitchen_morning=set_kitchen_morning, planning_wall=set_planning_wall, cafe=set_cafe, park=set_park)
