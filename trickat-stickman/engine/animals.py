"""Trickat StickMan animals: 15 procedural vector animals in the flat ink-on-paper style.
Drawn with skia-python, following the LW=6 near-black outline, cel-shading and snappy motion rules.
Can be used as actors (in cast), as world props, or standalone.

face=0  -> front-facing (camera-facing, default for quadrupeds)
face=1  -> side profile facing right
face=-1 -> side profile facing left
pose='attack' (or 'pounce', 'roar', 'strike', 'charge', 'sting', 'bite', 'dive', 'peck')
"""
import math
import skia
from .kit import *


ATTACK_POSES = {'attack', 'pounce', 'strike', 'roar', 'charge', 'sting', 'bite', 'dive', 'peck'}


# ---------------------------------------------------------------- helpers
def _flip(c, x, y, s, face):
    """Setup translation, scale and horizontal flip based on facing direction."""
    c.save()
    c.translate(x, y)
    if face < 0:
        c.scale(-s, s)
    else:
        c.scale(s, s)


def poly_path(pts):
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    p.close(); return p


def _side(face):
    """Return True if this is a side-profile view (face != 0)."""
    return abs(face) > 0.3


def _is_attack(pose):
    return pose in ATTACK_POSES


def _claws(c, cx, cy, lw, angle=0):
    """Draw 3 sharp white claws."""
    c.save(); c.translate(cx, cy); c.rotate(angle)
    for dx in (-10, 0, 10):
        poly(c, [(dx - 4, 0), (dx, 18), (dx + 4, 0)], '#FFFFFF', lw * .45)
    c.restore()


def _fangs_mouth(c, cx, cy, w, h, lw):
    """Open dark mouth with sharp white fangs."""
    mp = skia.Path()
    mp.addOval(skia.Rect(cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2))
    shape(c, mp, '#5A1A1E', lw * .6)
    # Upper fangs
    for fx in (-w * .28, w * .28):
        poly(c, [(cx + fx - 4, cy - h * .38), (cx + fx, cy + h * .15), (cx + fx + 4, cy - h * .38)], '#FFFFFF', lw * .35)


def _cat_nose(c, cx, cy, lw, size=1.0, atk=False):
    """Cute upside-down-triangle cat nose with W-shaped mouth (or hissed fangs if attacking)."""
    s = size
    nose = skia.Path()
    nose.moveTo(cx, cy - 8 * s)
    nose.cubicTo(cx - 12 * s, cy - 8 * s, cx - 14 * s, cy + 2 * s, cx - 6 * s, cy + 6 * s)
    nose.lineTo(cx, cy + 2 * s)
    nose.lineTo(cx + 6 * s, cy + 6 * s)
    nose.cubicTo(cx + 14 * s, cy + 2 * s, cx + 12 * s, cy - 8 * s, cx, cy - 8 * s)
    nose.close()
    c.drawPath(nose, fp('#3E2723'))
    if atk:
        _fangs_mouth(c, cx, cy + 16 * s, 26 * s, 16 * s, lw)
    else:
        mp = skia.Path()
        mp.moveTo(cx - 16 * s, cy + 16 * s)
        mp.quadTo(cx - 8 * s, cy + 24 * s, cx, cy + 14 * s)
        mp.quadTo(cx + 8 * s, cy + 24 * s, cx + 16 * s, cy + 16 * s)
        c.drawPath(mp, ink(lw * .7))


def _dog_nose(c, cx, cy, lw, size=1.0, atk=False):
    """Big round dog nose with happy mouth or snarling fangs."""
    s = size
    oval(c, cx - 28 * s, cy - 10 * s, cx + 28 * s, cy + 20 * s, '#FFF5E4', lw * .6)
    circ(c, cx, cy, 12 * s, '#1A181C', 0)
    c.drawCircle(cx - 3 * s, cy - 3 * s, 3 * s, fp('#4A4A4A'))
    if atk:
        _fangs_mouth(c, cx, cy + 20 * s, 34 * s, 18 * s, lw)
    else:
        c.drawLine(cx, cy + 12 * s, cx, cy + 18 * s, ink(lw * .6))
        ma = skia.Path()
        ma.moveTo(cx - 18 * s, cy + 16 * s)
        ma.cubicTo(cx - 10 * s, cy + 28 * s, cx + 10 * s, cy + 28 * s, cx + 18 * s, cy + 16 * s)
        c.drawPath(ma, ink(lw * .7))
        tongue = skia.Path()
        tongue.addRRect(skia.RRect.MakeRectXY(skia.Rect(cx - 8 * s, cy + 22 * s, cx + 8 * s, cy + 42 * s), 7 * s, 7 * s))
        shape(c, tongue, '#FF5252', lw * .5)


def _canine_nose(c, cx, cy, lw, size=1.0, col='#1A181C', atk=False):
    """Angular canine (wolf/fox) nose."""
    s = size
    snout = skia.Path()
    snout.moveTo(cx - 22 * s, cy - 6 * s)
    snout.cubicTo(cx - 24 * s, cy + 24 * s, cx + 24 * s, cy + 24 * s, cx + 22 * s, cy - 6 * s)
    snout.close()
    shape(c, snout, '#ECEFF1', lw * .6)
    oval(c, cx - 10 * s, cy - 2 * s, cx + 10 * s, cy + 10 * s, col, 0)
    c.drawCircle(cx - 2 * s, cy + 1 * s, 2 * s, fp('#4A4A4A'))
    if atk:
        _fangs_mouth(c, cx, cy + 20 * s, 30 * s, 16 * s, lw)


def _big_cat_nose(c, cx, cy, lw, size=1.0, nose_col='#3E2723', atk=False):
    """Broad lion/tiger nose with muzzle bump or roaring jaw."""
    s = size
    oval(c, cx - 30 * s, cy - 8 * s, cx + 30 * s, cy + 28 * s, '#FFF6DE', lw * .6)
    nose = skia.Path()
    nose.moveTo(cx - 12 * s, cy + 6 * s)
    nose.cubicTo(cx - 14 * s, cy - 6 * s, cx + 14 * s, cy - 6 * s, cx + 12 * s, cy + 6 * s)
    nose.lineTo(cx, cy + 12 * s)
    nose.close()
    c.drawPath(nose, fp(nose_col))
    if atk:
        _fangs_mouth(c, cx, cy + 24 * s, 38 * s, 24 * s, lw)
    else:
        c.drawLine(cx, cy + 12 * s, cx, cy + 20 * s, ink(lw * .6))
        mp = skia.Path()
        mp.moveTo(cx - 14 * s, cy + 20 * s)
        mp.quadTo(cx, cy + 26 * s, cx + 14 * s, cy + 20 * s)
        c.drawPath(mp, ink(lw * .6))


def _expressive_eyes(c, x, y, r, lw, pupil_col='#18161B', iris_col=None, brow=0.0, shine=True):
    """Draw a more expressive eye with optional iris color and brow."""
    if iris_col:
        circ(c, x, y, r, '#FFFFFF', lw * .6)
        circ(c, x, y, r * .7, iris_col, 0)
        circ(c, x, y, r * .4, pupil_col, 0)
    else:
        circ(c, x, y, r, pupil_col, 0)
    if shine:
        c.drawCircle(x - r * .25, y - r * .3, r * .3, fp('#FFFFFF'))
    if brow != 0:
        bx0, bx1 = x - r * 1.6, x + r * 1.6
        by0 = y - r * 1.8 + brow * 4
        by1 = y - r * 1.8 - brow * 4
        c.drawLine(bx0, by0, bx1, by1, ink(lw * .9, '#18161B'))


