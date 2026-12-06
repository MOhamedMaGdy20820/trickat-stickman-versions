"""Props + icons in the ink style. draw_prop(c, name, x, y, s, t, **opts) draws centred at x,y.
A prop is about 300 px wide at s=1."""
import math, random
import skia
from .kit import *


def soft_shadow(c, x0, y0, x1, y1):
    """Cheap soft drop shadow (three stacked translucent round rects, no blur filter)."""
    for g, a in ((10, 22), (5, 26), (0, 30)):
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0 - g, y0 - g, x1 + g, y1 + g), 14 + g, 14 + g), fp((40, 28, 8), a))


def textlines(c, x0, y0, x1, n, gap=30, v='#8E8878', w=6):
    r = random.Random(int(x0 * 7 + y0))
    for i in range(n): c.drawLine(x0, y0 + i * gap, x1 - r.uniform(0, (x1 - x0) * .3), y0 + i * gap, ink(w, v))


def bills(c, x, y, rot=0, n=3):
    c.save(); c.translate(x, y); c.rotate(rot)
    for a_ in (-16, -4, 9)[:n]:
        c.save(); c.rotate(a_); rect(c, -130, -70, 130, 70, '#6FA36A', LW); rect(c, -108, -50, 108, 50, '#84B67E', LW * .5)
        circ(c, 0, 0, 26, '#6FA36A', LW * .5); label(c, "$", 0, 14, 40, '#2F5A2E', align='center', skew=0); c.restore()
    c.restore()


def sleeve(c, x0, y0, x1, y1, width, v, cuff='#F4EFE2', skin='#E6BE8E', fingers=True):
    ang = math.degrees(math.atan2(y1 - y0, x1 - x0)); L = math.hypot(x1 - x0, y1 - y0); hr = width * .5
    c.save(); c.translate(x0, y0); c.rotate(ang); circ(c, L + hr * .55, 0, hr, skin, LW)
    if fingers:
        for k in (-.42, 0, .42): c.drawLine(L + hr * 1.2, k * hr, L + hr * 1.52, k * hr * 1.1, ink(LW * .8))
    rect(c, -200, -width / 2, L, width / 2, v, LW); rect(c, L - 34, -width / 2 - 5, L + 6, width / 2 + 5, cuff, LW); c.restore()


# ---------------------------------------------------------------- documents (table items, ~800x600)
def doc_newspaper(c, o, t, ring=0.0):
    soft_shadow(c, -392, -288, 412, 312); rect(c, -400, -300, 400, 300, '#F1EAD6', LW)
    title = o.get('title', 'الجريدة اليومية'); head = o.get('text', 'خبر عاجل')
    label(c, title, 0, -222, fit_size(title, 84, 740, MARKER), INK, font=MARKER, align='center', skew=0)
    c.drawLine(-370, -196, 370, -196, ink(5)); c.drawLine(-370, -184, 370, -184, ink(2.5))
    hs = fit_size(head, 54, 720); label(c, head, 0, -118, hs, INK, align='center', skew=-0.08)
    rect(c, -360, -80, -60, 262, '#E3DAC2', LW * .6)
    poly(c, [(-340, 240), (-260, 60), (-200, 150), (-140, 20), (-80, 240)], '#B9AE90', LW * .5); circ(c, -120, -20, 24, '#D9C27A', LW * .5)
    textlines(c, -20, -62, 360, 11)
    if ring > 0:
        rg = skia.Path(); hw = text_w(head, hs) / 2; rg.addArc(skia.Rect(-hw - 40, -176, hw + 40, -92), -170, 356 * ease(ring)); c.drawPath(rg, ink(11, RED))


def doc_letter(c, o, t, ring=0.0):
    soft_shadow(c, -312, -348, 332, 372); rect(c, -320, -360, 320, 360, '#FBFAF2', LW)
    head = o.get('title', 'خطاب رسمي'); blue = o.get('ink', '#2A44A8')
    circ(c, 0, -280, 40, blue, LW * .6); c.drawCircle(0, -280, 22, fp('#FBFAF2'))
    label(c, head, 0, -196, fit_size(head, 46, 560), blue, align='center', skew=0); c.drawLine(-270, -168, 270, -168, ink(3, blue))
    if o.get('text'): r_ = is_rtl(o['text']); label(c, o['text'], 260 if r_ else -260, -110, fit_size(o['text'], 40, 520), INK, align='right' if r_ else 'left', skew=-0.06)
    textlines(c, -260, -60, 270, 8, 38)
    sg = skia.Path(); sg.moveTo(60, 300); sg.cubicTo(100, 240, 130, 330, 170, 280); sg.cubicTo(200, 250, 220, 320, 270, 290); c.drawPath(sg, ink(5, '#1B2A6A'))


def doc_contract(c, o, t, ring=0.0):
    o = dict(o); o.setdefault('title', 'عقد'); o['ink'] = INK; doc_letter(c, o, t, ring)
    c.drawLine(-260, 300, 0, 300, ink(3, INK)); label(c, "التوقيع", -10, 340, 30, '#8E8878', align='right', skew=0)


def doc_receipt(c, o, t, ring=0.0):
    soft_shadow(c, -182, -392, 202, 412)
    p = skia.Path(); p.moveTo(-190, -400); p.lineTo(190, -400)
    for i in range(12): p.lineTo(190 - (i + .5) * 31.6, 400 - (12 if i % 2 == 0 else 0))
    p.lineTo(-190, 400); p.close(); shape(c, p, '#FFFFFF', LW)
    label(c, o.get('title', 'فاتورة'), 0, -320, 52, INK, font=MARKER, align='center', skew=0)
    rows = o.get('rows', [["منتج", "$9.99"], ["منتج", "$4.50"], ["منتج", "$12.00"]])
    for i, (a, b) in enumerate(rows[:7]):
        # Arabic receipt: item on the right, price on the left
        label(c, str(a), 160, -230 + i * 62, 36, '#4A4650', align='right', skew=0); label(c, str(b), -160, -230 + i * 62, 36, '#4A4650', skew=0)
    c.drawLine(-160, 230, 160, 230, ink(3, INK, 160)); label(c, "الإجمالي", 160, 300, 46, INK, align='right', skew=0)
    label(c, o.get('text', '$26.49'), -160, 300, 50, RED, skew=0)


