"""Trickat StickMan kit: helpers, lighting, grade, puppet characters.
Flat cel-shaded round-head puppets with one uniform ink line, navy night lighting,
bloom, vignette. Everything is drawn with skia-python."""
import hashlib, math, os, random
import numpy as np, skia

W, H, FPS = 1920, 1080, 30  # design space: everything is drawn in 1920x1080 coordinates
RES = int(os.environ.get("RM_RES", "1080"))  # output height: 1080 (final) or 720 (2.25x faster)
OW, OH = (1280, 720) if RES == 720 else (1920, 1080)
OS = OW / W  # design -> output scale
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FD = os.environ.get("RM_FONTS", os.path.join(ROOT, "fonts")) + os.sep


from . import artext
from .artext import is_rtl


def _face(ar, lat, **k): return artext.Face(FD + ar, FD + lat, **k)


# Each role pairs an Arabic font with the original Latin hand-lettering font (used for English words and numbers).
FONT_HAND = _face("ArefRuqaa-Bold.ttf", "CaveatBrush-Regular.ttf", ar_scale=1.0)   # typed chapter cards, notes, polaroid
KALAM = _face("Marhey-Bold.ttf", "Kalam-Bold.ttf", ar_scale=.8)                     # labels, tags, lower thirds, bubbles
MARKER = _face("Lalezar-Regular.ttf", "PermanentMarker-Regular.ttf", ar_scale=.98)  # stamps, counters, badges
INK = (24, 22, 27); LW = 6.0
GOLD = '#F2C14E'; RED = '#C8242C'; LIME = '#B8F04A'; CREAM = '#FFF6DC'; SKY = '#7FC8F8'; PINK = '#FF6FA0'
NAMED = dict(lime=LIME, cream=CREAM, red=RED, gold=GOLD, sky=SKY, pink=PINK, white='#FFFFFF', green='#5FCB72', orange='#FF9A3C')


# ---------------------------------------------------------------- colour + easing
def C(rgb, a=255): return skia.Color(int(rgb[0]), int(rgb[1]), int(rgb[2]), int(max(0, min(255, a))))
def hx(h, a=255):
    h = NAMED.get(h, h).lstrip('#'); return C((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)), a)
def col(v, a=255): return hx(v, a) if isinstance(v, str) else C(v, a)
def rgb(h):
    h = NAMED.get(h, h).lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
def shade(h, k):  # k<1 darker, k>1 lighter
    r, g, b = rgb(h)
    if k <= 1: r, g, b = r * k, g * k, b * k
    else: r, g, b = r + (255 - r) * (k - 1), g + (255 - g) * (k - 1), b + (255 - b) * (k - 1)
    return '#%02X%02X%02X' % (int(min(255, r)), int(min(255, g)), int(min(255, b)))
def radial(cx, cy, r, colors, pos=None): return skia.GradientShader.MakeRadial(center=(cx, cy), radius=r, colors=colors, positions=pos)
def linear(x0, y0, x1, y1, colors, pos=None): return skia.GradientShader.MakeLinear(points=[(x0, y0), (x1, y1)], colors=colors, positions=pos)
def ease(u): u = min(max(u, 0), 1); return 0.5 - 0.5 * math.cos(math.pi * u)
def ease_out(u): u = min(max(u, 0), 1); return 1 - (1 - u) ** 3
def pop(u):  # 0 -> 1.15 -> 1
    if u <= 0: return 0.0
    if u >= 1: return 1.0
    return 1.15 * ease_out(u / 0.6) if u < 0.6 else 1.15 - 0.15 * ease((u - 0.6) / 0.4)
def back(u, k=1.9):  # snappy overshoot for pose changes
    u = min(max(u, 0.0), 1.0) - 1; return 1 + (k + 1) * u ** 3 + k * u ** 2
def lerp(a, b, k): return a + (b - a) * k
def K(t, t0, d): return min(max((t - t0) / d, 0.0), 1.0)
def blink(t, period=2.7, phase=0.0): return ((t + phase) % period) < 0.1


# ---------------------------------------------------------------- paints + shapes
def fp(v, a=255, blur=0, blend=None):
    p = skia.Paint(AntiAlias=True, Color=col(v, a))
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    if blend: p.setBlendMode(blend)
    return p
def sp(shader, blend=None, blur=0):
    p = skia.Paint(AntiAlias=True); p.setShader(shader)
    if blend: p.setBlendMode(blend)
    if blur: p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p
def ink(w=LW, v=INK, a=255):
    p = skia.Paint(AntiAlias=True, Color=col(v, a)); p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w)
    p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join); return p
def shape(c, path, fill, w=LW, v=INK):
    c.drawPath(path, fill if isinstance(fill, skia.Paint) else fp(fill))
    if w: c.drawPath(path, ink(w, v))
def rect(c, x0, y0, x1, y1, fill, w=LW, r=0, v=INK):
    p = skia.Path()
    if r: p.addRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r))
    else: p.addRect(skia.Rect(x0, y0, x1, y1))
    shape(c, p, fill, w, v); return p
def circ(c, x, y, r, fill, w=LW, v=INK): p = skia.Path(); p.addCircle(x, y, r); shape(c, p, fill, w, v); return p
def oval(c, x0, y0, x1, y1, fill, w=LW, v=INK): p = skia.Path(); p.addOval(skia.Rect(x0, y0, x1, y1)); shape(c, p, fill, w, v); return p
def line(c, x0, y0, x1, y1, w=LW, v=INK, a=255): c.drawLine(x0, y0, x1, y1, ink(w, v, a))
def poly(c, pts, fill, w=LW, v=INK):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); shape(c, p, fill, w, v); return p
def text_w(s, size, font=None): return artext.width(str(s), font or KALAM, size)
def label(c, s, x, y, size, color, font=None, align='left', stroke=0, stroke_col=INK, skew=-0.16, alpha=1.0, rot=0.0):
    """Arabic-aware: Arabic is shaped and laid out right-to-left; mixed Arabic/English/numbers keep the right order."""
    s = str(s); f = font or KALAM; w = artext.width(s, f, size)
    if artext.is_rtl(s): skew = 0.0  # Latin italic lean looks wrong on Arabic
    ox = -w / 2 if align == 'center' else -w if align == 'right' else 0
    c.save(); c.translate(x, y); c.rotate(rot); c.skew(skew, 0)
    if stroke: artext.draw(c, s, ox, 0, f, size, ink(stroke, stroke_col, 255 * alpha))
    artext.draw(c, s, ox, 0, f, size, fp(color, 255 * alpha)); c.restore(); return w
def fit_size(s, size, max_w, font=None):
    w = text_w(s, size, font); return size if w <= max_w else size * max_w / w
def wrap(s, size, max_w, font=None):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if cur and text_w(t, size, font) > max_w: lines.append(cur); cur = w_
        else: cur = t
    if cur: lines.append(cur)
    return lines


