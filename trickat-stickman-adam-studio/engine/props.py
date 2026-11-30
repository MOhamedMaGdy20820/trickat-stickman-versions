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


def doc_video_card(c, o, t, ring=0.0):
    soft_shadow(c, -392, -292, 408, 332)
    rect(c, -400, -300, 400, 300, '#FBFAF2', LW * 1.1, r=20)
    rect(c, -368, -264, 368, 64, o.get('screen', '#29344A'), LW * .7, r=12)
    poly(c, [(-270, -170), (-270, 30), (-90, -70)], o.get('accent', '#F2C14E'), LW * .6)
    poly(c, [(-90, -70), (20, -180), (150, -30)], '#5C7B8E', LW * .5)
    circ(c, 256, -182, 38, '#F4EFE2', LW * .6); circ(c, 256, -182, 10, RED, 0)
    title = o.get('title', 'فيديو جديد')
    label(c, title, 350, 118, fit_size(title, 64, 700), INK, align='right', skew=0)
    label(c, o.get('meta', 'مسودة جاهزة'), -350, 190, 38, '#8E8878', align='left', skew=0)
    if ring > 0:
        rg = skia.Path(); hw = text_w(title, 64) / 2; rg.addArc(skia.Rect(-hw - 40, 60, hw + 40, 160), -170, 356 * ease(ring)); c.drawPath(rg, ink(11, RED))


def doc_comment_thread(c, o, t, ring=0.0):
    soft_shadow(c, -412, -312, 428, 342)
    rect(c, -420, -320, 420, 320, '#F4EFE2', LW, r=18)
    label(c, o.get('title', 'التعليقات'), 380, -252, 56, INK, align='right', skew=0)
    msgs = o.get('comments') or ['أحببتُ الفكرة', 'جرّب زاوية أخرى', 'واصل!']
    cols = ('#FFFFFF', '#DCEFE4', '#F6E6C8')
    for i, m in enumerate(msgs[:3]):
        y = -170 + i * 150; mine = i % 2 == 1; x0, x1 = (-360, 130) if not mine else (-130, 360)
        rect(c, x0, y, x1, y + 116, cols[i % len(cols)], LW * .7, r=22)
        circ(c, x0 + 44 if mine else x1 - 44, y + 58, 26, ('#3E9A56', '#C8242C', '#7FC8F8')[i % 3], LW * .5)
        lines = wrap(str(m), 36, x1 - x0 - 106)
        for j, ln in enumerate(lines[:2]):
            r_ = is_rtl(ln); tx = x1 - 84 if mine or r_ else x0 + 84
            label(c, ln, tx, y + 50 + j * 40, 36, INK, align='right' if (mine or r_) else 'left', skew=0)


def doc_file_list(c, o, t, ring=0.0):
    soft_shadow(c, -372, -352, 392, 382)
    rect(c, -380, -360, 380, 360, '#FBFAF2', LW, r=14)
    label(c, o.get('title', 'ملفات المشروع'), 330, -286, 62, INK, align='right', skew=0)
    c.drawLine(-330, -222, 330, -222, ink(3, '#C8C4B8'))
    names = o.get('files') or ['المسودة', 'الموسيقى', 'الصور', 'النسخة الأخيرة']
    for i, nm in enumerate(names[:6]):
        y = -160 + i * 82
        circ(c, -286, y + 24, 20, ('#7FC8F8', '#F2C14E', '#5FCB72', '#FF6FA0')[i % 4], LW * .5)
        rect(c, -250, y, 214, y + 52, '#F1EAD6', LW * .5, r=10)
        label(c, str(nm), 196, y + 12, fit_size(str(nm), 36, 430), '#4A4650', align='right', skew=0)
        c.drawLine(244, y + 26, 300, y + 26, ink(4, '#8E8878'))