def doc_photo(c, o, t, ring=0.0):
    soft_shadow(c, -262, -292, 282, 332); rect(c, -270, -300, 270, 320, '#FBFAF2', LW)
    rect(c, -230, -260, 230, 200, '#8FB5D0', LW * .6)
    poly(c, [(-230, 200), (-120, 20), (-40, 120), (60, -40), (230, 200)], '#5A7A5A', LW * .5); circ(c, 140, -170, 34, '#FFE27A', LW * .5)
    if o.get('text'): label(c, o['text'], 0, 280, fit_size(o['text'], 54, 480), INK, font=FONT_HAND, align='center', skew=0)


def doc_cash(c, o, t, ring=0.0):
    bills(c, -120, -60, 8); bills(c, 120, 80, -10)
    if o.get('text'): label(c, o['text'], 0, 300, fit_size(o['text'], 90, 700), LIME, align='center', stroke=14)


def doc_phone(c, o, t, ring=0.0):
    soft_shadow(c, -182, -352, 202, 372); rect(c, -190, -360, 190, 360, '#1E1E26', LW, r=40)
    rect(c, -166, -320, 166, 320, '#EAF2FA', LW * .5, r=18); rect(c, -40, -344, 40, -332, '#3A3A46', 0, r=6)
    msgs = o.get('messages') or [o.get('text', 'رسالة جديدة')]
    for i, m in enumerate(msgs[:4]):
        y = -270 + i * 140; mine = i % 2 == 1; x0, x1 = (-140, 110) if not mine else (-110, 140)
        rect(c, x0, y, x1, y + 110, '#FFFFFF' if not mine else '#7FD07A', LW * .5, r=22)
        lines = wrap(str(m), 34, x1 - x0 - 30)
        for j, ln in enumerate(lines[:2]): r_ = is_rtl(ln); label(c, ln, x1 - 16 if r_ else x0 + 16, y + 44 + j * 40, 34, INK, align='right' if r_ else 'left', skew=0)


def doc_certificate(c, o, t, ring=0.0):
    soft_shadow(c, -372, -292, 392, 312); rect(c, -380, -300, 380, 300, '#FFF8E8', LW)
    rect(c, -340, -260, 340, 260, '#F4E8C8', LW * .6); rect(c, -318, -238, 318, 238, '#FFF8E8', LW * .4)
    label(c, o.get('title', 'شهادة'), 0, -158, fit_size(o.get('title', 'شهادة'), 86, 560, MARKER), '#8A5A22', font=MARKER, align='center', skew=0)
    c.drawLine(-240, -120, 240, -120, ink(3, '#B8862A')); label(c, o.get('text', 'إتمام المرحلة'), 0, -34, fit_size(o.get('text', 'إتمام المرحلة'), 48, 570), INK, align='center', skew=0)
    textlines(c, -246, 28, 246, 4, 36, '#B9AE90', 4); circ(c, 210, 150, 58, '#C9A25A', LW * .8); circ(c, 210, 150, 38, '#E8C070', LW * .5)
    for i in range(8):
        a = i * math.pi / 4; line(c, 210 + 26 * math.cos(a), 150 + 26 * math.sin(a), 210 + 42 * math.cos(a), 150 + 42 * math.sin(a), 4, '#8A5A22')
    if ring > 0:
        rg = skia.Path(); rg.addOval(skia.Rect(-300, -220, 300, 245)); c.drawPath(rg, ink(10, RED, 220 * ease(ring)))


def doc_exam(c, o, t, ring=0.0):
    soft_shadow(c, -312, -362, 332, 382); rect(c, -320, -370, 320, 370, '#FBFAF2', LW)
    label(c, o.get('title', 'نتيجة الامتحان'), 0, -286, fit_size(o.get('title', 'نتيجة الامتحان'), 50, 560), INK, align='center', skew=0)
    c.drawLine(-270, -248, 270, -248, ink(3)); circ(c, 0, -94, 112, o.get('color', '#EAF2FA'), LW); label(c, o.get('text', '18/20'), 0, -54, fit_size(o.get('text', '18/20'), 72, 198, MARKER), '#2E6F72', font=MARKER, align='center', skew=0)
    rows = o.get('rows', [['المادة', 'الدرجة'], ['عربي', '18'], ['رياضة', '16'], ['علوم', '17']])
    for i, (a, b) in enumerate(rows[:5]):
        y = 68 + i * 54; line(c, -260, y + 30, 260, y + 30, 2, '#D9D0BE'); label(c, str(a), 240, y, 32, '#4A4650', align='right', skew=0); label(c, str(b), -240, y, 32, '#4A4650', skew=0)
    if ring > 0:
        rg = skia.Path(); rg.addOval(skia.Rect(-152, -202, 152, 14)); c.drawPath(rg, ink(11, RED, 220 * ease(ring)))


def doc_job_ad(c, o, t, ring=0.0):
    soft_shadow(c, -362, -322, 382, 342); rect(c, -370, -330, 370, 330, '#F1EAD6', LW)
    label(c, o.get('title', 'إعلان وظيفة'), 0, -238, fit_size(o.get('title', 'إعلان وظيفة'), 82, 650, MARKER), INK, font=MARKER, align='center', skew=0)
    c.drawLine(-330, -190, 330, -190, ink(5)); rect(c, -330, -162, 330, -90, '#C8242C', LW * .6)
    label(c, o.get('text', 'مطلوب خبرة'), 0, -108, fit_size(o.get('text', 'مطلوب خبرة'), 48, 600), CREAM, align='center', skew=0)
    textlines(c, -320, -30, 320, 7, 40); rect(c, -320, 260, 320, 312, '#E3DAC2', LW * .5)
    label(c, o.get('sub', 'التقديم الأسبوع الجاي'), 0, 294, fit_size(o.get('sub', 'التقديم الأسبوع الجاي'), 34, 580), '#6E5A42', align='center', skew=0)