# ---------------------------------------------------------------- lighting + grade
def night(c, lights, ambient='#4C5CA0'):
    """Multiply darkness over everything drawn so far, with soft holes for lights.
    lights: ('pool',x,y,r,a) | ('oval',x,y,rx,ry,a) | ('path',skia.Path,a,blur)"""
    p = skia.Paint(); p.setBlendMode(skia.BlendMode.kMultiply); c.saveLayer(None, p); c.drawPaint(fp(ambient))
    for L in lights:
        if L[0] == 'pool':
            _, x, y, r, a = L
            c.drawCircle(x, y, r, sp(radial(x, y, r, [C((0, 0, 0), 255 * a), C((0, 0, 0), 255 * a * .75), C((0, 0, 0), 0)], [0, .5, 1]), blend=skia.BlendMode.kDstOut))
        elif L[0] == 'oval':
            _, x, y, rx, ry, a = L; c.save(); c.translate(x, y); c.scale(1, ry / rx)
            c.drawCircle(0, 0, rx, sp(radial(0, 0, rx, [C((0, 0, 0), 255 * a), C((0, 0, 0), 255 * a * .7), C((0, 0, 0), 0)], [0, .55, 1]), blend=skia.BlendMode.kDstOut)); c.restore()
        else:
            _, path, a, blur = L; c.drawPath(path, fp((0, 0, 0), 255 * a, blur=blur, blend=skia.BlendMode.kDstOut))
    c.restore()
def add_light(c, x, y, r, v, a):
    c.drawCircle(x, y, r, sp(radial(x, y, r, [col(v, a), col(v, a * .4), col(v, 0)], [0, .5, 1]), blend=skia.BlendMode.kPlus))
def cone_path(x, y, top_w, bot_w, length, lean=0):
    p = skia.Path(); p.moveTo(x - top_w / 2, y); p.lineTo(x + top_w / 2, y); p.lineTo(x + lean + bot_w / 2, y + length); p.lineTo(x + lean - bot_w / 2, y + length); p.close(); return p
def blur_begin(c, sigma):  # depth blur for everything until c.restore()
    p = skia.Paint(); p.setImageFilter(skia.ImageFilters.Blur(sigma, sigma)); c.saveLayer(None, p)
def vignette(c, strength=0.64, inner=.42):
    if strength <= 0: return
    c.drawRect(skia.Rect(0, 0, W, H), sp(radial(W / 2, H / 2, W * .74, [C((0, 0, 0), 0), C((0, 0, 0), 0), C((2, 3, 12), 255 * strength)], [0, inner, 1])))
def _sat(s, contrast, lift):
    lr, lg, lb = 0.2126, 0.7152, 0.0722
    m = [lr * (1 - s) + s, lg * (1 - s), lb * (1 - s), lr * (1 - s), lg * (1 - s) + s, lb * (1 - s), lr * (1 - s), lg * (1 - s), lb * (1 - s) + s]
    out = []
    for r in range(3): out += [m[r * 3 + i] * contrast for i in range(3)] + [0, lift]
    return out + [0, 0, 0, 1, 0]
# ---------------------------------------------------------------- frame buffers + numpy post (fast on every platform)
# Full-screen gradients, blend modes and colour filters are very slow in CPU skia on some builds, so every
# full-frame pass (lighting multiply, glow add, grade, bloom, vignette, whip blur) runs in numpy instead.
# Surfaces are premultiplied native-format (N32) numpy buffers: drawing is zero-copy and image blits stay fast.
N32 = skia.kN32_ColorType
BGR = N32 == skia.kBGRA_8888_ColorType
PIX_FMT = 'bgra' if BGR else 'rgba'
LUM = np.array([0.0722, 0.7152, 0.2126] if BGR else [0.2126, 0.7152, 0.0722], np.float32)
LINEAR = skia.SamplingOptions(skia.FilterMode.kLinear)


def np_surface(w=None, h=None):
    w = OW if w is None else w; h = OH if h is None else h
    a = np.zeros((h, w, 4), np.uint8); return a, skia.Surface(a, colorType=N32, alphaType=skia.kPremul_AlphaType)


def np_image(a): return skia.Image.fromarray(np.ascontiguousarray(a), colorType=N32, alphaType=skia.kPremul_AlphaType)


def multiply_into(buf, m):
    x = buf[..., :3].astype(np.uint16); x *= m[..., :3]; x += 127; x //= 255; buf[..., :3] = x


def add_into(buf, g):
    x = buf[..., :3].astype(np.uint16); x += g[..., :3]; np.minimum(x, 255, out=x); buf[..., :3] = x


_VIG = {}


def _vig_map(strength, inner=.42):
    k = (round(strength, 3), inner)
    if k not in _VIG:
        yy, xx = np.mgrid[0:OH, 0:OW].astype(np.float32); r = np.hypot(xx - OW / 2, yy - OH / 2) / (OW * .74)
        _VIG[k] = (strength * np.clip((r - inner) / (1 - inner), 0, 1))[..., None].astype(np.float32)
    return _VIG[k]


VCOL = (np.array([12, 3, 2] if BGR else [2, 3, 12], np.float32) / 255)
_POST = {}


_LUT = {}


def _lut(contrast, lift):
    k = (contrast, lift)
    if k not in _LUT: _LUT[k] = np.clip((np.arange(256) / 255 * contrast + lift) * 255 + .5, 0, 255).astype(np.uint8)
    return _LUT[k]


def _vig16(strength):
    k = ('v16', round(strength, 3))
    if k not in _VIG: _VIG[k] = np.round((1 - _vig_map(strength)) * 256).astype(np.uint16)
    return _VIG[k]