# ---------------------------------------------------------------- 1. Cat
def draw_cat(c, x, y, s=1.0, face=0.0, color='#F39C12', t=0.0, pose='idle', emotion='neutral', bob=0.0, **_):
    """Cute cat. Supports pose='attack' (pounce + swiping claws + hiss)."""
    lw = max(4.0, LW * .8 / s)
    _flip(c, x, y - bob, s, face)
    body_col = color or '#F39C12'
    dark_col = shade(body_col, .78)
    tail_ang = 12 * math.sin(t * 3.2)
    side = _side(face)
    atk = _is_attack(pose)

    c.drawOval(skia.Rect(-90, -14, 90, 14), fp((0, 0, 0), 60, blur=6))

    if atk and side:
        c.rotate(10)

    # Tail
    tp = skia.Path()
    if side:
        tp.moveTo(-54, -70)
        tp.cubicTo(-110, -110 + tail_ang, -130, -180 + tail_ang * 1.5, -95, -220 + tail_ang)
    else:
        tp.moveTo(60, -60)
        tp.cubicTo(110, -80 + tail_ang, 130, -150 + tail_ang * 1.5, 100, -200 + tail_ang)
    c.drawPath(tp, ink(lw * 2.2, body_col))

    # Body
    bw = 50 if side else 60
    body = skia.Path()
    body.addRRect(skia.RRect.MakeRectXY(skia.Rect(-bw, -160, bw, -10), 44, 56))
    c.drawPath(body, fp(body_col))
    c.save(); c.clipPath(body, doAntiAlias=True)
    sh = skia.Path(body); sh.offset(-18, -6)
    c.drawPath(skia.Op(body, sh, skia.PathOp.kDifference_PathOp), fp(dark_col))
    c.drawOval(skia.Rect(-24, -130, 24, -30), fp('#FFFDF0'))
    c.restore()
    c.drawPath(body, ink(lw))

    # Paws (or raised swiping paw on attack)
    if atk:
        circ(c, -28, -10, 18, body_col, lw * .8)
        # Raised swiping paw
        px, py = (62, -135) if side else (56, -125)
        c.drawLine(25, -110, px, py, ink(lw * 2.6, body_col))
        circ(c, px, py, 20, body_col, lw * .8)
        _claws(c, px + 8, py + 6, lw, -40)
    else:
        for px in (-36, 36) if not side else (-20, 20):
            circ(c, px, -10, 18, body_col, lw * .8)
            for d in (-5, 5): c.drawLine(px + d, -2, px + d, -16, ink(lw * .4))

    # Head
    hy = -190
    head = skia.Path(); head.addCircle(0, hy, 54)
    ears = [(-34, 34)] if not side else [(-28,)]
    for exs in ears:
        for ex in (exs if isinstance(exs, tuple) else (exs,)):
            ear = skia.Path(); ear.moveTo(ex - 18, hy - 28); ear.lineTo(ex * 1.2, hy - 84); ear.lineTo(ex + 18, hy - 28); ear.close()
            shape(c, ear, body_col, lw)
            iear = skia.Path(); iear.moveTo(ex - 9, hy - 32); iear.lineTo(ex * 1.15, hy - 70); iear.lineTo(ex + 9, hy - 32); iear.close()
            shape(c, iear, '#FFAAA6', 0)

    c.drawPath(head, fp(body_col))
    c.save(); c.clipPath(head, doAntiAlias=True)
    hsh = skia.Path(head); hsh.offset(-12, -8)
    c.drawPath(skia.Op(head, hsh, skia.PathOp.kDifference_PathOp), fp(dark_col))
    c.restore()
    c.drawPath(head, ink(lw))

    if side:
        _expressive_eyes(c, 22, hy - 8, 7, lw, brow=-2.5 if atk else 0)
        mz = skia.Path()
        mz.moveTo(34, hy - 2); mz.cubicTo(62, hy - 2, 66, hy + 10, 62, hy + 20)
        mz.cubicTo(56, hy + 28, 40, hy + 26, 30, hy + 22); mz.close()
        shape(c, mz, body_col, lw * .8)
        poly(c, [(58, hy + 2), (65, hy + 2), (62, hy + 9)], '#3E2723', lw * .4)
        if atk:
            _fangs_mouth(c, 50, hy + 18, 22, 14, lw)
        else:
            mp = skia.Path(); mp.moveTo(60, hy + 12); mp.quadTo(52, hy + 20, 42, hy + 16)
            c.drawPath(mp, ink(lw * .6))
        for wy in (-3, 5):
            c.drawLine(46, hy + 12 + wy, 82, hy + 8 + wy * 1.6, ink(lw * .4, '#18161B'))
    else:
        for sd, ex in ((-1, -18), (1, 18)):
            _expressive_eyes(c, ex, hy - 6, 7, lw, brow=(sd * 2.5 if atk else 0))
        _cat_nose(c, 0, hy + 8, lw, atk=atk)
        for sd in (-1, 1):
            for wy in (-3, 5):
                c.drawLine(sd * 20, hy + 14 + wy, sd * 60, hy + 10 + wy * 1.6, ink(lw * .4, '#18161B'))
    c.restore()


# ---------------------------------------------------------------- 2. Dog
def draw_dog(c, x, y, s=1.0, face=0.0, color='#D49757', t=0.0, pose='idle', emotion='happy', bob=0.0, **_):
    """Playful dog. Supports pose='attack' (forward lunge + snarling fangs)."""
    lw = max(4.0, LW * .8 / s)
    _flip(c, x, y - bob, s, face)
    body_col = color or '#D49757'
    dark_col = shade(body_col, .76)
    wag = 24 * math.sin(t * 12.0)
    side = _side(face)
    atk = _is_attack(pose)

    c.drawOval(skia.Rect(-100, -14, 100, 14), fp((0, 0, 0), 60, blur=6))

    if atk and side:
        c.rotate(12)

    tp = skia.Path()
    if side:
        tp.moveTo(-60, -70); tp.quadTo(-110 + wag, -120, -120 + wag, -170)
    else:
        tp.moveTo(55, -60); tp.quadTo(100 + wag, -100, 110 + wag, -160)
    c.drawPath(tp, ink(lw * 2.4, body_col))

    bw = 55 if side else 65
    body = skia.Path()
    body.addRRect(skia.RRect.MakeRectXY(skia.Rect(-bw, -150, bw, -12), 42, 52))
    c.drawPath(body, fp(body_col))
    c.save(); c.clipPath(body, doAntiAlias=True)
    sh = skia.Path(body); sh.offset(-18, -6); c.drawPath(skia.Op(body, sh, skia.PathOp.kDifference_PathOp), fp(dark_col))
    c.drawOval(skia.Rect(-26, -110, 26, -20), fp('#FFF5E4'))
    c.restore()
    c.drawPath(body, ink(lw))

    if atk:
        circ(c, -30, -10, 20, body_col, lw * .8)
        px, py = (64, -105) if side else (58, -105)
        c.drawLine(25, -90, px, py, ink(lw * 2.8, body_col))
        circ(c, px, py, 20, body_col, lw * .8)
        _claws(c, px + 8, py + 6, lw, -35)
    else:
        for px in (-38, 38) if not side else (-22, 22):
            circ(c, px, -10, 20, body_col, lw * .8)
            for d in (-6, 6): c.drawLine(px + d, -2, px + d, -16, ink(lw * .4))

    cw = 38 if not side else 30
    rect(c, -cw, -170, cw, -154, '#C8242C', lw * .6, r=6)
    circ(c, 0, -150, 7, '#F2C14E', lw * .5)

    hy = -208
    head = skia.Path(); head.addCircle(0, hy, 58)

    if side:
        ear = skia.Path(); ear.moveTo(-36, hy - 22)
        ear.cubicTo(-64, hy + 10, -60, hy + 60, -40, hy + 70)
        ear.cubicTo(-28, hy + 60, -26, hy + 14, -20, hy - 16); ear.close()
        shape(c, ear, dark_col, lw)
    else:
        for ex in (-48, 48):
            ear = skia.Path(); ear.moveTo(ex, hy - 22)
            ear.cubicTo(ex * 1.45, hy + 14, ex * 1.35, hy + 64, ex * 1.05, hy + 72)
            ear.cubicTo(ex * .78, hy + 64, ex * .78, hy + 14, ex * .58, hy - 16); ear.close()
            shape(c, ear, dark_col, lw)

    c.drawPath(head, fp(body_col))
    c.save(); c.clipPath(head, doAntiAlias=True)
    hsh = skia.Path(head); hsh.offset(-14, -8); c.drawPath(skia.Op(head, hsh, skia.PathOp.kDifference_PathOp), fp(dark_col))
    c.restore()
    c.drawPath(head, ink(lw))

    if side:
        _expressive_eyes(c, 22, hy - 12, 8, lw, brow=-3.0 if atk else 0)
        snout = skia.Path()
        snout.moveTo(32, hy - 6); snout.cubicTo(72, hy - 6, 80, hy + 14, 72, hy + 28)
        snout.cubicTo(60, hy + 36, 36, hy + 34, 24, hy + 26); snout.close()
        shape(c, snout, '#FFF5E4', lw * .8)
        circ(c, 72, hy + 6, 10, '#1A181C', 0)
        c.drawCircle(70, hy + 4, 2.5, fp('#4A4A4A'))
        if atk:
            _fangs_mouth(c, 54, hy + 22, 28, 16, lw)
        else:
            ma = skia.Path(); ma.moveTo(66, hy + 18); ma.quadTo(52, hy + 30, 38, hy + 24); c.drawPath(ma, ink(lw * .6))
            tongue = skia.Path(); tongue.addRRect(skia.RRect.MakeRectXY(skia.Rect(46, hy + 25, 58, hy + 45), 5, 5))
            shape(c, tongue, '#FF5252', lw * .4)
    else:
        for sd, ex in ((-1, -20), (1, 20)):
            _expressive_eyes(c, ex, hy - 12, 8, lw, brow=(sd * 3.0 if atk else 0))
        _dog_nose(c, 0, hy + 4, lw, atk=atk)
    c.restore()