def doc_rejection(c, o, t, ring=0.0):
    o = dict(o); o.setdefault('title', 'خطاب رفض'); o.setdefault('text', 'نأسف، الاختيار وقع على حد تاني.'); o.setdefault('ink', '#5A5E68'); doc_letter(c, o, t, ring)
    c.drawLine(-260, 210, 260, 210, ink(2, '#B9AE90')); label(c, o.get('sub', 'إدارة التوظيف'), 250, 258, 28, '#8E8878', align='right', skew=0)


def doc_eviction(c, o, t, ring=0.0):
    soft_shadow(c, -312, -342, 332, 362); rect(c, -320, -350, 320, 350, '#FFF8E8', LW); rect(c, -320, -350, 320, -270, '#C8242C', LW)
    label(c, o.get('title', 'إنذار إخلاء'), 0, -304, fit_size(o.get('title', 'إنذار إخلاء'), 58, 560), CREAM, align='center', skew=0)
    label(c, o.get('text', 'مطلوب السداد'), 0, -188, fit_size(o.get('text', 'مطلوب السداد'), 54, 560), RED, font=MARKER, align='center', skew=0)
    textlines(c, -260, -120, 260, 7, 40); rect(c, -260, 260, 260, 306, '#E3DAC2', LW * .5)
    label(c, o.get('sub', 'آخر موعد'), 0, 290, 34, '#6E5A42', align='center', skew=0)


def doc_business_card(c, o, t, ring=0.0):
    soft_shadow(c, -362, -202, 382, 222); rect(c, -370, -210, 370, 210, o.get('color', '#26395E'), LW, r=18)
    circ(c, -270, -80, 42, '#F2C14E', LW * .8); label(c, o.get('title', 'اسمك هنا'), 40, -74, fit_size(o.get('title', 'اسمك هنا'), 58, 450, MARKER), CREAM, font=MARKER, align='center', skew=0)
    label(c, o.get('text', 'المسمى الوظيفي'), 40, 8, fit_size(o.get('text', 'المسمى الوظيفي'), 34, 480), '#E8DCC0', align='center', skew=0)
    c.drawLine(-270, 74, 270, 74, ink(2, '#E8DCC0', 130))
    label(c, o.get('sub', 'الهاتف · البريد'), 0, 128, 30, '#E8DCC0', align='center', skew=0)


def doc_prescription(c, o, t, ring=0.0):
    soft_shadow(c, -262, -342, 282, 362); rect(c, -270, -350, 270, 350, '#FFFFFF', LW)
    label(c, 'Rx', -210, -280, 108, '#2E6F72', font=MARKER, skew=0); label(c, o.get('title', 'روشتة'), 190, -258, 42, INK, align='right', skew=0)
    c.drawLine(-220, -218, 220, -218, ink(3)); label(c, o.get('text', 'الدواء'), 220, -164, 36, INK, align='right', skew=0)
    textlines(c, -220, -112, 220, 6, 42); label(c, o.get('sub', 'مرتين يوميًا'), 220, 230, 32, '#6E5A42', align='right', skew=0)
    sg = skia.Path(); sg.moveTo(-190, 292); sg.cubicTo(-120, 250, -60, 322, 10, 278); sg.cubicTo(70, 242, 120, 318, 190, 286); c.drawPath(sg, ink(4, '#2E6F72'))


DOCS = dict(newspaper=doc_newspaper, letter=doc_letter, contract=doc_contract, receipt=doc_receipt, photo=doc_photo, cash=doc_cash, phone=doc_phone,
            certificate=doc_certificate, exam=doc_exam, job_ad=doc_job_ad, rejection=doc_rejection, eviction=doc_eviction,
            business_card=doc_business_card, prescription=doc_prescription)


# ---------------------------------------------------------------- icons (centred, ~300 px)
def ic_bulb(c, t, o):
    for k, a in ((260, 20), (190, 30)): c.drawCircle(0, -40, k, fp('#FFE9A0', a))
    circ(c, 0, -40, 120, '#FFE27A', LW); rect(c, -56, 70, 56, 150, '#A0A4B0', LW, r=10)
    for y in (96, 122): c.drawLine(-56, y, 56, y, ink(LW * .6))
    w = skia.Path(); w.moveTo(-36, 70); w.lineTo(-20, -30); w.lineTo(0, 10); w.lineTo(20, -30); w.lineTo(36, 70); c.drawPath(w, ink(LW * .7, '#B8862A'))


def ic_brain(c, t, o):
    p = skia.Path()
    for (x, y, r) in ((-80, -40, 80), (0, -80, 90), (80, -40, 80), (-60, 40, 80), (60, 40, 80), (0, 10, 80)): p.addCircle(x, y, r)
    p = skia.Op(p, skia.Path(), skia.PathOp.kUnion_PathOp); shape(c, p, '#F4A0B8', LW)
    for s in ((-90, -60, -30, -10, -70, 40), (20, -110, 60, -40, 10, 20), (90, -20, 60, 30, 110, 70)):
        q = skia.Path(); q.moveTo(s[0], s[1]); q.cubicTo(s[2], s[3], s[4], s[5], s[4] + 20, s[5] + 20); c.drawPath(q, ink(LW * .7, '#B85A78'))
    line(c, 0, -160, 0, 110, LW * .7, '#B85A78')