def finish(buf, bloom=0.40, vig=0.64, contrast=0.97, lift=0.012):
    """Grade (contrast/lift LUT) + quarter-res bloom (screen blend) + vignette, in place, integer math (~90 ms at 1080p)."""
    from scipy.ndimage import gaussian_filter
    if 'small' not in _POST: _POST['small'] = np_surface(OW // 4, OH // 4); _POST['up'] = np_surface(OW, OH)
    if bloom > 0:
        sa, ss = _POST['small']; sc_ = ss.getCanvas(); sc_.save(); sc_.scale(.25, .25); sc_.drawImage(np_image(buf), 0, 0, LINEAR); sc_.restore()
        s = sa[..., :3].astype(np.float32) * (1.7 / 255) - .78; np.clip(s, 0, 1, out=s); s = gaussian_filter(s, (5 * OS, 5 * OS, 0))
        sa[..., :3] = (s * (255 * bloom)).astype(np.uint8); sa[..., 3] = 255
        ua, us = _POST['up']; uc = us.getCanvas(); uc.save(); uc.scale(4, 4); uc.drawImage(np_image(sa), 0, 0, LINEAR); uc.restore()
    x = _lut(contrast, lift)[buf[..., :3]].astype(np.uint16)
    if bloom > 0:
        b = ua[..., :3].astype(np.uint16); xb = x * b; xb += 255; xb >>= 8; x += b; x -= xb  # screen: x + b - x*b/255
    if vig > 0: x *= _vig16(vig); x >>= 8
    np.minimum(x, 255, out=x); buf[..., :3] = x


def hblur(buf, sig):
    """Fast horizontal motion blur for whip pans (box blur ~ gaussian sigma)."""
    k = max(1, int(sig * 1.2 * OS)); x = buf[..., :3].astype(np.float32); w = buf.shape[1]
    pad = np.concatenate([np.repeat(x[:, :1], k + 1, 1), x, np.repeat(x[:, -1:], k, 1)], 1)
    cs = np.cumsum(pad, axis=1); out = (cs[:, 2 * k + 1:] - cs[:, :-2 * k - 1]) / (2 * k + 1)
    buf[..., :3] = np.clip(out[:, :w], 0, 255).astype(np.uint8)


# ---------------------------------------------------------------- puppet character
BODY_TOP, BODY_BOT, HEAD_R = -345, -128, 100
HEAD_CY = BODY_TOP - 74
SHOULDER = (-56, BODY_TOP + 54)
BODY_TYPES = {
    'normal': dict(w=84, w_bot=84, top=-345, bot=-128, rx=66, ry=72, sx=-56, hx=24, head_dy=-74, arm_w=1.0),
    'slim':   dict(w=60, w_bot=58, top=-370, bot=-128, rx=48, ry=64, sx=-42, hx=18, head_dy=-74, arm_w=0.88),
    'chubby': dict(w=118, w_bot=116, top=-335, bot=-112, rx=106, ry=98, sx=-78, hx=34, head_dy=-70, arm_w=1.05),
    'buff':   dict(w=108, w_bot=66, top=-360, bot=-128, rx=52, ry=58, sx=-82, hx=24, head_dy=-76, arm_w=1.25, taper=True),
    'kid':    dict(w=68, w_bot=68, top=-275, bot=-98, rx=54, ry=56, sx=-46, hx=18, head_dy=-68, arm_w=0.88),
    'tall':   dict(w=76, w_bot=74, top=-410, bot=-185, rx=60, ry=68, sx=-52, hx=22, head_dy=-74, arm_w=0.95),
}
def body_head_cy(spec):
    bt = BODY_TYPES.get(spec.get('body', 'normal'), BODY_TYPES['normal'])
    return bt['top'] + bt['head_dy']
ARM = {  # left arm: (elbow, hand, show_hand); the right arm is mirrored
    'down': ((-90, -235), (-96, -168), True), 'pocket': ((-96, -232), (-70, -176), False),
    'hip': ((-128, -238), (-84, -190), True), 'present': ((-128, -306), (-208, -338), True),
    'gesture': ((-136, -262), (-152, -352), True), 'chin': ((-128, -262), (-62, -322), True),
    'hat': ((-140, -400), (-104, -482), True), 'hold': ((-96, -236), (-44, -214), True),
    'push': ((-120, -270), (-190, -262), True), 'up': ((-138, -392), (-150, -500), True),
    'shrug': ((-132, -246), (-184, -312), True), 'cross': ((-70, -236), (40, -262), True),
    'wave': ((-150, -330), (-176, -446), True), 'head': ((-150, -380), (-86, -470), True),
    'point': ((-150, -300), (-236, -306), True), 'whip': ((-134, -296), (-196, -346), True)}
POSES = dict(idle=('down', 'down'), present=('down', 'present'), explain=('gesture', 'down'), think=('down', 'chin'),
             pockets=('pocket', 'pocket'), celebrate=('up', 'up'), shrug=('shrug', 'shrug'), point=('down', 'point'),
             hips=('hip', 'hip'), hold=('hold', 'hold'), tiphat=('down', 'hat'), wave=('down', 'wave'), arms_crossed=('cross', 'cross'),
             facepalm=('down', 'head'), stressed=('head', 'head'), push=('down', 'push'), present_left=('present', 'down'),
             whip=('hip', 'whip'))
EMOTIONS = {  # eyes, mouth, brow, brow_tilt, extras
    'neutral': ('dot', 'smile', 0.0, 0.0, {}), 'calm': ('half', 'flat', 0.0, 0.0, {}),
    'happy': ('happy_arc', 'grin', 0.4, 0.0, {'blush': True}), 'smile': ('dot', 'smile', 0.25, 0.0, {'blush': True}),
    'smug': ('half', 'smirk', 0.9, 0.2, {}), 'shocked': ('wide', 'yell', 1.1, 0.0, {}),
    'nervous': ('wide', 'wavy', 1.0, -0.8, {'sweat': True, 'shiver': True}),
    'sad': ('sad_pupils', 'frown', -0.1, -1.0, {'tears': True, 'gloom': True}),
    'angry': ('glare', 'grit', 0.2, 1.1, {'anger': True, 'shiver': True}),
    'thinking': ('dot', 'flat', 0.5, -0.35, {'pupil': -1}),
    'excited': ('wide', 'grin', 1.0, 0.0, {'sparkle': True, 'blush': True}),
    'tired': ('half', 'frown', -0.3, -0.6, {'gloom': True}),
    'confident': ('half', 'grin', 0.5, 0.2, {}),
    'worried': ('sad_pupils', 'wavy', 0.85, -0.85, {'sweat': True}),
    'embarrassed': ('squint', 'wavy', 0.2, -0.8, {'sweat': True, 'blush': True}),
    'greedy': ('glare', 'grin', 0.9, 0.4, {'sparkle': True}),
    'evil_grin': ('glare', 'grin', 0.65, 0.85, {'sparkle': True})}
SKINS = dict(light=('#F1CFA8', '#D6AE84'), fair=('#EBC79C', '#CFA677'), tan=('#E6BE8E', '#C99F70'),
             olive=('#C99C6E', '#A97E52'), brown=('#A8754D', '#8A5C38'), dark=('#7A4E32', '#603B24'))


def seeded_look(seed):
    """Deterministically generate a stickman look from `seed` (str or int) using MD5."""
    h = int(hashlib.md5(str(seed).encode("utf-8")).hexdigest()[:16], 16)
    r = random.Random(h)
    palette = ['#2E3E66', '#8E2A3C', '#3B6E5C', '#5C4D3C', '#6A2C70', '#3F5F72', '#2A2832', '#C8242C', '#2E86DE', '#7A5A3C']
    hair_cols = ['#1C1B22', '#2B221E', '#4A3628', '#6B4A2A', '#C9A04A', '#8A8A92']
    ties = ['#C8242C', '#F2C14E', '#2E86DE', '#3B4660', '#8A1C24']
    out = dict(
        skin=r.choice(list(SKINS)),
        body=r.choice(list(BODY_TYPES)),
        outfit=r.choice(['suit', 'hoodie', 'tshirt', 'sweater', 'labcoat']),
        color=r.choice(palette),
        shirt='#F4EFE2',
        tie=r.choice(ties),
        hair=r.choice(['short', 'slick', 'bun', 'curly', 'bald']),
        hair_col=r.choice(hair_cols),
        glasses=r.random() < 0.30,
        moustache=r.choice([False, False, False, True, 'walrus']),
        beard=r.random() < 0.20,
    )
    if r.random() < 0.18:
        out['hat'] = r.choice(['fedora', 'cap'])
        out['hat_col'] = r.choice(['#2E2E38', '#4A3D2F', '#8A1C24', '#2E3E66'])
    return out


def make_look(d):
    """Fill a cast look with defaults. Keys: preset (from ASSETS), seed (deterministic generator),
    skin (preset or hex), body normal|slim|chubby|buff|kid|tall, outfit suit|hoodie|tshirt|dress|sweater|labcoat,
    color, shirt, tie, bowtie, hair slick|short|bun|long|curly|bald|none, hair_col,
    glasses, moustache, beard, hat fedora|cap|none, hat_col, horns, halo, wings, tail, headset, crown, visor, antenna."""
    d = dict(d or {})
    base = {}
    if d.get('seed') is not None:
        base.update(seeded_look(d['seed']))
    if d.get('preset') in ASSETS:
        base.update(ASSETS[d['preset']])
    base.update(d)
    d = base
    sk = d.get('skin', 'tan')
    if sk in SKINS:
        d.setdefault('skin_d', SKINS[sk][1]); d['skin'] = SKINS[sk][0]
    else:
        d['skin'] = sk; d.setdefault('skin_d', shade(sk, .84))
    d.setdefault('outfit', 'suit'); d.setdefault('color', d.get('suit', '#3B4660'))
    d['suit'] = d['color']; d.setdefault('suit_d', shade(d['color'], .74))
    d.setdefault('shirt', '#F4EFE2'); d.setdefault('tie', '#A8232B'); d.setdefault('hair', 'short')
    d.setdefault('hair_col', '#1C1B22'); d.setdefault('hat_col', '#2E2E38'); d.setdefault('hat_band', '#7E1C24')
    if d.get('hat') is True: d['hat'] = 'fedora'
    return d


def _draw_whip(c, hx_, hy_, d, t, lw):
    """Draw an animated leather whip gripped in hand (hx_, hy_). d=1 right arm, -1 left arm."""
    cyc = t % 2.2
    crack = 0.0
    if 0.35 <= cyc < 0.55:
        crack = -ease_out((cyc - 0.35) / 0.20) * 0.55  # wind-up
    elif 0.55 <= cyc < 0.85:
        crack = (1.0 - ease_out((cyc - 0.55) / 0.30)) * 1.25  # snap forward
    sway = math.sin(t * 3.8) * 14.0
    ang = d * (-0.35 + crack * 0.65)
    c.save()
    c.translate(hx_, hy_)
    c.rotate(math.degrees(ang))
    # Handle
    hx0, hy0 = 0, 14
    hx1, hy1 = d * 12, -38
    c.drawLine(hx0, hy0, hx1, hy1, ink(lw * 1.9, INK))
    c.drawLine(hx0, hy0, hx1, hy1, ink(lw * 1.15, '#5C3317'))
    circ(c, hx0, hy0, 6.5, '#D0A548', lw * .6)
    # Lash segments (tapering leather whip)
    if 0.55 <= cyc < 0.85:
        u = (cyc - 0.55) / 0.30
        pts = [
            (hx1, hy1),
            (hx1 + d * lerp(40, 110, u), hy1 - 55 + 35 * math.sin(u * math.pi * 2)),
            (hx1 + d * lerp(110, 210, u), hy1 - 10 - 45 * math.sin(u * math.pi * 2)),
            (hx1 + d * lerp(160, 295, u), hy1 + 15 + 25 * math.cos(u * math.pi * 2)),
        ]
    else:
        pts = [
            (hx1, hy1),
            (hx1 + d * 55 + sway * 0.25, hy1 - 48),
            (hx1 + d * 105 + sway * 0.6, hy1 + 38),
            (hx1 + d * 68 + sway, hy1 + 128),
        ]
    # Sample smooth cubic curve for tapered lash
    n_seg = 12
    prev = pts[0]
    for i in range(1, n_seg + 1):
        u_ = i / n_seg
        om = 1 - u_
        px = om**3 * pts[0][0] + 3 * om**2 * u_ * pts[1][0] + 3 * om * u_**2 * pts[2][0] + u_**3 * pts[3][0]
        py = om**3 * pts[0][1] + 3 * om**2 * u_ * pts[1][1] + 3 * om * u_**2 * pts[2][1] + u_**3 * pts[3][1]
        w_ = lerp(lw * 1.45, lw * 0.55, u_)
        c.drawLine(prev[0], prev[1], px, py, ink(w_ + 3.0, INK))
        c.drawLine(prev[0], prev[1], px, py, ink(w_, '#6B3A20'))
        prev = (px, py)
    # Crimson cracker tip
    c.drawLine(prev[0], prev[1], prev[0] + d * 14, prev[1] + 8, ink(lw * 0.6, RED))
    # Snap starburst at crack peak
    if 0.56 <= cyc < 0.72:
        su = 1.0 - (cyc - 0.56) / 0.16
        st = skia.Path()
        for k in range(8):
            r_ = (26 if k % 2 == 0 else 8) * su
            a_ = k * math.pi / 4
            (st.moveTo if k == 0 else st.lineTo)(prev[0] + r_ * math.cos(a_), prev[1] + r_ * math.sin(a_))
        st.close()
        shape(c, st, '#FFF6DC', lw * 0.45, '#F2C14E')
    c.restore()


def _arm(spec):  # 'name' or ('from', 'to', k) blended with overshoot
    if isinstance(spec, str): return ARM[spec]
    a, b, k = spec; k = back(k, 1.6); ea, ha, sa = ARM[a]; eb, hb, sb = ARM[b]
    return (lerp(ea[0], eb[0], k), lerp(ea[1], eb[1], k)), (lerp(ha[0], hb[0], k), lerp(ha[1], hb[1], k)), (sb if k > .5 else sa)


def _hair_cap(c, R, face, colr, lw, fringe=-62):
    fs = face * 14; hp = skia.Path(); hp.moveTo(-R - 4, -14)
    hp.arcTo(skia.Rect(-R - 4, -R - 6, R + 4, R + 4), 188, 164, False)
    hp.cubicTo(R - 8, -44, 46 + fs, fringe - 8, fs, fringe); hp.cubicTo(-44 + fs, fringe + 4, -R + 6, -40, -R - 4, -14); hp.close()
    shape(c, hp, colr, lw); return hp


def draw_char(c, x, y, s, spec, face=0.0, eyes='dot', mouth='smile', brow=0.0, brow_tilt=0.0, arms=('down', 'down'),
              tilt=0.0, bob=0.0, squash=0.0, sweat=-1.0, light=-1, rim=None, hat=None, legs=None, pupil=0.0, sparkle=0.0,
              blush=False, anger=False, gloom=False, tears=False, whip=False, whip_t=0.0):
    """x,y = feet. s=1 -> head radius 100 px (s=1 wide shot, s~2.15 close-up with feet at y~1390).
    face -1..1 = 3/4 turn. light -1 = key from left. eyes: dot/half/wide/closed. mouth: smile/smirk/flat/o/mid/open."""
    lw = max(5.2, 4.0 / s); R = HEAD_R; outfit = spec.get('outfit', 'suit')
    bt = BODY_TYPES.get(spec.get('body', 'normal'), BODY_TYPES['normal'])
    b_top, b_bot, bw, bw_bot = bt['top'], bt['bot'], bt['w'], bt['w_bot']
    head_cy = b_top + bt['head_dy']; sh_x, sh_y = bt['sx'], b_top + 54
    dy_top = b_top - BODY_TOP; dx_sh = abs(sh_x) - abs(SHOULDER[0])
    hat = spec.get('hat') if hat is None else hat
    c.save(); c.translate(x, y); c.scale(s, s)
    hx_def = bt['hx']
    for (hx0, fx, lift) in (legs or ((-hx_def, 0, 0), (hx_def, 0, 0))):
        c.drawLine(hx0, b_bot - 8, hx0 + fx, -lift, ink(lw * (1.1 if spec.get('body') == 'buff' else 1.0)))
    c.translate(0, -bob); c.scale(1 + squash * .6, 1 - squash)
    if spec.get('wings'):
        for sd in (-1, 1):
            wg = skia.Path()
            wg.moveTo(sd * (bw * .6), b_top + 60)
            wg.cubicTo(sd * (bw + 56), b_top - 10, sd * (bw + 106), b_top + 40, sd * (bw + 86), b_top + 130)
            wg.cubicTo(sd * (bw + 66), b_top + 150, sd * (bw + 46), b_top + 140, sd * (bw + 36), b_top + 165)
            wg.cubicTo(sd * (bw + 11), b_top + 175, sd * (bw * .9), b_top + 150, sd * (bw * .6), b_top + 155)
            wg.close()
            shape(c, wg, '#FBF9F2', lw * .8)
    if spec.get('tail') == 'demon':
        tp = skia.Path()
        d = -1 if face >= 0 else 1
        tp.moveTo(d * (bw_bot * .6), b_bot - 30)
        tp.cubicTo(d * (bw_bot + 46), b_bot - 10, d * (bw_bot + 71), b_bot - 90, d * (bw_bot + 51), b_bot - 140)
        c.drawPath(tp, ink(lw * 1.4, '#C8242C'))
        poly(c, [(d * (bw_bot + 51), b_bot - 165), (d * (bw_bot + 36), b_bot - 135), (d * (bw_bot + 66), b_bot - 135)], '#C8242C', lw * .6)
    if outfit == 'dress':
        sk = skia.Path(); sk.moveTo(-bw_bot * .83, b_bot - 70); sk.lineTo(bw_bot * .83, b_bot - 70); sk.lineTo(bw_bot + 20, b_bot + 30); sk.quadTo(0, b_bot + 46, -bw_bot - 20, b_bot + 30); sk.close()
        shape(c, sk, spec['suit'], lw)
    if spec.get('hair') == 'long':
        lh = skia.Path(); lh.addRRect(skia.RRect.MakeRectXY(skia.Rect(-R - 14, head_cy - 40, R + 14, head_cy + 150), 60, 60)); shape(c, lh, spec['hair_col'], lw)
    body = skia.Path()
    if bt.get('taper'):
        # Broad-shouldered V-tapered torso for 'buff'
        body.moveTo(0, b_top)
        body.cubicTo(bw * .75, b_top, bw, b_top + 28, bw, b_top + 78)
        body.cubicTo(bw, b_top + 135, bw_bot + 10, b_bot - 50, bw_bot, b_bot - 22)
        body.cubicTo(bw_bot - 4, b_bot + 4, 30, b_bot, 0, b_bot)
        body.cubicTo(-30, b_bot, -bw_bot + 4, b_bot + 4, -bw_bot, b_bot - 22)
        body.cubicTo(-bw_bot - 10, b_bot - 50, -bw, b_top + 135, -bw, b_top + 78)
        body.cubicTo(-bw, b_top + 28, -bw * .75, b_top, 0, b_top)
        body.close()
    else:
        body.addRRect(skia.RRect.MakeRectXY(skia.Rect(-bw, b_top, bw, b_bot), bt['rx'], bt['ry']))
    c.drawPath(body, fp(spec['suit'])); c.save(); c.clipPath(body, doAntiAlias=True)
    sh = skia.Path(body); sh.offset(light * 16, -5); c.drawPath(skia.Op(body, sh, skia.PathOp.kDifference_PathOp), fp(spec['suit_d']))
    if outfit in ('suit', 'labcoat'):
        v = skia.Path(); v.moveTo(-34, b_top - 4); v.lineTo(0, b_top + 96); v.lineTo(34, b_top - 4); v.close(); c.drawPath(v, fp(spec['shirt']))
        if spec.get('bowtie'):
            by = b_top + 40; bt_ = skia.Path(); bt_.moveTo(0, by); bt_.lineTo(-24, by - 14); bt_.lineTo(-24, by + 14); bt_.close()
            bt_.moveTo(0, by); bt_.lineTo(24, by - 14); bt_.lineTo(24, by + 14); bt_.close(); shape(c, bt_, spec['tie'], lw * .75); circ(c, 0, by, 5, spec['tie'], lw * .7)
        elif spec.get('tie') not in (None, 'none'):
            poly(c, [(-9, b_top + 24), (9, b_top + 24), (13, b_top + 82), (0, b_top + 98), (-13, b_top + 82)], spec['tie'], lw * .75)
        for sx in (-1, 1):
            lp = skia.Path(); lp.moveTo(sx * 36, b_top - 2); lp.lineTo(sx * 2, b_top + 98); lp.lineTo(sx * 2, b_bot); c.drawPath(lp, ink(lw * .75))
            c.drawLine(sx * 22, b_top + 58, sx * 40, b_top + 44, ink(lw * .6))
        if outfit == 'labcoat':
            rect(c, 26, b_top + 115, 62, b_top + 150, '#E8ECEF', lw * .5, r=4)
            c.drawLine(40, b_top + 102, 40, b_top + 115, ink(lw * .6, '#C8242C'))
            c.drawLine(50, b_top + 104, 50, b_top + 115, ink(lw * .6, '#2E86DE'))
    elif outfit == 'hoodie':
        hood = skia.Path(); hood.moveTo(-60, b_top - 2); hood.quadTo(0, b_top + 44, 60, b_top - 2); c.drawPath(hood, ink(lw * .8))
        for sx in (-1, 1): c.drawLine(sx * 16, b_top + 20, sx * 18, b_top + 84, ink(lw * .55, spec['shirt']))
        pk = skia.Path(); pk.moveTo(-48, b_bot - 6); pk.lineTo(-38, b_bot - 66); pk.lineTo(38, b_bot - 66); pk.lineTo(48, b_bot - 6); c.drawPath(pk, ink(lw * .6))
    elif outfit in ('tshirt', 'dress', 'sweater'):
        nk = skia.Path(); nk.addArc(skia.Rect(-34, b_top - 30, 34, b_top + 26), 20, 140); c.drawPath(nk, ink(lw * .7))
        if outfit == 'sweater':
            for yy in (b_bot - 22,): c.drawLine(-bw_bot - 4, yy, bw_bot + 4, yy, ink(lw * .6))
    if spec.get('hanky'): poly(c, [(30, b_top + 96), (52, b_top + 92), (48, b_top + 76), (40, b_top + 86), (33, b_top + 76)], spec['hanky'], lw * .55)
    c.restore(); c.drawPath(body, ink(lw))
    arm_lw = lw * bt['arm_w']
    for side, a in ((-1, arms[0]), (1, arms[1])):
        e, h, show = _arm(a); m = 1 if side < 0 else -1
        sx, sy = sh_x * m, sh_y
        ex, ey = e[0] * m - m * dx_sh, e[1] + dy_top
        hx_, hy_ = h[0] * m - m * dx_sh, h[1] + dy_top
        ap = skia.Path(); ap.moveTo(sx, sy); ap.quadTo(1.35 * ex - .175 * (sx + hx_), 1.35 * ey - .175 * (sy + hy_), hx_, hy_); c.drawPath(ap, ink(arm_lw))
        is_whip_arm = (a == 'whip') or (isinstance(a, tuple) and 'whip' in a[:2]) or (whip and side == 1)
        if is_whip_arm and show: _draw_whip(c, hx_, hy_, 1 if side == 1 else -1, whip_t, lw)
        if show: circ(c, hx_, hy_, 13 * (1.1 if spec.get('body') == 'buff' else 1.0), spec['skin'], lw * .8)
    c.save(); c.translate(0, head_cy); c.rotate(tilt)
    head = skia.Path(); head.addCircle(0, 0, R); hair = spec.get('hair', 'short')
    if hair == 'bald':
        for sx in (-1, 1):
            tf = skia.Path(); tf.moveTo(sx * 84, -44)
            for (px, py) in ((112, -34), (98, -18), (118, -4), (100, 10), (112, 26), (86, 34)): tf.lineTo(sx * px, py)
            tf.close(); shape(c, tf, spec.get('hair_col', '#8A8A92'), lw * .8)
    if hair == 'curly':
        for i in range(11):
            a = math.radians(165 + i * 21); circ(c, (R + 4) * math.cos(a), (R + 4) * math.sin(a) + 6, 34, spec['hair_col'], lw * .8)
    if hair == 'bun': circ(c, 0, -R - 26, 44, spec['hair_col'], lw)
    c.drawPath(head, fp(spec['skin'])); c.save(); c.clipPath(head, doAntiAlias=True)
    lit = skia.Path(head); lit.offset(light * 7, -17); c.drawPath(skia.Op(head, lit, skia.PathOp.kDifference_PathOp), fp(spec['skin_d']))
    if rim: rm = skia.Path(head); rm.offset(-light * 11, 4); c.drawPath(skia.Op(head, rm, skia.PathOp.kDifference_PathOp), fp(rim, 215))
    c.restore()
    if hair == 'slick':
        hp = skia.Path(); hp.moveTo(-R - 4, -4); hp.arcTo(skia.Rect(-R - 4, -R - 5, R + 4, R + 3), 181, 178, False); fs = face * 14
        hp.cubicTo(R - 6, -40, 56 + fs, -70, 4 + fs, -62); hp.cubicTo(-36 + fs, -58, -78, -44, -R - 4, -4); hp.close()
        shape(c, hp, spec['hair_col'], lw)
        shn = skia.Path(); shn.addArc(skia.Rect(-R + 20, -R + 14, R - 20, R - 14), 208 if light < 0 else 282, 50); c.drawPath(shn, ink(lw * 1.3, (92, 96, 122)))
    elif hair in ('short', 'bun', 'long', 'curly'):
        _hair_cap(c, R, face, spec['hair_col'], lw, -58 if hair != 'curly' else -66)
    c.drawPath(head, ink(lw))
    if hat == 'fedora':
        crown = skia.Path(); crown.moveTo(-R + 6, -56); crown.cubicTo(-R - 2, -R - 82, R + 2, -R - 82, R - 6, -56); crown.close()
        shape(c, crown, spec['hat_col'], lw); c.save(); c.clipPath(crown, doAntiAlias=True)
        c.drawRect(skia.Rect(-R, -86, R, -56), fp(spec['hat_band'])); c.drawLine(-R, -86, R, -86, ink(lw * .7)); c.restore()
        c.drawPath(crown, ink(lw)); oval(c, -R - 40, -70, R + 40, -40, spec['hat_col'], lw)
    elif hat == 'cap':
        cp = skia.Path(); cp.moveTo(-R - 2, -40); cp.arcTo(skia.Rect(-R - 2, -R - 10, R + 2, R), 182, 176, False); cp.close(); shape(c, cp, spec['hat_col'], lw)
        d = 1 if face >= 0 else -1; br = skia.Path(); br.moveTo(d * 10, -44); br.quadTo(d * (R + 70), -52, d * (R + 76), -30); br.lineTo(d * 10, -34); br.close(); shape(c, br, spec['hat_col'], lw)
    if spec.get('horns'):
        for sd in (-1, 1):
            hr = skia.Path(); hr.moveTo(sd * 32, -R + 14); hr.cubicTo(sd * 56, -R - 45, sd * 84, -R - 35, sd * 78, -R - 72)
            hr.cubicTo(sd * 62, -R - 45, sd * 46, -R - 20, sd * 56, -R + 22); hr.close()
            shape(c, hr, '#2B1B1D', lw * .8)
    if spec.get('halo'):
        oval(c, -56, -R - 54, 56, -R - 24, '#F2C14E', lw * .85)
        c.drawOval(skia.Rect(-38, -R - 46, 38, -R - 32), fp('#FFF6DC'))
    if spec.get('crown'):
        cr = skia.Path(); cr.moveTo(-48, -R + 8); cr.lineTo(-56, -R - 44); cr.lineTo(-22, -R - 18); cr.lineTo(0, -R - 54); cr.lineTo(22, -R - 18); cr.lineTo(56, -R - 44); cr.lineTo(48, -R + 8); cr.close()
        shape(c, cr, '#F2C14E', lw * .85)
    if spec.get('antenna'):
        c.drawLine(0, -R, 0, -R - 44, ink(lw * .9))
        circ(c, 0, -R - 48, 10, '#00E5FF', lw * .7)
    if spec.get('headset'):
        hb = skia.Path(); hb.addArc(skia.Rect(-R - 8, -R - 10, R + 8, R + 10), 180, 180); c.drawPath(hb, ink(lw * 1.4, '#24242C'))
        for sd in (-1, 1):
            rect(c, sd * (R - 6) - 12, -32, sd * (R - 6) + 12, 26, '#C8242C', lw * .8, r=10)
        d = 1 if face >= 0 else -1
        mic = skia.Path(); mic.moveTo(-d * (R - 2), 18); mic.quadTo(0, 48, d * 24, 42); c.drawPath(mic, ink(lw * .7, '#18161B'))
        circ(c, d * 26, 42, 6, '#24242C', lw * .5)
    fx = face * 40; eyy = -6
    if gloom:
        c.save(); c.clipPath(head, doAntiAlias=True)
        for gx in range(-75, 80, 14):
            c.drawLine(gx, -R, gx, -22, ink(lw * .5, (28, 30, 56), 110))
        c.restore()
    if blush:
        for bx0 in (-44, 44):
            bx = bx0 + fx * .85
            c.drawOval(skia.Rect(bx - 16, eyy + 18, bx + 16, eyy + 34), fp('#FF6F80', 110))
    for ex0 in (-30, 30):
        ex = ex0 + fx; far = (face > 0 and ex0 > 0) or (face < 0 and ex0 < 0); sq = 1 - .3 * abs(face) if far else 1.0
        if eyes == 'wide':
            oval(c, ex - 18 * sq, eyy - 18, ex + 18 * sq, eyy + 18, '#FBFBF7', lw * .7)
            c.drawOval(skia.Rect(ex - 6 * sq + pupil * 6, eyy - 6, ex + 6 * sq + pupil * 6, eyy + 6), fp(INK))
            c.drawCircle(ex - 2 * sq + pupil * 6, eyy - 2, 2.2, fp((255, 255, 255), 230))
        elif eyes == 'closed':
            e = skia.Path(); e.moveTo(ex - 11 * sq, eyy); e.quadTo(ex, eyy + 9, ex + 11 * sq, eyy); c.drawPath(e, ink(lw * .8))
        elif eyes == 'happy_arc':
            e = skia.Path(); e.moveTo(ex - 13 * sq, eyy + 4); e.quadTo(ex, eyy - 12, ex + 13 * sq, eyy + 4); c.drawPath(e, ink(lw * .9))
        elif eyes == 'squint':
            d = 1 if ex0 < 0 else -1
            e = skia.Path(); e.moveTo(ex - 12 * sq * d, eyy - 7); e.lineTo(ex + 10 * sq * d, eyy); e.lineTo(ex - 12 * sq * d, eyy + 7); c.drawPath(e, ink(lw * .85))
        elif eyes == 'sad_pupils':
            oval(c, ex - 14 * sq, eyy - 13, ex + 14 * sq, eyy + 13, '#FBFBF7', lw * .65)
            c.drawOval(skia.Rect(ex - 7 * sq, eyy - 6, ex + 7 * sq, eyy + 8), fp(INK))
            c.drawCircle(ex - 2.5 * sq, eyy - 3, 2.8, fp((255, 255, 255), 240))
            if tears:
                c.drawOval(skia.Rect(ex - 10 * sq, eyy + 10, ex - 2 * sq, eyy + 22), fp('#8FC8EE', 215))
        elif eyes == 'glare':
            c.save()
            gl = skia.Path(); gl.addOval(skia.Rect(ex - 16 * sq, eyy - 13, ex + 16 * sq, eyy + 13))
            c.drawPath(gl, fp('#FBFBF7')); c.clipPath(gl, doAntiAlias=True)
            c.drawOval(skia.Rect(ex - 5 * sq + pupil * 4, eyy - 5, ex + 5 * sq + pupil * 4, eyy + 7), fp(INK))
            lid = skia.Path(); d = 1 if ex0 < 0 else -1
            lid.moveTo(ex - 20, eyy - 18); lid.lineTo(ex + 20, eyy - 18); lid.lineTo(ex + 20 * d, eyy + 2); lid.lineTo(ex - 20 * d, eyy - 6); lid.close()
            c.drawPath(lid, fp(spec['skin'])); c.restore()
            c.drawPath(gl, ink(lw * .68))
        elif eyes == 'half':
            c.save(); c.clipRect(skia.Rect(ex - 20, eyy - 3, ex + 20, eyy + 20)); c.drawOval(skia.Rect(ex - 6.5 * sq, eyy - 9, ex + 6.5 * sq, eyy + 9), fp(INK)); c.restore()
            c.drawLine(ex - 13 * sq, eyy - 4, ex + 13 * sq, eyy - 4, ink(lw * .8))
        else:
            py = -4 if pupil < 0 and eyes == 'dot' and abs(pupil) > .5 else 0
            c.drawOval(skia.Rect(ex - 5.5 * sq, eyy - 8 + py, ex + 5.5 * sq, eyy + 8 + py), fp(INK)); c.drawCircle(ex + 1.5, eyy - 3 + py, 1.8, fp((255, 255, 255), 220))
        inner = 1 if ex0 < 0 else -1; by = eyy - 29 - brow * 9
        y0 = by + (brow_tilt * 7 if inner < 0 else -brow_tilt * 7); y1 = by + (brow_tilt * 7 if inner > 0 else -brow_tilt * 7)
        arch = -6 * (1 if brow > .4 else 0) + (4 if brow_tilt > .6 else 0)
        bp = skia.Path(); bp.moveTo(ex - 14 * sq, y0); bp.quadTo(ex, (y0 + y1) / 2 + arch, ex + 14 * sq, y1)
        c.drawPath(bp, ink(lw * .82))
    if brow_tilt > .6:
        c.drawLine(fx - 4, eyy - 34, fx - 2, eyy - 24, ink(lw * .55)); c.drawLine(fx + 4, eyy - 34, fx + 2, eyy - 24, ink(lw * .55))
    if anger:
        vx, vy = fx + (-52 if face >= 0 else 52), -48
        for dx, dy in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
            vp = skia.Path(); vp.moveTo(vx + dx * 3, vy + dy * 10); vp.quadTo(vx + dx * 2, vy + dy * 2, vx + dx * 10, vy + dy * 3)
            c.drawPath(vp, ink(lw * .7, RED))
    if spec.get('glasses'):
        for ex0 in (-30, 30):
            ex = ex0 + fx; far = (face > 0 and ex0 > 0) or (face < 0 and ex0 < 0); sq = 1 - .3 * abs(face) if far else 1.0
            g = skia.Path(); g.addOval(skia.Rect(ex - 24 * sq, eyy - 24, ex + 24 * sq, eyy + 24)); c.drawPath(g, fp((225, 240, 255), 55)); c.drawPath(g, ink(lw * .7))
        c.drawLine(fx - 7, eyy - 3, fx + 7, eyy - 3, ink(lw * .7))
    if spec.get('visor'):
        rect(c, fx - 54, eyy - 20, fx + 54, eyy + 18, '#263238', lw * .8, r=12)
        rect(c, fx - 44, eyy - 12, fx + 44, eyy + 10, '#00E5FF', lw * .4, r=8)
    mx, my = face * 34, 42
    if spec.get('beard'):
        bd = skia.Path(); bd.moveTo(-R + 6, 6); bd.quadTo(-R + 4, R - 4, mx, R + 18); bd.quadTo(R - 4, R - 4, R - 6, 6)
        bd.quadTo(R * .5, 40, mx + 26, 30); bd.quadTo(mx, 22, mx - 26, 30); bd.quadTo(-R * .5, 40, -R + 6, 6); bd.close()
        shape(c, bd, spec['hair_col'], lw * .8)
    if spec.get('moustache') == 'walrus':
        mu = skia.Path(); mu.moveTo(mx, my - 22)
        mu.cubicTo(mx - 18, my - 30, mx - 44, my - 16, mx - 48, my + 12); mu.cubicTo(mx - 32, my + 18, mx - 14, my + 2, mx, my - 6)
        mu.cubicTo(mx + 14, my + 2, mx + 32, my + 18, mx + 48, my + 12); mu.cubicTo(mx + 44, my - 16, mx + 18, my - 30, mx, my - 22); mu.close()
        shape(c, mu, spec['hair_col'], lw * .6)
    elif spec.get('moustache'):
        mu = skia.Path(); mu.moveTo(mx, my - 20)
        mu.cubicTo(mx - 12, my - 28, mx - 30, my - 22, mx - 40, my - 30); mu.cubicTo(mx - 30, my - 10, mx - 12, my - 12, mx, my - 15)
        mu.cubicTo(mx + 12, my - 12, mx + 30, my - 10, mx + 40, my - 30); mu.cubicTo(mx + 30, my - 22, mx + 12, my - 28, mx, my - 20); mu.close()
        c.drawPath(mu, fp(spec['hair_col']))
    if mouth == 'smile': m = skia.Path(); m.moveTo(mx - 17, my - 2); m.quadTo(mx, my + 13, mx + 17, my - 2); c.drawPath(m, ink(lw * .8))
    elif mouth == 'grin':
        mp = skia.Path(); mp.moveTo(mx - 22, my - 4); mp.lineTo(mx + 22, my - 4); mp.cubicTo(mx + 20, my + 22, mx - 20, my + 22, mx - 22, my - 4); mp.close()
        shape(c, mp, '#FAFAF4', lw * .72)
    elif mouth == 'frown':
        m = skia.Path(); m.moveTo(mx - 16, my + 9); m.quadTo(mx, my - 6, mx + 16, my + 9); c.drawPath(m, ink(lw * .8))
    elif mouth == 'wavy':
        m = skia.Path(); m.moveTo(mx - 18, my + 2); m.quadTo(mx - 9, my - 6, mx, my + 2); m.quadTo(mx + 9, my + 10, mx + 18, my + 2); c.drawPath(m, ink(lw * .78))
    elif mouth == 'grit':
        rect(c, mx - 20, my - 5, mx + 20, my + 12, '#FAFAF4', lw * .68, r=5)
        for gx in (-10, 0, 10): c.drawLine(mx + gx, my - 5, mx + gx, my + 12, ink(lw * .45))
    elif mouth == 'smirk':
        d = 1 if face >= 0 else -1; m = skia.Path(); m.moveTo(mx - 15 * d, my + 3); m.quadTo(mx + 4 * d, my + 12, mx + 20 * d, my - 6); c.drawPath(m, ink(lw * .8))
    elif mouth == 'flat': c.drawLine(mx - 12, my + 2, mx + 12, my + 2, ink(lw * .8))
    elif mouth == 'o': oval(c, mx - 8, my - 9, mx + 8, my + 11, '#5A1A1E', lw * .7)
    elif mouth == 'mid': oval(c, mx - 12, my - 4, mx + 12, my + 10, '#5A1A1E', lw * .7)
    elif mouth in ('open', 'yell'):
        w_ = 24 if mouth == 'yell' else 20; h_ = 30 if mouth == 'yell' else 24
        mp = skia.Path(); mp.moveTo(mx - w_, my - 5); mp.lineTo(mx + w_, my - 5); mp.cubicTo(mx + w_ - 1, my + h_, mx - w_ + 1, my + h_, mx - w_, my - 5); mp.close()
        c.drawPath(mp, fp('#5A1A1E')); c.save(); c.clipPath(mp, doAntiAlias=True)
        c.drawRect(skia.Rect(mx - w_ - 2, my - 6, mx + w_ + 2, my + 2), fp('#FAFAF4')); c.drawOval(skia.Rect(mx - 12, my + 10, mx + 12, my + h_ + 4), fp('#D05860')); c.restore()
        c.drawPath(mp, ink(lw * .7))
    if sparkle > 0:
        k = pop(sparkle) * (1 if sparkle < 1 else max(0, 2 - sparkle)); sx_, sy_ = mx + 26 * (1 if face >= 0 else -1), my - 8; st = skia.Path()
        for i in range(8):
            r_ = (20 if i % 2 == 0 else 5) * k; a = i * math.pi / 4; (st.moveTo if i == 0 else st.lineTo)(sx_ + r_ * math.cos(a), sy_ + r_ * math.sin(a))
        st.close(); c.drawPath(st, fp('#FFFFFF'))
    if sweat >= 0:
        sx0, sy0 = (-1 if face > 0 else 1) * 62, -66 + 30 * (sweat % 1.0)
        d = skia.Path(); d.moveTo(sx0, sy0 - 19); d.cubicTo(sx0 + 12, sy0 - 3, sx0 + 11, sy0 + 10, sx0, sy0 + 10); d.cubicTo(sx0 - 11, sy0 + 10, sx0 - 12, sy0 - 3, sx0, sy0 - 19); d.close()
        shape(c, d, '#8FC8EE', lw * .7)
    c.restore(); c.restore()


def walk_legs(phase, stride=46, lift=20):  # legs=walk_legs((t-t0)*11) with bob=7*abs(sin(phase))
    a = math.sin(phase)
    return ((-10, a * stride, max(0, math.cos(phase)) * lift), (10, -a * stride, max(0, -math.cos(phase)) * lift))


from .assets import ASSETS
from .animals import ANIMALS, draw_cat, draw_dog, draw_fox, draw_wolf, draw_lion, draw_tiger, draw_elephant, draw_mammoth, draw_snake, draw_ant, draw_bee, draw_pigeon, draw_eagle, draw_fish, draw_jellyfish

