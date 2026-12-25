import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 37.9, 34.57
R = random.Random(12)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
def smooth(x): x = clamp(x); return x*x*(3 - 2*x)
def mixc(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(rgb(a), rgb(b)))
LIME, PINKG, CYAN, AMBER = '#6dff5c', '#ff4fd8', '#3fd0ff', '#ffb43a'
H2O2, OUTER = '#bfe6ff', '#e9f2a8'

# ---------- sfondo: notte di festa, luci colorate sfocate
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.LinearGradient(0, 0, 0, H)
for st, col in ((0, '#080b22'), (0.55, '#12112e'), (1, '#1d0f33')): g.add_color_stop_rgb(st, *rgb(col))
b.set_source(g); b.paint()
for _ in range(24):
    x, y, r = R.uniform(0, W), R.uniform(0, H), R.uniform(30, 120)
    gg = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(R.choice((LIME, PINKG, CYAN, AMBER)))
    a = R.uniform(0.04, 0.11)
    gg.add_color_stop_rgba(0, *k, a); gg.add_color_stop_rgba(0.7, *k, a*0.55); gg.add_color_stop_rgba(1, *k, 0)
    b.set_source(gg); b.arc(x, y, r, 0, 2*math.pi); b.fill()
TWINK = [(R.uniform(0, W), R.uniform(0, H), R.uniform(0, 6), R.uniform(1.5, 3.2)) for _ in range(40)]
def twinkle(c, t):
    for x, y, ph, r in TWINK:
        a = 0.5 + 0.5*math.sin(t*2.0 + ph)
        c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(0.85, 0.95, 1, 0.45*a); c.fill()

def glow(c, x, y, r, col, a):
    if a <= 0.01: return
    g = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(col)
    g.add_color_stop_rgba(0, *k, 0.6*a); g.add_color_stop_rgba(0.4, *k, 0.22*a); g.add_color_stop_rgba(1, *k, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2*math.pi); c.fill()