def ic_clock(c, t, o):
    circ(c, 0, 0, 140, '#F4EFE2', LW * 1.2)
    for i in range(12): a = i * math.pi / 6; c.drawLine(118 * math.cos(a), 118 * math.sin(a), 132 * math.cos(a), 132 * math.sin(a), ink(LW * .7))
    a1 = t * 4; a2 = t * .4
    line(c, 0, 0, 100 * math.sin(a1), -100 * math.cos(a1), LW, RED); line(c, 0, 0, 64 * math.sin(a2), -64 * math.cos(a2), LW * 1.3); c.drawCircle(0, 0, 9, fp(INK))


def ic_moneybag(c, t, o):
    p = skia.Path(); p.moveTo(-50, -90); p.cubicTo(-200, -20, -170, 150, 0, 150); p.cubicTo(170, 150, 200, -20, 50, -90); p.close(); shape(c, p, '#C9A25A', LW)
    poly(c, [(-50, -90), (50, -90), (80, -150), (30, -130), (0, -160), (-30, -130), (-80, -150)], '#C9A25A', LW); rect(c, -60, -102, 60, -82, '#8A6A3A', LW * .8, r=8)
    label(c, "$", 0, 70, 150, '#5E4A20', font=MARKER, align='center', skew=0)


def ic_coins(c, t, o):
    n = int(o.get('n', 5))
    for k in range(3):
        for i in range(n - k * 2):
            x = (k - 1) * 130; y = 120 - i * 26; oval(c, x - 60, y - 22, x + 60, y + 22, '#E8B84A', LW * .8)
    c.drawCircle(-30, 20, 10, fp('#FFFFFF', 200))


def ic_house(c, t, o):
    rect(c, -140, -40, 140, 150, o.get('color', '#E8D6B0'), LW); poly(c, [(-180, -30), (0, -170), (180, -30)], '#C8242C', LW)
    rect(c, -40, 40, 40, 150, '#6A4428', LW); rect(c, 60, 0, 120, 60, '#BFE3F2', LW * .7); rect(c, -120, 0, -60, 60, '#BFE3F2', LW * .7); rect(c, 80, -150, 120, -80, '#8A4A3A', LW * .8)


def ic_trophy(c, t, o):
    p = skia.Path(); p.moveTo(-110, -140); p.lineTo(110, -140); p.cubicTo(110, 0, 50, 40, 0, 40); p.cubicTo(-50, 40, -110, 0, -110, -140); p.close(); shape(c, p, '#F2C14E', LW)
    for sx in (-1, 1):
        h = skia.Path(); h.addArc(skia.Rect(sx * 110 - 50, -130, sx * 110 + 50, -30), -90 if sx > 0 else 90, 180); c.drawPath(h, ink(LW * 1.6))
    rect(c, -20, 40, 20, 100, '#D9A53A', LW); rect(c, -80, 100, 80, 150, '#6A4428', LW, r=8); label(c, "1", 0, -40, 100, '#B8862A', font=MARKER, align='center', skew=0)


def ic_heart(c, t, o):
    b = 1 + .06 * math.sin(t * 7); c.save(); c.scale(b, b)
    p = skia.Path(); p.moveTo(0, 130); p.cubicTo(-220, -10, -130, -190, 0, -80); p.cubicTo(130, -190, 220, -10, 0, 130); p.close(); shape(c, p, o.get('color', '#E8485A'), LW)
    c.drawCircle(-80, -60, 18, fp('#FFFFFF', 200)); c.restore()


def ic_lock(c, t, o):
    sh = skia.Path(); sh.addArc(skia.Rect(-80, -190, 80, -30), 180, 180); c.drawPath(sh, ink(LW * 4)); c.drawPath(sh, ink(LW * 2.4, '#A0A4B0'))
    rect(c, -130, -110, 130, 120, '#F2C14E', LW, r=20); circ(c, 0, -10, 24, INK, 0); rect(c, -9, -10, 9, 50, INK, 0)


def ic_hourglass(c, t, o):
    rect(c, -130, -170, 130, -140, '#8E5C36', LW); rect(c, -130, 140, 130, 170, '#8E5C36', LW)
    g = skia.Path(); g.moveTo(-100, -140); g.lineTo(100, -140); g.lineTo(10, 0); g.lineTo(100, 140); g.lineTo(-100, 140); g.lineTo(-10, 0); g.close(); shape(c, g, '#E8F4FA', LW)
    k = (t * .15) % 1; poly(c, [(-100 + 90 * k, -140 + 140 * k), (100 - 90 * k, -140 + 140 * k), (10, 0), (-10, 0)], '#E8C070', 0)
    poly(c, [(-100, 140), (100, 140), (100 - 90 * (1 - k), 140 - 100 * k), (-100 + 90 * (1 - k), 140 - 100 * k)], '#E8C070', 0); c.drawLine(0, 0, 0, 140, ink(4, '#E8C070'))


def ic_warning(c, t, o):
    poly(c, [(0, -170), (190, 150), (-190, 150)], '#F2C14E', LW * 1.3); label(c, "!", 0, 120, 220, INK, font=MARKER, align='center', skew=0)


def ic_laptop(c, t, o):
    rect(c, -200, -170, 200, 80, '#2A2A34', LW, r=14); rect(c, -176, -148, 176, 58, o.get('screen', '#7FD0FF'), LW * .6)
    poly(c, [(-240, 80), (240, 80), (270, 130), (-270, 130)], '#A0A4B0', LW)
    if o.get('text'): label(c, o['text'], 0, -30, fit_size(o['text'], 70, 320), INK, align='center', skew=0)


def ic_gift(c, t, o):
    rect(c, -150, -60, 150, 150, '#C8242C', LW); rect(c, -170, -110, 170, -50, '#E04A4A', LW); rect(c, -24, -110, 24, 150, '#F2C14E', LW * .8)
    for sx in (-1, 1):
        b = skia.Path(); b.addOval(skia.Rect(sx * 10 - (90 if sx < 0 else 0), -170, sx * 10 + (0 if sx < 0 else 90), -110)); shape(c, b, '#F2C14E', LW * .8)