# ---------------------------------------------------------------- 3. Fox
def draw_fox(c, x, y, s=1.0, face=0.0, color='#D35400', t=0.0, pose='idle', emotion='smug', bob=0.0, **_):
    """Cunning fox. Supports pose='attack' (low pounce crouch + bared fangs)."""
    lw = max(4.0, LW * .8 / s)
    _flip(c, x, y - bob, s, face)
    body_col = color or '#D35400'
    dark_col = shade(body_col, .74)
    side = _side(face)
    atk = _is_attack(pose)

    c.drawOval(skia.Rect(-110, -14, 110, 14), fp((0, 0, 0), 60, blur=6))

    if atk and side:
        c.rotate(14)

    tail = skia.Path()
    if side:
        tail.moveTo(-50, -70); tail.cubicTo(-140, -100, -190, -170, -160, -240)
        tail.cubicTo(-110, -210, -80, -140, -40, -90); tail.close()
    else:
        tail.moveTo(55, -60); tail.cubicTo(120, -80, 170, -150, 150, -220)
        tail.cubicTo(110, -190, 85, -130, 50, -80); tail.close()
    shape(c, tail, body_col, lw)
    c.save(); c.clipPath(tail, doAntiAlias=True)
    tx_, ty_ = (-160, -230) if side else (150, -210)
    c.drawCircle(tx_, ty_, 48, fp('#FFFFFF'))
    c.restore(); c.drawPath(tail, ink(lw))

    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect(-55, -155, 55, -12), 40, 50))
    c.drawPath(body, fp(body_col))
    c.save(); c.clipPath(body, doAntiAlias=True)
    sh = skia.Path(body); sh.offset(-16, -6); c.drawPath(skia.Op(body, sh, skia.PathOp.kDifference_PathOp), fp(dark_col))
    c.drawOval(skia.Rect(-22, -120, 22, -20), fp('#FFFFFF'))
    c.restore(); c.drawPath(body, ink(lw))

    if atk:
        rect(c, -30, -26, -6, -6, '#1A181C', lw * .5, r=6)
        px, py = (58, -110) if side else (50, -105)
        c.drawLine(20, -90, px, py, ink(lw * 2.4, body_col))
        rect(c, px - 10, py - 10, px + 10, py + 10, '#1A181C', lw * .5, r=6)
        _claws(c, px + 8, py + 4, lw, -35)
    else:
        for px in (-32, 32) if not side else (-18, 18):
            rect(c, px - 12, -26, px + 12, -6, '#1A181C', lw * .5, r=6)

    hy = -200
    head = skia.Path(); head.addCircle(0, hy, 52)
    if side:
        ear = skia.Path(); ear.moveTo(-22, hy - 24); ear.lineTo(-34, hy - 90); ear.lineTo(-4, hy - 24); ear.close()
        shape(c, ear, '#1A181C', lw)
        iear = skia.Path(); iear.moveTo(-18, hy - 28); iear.lineTo(-28, hy - 76); iear.lineTo(-8, hy - 28); iear.close()
        shape(c, iear, body_col, 0)
    else:
        for ex in (-34, 34):
            ear = skia.Path(); ear.moveTo(ex - 18, hy - 24); ear.lineTo(ex * 1.4, hy - 92); ear.lineTo(ex + 18, hy - 24); ear.close()
            shape(c, ear, '#1A181C', lw)
            iear = skia.Path(); iear.moveTo(ex - 10, hy - 28); iear.lineTo(ex * 1.3, hy - 78); iear.lineTo(ex + 10, hy - 28); iear.close()
            shape(c, iear, body_col, 0)

    c.drawPath(head, fp(body_col))
    c.save(); c.clipPath(head, doAntiAlias=True)
    hsh = skia.Path(head); hsh.offset(-12, -8)
    c.drawPath(skia.Op(head, hsh, skia.PathOp.kDifference_PathOp), fp(dark_col))
    c.restore()
    c.drawPath(head, ink(lw))

    if side:
        snout = skia.Path()
        snout.moveTo(28, hy - 6); snout.lineTo(86, hy + 12); snout.lineTo(74, hy + 28)
        snout.quadTo(40, hy + 34, 14, hy + 24); snout.close()
        shape(c, snout, body_col, lw * .8)
        wjaw = skia.Path()
        wjaw.moveTo(14, hy + 12); wjaw.lineTo(82, hy + 14); wjaw.lineTo(74, hy + 28); wjaw.quadTo(40, hy + 34, 14, hy + 24); wjaw.close()
        shape(c, wjaw, '#FFFFFF', lw * .5)
        circ(c, 85, hy + 12, 6, '#1A181C', 0)
        c.drawCircle(83, hy + 10, 1.8, fp('#4A4A4A'))
        if atk:
            _fangs_mouth(c, 58, hy + 22, 26, 14, lw)
            _expressive_eyes(c, 20, hy - 6, 7, lw, iris_col='#F39C12', brow=-3)
        else:
            ep = skia.Path(); ep.moveTo(12, hy - 4); ep.quadTo(20, hy - 14, 28, hy - 6)
            c.drawPath(ep, ink(lw * 1.1, '#1A181C'))
            circ(c, 20, hy - 6, 3, '#F39C12', 0)
    else:
        cheeks = skia.Path()
        cheeks.moveTo(-48, hy + 4); cheeks.quadTo(-24, hy + 16, 0, hy + 42); cheeks.quadTo(24, hy + 16, 48, hy + 4); cheeks.close()
        shape(c, cheeks, '#FFFFFF', lw * .5)
        circ(c, 0, hy + 34, 7, '#1A181C', 0)
        c.drawCircle(-2, hy + 32, 2, fp('#4A4A4A'))
        if atk:
            _fangs_mouth(c, 0, hy + 22, 26, 14, lw)
            for sd, ex in ((-1, -20), (1, 20)):
                _expressive_eyes(c, ex, hy - 6, 6, lw, iris_col='#F39C12', brow=sd * 3)
        else:
            for sd in (-1, 1):
                ep = skia.Path(); ep.moveTo(sd * 10, hy - 2); ep.quadTo(sd * 20, hy - 14, sd * 30, hy - 4)
                c.drawPath(ep, ink(lw * 1.1, '#1A181C'))
                circ(c, sd * 20, hy - 6, 3, '#F39C12', 0)
    c.restore()