def doc_dialog_box(c, o, t, ring=0.0):
    soft_shadow(c, -410, -220, 430, 282)
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-420, -230, 420, 230), 40, 40))
    shape(c, p, '#FFFFFF', LW * 1.2)
    tail = skia.Path(); tail.moveTo(-210, 220); tail.lineTo(-130, 220); tail.lineTo(-250, 322); tail.close(); shape(c, tail, '#FFFFFF', LW * 1.2)
    msg = o.get('text', 'هل تريد حذف المسودة؟')
    lines = wrap(str(msg), 72, 720)
    for i, ln in enumerate(lines[:3]):
        r_ = is_rtl(ln); label(c, ln, 350 if r_ else -350, -110 + i * 94, fit_size(ln, 72, 720), INK, align='right' if r_ else 'left', skew=0)
    yes, no = o.get('yes', 'حذف'), o.get('no', 'إلغاء')
    rect(c, -350, 132, -90, 208, RED, LW * .7, r=18); rect(c, 90, 132, 350, 208, '#E8E4D8', LW * .7, r=18)
    label(c, no, -220, 156, 46, CREAM, align='center', skew=0)
    label(c, yes, 220, 156, 46, INK, align='center', skew=0)


def doc_dashboard_empty(c, o, t, ring=0.0):
    soft_shadow(c, -442, -312, 458, 342)
    rect(c, -450, -320, 450, 320, o.get('screen', '#222A3A'), LW * 1.2, r=22)
    for y in (-232, -170): rect(c, -390, y, -50 + (0 if y == -232 else 90), y + 24, '#44506A', 0, r=10)
    circ(c, 300, -204, 44, '#F2C14E', 0); label(c, o.get('badge', 'جديد'), 300, -222, 28, INK, align='center', skew=0)
    c.drawCircle(0, -18, 112, fp('#2E3950', LW)); c.drawCircle(0, -18, 112, ink(LW * .8, '#7FC8F8'))
    line(c, 62, 44, 140, 122, LW * 1.4, '#7FC8F8'); c.drawCircle(-10, -30, 46, fp('#2E3950'))
    empty = o.get('text', 'لا توجد نتائج بعد')
    label(c, empty, 0, 178, fit_size(empty, 56, 720), CREAM, align='center', skew=0)
    label(c, o.get('meta', 'ابدأ بمشروع أول'), 0, 246, 34, '#A8B4CE', align='center', skew=0)