def ic_book(c, t, o):
    poly(c, [(-220, -120), (0, -90), (0, 150), (-220, 120)], '#F4EFE2', LW); poly(c, [(220, -120), (0, -90), (0, 150), (220, 120)], '#F4EFE2', LW)
    for i in range(5):
        c.drawLine(-190, -70 + i * 38, -30, -50 + i * 38, ink(4, '#8E8878')); c.drawLine(30, -50 + i * 38, 190, -70 + i * 38, ink(4, '#8E8878'))
    if o.get('text'): label(c, o['text'], 0, 220, fit_size(o['text'], 70, 480), CREAM, align='center', stroke=12)


def ic_phone(c, t, o): c.save(); c.scale(.5, .5); doc_phone(c, o, t); c.restore()


def ic_chart(c, t, o, up=True):
    rect(c, -200, -160, 200, 160, '#FBFAF2', LW, r=10)
    for i in range(4): c.drawLine(-170, -110 + i * 70, 170, -110 + i * 70, ink(2, '#C8C4B8'))
    pts = [(-160, 110), (-90, 60), (-30, 80), (40, -10), (100, 10), (160, -110)] if up else [(-160, -110), (-90, -40), (-30, -70), (40, 30), (100, 10), (160, 110)]
    p = skia.Path(); p.moveTo(*pts[0])
    for q in pts[1:]: p.lineTo(*q)
    c.drawPath(p, ink(LW * 1.6, '#3E9A56' if up else RED))
    arrow(c, pts[-2], pts[-1], '#3E9A56' if up else RED, 34)


def arrow(c, a, b, v, size=34):
    ang = math.atan2(b[1] - a[1], b[0] - a[0]); ca, sa = math.cos(ang), math.sin(ang)
    tip = (b[0] + ca * size * .6, b[1] + sa * size * .6)
    poly(c, [tip, (b[0] - sa * size * .7, b[1] + ca * size * .7), (b[0] + sa * size * .7, b[1] - ca * size * .7)], v, LW * .6)


def ic_calendar(c, t, o):
    rect(c, -150, -150, 150, 160, '#F7F3E8', LW); rect(c, -150, -150, 150, -70, '#C8242C', LW)
    top, big = o.get('top', 'يوم'), o.get('text', '1')
    label(c, top, 0, -94, fit_size(top, 56, 260), CREAM, align='center', skew=0); label(c, big, 0, 110, fit_size(big, 150, 260), INK, align='center', skew=0, font=MARKER)


def ic_target(c, t, o):
    for r_, v in ((170, '#E8485A'), (120, '#FFFFFF'), (70, '#E8485A'), (26, '#FFFFFF')): circ(c, 0, 0, r_, v, LW * .8)
    line(c, 0, 0, 160, -160, LW * 1.4); poly(c, [(160, -160), (200, -150), (170, -200)], '#F2C14E', LW * .7)


def ic_car(c, t, o):
    v = o.get('color', '#C8242C'); body = skia.Path(); body.moveTo(-250, 60); body.lineTo(-240, -10); body.lineTo(-120, -30); body.lineTo(-60, -110); body.lineTo(110, -110)
    body.lineTo(180, -30); body.lineTo(250, -10); body.lineTo(250, 60); body.close(); shape(c, body, v, LW)
    poly(c, [(-40, -95), (40, -95), (40, -35), (-95, -35)], '#BFE3F2', LW * .7); poly(c, [(60, -95), (100, -95), (150, -35), (60, -35)], '#BFE3F2', LW * .7)
    for x in (-150, 150): circ(c, x, 60, 50, '#2A2A34', LW); circ(c, x, 60, 20, '#A0A4B0', LW * .6)


def ic_money(c, t, o): bills(c, 0, 0, -6)


def ic_plane(c, t, o):
    v = o.get('color', '#E8EEF8'); body = skia.Path(); body.moveTo(-260, 0); body.lineTo(80, -58); body.lineTo(250, -20); body.lineTo(250, 20); body.lineTo(80, 58); body.close(); shape(c, body, v, LW)
    poly(c, [(-40, -44), (50, -180), (120, -170), (80, -48)], shade(v, .92), LW); poly(c, [(-40, 44), (50, 180), (120, 170), (80, 48)], shade(v, .84), LW)
    circ(c, 120, 0, 18, '#7FC8F8', LW * .7); poly(c, [(-260, 0), (-210, -24), (-190, 0), (-210, 24)], '#C8242C', LW * .7)


def ic_ring(c, t, o):
    circ(c, 0, 60, 90, '#F4D06A', LW * 1.2); c.drawCircle(0, 60, 58, fp('#8DB8D8'))
    p = skia.Path(); p.moveTo(0, -170); p.lineTo(96, -54); p.lineTo(0, 24); p.lineTo(-96, -54); p.close(); shape(c, p, '#BFE8FF', LW)
    poly(c, [(0, -170), (0, 24), (-96, -54)], '#8DB8D8', LW * .6); line(c, -96, -54, 96, -54, LW * .6); c.drawCircle(-16, -72, 10, fp('#FFFFFF', 220))


def ic_star(c, t, o):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; r = 190 if i % 2 == 0 else 82; pts.append((r * math.cos(a), r * math.sin(a)))
    poly(c, pts, o.get('color', '#F2C14E'), LW * 1.1); c.drawCircle(-38, -48, 11, fp('#FFFFFF', 210))


def ic_marshmallow(c, t, o):
    n = int(o.get('n', 1)); oval(c, -200, 90, 200, 160, '#F4F4F8', LW)
    for k in range(n):
        x = (k - (n - 1) / 2) * 150; rect(c, x - 70, -40, x + 70, 110, '#FFFDF6', LW, r=34); oval(c, x - 70, -66, x + 70, -14, '#FFFFFF', LW)
        c.drawLine(x - 40, 0, x - 40, 80, ink(5, '#E8E2D6'))