# ---------------------------------------------------------------- 4. Wolf
def draw_wolf(c, x, y, s=1.0, face=0.0, color='#546E7A', t=0.0, pose='idle', emotion='neutral', bob=0.0, **_):
    """Timber wolf. Supports pose='attack' (aggressive lunge + snarling fangs + claws) and pose='howl'."""
    lw = max(4.0, LW * .8 / s)
    _flip(c, x, y - bob, s, face)
    body_col = color or '#546E7A'
    dark_col = shade(body_col, .72)
    howl = (pose == 'howl')
    atk = _is_attack(pose)
    side = _side(face)

    c.drawOval(skia.Rect(-120, -14, 120, 14), fp((0, 0, 0), 60, blur=6))

    if atk and side:
        c.rotate(14)

    if side:
        tail = skia.Path(); tail.moveTo(-60, -80); tail.cubicTo(-130, -90, -170, -140, -160, -200); tail.lineTo(-110, -140); tail.close()
    else:
        tail = skia.Path(); tail.moveTo(65, -70); tail.cubicTo(120, -80, 150, -130, 140, -180); tail.lineTo(100, -130); tail.close()
    shape(c, tail, dark_col, lw)

    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect(-70, -170, 70, -14), 50, 60))
    c.drawPath(body, fp(body_col))
    c.save(); c.clipPath(body, doAntiAlias=True)
    sh = skia.Path(body); sh.offset(-20, -8); c.drawPath(skia.Op(body, sh, skia.PathOp.kDifference_PathOp), fp(dark_col))
    ruff = skia.Path()
    ruff.moveTo(-36, -160); ruff.lineTo(-44, -100); ruff.lineTo(-20, -110); ruff.lineTo(-28, -60); ruff.lineTo(0, -70)
    ruff.lineTo(28, -60); ruff.lineTo(20, -110); ruff.lineTo(44, -100); ruff.lineTo(36, -160); ruff.close()
    shape(c, ruff, '#CFD8DC', lw * .5)
    c.restore(); c.drawPath(body, ink(lw))

    if atk:
        circ(c, -36, -12, 22, dark_col, lw * .8)
        px, py = (68, -120) if side else (62, -120)
        c.drawLine(30, -100, px, py, ink(lw * 2.8, body_col))
        circ(c, px, py, 22, dark_col, lw * .8)
        _claws(c, px + 10, py + 6, lw, -35)
    else:
        for px in (-42, 42) if not side else (-26, 26):
            circ(c, px, -12, 22, dark_col, lw * .8)

    c.save()
    if howl:
        c.translate(0, -210); c.rotate(-38); hy = 0
    else:
        hy = -218

    head = skia.Path(); head.addCircle(0, hy, 56)
    if side:
        ear = skia.Path(); ear.moveTo(-32, hy - 26); ear.lineTo(-44, hy - 78); ear.lineTo(-8, hy - 26); ear.close()
        shape(c, ear, dark_col, lw)
        iear = skia.Path(); iear.moveTo(-28, hy - 30); iear.lineTo(-38, hy - 66); iear.lineTo(-12, hy - 30); iear.close()
        shape(c, iear, shade(body_col, 1.1), 0)
    else:
        for ex in (-36, 36):
            ear = skia.Path(); ear.moveTo(ex - 22, hy - 24); ear.lineTo(ex * 1.1, hy - 82); ear.lineTo(ex + 22, hy - 24); ear.close()
            shape(c, ear, dark_col, lw)
            iear = skia.Path(); iear.moveTo(ex - 14, hy - 28); iear.lineTo(ex * 1.0, hy - 68); iear.lineTo(ex + 14, hy - 28); iear.close()
            shape(c, iear, shade(body_col, 1.1), 0)

    c.drawPath(head, fp(body_col))
    c.save(); c.clipPath(head, doAntiAlias=True)
    hsh = skia.Path(head); hsh.offset(-14, -8)
    c.drawPath(skia.Op(head, hsh, skia.PathOp.kDifference_PathOp), fp(dark_col))
    c.restore()
    c.drawPath(head, ink(lw))

    if side:
        snout = skia.Path()
        snout.moveTo(30, hy - 8); snout.lineTo(84, hy + 4); snout.lineTo(80, hy + 24); snout.quadTo(48, hy + 30, 24, hy + 24); snout.close()
        shape(c, snout, body_col, lw * .8)
        ljaw = skia.Path()
        ljaw.moveTo(26, hy + 14); ljaw.lineTo(82, hy + 14); ljaw.lineTo(80, hy + 24); ljaw.quadTo(48, hy + 30, 24, hy + 24); ljaw.close()
        shape(c, ljaw, '#ECEFF1', lw * .5)
        circ(c, 83, hy + 6, 7, '#1A181C', 0)
        c.drawCircle(81, hy + 4, 2, fp('#4A4A4A'))
        if atk:
            _fangs_mouth(c, 58, hy + 20, 28, 16, lw)
        if howl:
            line(c, 12, hy - 8, 26, hy - 8, lw, '#1A181C')
        else:
            _expressive_eyes(c, 20, hy - 12, 8, lw, iris_col='#F1C40F', brow=-4 if atk else -3)
    else:
        _canine_nose(c, 0, hy + 10, lw, atk=atk)
        if howl:
            line(c, -20, hy - 8, -6, hy - 8, lw, '#1A181C')
            line(c, 6, hy - 8, 20, hy - 8, lw, '#1A181C')
        else:
            for sd, ex in ((-1, -22), (1, 22)):
                _expressive_eyes(c, ex, hy - 10, 8, lw, iris_col='#F1C40F', brow=(sd * 3.5 if atk else -3))
    c.restore()
    c.restore()


# ---------------------------------------------------------------- 5. Lion
def draw_lion(c, x, y, s=1.0, face=0.0, color='#E5A93C', t=0.0, pose='idle', emotion='confident', bob=0.0, **_):
    """Regal lion. Supports pose='attack' (roaring wide jaw + fangs + swiping clawed paw)."""
    lw = max(4.0, LW * .8 / s)
    _flip(c, x, y - bob, s, face)
    body_col = color or '#E5A93C'
    dark_col = shade(body_col, .75)
    mane_col = '#7A431D'
    side = _side(face)
    atk = _is_attack(pose)

    c.drawOval(skia.Rect(-130, -16, 130, 16), fp((0, 0, 0), 60, blur=6))

    if atk and side:
        c.rotate(10)

    tp = skia.Path()
    if side:
        tp.moveTo(-70, -90); tp.cubicTo(-130, -110, -180, -160, -150, -220)
    else:
        tp.moveTo(65, -80); tp.cubicTo(120, -100, 160, -140, 140, -200)
    c.drawPath(tp, ink(lw * 2.2, body_col))
    tx_, ty_ = (-150, -220) if side else (140, -200)
    circ(c, tx_, ty_, 22, mane_col, lw * .8)

    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect(-75, -180, 75, -16), 55, 65))
    c.drawPath(body, fp(body_col))
    c.save(); c.clipPath(body, doAntiAlias=True)
    sh = skia.Path(body); sh.offset(-22, -8); c.drawPath(skia.Op(body, sh, skia.PathOp.kDifference_PathOp), fp(dark_col))
    c.restore(); c.drawPath(body, ink(lw))

    if atk:
        circ(c, -40, -14, 25, body_col, lw * .8)
        px, py = (76, -135) if side else (70, -135)
        c.drawLine(35, -115, px, py, ink(lw * 3.0, body_col))
        circ(c, px, py, 24, body_col, lw * .8)
        _claws(c, px + 10, py + 8, lw, -40)
    else:
        for px in (-46, 46) if not side else (-30, 30):
            circ(c, px, -14, 25, body_col, lw * .8)
            for d in (-8, 0, 8): c.drawLine(px + d, -4, px + d, -18, ink(lw * .4))

    hy = -234
    for i in range(12):
        ang = i * (2 * math.pi / 12) - math.pi / 2
        r_ = 70 + 20 * (1 if i % 2 == 0 else 0)
        mx, my = r_ * math.cos(ang), hy + r_ * math.sin(ang)
        circ(c, mx, my, 36, mane_col, lw * .7)

    head = skia.Path(); head.addCircle(0, hy, 58)
    c.drawPath(head, fp(body_col))
    if side:
        circ(c, -40, hy - 44, 18, body_col, lw * .7); circ(c, -40, hy - 44, 9, '#E67E22', 0)
    else:
        for ex in (-48, 48):
            circ(c, ex, hy - 44, 18, body_col, lw * .7); circ(c, ex, hy - 44, 9, '#E67E22', 0)
    c.drawPath(head, ink(lw))

    if side:
        mz = skia.Path()
        mz.moveTo(32, hy - 4); mz.cubicTo(68, hy - 4, 74, hy + 10, 70, hy + 28)
        mz.cubicTo(60, hy + 36, 36, hy + 34, 26, hy + 26); mz.close()
        shape(c, mz, '#FFF6DE', lw * .8)
        poly(c, [(60, hy + 0), (72, hy + 2), (66, hy + 12)], '#3E2723', lw * .5)
        if atk:
            _fangs_mouth(c, 52, hy + 22, 28, 22, lw)
        else:
            mp = skia.Path(); mp.moveTo(64, hy + 18); mp.quadTo(50, hy + 26, 38, hy + 20); c.drawPath(mp, ink(lw * .6))
        _expressive_eyes(c, 20, hy - 16, 8, lw, iris_col='#F1C40F', brow=-3 if atk else 2)
    else:
        _big_cat_nose(c, 0, hy + 8, lw, atk=atk)
        for sd, ex in ((-1, -22), (1, 22)):
            _expressive_eyes(c, ex, hy - 14, 8, lw, iris_col='#F1C40F', brow=(sd * 3.5 if atk else 2))
    c.restore()