def fillstroke(c, col, lw=7, a=1):
    c.set_source_rgba(*hexc(col, a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(lw); c.stroke()
def xmark(c, x, y, a, s=1.0):
    for cc, w in ((INK, 26), (RED, 14)):
        c.set_source_rgba(*hexc(cc, a)); c.set_line_width(w*s); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x - 40*s, y - 36*s); c.line_to(x + 40*s, y + 36*s); c.move_to(x + 40*s, y - 36*s); c.line_to(x - 40*s, y + 36*s); c.stroke()
def star(c, x, y, r, rot, col=YELLOW, a=1):
    c.save(); c.translate(x, y); c.rotate(rot); c.new_path()
    for q in range(10):
        rr = r if q % 2 == 0 else r*0.4; an = q*math.pi/5 - math.pi/2; c.line_to(rr*math.cos(an), rr*math.sin(an))
    c.close_path(); fillstroke(c, col, 5, a); c.restore()
def hexa(c, x, y, r, col, fill_a, a=1, rot=0):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.rotate(rot); c.new_path()
    for q in range(6):
        an = q*math.pi/3; c.line_to(r*math.cos(an), r*math.sin(an))
    c.close_path()
    c.set_source_rgba(*rgb(col), fill_a*a); c.fill_preserve()
    c.set_source_rgba(*hexc(INK, a)); c.set_line_width(13); c.stroke_preserve()
    c.set_source_rgba(*rgb(col), a); c.set_line_width(6); c.stroke()
    c.restore()

# ---------- il bastoncino luminoso (si può piegare: arco di cerchio)
def center_pts(cx, cy, L, bend, n=60):
    k = bend*1.5/(L/2)
    pts = []
    for i in range(n + 1):
        u = -L/2 + L*i/n
        if abs(k) < 1e-5: x, y = 0.0, u
        else: x, y = (1 - math.cos(k*u))/k, math.sin(k*u)/k
        pts.append((x, y, u))
    xm = max(p[0] for p in pts)/2
    return [(cx + x - xm, cy + y, u) for x, y, u in pts]
def poly(c, pts, u0, u1):
    c.new_path(); first = True
    for x, y, u in pts:
        if u0 - 1e-6 <= u <= u1 + 1e-6:
            if first: c.move_to(x, y); first = False
            else: c.line_to(x, y)
def stroke_poly(c, pts, u0, u1, w, col, a):
    poly(c, pts, u0, u1)
    c.set_source_rgba(*col, a) if len(col) == 3 else c.set_source_rgba(*col)
    c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
SHARD = [(R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(0, 6)) for _ in range(5)]
def stick(c, t, cx, cy, L, w, bend=0.0, xray=0.0, lit=0.0, col=LIME, broken=0.0, mixk=0.0, a=1.0, dim=1.0):
    """xray: 0 = vedi solo il liquido, 1 = vedi la fiala dentro; lit: 0 spento, 1 acceso."""
    if a <= 0.01: return
    pts = center_pts(cx, cy, L, bend)
    c.push_group()
    U = L/2 - w/2
    # alone della luce
    if lit > 0.01:
        for k, al in ((3.6, 0.05), (2.6, 0.08), (1.8, 0.12)):
            stroke_poly(c, pts, -U, U, w*k, rgb(col), al*lit*dim)
    # tubo di plastica
    stroke_poly(c, pts, -U, U, w + 16, rgb(INK), 1)
    stroke_poly(c, pts, -U, U, w, mixc('#3a4660', '#ffffff', 0.25), 1)
    # liquido esterno: da pallido (spento) al colore acceso
    k = clamp(max(mixk, lit))
    base = mixc(OUTER, col, k)
    stroke_poly(c, pts, -U + 6, U - 6, w - 18, base, 0.92)
    if lit > 0.01:
        stroke_poly(c, pts, -U + 6, U - 6, (w - 18)*0.55, mixc(col, '#ffffff', 0.55), 0.8*lit*dim)
    # fiala di vetro (visibile ai raggi X)
    va = xray*(1 - 0.85*clamp(lit))
    if va > 0.01:
        V = L*0.30; vw = w*0.38
        if broken < 0.01:
            stroke_poly(c, pts, -V, V, vw + 10, (1, 1, 1), 0.9*va)
            stroke_poly(c, pts, -V, V, vw, rgb(H2O2), va)
            stroke_poly(c, pts, -V*0.85, V*0.2, vw*0.22, (1, 1, 1), 0.7*va)
        else:
            nseg = 5; gap = 14*broken
            for i in range(nseg):
                u0 = -V + 2*V*i/nseg + gap; u1 = -V + 2*V*(i + 1)/nseg - gap
                dx, dy, ph = SHARD[i]
                c.save(); c.translate(dx*10*broken, dy*6*broken)
                stroke_poly(c, pts, u0, u1, vw + 10, (1, 1, 1), 0.9*va)
                stroke_poly(c, pts, u0, u1, vw, mixc(H2O2, col, mixk), va*(1 - 0.6*mixk))
                c.restore()
    # riflesso sulla plastica
    c.save(); c.translate(-w*0.28, 0); stroke_poly(c, pts, -U*0.8, U*0.6, 8, (1, 1, 1), 0.35); c.restore()
    c.pop_group_to_source(); c.paint_with_alpha(a)
    return pts

# ---------- particelle del mescolamento
SWIRL = [(R.uniform(-1, 1), R.uniform(-0.35, 0.35), R.uniform(0, 6), R.uniform(5, 10)) for _ in range(70)]
def swirl(c, t, cx, cy, L, w, k, col=LIME):
    if k <= 0.01: return
    for u, v, ph, r in SWIRL:
        y = cy + v*L + 0.25*L*u*k + 12*math.sin(t*5 + ph)
        x = cx + (w*0.32)*math.sin(t*3 + ph + u*4)*k
        if abs(y - cy) > L/2 - w/2: continue
        c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(*mixc(H2O2, col, smooth(k)), 0.85*(1 - seg(k, 0.8, 1))); c.fill()

# ---------- scena 1: intro (piego, crac, si accende)
def s_intro(c, t):
    bend = 0.55*eio(seg(t, 0.25, 2.3))*(1 - eio(seg(t, 2.9, 3.6)))
    lit = eout(seg(t, 3.1, 4.1))
    shake = 7*math.sin(t*40)*fade(t, 2.32, 2.6, 0.05)
    stick(c, t, 540 + shake, 900, 820, 120, bend, 0, lit)
    # scintille del "crac"
    ca = fade(t, 2.32, 2.9, 0.05)
    if ca > 0.01:
        for i in range(8):
            an = i*math.pi/4 + 0.3; rr = 60 + 140*seg(t, 2.32, 2.9)
            c.move_to(540 + 30*math.cos(an) - 70, 900 + 30*math.sin(an)); c.line_to(540 + rr*math.cos(an) - 70, 900 + rr*math.sin(an))
        c.set_source_rgba(*hexc(YELLOW, ca)); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        s = eback(seg(t, 2.32, 2.55)); c.save(); c.translate(820, 760); c.rotate(-0.15); c.scale(s, s)
        text(c, "CRAC!", 0, 0, 110, fill=YELLOW, sw=22, alpha=ca); c.restore()
    if lit > 0.01:
        for i, (dx, dy, r) in enumerate(((-230, -260, 30), (220, -140, 24), (-200, 220, 20), (230, 300, 26))):
            s = eback(seg(t, 3.4 + i*0.1, 3.7 + i*0.1))*(1 - seg(t, 5.6, 6.0))
            if s > 0.01: star(c, 540 + dx, 900 + dy + 8*math.sin(t*3 + i), r*s, t + i, col=LIME)
    q = fade(t, 4.28, 9.1, 0.2)
    if q > 0.01:
        s = eback(seg(t, 4.28, 4.58))*(1 + 0.06*math.sin(t*7))
        c.save(); c.translate(850, 700); c.scale(s, s); text(c, "?", 0, 0, 200, fill=YELLOW, sw=22, alpha=q); c.restore()

# ---------- scena 2: dentro il tubo → piego → si rompe → si mescola → reazione
MOL = [(-120, -110), (110, -120), (-130, 110), (120, 100)]
SPARK = [(R.uniform(-1, 1), R.uniform(-1, 1)) for _ in range(4)]
def s_inside(c, t):
    bend = 0.5*eio(seg(t, 15.9, 17.3))*(1 - eio(seg(t, 17.7, 18.4)))
    broken = eout(seg(t, 17.36, 17.7))
    mixk = smooth(seg(t, 17.8, 19.6))
    lit = eout(seg(t, 23.1, 23.9))
    slide = eio(seg(t, 19.56, 20.1))
    cx = lerp(540, 250, slide)
    shake = 8*math.sin(t*40)*fade(t, 17.36, 17.6, 0.05)
    stick(c, t, cx + shake, 900, 860, 150, bend, 1, lit, broken=broken, mixk=mixk)
    swirl(c, t, cx, 900, 860, 150, seg(t, 17.8, 19.6)*(1 - seg(t, 19.4, 19.9)))
    # schegge che volano
    if 17.36 < t < 18.3:
        k = seg(t, 17.36, 18.3)
        for i in range(6):
            an = i*1.05 + 0.4; x = cx + 40*math.cos(an)*(1 + 3*k); y = 900 + 120*math.sin(an)*(1 + 1.5*k)
            c.save(); c.translate(x, y); c.rotate(t*8 + i); c.move_to(-10, -6); c.line_to(12, 0); c.line_to(-6, 9); c.close_path()
            c.set_source_rgba(1, 1, 1, 0.9*(1 - k)); c.fill(); c.restore()
    # cartellini delle parti
    def tag(s_, x, y, tx, ty, t0, t1, colr, fg=INK):
        a = fade(t, t0, t1, 0.2)
        if a <= 0.01: return
        arrow(c, x, y + (50 if ty > y else -50), tx, ty, colr, w=12, alpha=a, head=30)
        pill(c, s_, x, y, 42, colr, fg=fg, alpha=a, scale=eback(seg(t, t0, t0 + 0.3)))
    tag("VETRO", 840, 640, 590, 760, 10.4, 15.6, WHITE)
    tag("ACQUA OSSIGENATA", 760, 1120, 580, 960, 11.84, 15.6, CYAN)
    a = fade(t, 13.24, 15.6, 0.2)
    if a > 0.01:
        arrow(c, 260, 1215, 470, 1190, YELLOW, w=12, alpha=a, head=30)
        arrow(c, 260, 1215, 470, 600, YELLOW, w=12, alpha=a*seg(t, 13.5, 13.7), head=30)
        pill(c, "LIQUIDO", 210, 1260, 42, YELLOW, fg=INK, alpha=a, scale=eback(seg(t, 13.24, 13.54)))
        pc = fade(t, 14.88, 15.6, 0.2)
        if pc > 0.01: pill(c, "+ COLORANTE", 230, 1340, 38, LIME, fg=INK, alpha=pc, scale=eback(seg(t, 14.88, 15.18)))
    # vetro che si illumina quando viene nominato
    ga = fade(t, 10.4, 11.5, 0.2)
    if ga > 0.01: glow(c, 540, 900, 330, '#ffffff', 0.35*ga*(0.8 + 0.2*math.sin(t*8)))
    # frecce della piegatura
    pa = fade(t, 15.9, 17.3, 0.15)
    if pa > 0.01:
        for sgn in (-1, 1): arrow(c, 760, 900 + sgn*430, 700, 900 + sgn*330 + 10*math.sin(t*10), ORANGE, w=16, alpha=pa, head=36)
    # lente d'ingrandimento sulla reazione
    la = seg(t, 19.8, 20.15)*(1 - seg(t, 24.2, 24.45))
    if la > 0.01:
        LX, LY, LR = 720, 900, 300
        s = eback(seg(t, 19.8, 20.15))
        c.save(); c.translate(LX, LY); c.scale(s, s)
        c.push_group()
        c.arc(0, 0, LR, 0, 2*math.pi); c.set_source_rgba(*mixc('#0b1a12', LIME, 0.06 + 0.12*lit), 1); c.fill()
        c.save(); c.arc(0, 0, LR - 4, 0, 2*math.pi); c.clip()
        # le "scintille" di energia della reazione
        for i, (mx, my) in enumerate(MOL):
            sx, sy = 0.25*mx + 30*SPARK[i][0], 0.25*my + 30*SPARK[i][1]
            k1 = seg(t, 20.3 + i*0.15, 21.2 + i*0.15)
            go = eio(seg(t, 21.5 + i*0.12, 22.3 + i*0.12))
            bx, by = lerp(sx, mx, go), lerp(sy, my, go)
            ea = k1*(1 - seg(t, 22.3 + i*0.12, 22.5 + i*0.12))
            if ea > 0.01:
                glow(c, bx, by, 70, ORANGE, ea)
                c.save(); c.translate(bx, by); c.rotate(t*3 + i); c.new_path()
                for q in range(6):
                    rr = 34 if q % 2 == 0 else 14; an = q*math.pi/3; c.line_to(rr*math.cos(an), rr*math.sin(an))
                c.close_path(); fillstroke(c, ORANGE, 4, ea); c.restore()
            # molecola di colorante: si carica e poi emette luce
            ex = seg(t, 22.3 + i*0.12, 22.6 + i*0.12)
            emit = seg(t, 23.04 + i*0.1, 24.3)
            hexa(c, mx, my, 46 + 6*ex*math.sin(t*14 + i), LIME, 0.15 + 0.75*ex, 1, 0.2*i + 0.3*t)
            if emit > 0:
                glow(c, mx, my, 120, LIME, 0.9*seg(emit, 0, 0.15))
                for j in range(6):
                    an = j*math.pi/3 + i*0.5
                    ph = (emit*2.0 + j*0.17) % 1
                    d0 = 52 + 100*ph
                    c.new_path()
                    for q in range(17):
                        d = d0 + q*4; o = 9*math.sin(q*0.9 - t*18)
                        c.line_to(mx + d*math.cos(an) - o*math.sin(an), my + d*math.sin(an) + o*math.cos(an))
                    c.set_source_rgba(*mixc(LIME, '#ffffff', 0.45), 0.95*(1 - ph**2)); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.restore()
        c.pop_group_to_source(); c.paint()
        for cc, lw in ((INK, 26), ('#dfe6f2', 14)):
            c.arc(0, 0, LR, 0, 2*math.pi); c.set_source_rgba(*hexc(cc)); c.set_line_width(lw); c.stroke()
        c.restore()
        # collegamento lente → bastoncino
        c.move_to(cx + 80, 900 - 60); c.line_to(LX - LR*s + 10, LY - 90*s); c.move_to(cx + 80, 900 + 60); c.line_to(LX - LR*s + 10, LY + 90*s)
        c.set_source_rgba(1, 1, 1, 0.35*la); c.set_line_width(5); c.stroke()

# ---------- scena 3: tanti colori
COLS = [LIME, PINKG, CYAN, AMBER]
def s_colors(c, t):
    for i, col in enumerate(COLS):
        x = 180 + i*240; s = eback(seg(t, 24.5 + i*0.12, 24.85 + i*0.12))
        if s <= 0.01: continue
        c.save(); c.translate(x, 960); c.scale(s, s)
        stick(c, t, 0, 0, 640, 100, 0, 0, 1, col=col)
        c.restore()
        hs = eback(seg(t, 25.4 + i*0.12, 25.75 + i*0.12))
        if hs > 0.01:
            c.save(); c.translate(x, 540); c.scale(hs, hs); hexa(c, 0, 0, 52, col, 0.9, 1, 0.3*t + i); c.restore()

# ---------- scena 4: freezer
FLAKE = [(R.uniform(0, W), R.uniform(0, H), R.uniform(30, 80), R.uniform(0, 6), R.uniform(10, 20)) for _ in range(28)]
def flake(c, x, y, r, rot, a):
    c.save(); c.translate(x, y); c.rotate(rot)
    for q in range(3):
        c.rotate(math.pi/3); c.move_to(-r, 0); c.line_to(r, 0)
    c.set_source_rgba(0.85, 0.95, 1, a); c.set_line_width(4); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.restore()
def bar(c, x, y, wmax, k, col, a):
    rrect(c, x, y, wmax, 70, 35); c.set_source_rgba(0, 0, 0, 0.35*a); c.fill_preserve()
    c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
    if k > 0.02:
        rrect(c, x + 8, y + 8, (wmax - 16)*k, 54, 27); c.set_source_rgba(*hexc(col, a)); c.fill()
def s_freezer(c, t):
    for x, y, sp, ph, r in FLAKE:
        yy = (y + t*sp*2) % H
        flake(c, x + 20*math.sin(t + ph), yy, r*0.5, t*0.5 + ph, 0.35)
    s = eback(seg(t, 26.8, 27.15))
    c.save(); c.translate(300, 900); c.scale(s, s)
    rrect(c, -220, -330, 440, 660, 40); c.set_source_rgba(*rgb('#dcefff'), 1); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.set_line_width(10); c.stroke()
    rrect(c, -180, -290, 360, 580, 26); c.set_source_rgba(*rgb('#8fc8ef'), 1); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.set_line_width(7); c.stroke()
    for xx, yy in ((-140, -250), (130, -230), (-120, 240), (140, 230), (0, -260)):
        flake(c, xx, yy, 22, 0.3, 0.9)
    c.restore()
    drop = eout(seg(t, 27.1, 27.7))
    cold = eio(seg(t, 28.16, 29.0))
    dimk = lerp(1.0, 0.35, cold)
    if drop > 0.01:
        c.save(); c.translate(300, lerp(-300, 900, drop)); c.rotate(0.35)
        stick(c, t, 0, 0, 470, 80, 0, 0, dimk, dim=dimk)
        c.restore()
    if cold > 0.01:
        for i in range(5):
            an = i*1.256 + t*0.6; flake(c, 300 + 150*math.cos(an), 900 + 220*math.sin(an), 16, t, 0.9*cold)
    # misuratori
    ma = seg(t, 29.0, 29.3)
    if ma > 0.01:
        text(c, "LUCE", 760, 720, 58, fill=WHITE, sw=14, alpha=ma)
        bar(c, 600, 770, 330, lerp(1.0, 0.35, eio(seg(t, 29.3, 29.9))), LIME, ma)
    mb = seg(t, 29.85, 30.15)
    if mb > 0.01:
        text(c, "DURATA", 760, 990, 58, fill=WHITE, sw=14, alpha=mb)
        bar(c, 600, 1040, 330, lerp(0.35, 1.0, eio(seg(t, 30.1, 30.8))), AMBER, mb)
        if t > 30.7:
            s2 = eback(seg(t, 30.7, 31.0)); c.save(); c.translate(980, 1075); c.scale(s2, s2); text(c, "+", 0, 0, 90, fill=AMBER, sw=16, alpha=mb); c.restore()

# ---------- scena 5: braccialetto finale
def s_final(c, t):
    s = eback(seg(t, 31.0, 31.4))
    r = 260*s
    if r < 2: return
    for k, al in ((3.4, 0.06), (2.4, 0.09), (1.6, 0.14)):
        c.arc(540, 920, r, 0, 2*math.pi); c.set_source_rgba(*rgb(LIME), al); c.set_line_width(70*k); c.stroke()
    c.arc(540, 920, r, 0, 2*math.pi); c.set_source_rgba(*hexc(INK)); c.set_line_width(86); c.stroke()
    c.arc(540, 920, r, 0, 2*math.pi); c.set_source_rgba(*rgb(LIME), 1); c.set_line_width(70); c.stroke()
    c.arc(540, 920, r, 0, 2*math.pi); c.set_source_rgba(*mixc(LIME, '#ffffff', 0.6), 0.9); c.set_line_width(30); c.stroke()
    # giuntura
    c.save(); c.translate(540 + r, 920); rrect(c, -50, -24, 100, 48, 14); fillstroke(c, '#e8eef7', 6); c.restore()
    for i, (dx, dy, rr) in enumerate(((-330, -330, 30), (320, -300, 26), (-300, 320, 24), (330, 300, 28))):
        ss = eback(seg(t, 31.4 + i*0.1, 31.7 + i*0.1))
        if ss > 0.01: star(c, 540 + dx, 920 + dy + 8*math.sin(t*3 + i), rr*ss, t*0.8 + i, col=LIME)

# ---------- UI
WORDS = [w for w in json.load(open('words.json')) if not (w[0].startswith('[') or w[0].endswith(']'))]
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 6.1 < t < 9.3: return
    for i, ch in enumerate(CHUNKS):
        st = ch[0][1]; en = min(CHUNKS[i+1][0][1] if i + 1 < len(CHUNKS) else 99, ch[-1][2] + 0.6)
        if st - 0.05 <= t < en - (0.05 if i + 1 < len(CHUNKS) else 0):
            ws = [w[0].upper() for w in ch]; size = 82
            while True:
                tot = sum(text_ext(c, s, size).x_advance for s in ws) + 22*(len(ws) - 1)
                if tot < 960 or size < 50: break
                size -= 4
            pop = eback(seg(t, st - 0.05, st + 0.12))
            c.save(); c.translate(540, 1460); c.scale(0.85 + 0.15*pop, 0.85 + 0.15*pop); x = -tot/2
            base = text_ext(c, "H", size).height/2
            for (w, a, e), s in zip(ch, ws):
                act = a - 0.02 <= t < e + 0.12
                ex = text_ext(c, s, size)
                text(c, s, x, base + ex.y_bearing + ex.height/2, size, fill=YELLOW if act else WHITE, sw=16, anchor='l'); x += ex.x_advance + 22
            c.restore(); return
def label(c, t, s, t0, t1, col, fg=INK, size=56):
    a = seg(t, t0, t0 + 0.2)*(1 - seg(t, t1 - 0.25, t1))
    pill(c, s, 540, 345, size, col, fg=fg, alpha=a, scale=eback(seg(t, t0, t0 + 0.3)))
def ui(c, t):
    pill(c, "PERCHÉ FUNZIONA?", 470, 190, 50, ORANGE, scale=eback(seg(t, 0, 0.35)))
    pill(c, "#12", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 4.28, 6.0, 0.2)
    if a > 0:
        s = eback(seg(t, 4.28, 4.58)); c.save(); c.translate(540, 340); c.scale(s, s); text(c, "COSA SI ROMPE?", 0, 0, 92, fill=YELLOW, sw=20, alpha=a); c.restore()
    a = 1 - seg(t, 9.1, 9.33)
    if t > 6.2 and a > 0:
        for (s_, y, t0, good) in (("UN PEZZO DI PLASTICA", 1420, 6.2, 0), ("UNA FIALA DI VETRO", 1565, 7.72, 1)):
            if t < t0: continue
            rv = seg(t, 8.45, 8.65)
            pill(c, s_, 540, y, 50, BLUE if not good else GREEN, fg=WHITE if not good else INK, alpha=a*(1 - (0.0 if good else 0.5)*rv), scale=eback(seg(t, t0, t0 + 0.3))*(1 + 0.1*math.sin(math.pi*seg(t, 8.6, 9.0))*good), pad=34)
            if rv > 0 and not good: xmark(c, 540, y, a*rv, 0.9)
    label(c, t, "IL BRACCIALETTO LUMINOSO", 0.1, 2.3, WHITE, size=50)
    label(c, t, "SI ACCENDE!", 3.1, 4.25, LIME)
    label(c, t, "QUAL È LA RISPOSTA?", 6.2, 8.4, WHITE, size=52)
    label(c, t, "ESATTO: VETRO!", 8.45, 9.3, GREEN)
    label(c, t, "DENTRO C'È UNA FIALETTA", 9.33, 11.44, WHITE, size=50)
    label(c, t, "PIENA DI ACQUA OSSIGENATA", 11.48, 13.2, CYAN, size=48)
    label(c, t, "INTORNO: UN ALTRO LIQUIDO", 13.24, 15.84, YELLOW, size=48)
    label(c, t, "QUANDO PIEGHI…", 15.88, 17.3, WHITE)
    label(c, t, "LA FIALETTA SI ROMPE!", 17.34, 18.6, RED, WHITE, size=52)
    label(c, t, "I LIQUIDI SI MESCOLANO", 18.64, 19.52, CYAN, size=52)
    label(c, t, "LA REAZIONE LIBERA ENERGIA", 19.56, 21.48, ORANGE, size=48)
    label(c, t, "IL COLORANTE LA ASSORBE", 21.52, 23.0, YELLOW, size=50)
    label(c, t, "…E LA TRASFORMA IN LUCE!", 23.04, 24.4, LIME, size=50)
    label(c, t, "IL COLORE LO DECIDE IL COLORANTE", 24.44, 26.72, WHITE, size=40)
    label(c, t, "IN FREEZER…", 26.76, 28.12, CYAN)
    label(c, t, "LA REAZIONE RALLENTA", 28.16, 29.04, WHITE, size=52)
    label(c, t, "BRILLA MENO…", 29.08, 29.86, LIME)
    label(c, t, "…MA DURA DI PIÙ!", 29.88, 30.96, AMBER)
    if t > 31.9:
        pill(c, "IO LO SAPEVO", 300, 345, 46, BLUE, scale=eback(seg(t, 31.92, 32.22)))
        pill(c, "NON LO SAPEVO", 790, 345, 46, ORANGE, scale=eback(seg(t, 32.1, 32.4)))
def scene(c, fn, t, a, zoom, cx=540, cy=900):
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-cx, -cy)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); twinkle(c, t)
    T = [(s_intro, -1, 9.3), (s_inside, 9.3, 24.42), (s_colors, 24.42, 26.74), (s_freezer, 26.74, 30.98), (s_final, 30.98, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.25))*(1 - seg(t, b_, b_ + 0.25))
        if al <= 0: continue
        if fn is s_intro: scene(c, fn, t, al, 0.92 + 0.12*eback(seg(t, 0, 0.5)) + 0.05*seg(t, 0.5, 9.3), 540, 900)
        elif fn is s_inside: scene(c, fn, t, al, 0.96 + 0.04*eout(seg(t, 9.3, 9.9)), 540, 900)
        else: scene(c, fn, t, al, 1.0 + 0.03*seg(t, a, b_ if b_ < 90 else OUTRO))
    ui(c, t); draw_outro(c, t, OUTRO); captions(c, t); sf.flush()
if __name__ == '__main__':
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if sys.argv[1] == 'stills':
        for tt in map(float, sys.argv[2:]): frame(tt, sf); sf.write_to_png(f'still_{tt:05.2f}.png')
    else:
        i0, i1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, int(DUR*FPS))
        p = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-',*ENC,sys.argv[2]], stdin=subprocess.PIPE)
        for i in range(i0, i1): frame(i/FPS, sf); p.stdin.write(bytes(sf.get_data()))
        p.stdin.close(); sys.exit(p.wait())