def ic_shopping(c, t, o):
    poly(c, [(-130, -60), (130, -60), (110, 160), (-110, 160)], o.get('color', '#E8485A'), LW)
    for sx in (-1, 1):
        h = skia.Path(); h.addArc(skia.Rect(sx * 50 - 40, -130, sx * 50 + 40, -10), 180, 180); c.drawPath(h, ink(LW * 1.2))
    label(c, o.get('text', 'خصم'), 0, 70, 70, '#FFFFFF', font=MARKER, align='center', skew=0)


def ic_envelope(c, t, o):
    rect(c, -210, -120, 210, 140, '#F7F0DF', LW); poly(c, [(-210, -120), (0, 34), (210, -120)], '#E8DCC0', LW); poly(c, [(-210, 140), (-44, -8), (44, -8), (210, 140)], '#F7F0DF', LW * .6)
    circ(c, 128, -58, 34, '#C8242C', LW * .6); c.drawCircle(128, -58, 20, fp('#F7F0DF'))


def ic_key(c, t, o):
    circ(c, -106, -12, 84, '#F2C14E', LW * 1.2); c.drawCircle(-106, -12, 44, fp('#F7E8C0'))
    rect(c, -26, -48, 230, -10, '#F2C14E', LW); rect(c, 118, 4, 156, 68, '#F2C14E', LW); rect(c, 184, 4, 226, 88, '#F2C14E', LW)
    c.drawCircle(-106, -12, 14, fp(INK))


def ic_door(c, t, o):
    rect(c, -150, -200, 150, 190, '#8A5A3A', LW); rect(c, -118, -168, 118, 160, '#A97850', LW * .6)
    for y in (-100, -20, 60): rect(c, -104, y, 104, y + 44, '#8A5A3A', LW * .4)
    circ(c, 86, 8, 15, '#F2C14E', LW * .7); rect(c, -190, 190, 190, 216, '#6E4028', LW * .7)


def ic_door_open(c, t, o):
    poly(c, [(-160, -210), (50, -160), (50, 190), (-160, 216)], '#8A5A3A', LW)
    poly(c, [(-160, -210), (-110, -184), (-110, 180), (-160, 216)], '#B9895A', LW * .6)
    poly(c, [(50, -160), (230, -210), (230, 216), (50, 190)], '#FFE9A0', LW)
    for i in range(4): line(c, 82 + i * 36, -150, 82 + i * 36, 180, 4, '#F2C14E', 120)
    circ(c, -124, 6, 13, '#F2C14E', LW * .6)


def ic_mirror(c, t, o):
    oval(c, -150, -220, 150, 210, '#F2C14E', LW * 1.2); oval(c, -122, -192, 122, 182, '#BFE3F2', LW * .6)
    p = skia.Path(); p.moveTo(-86, 100); p.lineTo(-20, -150); p.lineTo(14, -150); p.lineTo(-52, 100); p.close(); shape(c, p, '#FFFFFF', 0)
    oval(c, -60, 210, 60, 236, '#F2C14E', LW * .8)


def ic_dumbbell(c, t, o):
    rect(c, -150, -28, 150, 28, '#A0A4B0', LW); rect(c, -250, -120, -150, 120, '#2A2A34', LW, r=16)
    rect(c, 150, -120, 250, 120, '#2A2A34', LW, r=16); rect(c, -286, -72, -250, 72, '#5A5E68', LW * .8); rect(c, 250, -72, 286, 72, '#5A5E68', LW * .8)


def ic_palette(c, t, o):
    p = skia.Path(); p.addOval(skia.Rect(-240, -190, 240, 200)); circ(c, 0, 0, 200, '#E8DCC0', LW)
    c.drawCircle(-110, 76, 52, fp('#E8DCC0')); circ(c, -110, 50, 56, o.get('color', '#FFE8D0'), LW * .6)
    for x, y, v in ((-110, -80, '#C8242C'), (0, -112, '#F2C14E'), (102, -72, '#2E6F72'), (118, 24, '#8B6AA8'), (-12, 54, '#D95C7A')):
        circ(c, x, y, 28, v, LW * .6)


def ic_microphone(c, t, o):
    rect(c, -50, -210, 50, 20, '#A0A4B0', LW * 1.1, r=50); rect(c, -36, -190, 36, 0, '#E8485A', LW * .6, r=36)
    for y in (-150, -110, -70): line(c, -28, y, 28, y, 3, '#FFFFFF', 140)
    c.drawArc(skia.Rect(-110, -100, 110, 100), 0, 180, False, ink(LW * 1.2)); line(c, 0, 100, 0, 170, LW * 1.2); line(c, -70, 180, 70, 180, LW * 1.2)


def ic_camera(c, t, o):
    rect(c, -210, -90, 210, 150, '#2A2A34', LW, r=20); rect(c, -120, -130, 60, -78, '#5A5E68', LW, r=12)
    circ(c, 20, 36, 84, '#A0A4B0', LW); circ(c, 20, 36, 52, '#7FC8F8', LW * .8); circ(c, 20, 36, 20, '#26395E', 0)
    rect(c, 148, -62, 194, -20, '#F2C14E', LW * .6, r=8); circ(c, -168, -42, 10, '#E8485A', LW * .5)


def ic_oven(c, t, o):
    rect(c, -180, -190, 180, 190, '#A0A4B0', LW, r=16); rect(c, -146, -144, 146, 22, '#2A2A34', LW * .8, r=10)
    rect(c, -118, -118, 118, -4, '#4A4650', LW * .5, r=8); rect(c, -146, 48, 146, 154, '#2A2A34', LW * .8, r=10)
    for x in (-110, -44, 22, 88): circ(c, x, -162, 12, '#5A5E68', LW * .5)
    for x in (-90, 90): rect(c, x - 10, -170, x + 10, -154, '#E8DCC0', LW * .4, r=4)