# ---------------------------------------------------------------- 6. Tiger
def draw_tiger(c, x, y, s=1.0, face=0.0, color='#F38118', t=0.0, pose='idle', emotion='neutral', bob=0.0, **_):
    """Tiger. Supports pose='attack' (leaping pounce + roaring fangs + swiping claws)."""
    lw = max(4.0, LW * .8 / s)
    _flip(c, x, y - bob, s, face)
    body_col = color or '#F38118'
    dark_col = shade(body_col, .75)
    side = _side(face)
    atk = _is_attack(pose)

    c.drawOval(skia.Rect(-130, -16, 130, 16), fp((0, 0, 0), 60, blur=6))

    if atk and side:
        c.rotate(12)

    tp = skia.Path()
    if side:
        tp.moveTo(-70, -90); tp.cubicTo(-130, -120, -170, -180, -140, -230)
    else:
        tp.moveTo(65, -80); tp.cubicTo(120, -100, 155, -160, 130, -210)
    c.drawPath(tp, ink(lw * 2.2, body_col))

    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect(-75, -180, 75, -16), 55, 65))
    c.drawPath(body, fp(body_col))
    c.save(); c.clipPath(body, doAntiAlias=True)
    sh = skia.Path(body); sh.offset(-20, -8); c.drawPath(skia.Op(body, sh, skia.PathOp.kDifference_PathOp), fp(dark_col))
    for sy in (-155, -125, -95, -65):
        c.drawPath(poly_path([(-75, sy), (-38, sy + 10), (-75, sy + 18)]), fp('#18161B'))
        c.drawPath(poly_path([(75, sy), (38, sy + 10), (75, sy + 18)]), fp('#18161B'))
    c.restore(); c.drawPath(body, ink(lw))

    if atk:
        circ(c, -40, -14, 25, body_col, lw * .8)
        px, py = (76, -135) if side else (70, -135)
        c.drawLine(35, -115, px, py, ink(lw * 3.0, body_col))
        circ(c, px, py, 24, body_col, lw * .8)
        _claws(c, px + 10, py + 8, lw, -40)
    else:
        for px in (-46, 46) if not side else (-30, 30):
            circ(c, px, -14, 25, body_col, lw * .8)

    hy = -228
    head = skia.Path(); head.addCircle(0, hy, 60)
    if side:
        circ(c, -42, hy - 44, 18, body_col, lw * .7); circ(c, -42, hy - 44, 9, '#18161B', 0)
    else:
        for ex in (-50, 50):
            circ(c, ex, hy - 44, 18, body_col, lw * .7); circ(c, ex, hy - 44, 9, '#18161B', 0)

    c.drawPath(head, fp(body_col))
    c.save(); c.clipPath(head, doAntiAlias=True)
    for dx in (-20, 0, 20):
        stripe = skia.Path(); stripe.moveTo(dx - 6, hy - 50); stripe.lineTo(dx, hy - 20); stripe.lineTo(dx + 6, hy - 50); stripe.close()
        c.drawPath(stripe, fp('#18161B'))
    for sd in (-1, 1):
        for dy in (0, 14):
            c.drawLine(sd * 40, hy - 10 + dy, sd * 58, hy - 4 + dy, ink(lw * .9, '#18161B'))
    c.restore(); c.drawPath(head, ink(lw))

    for sd in (-1, 1) if not side else (1,):
        wc = skia.Path()
        wc.moveTo(sd * 30, hy + 2); wc.cubicTo(sd * 54, hy - 4, sd * 58, hy + 20, sd * 36, hy + 30); wc.close()
        shape(c, wc, '#FFFFFF', lw * .4)

    if side:
        mz = skia.Path()
        mz.moveTo(32, hy - 4); mz.cubicTo(66, hy - 4, 72, hy + 10, 68, hy + 26)
        mz.cubicTo(58, hy + 34, 36, hy + 32, 26, hy + 24); mz.close()
        shape(c, mz, '#FFF8E7', lw * .8)
        poly(c, [(58, hy + 0), (70, hy + 2), (64, hy + 12)], '#E8485A', lw * .5)
        if atk:
            _fangs_mouth(c, 50, hy + 20, 28, 20, lw)
        else:
            mp = skia.Path(); mp.moveTo(62, hy + 16); mp.quadTo(48, hy + 24, 36, hy + 18); c.drawPath(mp, ink(lw * .6))
        _expressive_eyes(c, 20, hy - 16, 8, lw, iris_col='#F1C40F', brow=-3 if atk else 0)
    else:
        _big_cat_nose(c, 0, hy + 8, lw, 1.0, '#E8485A', atk=atk)
        for sd, ex in ((-1, -24), (1, 24)):
            _expressive_eyes(c, ex, hy - 14, 8, lw, iris_col='#F1C40F', brow=(sd * 3.5 if atk else 0))
    c.restore()


# ---------------------------------------------------------------- 7. Elephant
def draw_elephant(c, x, y, s=1.0, face=1.0, color='#78909C', t=0.0, pose='idle', emotion='neutral', bob=0.0, **_):
    """Massive elephant. Supports pose='attack' (charging forward + trunk raised high)."""
    lw = max(4.0, LW * .8 / s)
    _flip(c, x, y - bob, s, face)
    body_col = color or '#78909C'
    dark_col = shade(body_col, .76)
    atk = _is_attack(pose) or pose == 'trump'
    trunk_curl = -130 if atk else 20 * math.sin(t * 2.5)
    tail_sway = 8 * math.sin(t * 2.0)

    c.drawOval(skia.Rect(-160, -20, 160, 20), fp((0, 0, 0), 60, blur=8))

    if atk:
        c.rotate(5)

    tp = skia.Path()
    tp.moveTo(-140, -180); tp.cubicTo(-170, -160 + tail_sway, -180, -120 + tail_sway, -175, -90 + tail_sway)
    c.drawPath(tp, ink(lw * 1.2, dark_col))
    circ(c, -175, -88 + tail_sway, 12, dark_col, lw * .7)

    for lx in (-100, -35, 35, 100):
        rect(c, lx - 24, -130, lx + 24, -16, dark_col if lx < 0 else body_col, lw * .8, r=10)
        for tx in (-10, 0, 10):
            c.drawArc(skia.Rect(lx + tx - 6, -22, lx + tx + 6, -12), 180, 180, True, fp('#ECEFF1'))

    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect(-140, -260, 140, -90), 80, 90))
    c.drawPath(body, fp(body_col))
    c.save(); c.clipPath(body, doAntiAlias=True)
    sh = skia.Path(body); sh.offset(-28, -12); c.drawPath(skia.Op(body, sh, skia.PathOp.kDifference_PathOp), fp(dark_col))
    c.restore(); c.drawPath(body, ink(lw))

    hx, hy = 90, -240
    ear = skia.Path()
    ear.moveTo(hx - 30, hy - 60); ear.cubicTo(hx - 130, hy - 90, hx - 140, hy + 70, hx - 40, hy + 80); ear.close()
    shape(c, ear, dark_col, lw)

    head = skia.Path(); head.addCircle(hx, hy, 70)
    c.drawPath(head, fp(body_col)); c.drawPath(head, ink(lw))

    tusk = skia.Path(); tusk.moveTo(hx + 30, hy + 30); tusk.quadTo(hx + 85, hy + 45, hx + 110, hy + 10)
    tusk.quadTo(hx + 75, hy + 20, hx + 35, hy + 18); tusk.close()
    shape(c, tusk, '#FFFDD0', lw * .7)

    trunk = skia.Path()
    trunk.moveTo(hx + 40, hy - 10)
    if atk:
        trunk.cubicTo(hx + 95, hy - 30, hx + 110, hy - 110, hx + 80, hy - 135)
        c.drawPath(trunk, ink(lw * 3.6, body_col))
        c.drawCircle(hx + 80, hy - 136, 6, fp(dark_col))
    else:
        trunk.cubicTo(hx + 80, hy + 40, hx + 70 + trunk_curl, hy + 130, hx + 110 + trunk_curl, hy + 140)
        c.drawPath(trunk, ink(lw * 3.6, body_col))
        c.drawCircle(hx + 112 + trunk_curl, hy + 142, 6, fp(dark_col))

    _expressive_eyes(c, hx + 22, hy - 22, 7, lw, brow=-2.5 if atk else 0)
    c.restore()


# ---------------------------------------------------------------- 8. Mammoth
def draw_mammoth(c, x, y, s=1.0, face=1.0, color='#5D4037', t=0.0, pose='idle', emotion='neutral', bob=0.0, **_):
    """Prehistoric mammoth. Supports pose='attack' (ice-age charge + raised trunk)."""
    lw = max(4.0, LW * .8 / s)
    _flip(c, x, y - bob, s, face)
    body_col = color or '#5D4037'
    dark_col = shade(body_col, .70)
    atk = _is_attack(pose)

    c.drawOval(skia.Rect(-170, -20, 170, 20), fp((0, 0, 0), 60, blur=8))

    if atk:
        c.rotate(8)

    tp = skia.Path()
    tp.moveTo(-150, -200); tp.cubicTo(-170, -180, -180, -140, -175, -110)
    c.drawPath(tp, ink(lw * 1.4, dark_col))
    circ(c, -175, -108, 14, dark_col, lw * .7)

    for lx in (-105, -40, 40, 105):
        rect(c, lx - 26, -140, lx + 26, -16, dark_col if lx < 0 else body_col, lw * .8, r=8)

    body = skia.Path()
    body.moveTo(-150, -120); body.lineTo(-130, -250); body.cubicTo(-60, -320, 40, -310, 120, -220)
    body.lineTo(150, -120)
    for kx in range(150, -160, -30):
        body.lineTo(kx - 15, -95); body.lineTo(kx - 30, -120)
    body.close()
    shape(c, body, body_col, lw)

    hx, hy = 110, -240
    head = skia.Path(); head.addCircle(hx, hy, 65)
    shape(c, head, body_col, lw)

    for sd in (-1, 1):
        tusk = skia.Path()
        tusk.moveTo(hx + 30, hy + 20 + sd * 15)
        tusk.cubicTo(hx + 120, hy + 70, hx + 180, hy - 40, hx + 140, hy - 110)
        tusk.cubicTo(hx + 160, hy - 30, hx + 105, hy + 50, hx + 35, hy + 10 + sd * 15)
        tusk.close()
        shape(c, tusk, '#FFFDD0', lw * .7)

    trunk = skia.Path(); trunk.moveTo(hx + 40, hy - 10)
    if atk:
        trunk.cubicTo(hx + 90, hy - 30, hx + 105, hy - 105, hx + 75, hy - 130)
        c.drawPath(trunk, ink(lw * 3.4, body_col))
        c.drawCircle(hx + 75, hy - 131, 5, fp(dark_col))
    else:
        trunk.cubicTo(hx + 80, hy + 50, hx + 60, hy + 130, hx + 100, hy + 140)
        c.drawPath(trunk, ink(lw * 3.4, body_col))
        c.drawCircle(hx + 102, hy + 142, 5, fp(dark_col))

    _expressive_eyes(c, hx + 18, hy - 18, 6, lw, brow=-2.5 if atk else 0)
    c.restore()