def doc_sticky_notes(c, o, t, ring=0.0):
    soft_shadow(c, -410, -320, 430, 350)
    rect(c, -420, -330, 420, 330, '#6A4428', LW * 1.1, r=12)
    notes = o.get('notes') or ['فكرة', 'زاوية', 'إيقاع', 'نهاية']
    cols = ('#F2C14E', '#7FC8F8', '#F4A0B8', '#5FCB72')
    for i, nt in enumerate(notes[:4]):
        x, y, rot = (-230 + (i % 2) * 250, -210 + (i // 2) * 240, (-5, 4, 3, -4)[i])
        c.save(); c.translate(x, y); c.rotate(rot)
        rect(c, -104, -92, 104, 92, cols[i % 4], LW * .7)
        poly(c, [(104, -92), (104, -42), (54, -92)], shade(cols[i % 4], .86), LW * .4)
        label(c, str(nt), -70, -28, fit_size(str(nt), 38, 170), INK, align='right', skew=0)
        c.restore()


def doc_review_sheet(c, o, t, ring=0.0):
    soft_shadow(c, -352, -372, 372, 402)
    rect(c, -360, -380, 360, 380, '#FBFAF2', LW, r=12)
    label(c, o.get('title', 'ورقة مراجعة'), 300, -310, 58, INK, align='right', skew=0)
    c.drawLine(-300, -252, 300, -252, ink(3, '#C8C4B8'))
    rows = o.get('rows') or ['الوضوح', 'الإيقاع', 'الصوت', 'النهاية']
    for i, rw in enumerate(rows[:5]):
        y = -190 + i * 104
        circ(c, -246, y, 30, '#E8E4D8', LW * .6)
        if i != 2:
            p = skia.Path(); p.moveTo(-266, y); p.lineTo(-254, y + 14); p.lineTo(-226, y - 16); c.drawPath(p, ink(LW * .8, '#3E9A56'))
        label(c, str(rw), 280, y - 22, fit_size(str(rw), 44, 480), '#4A4650', align='right', skew=0)
        c.drawLine(-190, y + 38, 280, y + 38, ink(2, '#C8C4B8'))


DOCS = dict(newspaper=doc_newspaper, letter=doc_letter, contract=doc_contract, receipt=doc_receipt, photo=doc_photo, cash=doc_cash,
            phone=doc_phone, video_card=doc_video_card, comment_thread=doc_comment_thread, file_list=doc_file_list,
            dialog_box=doc_dialog_box, dashboard_empty=doc_dashboard_empty, sticky_notes=doc_sticky_notes, review_sheet=doc_review_sheet)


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


def ic_trash(c, t, o):
    rect(c, -120, -130, 120, -94, '#A0A4B0', LW, r=12)
    rect(c, -34, -166, 34, -130, '#A0A4B0', LW * .8, r=8)
    p = skia.Path(); p.moveTo(-96, -90); p.lineTo(96, -90); p.lineTo(70, 150); p.quadTo(0, 176, -70, 150); p.close()
    shape(c, p, o.get('color', '#E8E4D8'), LW)
    for x in (-42, 0, 42): c.drawLine(x, -50, x - 10, 112, ink(LW * .6, '#8E8878'))
    poly(c, [(-24, -30), (24, -30), (8, 96), (-8, 96)], RED, 0)


def ic_publish_button(c, t, o):
    rect(c, -190, -92, 120, 92, o.get('color', '#3E9A56'), LW * 1.2, r=46)
    label(c, o.get('text', 'نشر'), -76, -30, 74, CREAM, align='center', skew=0)
    arrow(c, (30, 0), (170, 0), '#F2C14E', 46)


def ic_cursor(c, t, o):
    p = skia.Path(); p.moveTo(-110, -150); p.lineTo(110, 10); p.lineTo(14, 34); p.lineTo(70, 150); p.lineTo(10, 174); p.lineTo(-50, 64); p.lineTo(-130, 110); p.close()
    shape(c, p, '#FFFFFF', LW * 1.2)


def ic_thumbnail(c, t, o):
    rect(c, -190, -130, 190, 130, '#FBFAF2', LW * 1.1, r=14)
    rect(c, -166, -106, 166, 74, o.get('screen', '#29344A'), LW * .6, r=8)
    poly(c, [(-150, 60), (-150, -20), (-70, 30)], '#F2C14E', 0)
    poly(c, [(-60, 30), (20, -60), (120, 60)], '#5C7B8E', 0)
    circ(c, 106, -64, 24, '#F4EFE2', LW * .5); circ(c, 106, -64, 7, RED, 0)
    label(c, o.get('text', 'مسودة'), 0, 100, 34, '#4A4650', align='center', skew=0)


def ic_play_button(c, t, o):
    circ(c, 0, 0, 140, o.get('color', '#C8242C'), LW * 1.2)
    poly(c, [(-44, -76), (-44, 76), (84, 0)], CREAM, LW * .8)


def ic_comment(c, t, o):
    p = skia.Path(); p.addRRect(skia.RRect.MakeRectXY(skia.Rect(-180, -140, 180, 100), 36, 36)); shape(c, p, '#FFFFFF', LW * 1.1)
    tl = skia.Path(); tl.moveTo(-90, 90); tl.lineTo(-20, 90); tl.lineTo(-110, 170); tl.close(); shape(c, tl, '#FFFFFF', LW * 1.1)
    for i, x in enumerate((-110, -20, 70)): circ(c, x, -20, 18, ('#C8242C', '#F2C14E', '#3E9A56')[i], LW * .5)


def ic_eye(c, t, o):
    p = skia.Path(); p.moveTo(-190, 0); p.quadTo(0, -170, 190, 0); p.quadTo(0, 170, -190, 0); p.close(); shape(c, p, '#FBFAF2', LW * 1.2)
    circ(c, 0, 0, 72, '#7FC8F8', LW * .9); circ(c, 0, 0, 32, INK, 0); c.drawCircle(-22, -24, 12, fp('#FFFFFF', 220))


def ic_palette(c, t, o):
    p = skia.Path(); p.moveTo(-170, 20); p.cubicTo(-170, -150, 170, -150, 170, 20); p.cubicTo(170, 120, 60, 150, 20, 70); p.cubicTo(0, 30, -70, 40, -90, 100); p.cubicTo(-140, 120, -170, 80, -170, 20); p.close()
    shape(c, p, '#E8D9BC', LW * 1.1)
    for k, v in enumerate(('#C8242C', '#F2C14E', '#3E9A56', '#7FC8F8')): c.drawCircle(-96 + k * 64, -32, 22, fp(v))
    circ(c, 78, 34, 26, '#B9A98E', LW * .6)


def ic_brush(c, t, o):
    c.save(); c.rotate(-40)
    rect(c, -26, -160, 26, 66, '#8E5C36', LW * .9, r=10)
    rect(c, -34, 60, 34, 104, '#A0A4B0', LW * .7, r=6)
    poly(c, [(-34, 100), (34, 100), (20, 170), (-20, 170)], o.get('color', '#C8242C'), LW * .8)
    c.restore()


def ic_stylus(c, t, o):
    c.save(); c.rotate(-38)
    rect(c, -24, -170, 24, 90, '#2C2E3C', LW * .9, r=10)
    poly(c, [(-24, 86), (24, 86), (0, 176)], '#F2C14E', LW * .7)
    c.drawLine(-24, -100, 24, -100, ink(LW * .6, '#A0A4B0'))
    c.restore()


def ic_camera(c, t, o):
    rect(c, -180, -100, 180, 120, o.get('color', '#4C5F80'), LW * 1.1, r=18)
    poly(c, [(-150, -100), (-110, -160), (-20, -160), (10, -100)], o.get('color', '#4C5F80'), LW * .8)
    circ(c, 0, 10, 78, '#FBFAF2', LW * 1.1); circ(c, 0, 10, 46, '#7FC8F8', LW * .7); circ(c, 0, 10, 18, INK, 0)
    circ(c, 124, -52, 18, '#F2C14E', LW * .6)


def ic_clapperboard(c, t, o):
    rect(c, -180, -70, 180, 140, '#2A2A34', LW * 1.1, r=10)
    rect(c, -180, -140, 180, -70, '#FBFAF2', LW * 1.1)
    for x in (-140, -60, 20, 100): poly(c, [(x, -136), (x + 38, -136), (x - 22, -74), (x - 60, -74)], INK, 0)
    c.drawLine(-180, -70, 180, -70, ink(LW * 1.1))
    for x in (-100, 40): line(c, x, 40, x + 60, -30, LW * .7, '#7FC8F8')


def ic_music_note(c, t, o):
    p = skia.Path(); p.moveTo(-90, 110); p.lineTo(-90, -90); p.lineTo(110, -140); p.lineTo(110, 60); p.close(); shape(c, p, o.get('color', '#7FC8F8'), LW * .9)
    oval(c, -150, 70, -50, 150, o.get('color', '#7FC8F8'), LW * .8)
    oval(c, 50, 20, 150, 100, o.get('color', '#7FC8F8'), LW * .8)
    line(c, -90, -90, 110, -140, LW * 1.4, '#2C2E3C')


def ic_ruler(c, t, o):
    c.save(); c.rotate(-18)
    rect(c, -190, -54, 190, 54, '#F2C14E', LW * 1.1, r=8)
    for i in range(-4, 5): c.drawLine(i * 40, -54, i * 40, -10 if i % 2 else 8, ink(LW * .6))
    c.restore()


def ic_ball(c, t, o):
    circ(c, 0, 0, 150, '#FBFAF2', LW * 1.2)
    poly(c, [(0, -62), (58, -20), (38, 52), (-38, 52), (-58, -20)], '#2A2A34', LW * .5)
    for a in (-90, 30, 150):
        r_ = math.radians(a); x, y = 116 * math.cos(r_), 116 * math.sin(r_)
        poly(c, [(x, y), (x - 30 * math.cos(r_ + .6), y - 30 * math.sin(r_ + .6)), (x - 30 * math.cos(r_ - .6), y - 30 * math.sin(r_ - .6))], '#2A2A34', LW * .4)


def ic_ladder(c, t, o):
    line(c, -100, -170, -60, 170, LW * 1.8, '#8E5C36'); line(c, 100, -170, 60, 170, LW * 1.8, '#8E5C36')
    for i, y in enumerate((-120, -50, 20, 90)):
        k = 1 - (y + 170) * .12; c.drawLine(-100 + (1 - k) * 40, y, 100 - (1 - k) * 40, y, ink(LW * 1.2, '#8E5C36'))


def ic_mirror(c, t, o):
    oval(c, -130, -170, 130, 170, '#E8D9BC', LW * 1.1)
    oval(c, -104, -144, 104, 144, '#DCEEF8', LW * .6)
    p = skia.Path(); p.moveTo(-70, -110); p.lineTo(-20, -110); p.lineTo(-90, 100); p.lineTo(-110, 60); p.close(); c.drawPath(p, fp('#FFFFFF', 170))
    rect(c, -34, 170, 34, 200, '#8E5C36', LW * .8, r=8)


def ic_mask(c, t, o):
    p = skia.Path(); p.moveTo(-160, -120); p.quadTo(0, -190, 160, -120); p.lineTo(130, 90); p.quadTo(0, 180, -130, 90); p.close()
    shape(c, p, o.get('color', '#6A6A78'), LW * 1.2)
    for sx in (-1, 1): oval(c, sx * 66 - 40, -50, sx * 66 + 40, 20, '#F4EFE2', LW * .6)
    line(c, -50, 90, 50, 90, LW * .7, '#F4EFE2')


def ic_shield(c, t, o):
    p = skia.Path(); p.moveTo(0, -180); p.lineTo(150, -110); p.lineTo(130, 60); p.quadTo(0, 190, -130, 60); p.lineTo(-150, -110); p.close()
    shape(c, p, o.get('color', '#4C5F80'), LW * 1.2)
    q = skia.Path(); q.moveTo(-66, -10); q.lineTo(-16, 52); q.lineTo(80, -66); c.drawPath(q, ink(LW * 1.8, CREAM))


def ic_megaphone(c, t, o):
    poly(c, [(-170, -70), (-30, -110), (-30, 70), (-170, 30)], o.get('color', '#F2C14E'), LW * 1.1)
    rect(c, -200, -40, -160, 0, '#2A2A34', LW * .7, r=8)
    for r_ in (60, 110, 160):
        a = skia.Path(); a.addArc(skia.Rect(-10 - r_, -70 - r_, -10 + r_, 70 + r_), -58, 116); c.drawPath(a, ink(LW * .7, '#7FC8F8'))
    rect(c, -80, 66, -20, 160, '#8E5C36', LW * .8, r=10)


def ic_seedling(c, t, o):
    oval(c, -170, 100, 170, 170, '#8E5C36', LW * .8)
    line(c, 0, 120, 0, -70, LW * 1.6, '#3E9A56')
    for sx in (-1, 1):
        p = skia.Path(); p.moveTo(0, -40); p.quadTo(sx * 110, -150, sx * 150, -40); p.quadTo(sx * 80, -10, 0, -40); p.close(); shape(c, p, '#5FCB72', LW * .8)


def ic_sticky_note(c, t, o):
    rect(c, -130, -140, 130, 140, o.get('color', '#F2C14E'), LW * 1.1)
    poly(c, [(130, -140), (130, -70), (60, -140)], shade(o.get('color', '#F2C14E'), .86), LW * .5)
    for i, y in enumerate((-70, -20, 30)): c.drawLine(-90, y, 60 - i * 24, y, ink(LW * .6, '#8E8878'))


def ic_eraser(c, t, o):
    c.save(); c.rotate(-24)
    poly(c, [(-160, 40), (-20, -100), (160, 60), (20, 200)], '#FF6FA0', LW * 1.1)
    poly(c, [(-160, 40), (-20, -100), (46, -34), (-94, 106)], '#F2C14E', LW * .8)
    c.restore()


def ic_checkmark_big(c, t, o):
    p = skia.Path(); p.moveTo(-130, 0); p.lineTo(-30, 110); p.lineTo(150, -120); c.drawPath(p, ink(LW * 3.4, o.get('color', '#3E9A56')))


def ic_sparkle(c, t, o):
    p = skia.Path(); p.moveTo(0, -170); p.lineTo(38, -38); p.lineTo(170, 0); p.lineTo(38, 38); p.lineTo(0, 170); p.lineTo(-38, 38); p.lineTo(-170, 0); p.lineTo(-38, -38); p.close()
    shape(c, p, o.get('color', '#F2C14E'), LW * .9)
    for x, y, r_ in ((-140, -130, 28), (140, -120, 22), (130, 130, 26)):
        q = skia.Path(); q.moveTo(x, y - r_); q.lineTo(x + r_ * .3, y - r_ * .3); q.lineTo(x + r_, y); q.lineTo(x + r_ * .3, y + r_ * .3); q.lineTo(x, y + r_); q.lineTo(x - r_ * .3, y + r_ * .3); q.lineTo(x - r_, y); q.lineTo(x - r_ * .3, y - r_ * .3); q.close(); c.drawPath(q, fp(CREAM))


ICONS = dict(bulb=ic_bulb, brain=ic_brain, clock=ic_clock, moneybag=ic_moneybag, coins=ic_coins, house=ic_house, trophy=ic_trophy,
             heart=ic_heart, lock=ic_lock, hourglass=ic_hourglass, warning=ic_warning, laptop=ic_laptop, gift=ic_gift, book=ic_book,
             phone=ic_phone, chart_up=lambda c, t, o: ic_chart(c, t, o, True), chart_down=lambda c, t, o: ic_chart(c, t, o, False),
             calendar=ic_calendar, target=ic_target, car=ic_car, money=ic_money, marshmallow=ic_marshmallow, shopping=ic_shopping,
             trash=ic_trash, publish_button=ic_publish_button, cursor=ic_cursor, thumbnail=ic_thumbnail, play_button=ic_play_button,
             comment=ic_comment, eye=ic_eye, palette=ic_palette, brush=ic_brush, stylus=ic_stylus, camera=ic_camera,
             clapperboard=ic_clapperboard, music_note=ic_music_note, ruler=ic_ruler, ball=ic_ball, ladder=ic_ladder, mirror=ic_mirror,
             mask=ic_mask, shield=ic_shield, megaphone=ic_megaphone, seedling=ic_seedling, sticky_note=ic_sticky_note,
             eraser=ic_eraser, checkmark_big=ic_checkmark_big, sparkle=ic_sparkle)


def draw_prop(c, name, x, y, s, t, rot=0, **o):
    if name not in ICONS: raise ValueError(f"unknown icon '{name}'. Options: {', '.join(sorted(ICONS))}")
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawOval(skia.Rect(-170, 150, 170, 200), fp((0, 0, 0), 40, blur=12)); ICONS[name](c, t, o); c.restore()