def ic_baby(c, t, o):
    circ(c, 0, -40, 146, '#F1CFA8', LW * 1.1); c.drawOval(skia.Rect(-30, -88, 30, -50), fp('#8FC8EE', 120))
    for x in (-54, 54): c.drawCircle(x, -64, 11, fp(INK)); c.drawCircle(x, -64, 3, fp('#FFFFFF'))
    mouth = skia.Path(); mouth.moveTo(-18, 10); mouth.quadTo(0, 34, 18, 10); c.drawPath(mouth, ink(LW * .8))
    poly(c, [(-140, 120), (140, 120), (110, 220), (-110, 220)], '#BFE3F2', LW); circ(c, 0, 160, 34, '#F2C14E', LW * .6)


def ic_medal(c, t, o):
    poly(c, [(-58, -210), (58, -210), (26, -42), (-26, -42)], '#26395E', LW); poly(c, [(-6, -210), (6, -210), (6, -42), (-6, -42)], '#E8DCC0', 0)
    circ(c, 0, 44, 120, '#F2C14E', LW * 1.2); circ(c, 0, 44, 88, '#FFE27A', LW * .7)
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5; r = 62 if i % 2 == 0 else 28; pts.append((r * math.cos(a), 44 + r * math.sin(a)))
    poly(c, pts, '#C8242C', LW * .6)


def ic_mask(c, t, o):
    p = skia.Path(); p.moveTo(-180, -80); p.quadTo(0, -150, 180, -80); p.quadTo(140, 120, 0, 160); p.quadTo(-140, 120, -180, -80); p.close(); shape(c, p, '#BFE3F2', LW)
    for y in (-38, 2, 42): line(c, -148, y, 148, y, 4, '#8DB8D8')
    for s in (-1, 1):
        q = skia.Path(); q.addArc(skia.Rect(s * 200 - 50, -120, s * 200 + 50, 100), 90 if s > 0 else 270, 180); c.drawPath(q, ink(LW * 1.2))


def ic_chat(c, t, o):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-220, -170, 220, 120), 44, 44)); poly(c, [(-110, 120), (-150, 220), (-10, 120)], '#FFFFFF', 0); shape(c, p, '#FFFFFF', LW)
    for y in (-92, -34, 24): line(c, -160, y, 160 - (y % 40), y, 7, '#8E8878')


def ic_savings(c, t, o):
    oval(c, -230, 20, 230, 180, '#F4A0B8', LW); circ(c, 160, -8, 72, '#F4A0B8', LW); poly(c, [(-190, -28), (-160, -118), (-96, -88)], '#F4A0B8', LW * .8)
    poly(c, [(50, -62), (80, -62), (90, -20), (60, -20)], '#F4A0B8', LW * .6); rect(c, -150, 180, -90, 220, '#E88AA8', LW * .7, r=8); rect(c, 90, 180, 150, 220, '#E88AA8', LW * .7, r=8)
    line(c, -16, 54, 88, 54, 12, '#8A3A50'); circ(c, 188, -30, 9, fp(INK))
    for x in (-110, 110): c.drawCircle(x, 110, 7, fp('#FFFFFF', 150))


def ic_heartbreak(c, t, o):
    p = skia.Path(); p.moveTo(0, 170); p.cubicTo(-260, 10, -160, -220, 0, -100); p.cubicTo(160, -220, 260, 10, 0, 170); p.close(); shape(c, p, '#E8485A', LW)
    crack = skia.Path(); crack.moveTo(6, -96); crack.lineTo(-20, -30); crack.lineTo(18, 10); crack.lineTo(-8, 60); crack.lineTo(6, 166); c.drawPath(crack, ink(10, CREAM))
    c.drawCircle(-84, -62, 17, fp('#FFFFFF', 190))


def ic_climb(c, t, o):
    poly(c, [(-260, 190), (-60, -150), (40, -30), (140, -220), (280, 190)], '#8A7E6E', LW); poly(c, [(-60, -150), (-20, -80), (-80, -20), (-110, 44)], '#F4EFE2', LW * .6)
    circ(c, -12, -70, 22, '#F1CFA8', LW * .7); line(c, -12, -46, 4, 30, 8, '#26395E'); line(c, 4, 30, -36, 72, 8); line(c, 4, 30, 54, 82, 8); line(c, -6, -14, 54, -66, 7)
    line(c, 246, -220, 246, -300, 7, '#6E4028'); poly(c, [(246, -300), (330, -274), (246, -250)], '#C8242C', LW * .6)


def ic_sunset(c, t, o):
    c.drawRect(skia.Rect(-300, 20, 300, 190), fp('#4D456C')); c.drawArc(skia.Rect(-170, -120, 170, 180), 0, 180, False, fp('#FFB45A'))
    for i in range(7):
        a = math.pi + i * math.pi / 6; line(c, 210 * math.cos(a), 30 + 210 * math.sin(a), 270 * math.cos(a), 30 + 270 * math.sin(a), 7, '#F2C14E')
    line(c, -300, 20, 300, 20, 8, '#F2C14E')
    for x in (-220, -120, 20, 140, 240): line(c, x, 70, x + 70, 70, 5, '#FFB45A', 120)


def ic_sunrise(c, t, o):
    c.drawRect(skia.Rect(-300, 60, 300, 190), fp('#5E8A6E')); c.drawArc(skia.Rect(-170, -60, 170, 240), 0, 180, False, fp('#FFE27A'))
    for i in range(7):
        a = math.pi + i * math.pi / 6; line(c, 220 * math.cos(a), 60 + 220 * math.sin(a), 286 * math.cos(a), 60 + 286 * math.sin(a), 8, '#F2C14E')
    line(c, -300, 60, 300, 60, 8, '#6E5A42'); poly(c, [(-260, 190), (-150, 80), (-70, 190)], '#7FA66E', LW * .6); poly(c, [(40, 190), (160, 72), (270, 190)], '#5E8A6E', LW * .6)