# ---------------------------------------------------------------- 9. Snake
def draw_snake(c, x, y, s=1.0, face=1.0, color='#4CAF50', t=0.0, pose='idle', emotion='neutral', bob=0.0, **_):
    """Detailed cobra with seamless coiled body, tapered tail, flared hood, and forked tongue. Supports pose='attack'."""
    lw = max(4.0, LW * .8 / s)
    _flip(c, x, y - bob, s, face)
    body_col = color or '#4CAF50'
    belly_col = '#EDE0A6'
    dark_col = shade(body_col, .72)
    atk = _is_attack(pose)

    c.drawOval(skia.Rect(-125, -12, 125, 14), fp((0, 0, 0), 55, blur=6))

    hx, hy = (72, -190) if atk else (72, -154)
    hw = 54 if atk else 44
    hh = 100 if atk else 84
    nx, ny = hx - 14, hy + hh  # exact junction between Part 1 (hood) and Part 2 (middle neck)

    # --- PART 3: Tail / Ground Coil (drawn behind) ---
    tail_coil = skia.Path()
    tail_coil.moveTo(-138, -24)  # sharp tail tip on left
    tail_coil.cubicTo(-110, -14, -76, -34, -10, -34)
    tail_coil.cubicTo(56, -34, 70, -14, 46, 2)
    tail_coil.cubicTo(22, 14, -56, 14, -88, 0)
    tail_coil.cubicTo(-108, -10, -124, -14, -138, -24)
    tail_coil.close()
    shape(c, tail_coil, dark_col, lw)

    # --- PART 2: Middle Neck & Body (connects at exact hood junction nx ± 12, ny) ---
    mid_body = skia.Path()
    mid_body.moveTo(nx - 12, ny - 4)
    mid_body.cubicTo(nx - 24, ny + 36, 10, -38, -12, -36)
    mid_body.cubicTo(-44, -34, -72, -26, -64, -10)
    mid_body.cubicTo(-56, 4, 4, 4, 28, -8)
    mid_body.cubicTo(48, -18, nx + 26, ny + 32, nx + 12, ny - 4)
    mid_body.close()
    shape(c, mid_body, body_col, lw)

    # Subtle spots centered inside Part 2
    for sx_, sy_ in ((-42, -14), (-16, -16), (12, -18)):
        c.drawCircle(sx_, sy_, 3.8, fp(dark_col))

    # --- PART 1: Flared Cobra Hood + Head ---
    hood = skia.Path()
    hood.moveTo(hx - 12, hy - 18)
    hood.cubicTo(hx - hw - 16, hy - 8, hx - hw * 0.85, hy + hh * 0.58, nx - 12, ny)
    hood.quadTo(nx, ny + 6, nx + 12, ny)
    hood.cubicTo(hx + hw * 0.65, hy + hh * 0.58, hx + hw * 0.60, hy - 2, hx + 14, hy - 12)
    hood.close()
    c.drawPath(hood, fp(body_col))
    hood_edge = skia.Path()
    hood_edge.moveTo(hx - 12, hy - 18)
    hood_edge.cubicTo(hx - hw - 16, hy - 8, hx - hw * 0.85, hy + hh * 0.58, nx - 12, ny)
    hood_edge.moveTo(nx + 12, ny)
    hood_edge.cubicTo(hx + hw * 0.65, hy + hh * 0.58, hx + hw * 0.60, hy - 2, hx + 14, hy - 12)
    c.drawPath(hood_edge, ink(lw, INK))

    # Inner lighter throat / hood belly tapering smoothly
    throat = skia.Path()
    throat.moveTo(hx - 8, hy - 2)
    throat.cubicTo(hx - hw * 0.52, hy + 10, hx - hw * 0.40, hy + hh * 0.58, nx - 7, ny - 2)
    throat.quadTo(nx, ny + 2, nx + 7, ny - 2)
    throat.cubicTo(hx + hw * 0.34, hy + hh * 0.58, hx + hw * 0.32, hy + 10, hx + 8, hy - 2)
    throat.close()
    shape(c, throat, belly_col, lw * .55)

    # Ventral hood ribs + dark spectacle eye-spot
    for ry in (0.22, 0.40, 0.58, 0.76):
        yy = hy + hh * ry
        half_w = (hw * 0.30) * (1.0 - 0.55 * ry)
        cx_ = lerp(hx, nx, ry)
        c.drawLine(cx_ - half_w, yy, cx_ + half_w, yy, ink(lw * .5, '#9E8D54'))
    circ(c, hx - hw * 0.50, hy + hh * 0.24, 5.5, dark_col, lw * .4)
    circ(c, hx - hw * 0.50, hy + hh * 0.24, 2.2, '#F1C40F', 0)

    # Back spots along coiled body
    for sx_, sy_ in ((-58, -32), (-24, -29), (14, -18), (-42, 4), (-8, 5)):
        c.drawCircle(sx_, sy_, 4.5, fp(dark_col))

    if atk:
        # Open striking jaws with 2 sharp fangs
        jaw = skia.Path()
        jaw.moveTo(hx - 20, hy - 14); jaw.lineTo(hx + 38, hy - 28); jaw.lineTo(hx + 18, hy); jaw.lineTo(hx + 36, hy + 24); jaw.lineTo(hx - 18, hy + 14); jaw.close()
        shape(c, jaw, '#5A1A1E', lw * .8)
        upper = skia.Path(); upper.moveTo(hx - 26, hy); upper.quadTo(hx, hy - 34, hx + 40, hy - 28); upper.lineTo(hx + 10, hy - 4); upper.close()
        shape(c, upper, body_col, lw * .85)
        lower = skia.Path(); lower.moveTo(hx - 22, hy + 4); lower.quadTo(hx + 6, hy + 30, hx + 38, hy + 24); lower.lineTo(hx + 8, hy + 6); lower.close()
        shape(c, lower, body_col, lw * .85)
        poly(c, [(hx + 28, hy - 24), (hx + 32, hy - 5), (hx + 36, hy - 25)], '#FFFFFF', lw * .35)
        poly(c, [(hx + 19, hy - 22), (hx + 23, hy - 5), (hx + 27, hy - 24)], '#FFFFFF', lw * .35)
        circ(c, hx + 4, hy - 14, 6.5, '#F1C40F', lw * .35)
        slit = skia.Path(); slit.addRRect(skia.RRect.MakeRectXY(skia.Rect(hx + 3, hy - 18, hx + 6, hy - 10), 1, 2))
        c.drawPath(slit, fp('#18161B'))
        c.drawLine(hx - 6, hy - 24, hx + 14, hy - 17, ink(lw * .85, INK))
    else:
        # Angular cobra head with brow ridge
        head = skia.Path()
        head.moveTo(hx - 28, hy + 4)
        head.cubicTo(hx - 24, hy - 24, hx + 8, hy - 26, hx + 34, hy - 10)
        head.cubicTo(hx + 38, hy + 2, hx + 28, hy + 18, hx + 4, hy + 18)
        head.quadTo(hx - 20, hy + 18, hx - 28, hy + 4)
        head.close()
        shape(c, head, body_col, lw)
        # Lighter jaw highlight + mouth line + nostril
        c.drawLine(hx - 2, hy + 6, hx + 30, hy + 3, ink(lw * .65, INK))
        c.drawCircle(hx + 26, hy - 5, 2.2, fp(INK))
        # Fierce golden slit eye + brow
        circ(c, hx + 6, hy - 7, 7, '#F1C40F', lw * .4)
        slit = skia.Path(); slit.addRRect(skia.RRect.MakeRectXY(skia.Rect(hx + 4.5, hy - 12, hx + 7.5, hy - 2), 1, 2))
        c.drawPath(slit, fp('#18161B'))
        c.drawLine(hx - 4, hy - 16, hx + 16, hy - 12, ink(lw * .75, INK))

    # Forked tongue (always flicking in attack, animated in idle)
    if atk or math.sin(t * 9.0) > -0.2:
        tongue = skia.Path(); tongue.moveTo(hx + 30, hy + 2)
        tongue.lineTo(hx + 54, hy + 2); tongue.lineTo(hx + 66, hy - 7)
        tongue.moveTo(hx + 54, hy + 2); tongue.lineTo(hx + 66, hy + 10)
        c.drawPath(tongue, ink(lw * .7, '#E53935'))
    c.restore()


# ---------------------------------------------------------------- 10. Ant
def draw_ant(c, x, y, s=1.0, face=1.0, color='#263238', t=0.0, pose='idle', emotion='neutral', bob=0.0, **_):
    """Anatomical ant. Supports pose='attack' (oversized snapping mandibles + forward tilt)."""
    lw = max(3.5, LW * .7 / s)
    _flip(c, x, y - bob, s, face)
    body_col = color or '#263238'
    atk = _is_attack(pose)

    c.drawOval(skia.Rect(-70, -8, 70, 8), fp((0, 0, 0), 50, blur=4))

    if atk:
        c.rotate(10)

    for i, lx in enumerate((-25, 0, 25)):
        ph = t * 8.0 + i
        for sd in (-1, 1):
            leg = skia.Path()
            leg.moveTo(lx, -40)
            leg.lineTo(lx + sd * 30, -65 + 6 * math.sin(ph))
            leg.lineTo(lx + sd * 45, -6)
            c.drawPath(leg, ink(lw * .8, body_col))

    oval(c, -65, -65, -15, -25, body_col, lw)
    circ(c, 0, -45, 16, body_col, lw)
    circ(c, 32, -50, 18, body_col, lw)

    if atk:
        # Oversized snapping mandibles
        for sd in (-1, 1):
            mb = skia.Path(); mb.moveTo(42, -46 + sd * 8); mb.cubicTo(62, -48 + sd * 24, 78, -46 + sd * 14, 72, -46 + sd * 3)
            c.drawPath(mb, ink(lw * 1.1, '#C8242C'))
        _expressive_eyes(c, 38, -54, 4, lw, shine=True, brow=-2)
    else:
        for sd in (-1, 1):
            mb = skia.Path(); mb.moveTo(44, -44 + sd * 6); mb.quadTo(56, -44 + sd * 10, 60, -44 + sd * 2)
            c.drawPath(mb, ink(lw * .7, body_col))
        _expressive_eyes(c, 38, -54, 4, lw, shine=True)

    ant_wag = 5 * math.sin(t * 6.0)
    for ay in (-5, 5):
        ant = skia.Path(); ant.moveTo(46, -54 + ay); ant.lineTo(60, -72 + ay + ant_wag); ant.lineTo(76, -68 + ay)
        c.drawPath(ant, ink(lw * .6, body_col))
        circ(c, 76, -68 + ay, 3, body_col, 0)
    c.restore()


# ---------------------------------------------------------------- 11. Bee
def draw_bee(c, x, y, s=1.0, face=1.0, color='#FBC02D', t=0.0, pose='idle', emotion='happy', bob=0.0, **_):
    """Cute bumblebee. Supports pose='attack' (dive-sting angle + oversized stinger + angry brow)."""
    lw = max(3.5, LW * .7 / s)
    hover = 12 * math.sin(t * 7.0)
    _flip(c, x, y - bob - hover, s, face)
    atk = _is_attack(pose)

    if atk:
        c.rotate(24)

    w_ang = 25 * math.sin(t * 30.0)
    for wx, wy in ((-10, -72), (14, -78)):
        c.save(); c.translate(wx, wy); c.rotate(w_ang)
        wing = skia.Path(); wing.addOval(skia.Rect(-22, -58, 22, 0))
        c.drawPath(wing, fp('#E0F7FA', 180))
        c.drawPath(wing, ink(lw * .5, '#90CAF9'))
        c.restore()

    body = skia.Path(); body.addOval(skia.Rect(-55, -70, 35, -15))
    shape(c, body, '#FBC02D', lw)
    c.save(); c.clipPath(body, doAntiAlias=True)
    for sx in (-32, -6, 18):
        c.drawRect(skia.Rect(sx, -75, sx + 14, -10), fp('#18161B'))
    c.restore(); c.drawPath(body, ink(lw))

    # Stinger (oversized if attacking)
    if atk:
        poly(c, [(-55, -48), (-96, -42), (-55, -36)], '#C8242C', lw * .5)
    else:
        poly(c, [(-55, -44), (-72, -42), (-55, -40)], '#18161B', lw * .4)

    circ(c, 44, -44, 24, '#18161B', lw)
    _expressive_eyes(c, 50, -48, 6, lw, pupil_col='#FFFFFF', brow=-2.5 if atk else 0)

    for dy in (0, 1):
        c.drawLine(52, -62 - dy * 4, 66 + dy * 4, -82 - dy * 2, ink(lw * .6, '#18161B'))
        circ(c, 66 + dy * 4, -84 - dy * 2, 4, '#18161B', 0)
    c.restore()


# ---------------------------------------------------------------- 12. Pigeon
def draw_pigeon(c, x, y, s=1.0, face=1.0, color='#78909C', t=0.0, pose='idle', emotion='neutral', bob=0.0, **_):
    """Plump city pigeon. Supports pose='attack' (flared wings + pecking open beak + angry brow)."""
    lw = max(3.8, LW * .75 / s)
    h_bob = 6 * math.sin(t * 5.0)
    _flip(c, x, y - bob, s, face)
    body_col = color or '#78909C'
    atk = _is_attack(pose)

    c.drawOval(skia.Rect(-60, -10, 60, 10), fp((0, 0, 0), 50, blur=5))

    if atk:
        c.rotate(12)

    for fx in (-18, 14):
        c.drawLine(fx, -28, fx, -6, ink(lw * .9, '#FF7043'))
        for td in (-8, 0, 8):
            c.drawLine(fx, -6, fx + td * 1.2, -2, ink(lw * .6, '#FF7043'))

    body = skia.Path(); body.addOval(skia.Rect(-50, -110, 40, -25))
    shape(c, body, body_col, lw)

    if atk:
        # Flared wing swept up!
        wing = skia.Path(); wing.moveTo(-25, -80); wing.cubicTo(-80, -150, -30, -175, 10, -110); wing.close()
        shape(c, wing, shade(body_col, .82), lw * .8)
    else:
        wing = skia.Path(); wing.moveTo(-36, -85); wing.cubicTo(0, -95, 20, -60, -20, -35); wing.close()
        shape(c, wing, shade(body_col, .82), lw * .8)
        c.drawLine(-28, -65, 10, -55, ink(lw * .4, shade(body_col, .7)))
        c.drawLine(-24, -52, 5, -44, ink(lw * .4, shade(body_col, .7)))

    tail = skia.Path(); tail.moveTo(-45, -60); tail.lineTo(-85, -50); tail.lineTo(-80, -35); tail.lineTo(-45, -40); tail.close()
    shape(c, tail, shade(body_col, .7), lw * .8)

    hx, hy = 32 + h_bob, -122
    neck = skia.Path(); neck.moveTo(10, -88); neck.lineTo(hx - 10, hy + 6); neck.lineTo(hx + 18, hy + 6); neck.lineTo(35, -88); neck.close()
    shape(c, neck, '#4DB6AC', lw * .6)
    circ(c, hx, hy, 22, body_col, lw)

    if atk:
        # Open pecking beak
        poly(c, [(hx + 18, hy - 6), (hx + 40, hy - 12), (hx + 18, hy)], '#FFA726', lw * .5)
        poly(c, [(hx + 18, hy), (hx + 38, hy + 12), (hx + 18, hy + 8)], '#FFA726', lw * .5)
        _expressive_eyes(c, hx + 6, hy - 6, 5, lw, iris_col='#FF5722', brow=-2.5)
    else:
        poly(c, [(hx + 18, hy - 4), (hx + 36, hy + 2), (hx + 18, hy + 6)], '#FFA726', lw * .5)
        _expressive_eyes(c, hx + 6, hy - 6, 5, lw, iris_col='#FF5722')
    c.restore()