def ic_stairs_up(c, t, o):
    for i in range(5):
        x0 = -240 + i * 100; y0 = 160 - i * 80; rect(c, x0, y0 - 50, x0 + 100, y0 + 60, '#C9A25A' if i % 2 == 0 else '#E8D6B0', LW); rect(c, x0, y0 - 50, x0 + 100, y0 - 24, '#8A5A3A', LW * .6)
    poly(c, [(190, 50), (250, -30), (212, -24), (230, -96), (168, -18), (208, -20)], '#2E6F72', LW * .6)


def ic_stairs_down(c, t, o):
    for i in range(5):
        x0 = -240 + i * 100; y0 = -160 + i * 80; rect(c, x0, y0 - 50, x0 + 100, y0 + 60, '#E8D6B0' if i % 2 == 0 else '#C9A25A', LW); rect(c, x0, y0 - 50, x0 + 100, y0 - 24, '#8A5A3A', LW * .6)
    poly(c, [(190, -50), (250, 30), (212, 24), (230, 96), (168, 18), (208, 20)], '#C8242C', LW * .6)


def ic_handshake(c, t, o):
    for s in (-1, 1):
        rect(c, s * 300 - (130 if s > 0 else 0), -70, s * 300 + (0 if s > 0 else 130), 80, '#26395E' if s < 0 else '#7A343A', LW)
        circ(c, s * 140, 0, 58, '#E6BE8E' if s > 0 else '#F1CFA8', LW)
    circ(c, 0, 0, 70, '#E6BE8E', LW)
    for y in (-30, 0, 30): line(c, -56, y, 56, y, 4, '#C99F70')
    line(c, -130, -6, 130, -6, 8, '#C99F70', 170)


def ic_check(c, t, o):
    circ(c, 0, 0, 180, '#5FCB72', LW * 1.2); p = skia.Path(); p.moveTo(-92, 4); p.lineTo(-24, 74); p.lineTo(102, -72); c.drawPath(p, ink(22, '#FFFFFF'))
    c.drawCircle(-58, -74, 14, fp('#FFFFFF', 200))


def ic_cross(c, t, o):
    circ(c, 0, 0, 180, '#E8485A', LW * 1.2); line(c, -76, -76, 76, 76, 24, '#FFFFFF'); line(c, 76, -76, -76, 76, 24, '#FFFFFF')


def ic_bell(c, t, o):
    p = skia.Path(); p.moveTo(-170, 70); p.cubicTo(-150, -20, -110, -160, 0, -170); p.cubicTo(110, -160, 150, -20, 170, 70); p.close(); shape(c, p, '#F2C14E', LW)
    rect(c, -200, 64, 200, 100, '#D9A53A', LW * .8, r=14); circ(c, 0, 142, 30, '#8A5A22', LW * .8); rect(c, -18, 172, 18, 210, '#D9A53A', LW * .6)
    for s in (-1, 1):
        for k in range(3): c.drawArc(skia.Rect(s * 220 - 80, -110 + k * 50, s * 220 + 80, 10 + k * 50), 120 if s < 0 else 300, 80, False, ink(7, '#F2C14E', 180))


def ic_music(c, t, o):
    b = 4 * math.sin(t * 5)
    line(c, 20, -170, 20, 120, 10, INK); line(c, 20, -170, 190, -210, 10, INK); line(c, 190, -210, 190, 80, 10, INK)
    oval(c, -50, 120, 80, 210, '#8B6AA8', LW); oval(c, 120, 80 + b, 250, 170 + b, '#8B6AA8', LW); poly(c, [(20, -170), (190, -210), (190, -178), (20, -138)], INK, 0)


def ic_calendar_x(c, t, o):
    rect(c, -160, -160, 160, 170, '#F7F3E8', LW); rect(c, -160, -160, 160, -74, '#C8242C', LW)
    for x in (-90, 0, 90): rect(c, x - 12, -190, x + 12, -136, '#5A5E68', LW * .6, r=6)
    line(c, -78, -14, 78, 112, 20, '#C8242C'); line(c, 78, -14, -78, 112, 20, '#C8242C'); label(c, o.get('text', 'فات'), 0, 148, 34, '#8E8878', align='center', skew=0)


ICONS = dict(bulb=ic_bulb, brain=ic_brain, clock=ic_clock, moneybag=ic_moneybag, coins=ic_coins, house=ic_house, trophy=ic_trophy,
             heart=ic_heart, lock=ic_lock, hourglass=ic_hourglass, warning=ic_warning, laptop=ic_laptop, gift=ic_gift, book=ic_book,
             phone=ic_phone, chart_up=lambda c, t, o: ic_chart(c, t, o, True), chart_down=lambda c, t, o: ic_chart(c, t, o, False),
             calendar=ic_calendar, target=ic_target, car=ic_car, money=ic_money, marshmallow=ic_marshmallow, shopping=ic_shopping,
             plane=ic_plane, ring=ic_ring, star=ic_star, envelope=ic_envelope, key=ic_key, door=ic_door, door_open=ic_door_open,
             mirror=ic_mirror, dumbbell=ic_dumbbell, palette=ic_palette, microphone=ic_microphone, camera=ic_camera, oven=ic_oven,
             baby=ic_baby, medal=ic_medal, mask=ic_mask, chat=ic_chat, savings=ic_savings, heartbreak=ic_heartbreak,
             climb=ic_climb, sunset=ic_sunset, sunrise=ic_sunrise, stairs_up=ic_stairs_up, stairs_down=ic_stairs_down,
             handshake=ic_handshake, check=ic_check, cross=ic_cross, bell=ic_bell, music=ic_music, calendar_x=ic_calendar_x)


def draw_prop(c, name, x, y, s, t, rot=0, **o):
    if name not in ICONS: raise ValueError(f"unknown icon '{name}'. Options: {', '.join(sorted(ICONS))}")
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawOval(skia.Rect(-170, 150, 170, 200), fp((0, 0, 0), 40, blur=12)); ICONS[name](c, t, o); c.restore()