# ---------------------------------------------------------------- 13. Eagle
def draw_eagle(c, x, y, s=1.0, face=1.0, color='#3E2723', t=0.0, pose='idle', emotion='neutral', bob=0.0, **_):
    """Fierce eagle. Supports pose='attack' (swoop dive + talons forward + open screeching beak)."""
    lw = max(4.0, LW * .8 / s)
    _flip(c, x, y - bob, s, face)
    body_col = color or '#3E2723'
    wing_col = shade(body_col, 1.2)
    atk = _is_attack(pose)

    c.drawOval(skia.Rect(-90, -14, 90, 14), fp((0, 0, 0), 60, blur=6))

    if atk:
        c.rotate(18)

    # Talons (thrust forward if attacking)
    if atk:
        for fx in (10, 48):
            c.drawLine(fx - 20, -45, fx, -10, ink(lw * 1.2, '#FBC02D'))
            for dx in (-8, 0, 8): c.drawLine(fx + dx, -10, fx + dx * 1.5 + 10, -2, ink(lw * .9, '#FBC02D'))
    else:
        for fx in (-28, 28):
            c.drawLine(fx, -35, fx, -10, ink(lw * 1.1, '#FBC02D'))
            for dx in (-8, 0, 8): c.drawLine(fx + dx, -10, fx + dx * 1.5, -2, ink(lw * .8, '#FBC02D'))

    # Spread wings (swept higher in dive if attacking)
    wy_lift = -55 if atk else 0
    for sd in (-1, 1):
        wing = skia.Path()
        wing.moveTo(sd * 45, -130)
        wing.cubicTo(sd * 120, -165 + wy_lift, sd * 200, -205 + wy_lift, sd * 270, -185 + wy_lift)
        wing.cubicTo(sd * 255, -165 + wy_lift, sd * 235, -145 + wy_lift, sd * 215, -155 + wy_lift)
        wing.cubicTo(sd * 195, -138 + wy_lift, sd * 175, -118 + wy_lift, sd * 155, -128 + wy_lift)
        wing.cubicTo(sd * 135, -110 + wy_lift, sd * 115, -95 + wy_lift, sd * 45, -80)
        wing.close()
        shape(c, wing, body_col, lw)
        c.drawLine(sd * 80, -125, sd * 190, -180 + wy_lift, ink(lw * .5, wing_col))
        c.drawLine(sd * 75, -110, sd * 160, -150 + wy_lift, ink(lw * .5, wing_col))

    body = skia.Path(); body.addRRect(skia.RRect.MakeRectXY(skia.Rect(-55, -170, 55, -30), 40, 50))
    shape(c, body, body_col, lw)

    hy = -218
    head = skia.Path()
    head.moveTo(-38, -170); head.lineTo(-42, hy)
    head.cubicTo(-22, hy - 48, 22, hy - 48, 42, hy)
    head.lineTo(38, -170); head.close()
    shape(c, head, '#FFFFFF', lw)

    if atk:
        # Screeching open beak
        beak = skia.Path(); beak.moveTo(24, hy - 12); beak.lineTo(62, hy - 6); beak.cubicTo(66, hy + 16, 44, hy + 18, 24, hy + 2); beak.close()
        shape(c, beak, '#FBC02D', lw * .8)
        lbeak = skia.Path(); lbeak.moveTo(24, hy + 6); lbeak.lineTo(54, hy + 18); lbeak.lineTo(24, hy + 18); lbeak.close()
        shape(c, lbeak, '#F9A825', lw * .7)
    else:
        beak = skia.Path(); beak.moveTo(24, hy - 8); beak.lineTo(60, hy); beak.cubicTo(66, hy + 28, 42, hy + 34, 24, hy + 14); beak.close()
        shape(c, beak, '#FBC02D', lw * .8)
        c.drawLine(26, hy, 54, hy + 4, ink(lw * .4, shade('#FBC02D', .7)))

    _expressive_eyes(c, 10, hy - 8, 7, lw, iris_col='#FDD835', brow=-5 if atk else -4)
    c.restore()


# ---------------------------------------------------------------- 14. Fish
def draw_fish(c, x, y, s=1.0, face=1.0, color='#FF7043', t=0.0, pose='idle', emotion='neutral', bob=0.0, **_):
    """Streamlined fish. Supports pose='attack' (piranha chomp with sharp teeth + angry brow)."""
    lw = max(3.8, LW * .75 / s)
    atk = _is_attack(pose)
    swish = (22 if atk else 14) * math.sin(t * (12.0 if atk else 6.0))
    _flip(c, x, y - bob, s, face)
    body_col = color or '#FF7043'
    dark_col = shade(body_col, .78)

    tail = skia.Path()
    tail.moveTo(-50, 0)
    tail.lineTo(-95, -48 + swish); tail.quadTo(-80, swish, -95, 48 + swish); tail.close()
    shape(c, tail, dark_col, lw)

    body = skia.Path(); body.addOval(skia.Rect(-60, -42, 60, 42))
    shape(c, body, body_col, lw)
    c.save(); c.clipPath(body, doAntiAlias=True)
    c.drawRect(skia.Rect(-60, 10, 60, 42), fp(shade(body_col, 1.2)))
    c.restore()

    df = skia.Path(); df.moveTo(-20, -40); df.quadTo(0, -68, 25, -38); df.close()
    shape(c, df, dark_col, lw * .7)
    vf = skia.Path(); vf.moveTo(-8, 40); vf.quadTo(10, 60, 25, 38); vf.close()
    shape(c, vf, dark_col, lw * .7)

    pf = skia.Path(); pf.moveTo(10, 8); pf.quadTo(30, 30, 10, 36); pf.close()
    shape(c, pf, dark_col, lw * .6)

    c.drawArc(skia.Rect(2, -24, 26, 24), 100, 160, False, ink(lw * .6, dark_col))

    if atk:
        # Chomp jaw with sharp piranha teeth
        jaw = skia.Path(); jaw.moveTo(32, 6); jaw.lineTo(62, -6); jaw.lineTo(60, 24); jaw.close()
        shape(c, jaw, '#5A1A1E', lw * .7)
        for tx in (42, 50, 56):
            poly(c, [(tx - 3, 2), (tx, 10), (tx + 3, 0)], '#FFFFFF', lw * .3)
            poly(c, [(tx - 3, 18), (tx, 10), (tx + 3, 20)], '#FFFFFF', lw * .3)
        _expressive_eyes(c, 34, -10, 10, lw, brow=-3.5)
    else:
        _expressive_eyes(c, 34, -8, 10, lw, iris_col=None)
        for sx, sy in ((-10, -12), (-20, 6), (0, 10), (-30, -4)):
            c.drawArc(skia.Rect(sx, sy, sx + 16, sy + 12), 200, 140, False, ink(lw * .3, dark_col))

    for i, bx in enumerate((68, 84, 104)):
        circ(c, bx, -16 - i * 18 + 4 * math.sin(t * 4.0 + i), 5 + i * 2, '#B2EBF2', lw * .4)
    c.restore()


# ---------------------------------------------------------------- 15. Jellyfish
def draw_jellyfish(c, x, y, s=1.0, face=1.0, color='#CE93D8', t=0.0, pose='idle', emotion='neutral', bob=0.0, **_):
    """Ethereal pulsing jellyfish. Supports pose='attack' (flared electric sting tentacles)."""
    lw = max(3.8, LW * .75 / s)
    pulse = 0.12 * math.sin(t * 3.5)
    _flip(c, x, y - bob, s, face)
    body_col = color or '#CE93D8'
    dark_col = shade(body_col, .8)
    atk = _is_attack(pose)

    for i, (tx, length) in enumerate([(-34, 140), (-18, 160), (0, 150), (18, 155), (34, 130)]):
        tent = skia.Path()
        tent.moveTo(tx, 0)
        ph = t * (8.0 if atk else 4.0) + i * .9
        spread = 2.0 if atk else 1.0
        tent.cubicTo(tx * spread + 22 * math.sin(ph), length * .3, tx * spread - 22 * math.cos(ph), length * .6, tx * spread + 16 * math.sin(ph * 1.2), length)
        c.drawPath(tent, ink(lw * .8, '#FFF176' if atk else dark_col))
        if atk:
            # Electric sting sparks at tips
            ex_, ey_ = tx * spread + 16 * math.sin(ph * 1.2), length
            c.drawLine(ex_ - 8, ey_ - 4, ex_ + 8, ey_ + 6, ink(lw * .7, '#00E5FF'))

    c.save(); c.scale(1 + pulse, 1 - pulse)
    dome = skia.Path()
    dome.moveTo(-58, 0)
    dome.cubicTo(-62, -95, 62, -95, 58, 0)
    for sx in range(58, -68, -20):
        dome.quadTo(sx - 10, -10, sx - 20, 0)
    dome.close()
    shape(c, dome, body_col, lw)
    c.drawOval(skia.Rect(-38, -68, 38, -18), fp('#FFFFFF', 90))
    c.drawOval(skia.Rect(-28, -58, 28, -28), fp(shade(body_col, 1.15), 120))
    if atk:
        # Angry glowing eyes on bell
        for sd, ex in ((-1, -18), (1, 18)):
            _expressive_eyes(c, ex, -32, 6, lw, pupil_col='#FFF176', brow=sd * 3)
    c.restore()
    c.restore()


# ---------------------------------------------------------------- Animal Registry
ANIMALS = {
    'cat': draw_cat,
    'dog': draw_dog,
    'fox': draw_fox,
    'wolf': draw_wolf,
    'lion': draw_lion,
    'tiger': draw_tiger,
    'elephant': draw_elephant,
    'mammoth': draw_mammoth,
    'snake': draw_snake,
    'ant': draw_ant,
    'bee': draw_bee,
    'pigeon': draw_pigeon,
    'eagle': draw_eagle,
    'fish': draw_fish,
    'jellyfish': draw_jellyfish,
}
