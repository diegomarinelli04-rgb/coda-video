import sys, os
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, KIT)
from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 41.9, 38.6
R = random.Random(16)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
GOLD = '#ffc24a'; HOT = '#fff4c8'; SKIN = '#f2c29b'; STEEL = '#8a93a3'; COAT = '#6b6158'; WATER = '#4da3ff'

# ---------- sfondo: cielo di Capodanno, stelle e luci calde sfocate
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.LinearGradient(0, 0, 0, H)
for st, col in ((0, '#060a22'), (0.55, '#0c1233'), (1, '#1a1030')): g.add_color_stop_rgb(st, *rgb(col))
b.set_source(g); b.paint()
for _ in range(9):
    x, y, r = R.uniform(0, W), R.uniform(0, H), R.uniform(140, 280)
    gg = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(R.choice(('#7a5cff', '#ff8a1f', '#3fd0ff')))
    gg.add_color_stop_rgba(0, *k, 0.06); gg.add_color_stop_rgba(1, *k, 0)
    b.set_source(gg); b.arc(x, y, r, 0, 2*math.pi); b.fill()
STARS = [(R.uniform(0, W), R.uniform(0, H*0.75), R.uniform(1.2, 3.2), R.uniform(0, 6.28)) for _ in range(70)]
BOKEH = [(R.uniform(0, W), R.uniform(0, H), R.uniform(10, 36), R.uniform(8, 26), R.choice(('#ffb347', '#ffd23f', '#ff6b6b', '#c9a7ff'))) for _ in range(20)]
def backdrop(c, t):
    for x, y, r, ph in STARS:
        a = 0.35 + 0.35*math.sin(t*2.2 + ph)
        c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, a*0.6); c.fill()
    for x, y, r, sp, col in BOKEH:
        yy = (y - t*sp) % (H + 80) - 40
        gg = cairo.RadialGradient(x, yy, 0, x, yy, r); k = rgb(col)
        gg.add_color_stop_rgba(0, *k, 0.13); gg.add_color_stop_rgba(0.7, *k, 0.06); gg.add_color_stop_rgba(1, *k, 0)
        c.set_source(gg); c.arc(x, yy, r, 0, 2*math.pi); c.fill()

def glow(c, x, y, r, col, a):
    if a <= 0.01 or r <= 1: return
    g = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(col)
    g.add_color_stop_rgba(0, *k, 0.8*a); g.add_color_stop_rgba(0.3, *k, 0.3*a); g.add_color_stop_rgba(1, *k, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2*math.pi); c.fill()
def fillstroke(c, col, lw=7, a=1):
    c.set_source_rgba(*hexc(col, a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(lw); c.stroke()
def check(c, x, y, a, s=1.0):
    for cc, w in ((INK, 26), (GREEN, 14)):
        c.set_source_rgba(*hexc(cc, a)); c.set_line_width(w*s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(x - 36*s, y); c.line_to(x - 10*s, y + 28*s); c.line_to(x + 40*s, y - 30*s); c.stroke()
def xmark(c, x, y, a, s=1.0):
    for cc, w in ((INK, 26), (RED, 14)):
        c.set_source_rgba(*hexc(cc, a)); c.set_line_width(w*s); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x - 40*s, y - 36*s); c.line_to(x + 40*s, y + 36*s); c.move_to(x + 40*s, y - 36*s); c.line_to(x - 40*s, y + 36*s); c.stroke()

# ---------- scintille: sistema di particelle senza stato (dipende solo da t)
def spark_pos(vx, vy, a, kd=3.2, gr=520):
    e = (1 - math.exp(-kd*a))/kd
    return vx*e, vy*e + 0.5*gr*a*a
def sparks(c, origin, t, rate=170, sc=1.0, a=1.0, seed=0, t0=-9.0, t1=99.0, hits=None):
    """origin(te) -> (x, y) punto che brucia; scintille emesse tra t0 e t1"""
    if a <= 0.01: return
    c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_line_cap(cairo.LINE_CAP_ROUND)
    k0 = int(max(t0, t - 0.6)*rate); k1 = int(min(t, t1)*rate)
    for k in range(k0, k1 + 1):
        te = k/rate
        if te > t or te < t0: continue
        rr = random.Random(k*7919 + seed*104729)
        ang = rr.uniform(0, 2*math.pi); sp = rr.uniform(650, 1500)*sc; life = rr.uniform(0.22, 0.5)
        age = t - te
        if age > life + 0.18: continue
        ox, oy = origin(te)
        vx, vy = sp*math.cos(ang), sp*math.sin(ang)
        def P(q): x, y = spark_pos(vx, vy, q, gr=520*sc); return ox + x, oy + y
        aa = min(age, life)
        if age < life:
            fade_ = 1 - (age/life)**2
            p1 = P(max(0, aa - 0.035)); p2 = P(aa)
            for lw, al, col in ((12*sc, 0.18, GOLD), (4.2*sc, 0.95, HOT)):
                c.set_source_rgba(*hexc(col, al*fade_*a)); c.set_line_width(lw)
                c.move_to(*p1); c.line_to(*p2); c.stroke()
            if hits is not None and age > life*0.7: hits.append((p2, fade_))
        # rami: il granello si spezza mentre brucia
        if rr.random() < 0.45:
            ab = life*rr.uniform(0.55, 0.85)
            if ab < age < ab + 0.18:
                bx, by = P(ab); q = age - ab; ff = 1 - q/0.18
                for j in range(rr.randint(3, 5)):
                    an2 = ang + rr.uniform(-1.6, 1.6); s2 = rr.uniform(220, 420)*sc
                    x1, y1 = spark_pos(s2*math.cos(an2), s2*math.sin(an2), max(0, q - 0.03), 5, 300)
                    x2, y2 = spark_pos(s2*math.cos(an2), s2*math.sin(an2), q, 5, 300)
                    c.set_source_rgba(*hexc(HOT, 0.85*ff*a)); c.set_line_width(3.2*sc)
                    c.move_to(bx + x1, by + y1); c.line_to(bx + x2, by + y2); c.stroke()
    c.restore()

# ---------- stellina (filo + impasto) e mani
def sparkler(c, gx, gy, tx, ty, burn, a=1.0, lit=1.0, t=0.0, ember=0.0):
    """burn 0..1: frazione dell'impasto già bruciata (dall'alto). Ritorna il punto che brucia."""
    if a <= 0.01: return (tx, ty)
    cs = 0.58  # l'impasto copre la parte alta del filo
    def at(f): return (lerp(tx, gx, f), lerp(ty, gy, f))
    fb = burn*cs
    # filo intero
    c.move_to(tx, ty); c.line_to(gx, gy); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(13); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.move_to(tx, ty); c.line_to(gx, gy); c.set_source_rgba(*hexc(STEEL, a)); c.set_line_width(6); c.stroke()
    # parte già bruciata: filo scuro che resta rovente vicino al punto che brucia
    if fb > 0.001:
        p0 = at(max(0, fb - 0.22)); p1 = at(fb)
        lg = cairo.LinearGradient(p0[0], p0[1], p1[0], p1[1])
        hot = max(lit, ember)
        lg.add_color_stop_rgba(0, 0.35, 0.33, 0.33, a); lg.add_color_stop_rgba(1, 1, 0.35, 0.08, a*hot)
        c.move_to(*p0); c.line_to(*p1); c.set_source(lg); c.set_line_width(7); c.stroke()
    # impasto ancora da bruciare
    p0 = at(fb); p1 = at(cs)
    c.move_to(*p0); c.line_to(*p1); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(30); c.stroke()
    c.move_to(*p0); c.line_to(*p1); c.set_source_rgba(*hexc(COAT, a)); c.set_line_width(20); c.stroke()
    # granelli in rilievo sull'impasto
    rr = random.Random(5)
    for i in range(26):
        f = rr.uniform(0, 1); px, py = at(lerp(fb, cs, f))
        c.arc(px + rr.uniform(-6, 6), py + rr.uniform(-6, 6), rr.uniform(1.5, 3.2), 0, 2*math.pi)
        c.set_source_rgba(0.55, 0.52, 0.5, a*0.9); c.fill()
    bp = at(fb)
    if lit > 0.01:
        fl = 1 + 0.12*math.sin(t*37) + 0.08*math.sin(t*53)
        glow(c, bp[0], bp[1], 190*fl*lit, GOLD, a*lit)
        glow(c, bp[0], bp[1], 70*fl*lit, HOT, a*lit)
        c.arc(bp[0], bp[1], 15*lit, 0, 2*math.pi); c.set_source_rgba(1, 1, 0.92, a*lit); c.fill()
    if ember > 0.01:
        glow(c, bp[0], bp[1], 70, '#ff5a1f', a*ember*(0.8 + 0.2*math.sin(t*6)))
    return bp

def fist(c, x, y, a=1.0, rotd=0.0):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.rotate(math.radians(rotd))
    # avambraccio
    rrect(c, -70, 70, 140, 400, 60); fillstroke(c, '#3f5bd6', 8, a)
    rrect(c, -92, -60, 184, 160, 60); fillstroke(c, SKIN, 8, a)
    for i in range(3):
        c.move_to(-70 + i*0, -18 + i*38); c.line_to(60, -18 + i*38)
    c.set_source_rgba(*hexc(INK, a*0.5)); c.set_line_width(5); c.stroke()
    # pollice
    rrect(c, -30, -82, 120, 56, 28); fillstroke(c, SKIN, 7, a)
    c.restore()

def open_hand(c, x, y, a=1.0, rotd=0.0, sc=1.0):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.rotate(math.radians(rotd)); c.scale(sc, sc)
    rrect(c, -64, 150, 128, 420, 54); fillstroke(c, '#3f5bd6', 8, a)
    # dita
    for i, (dx, L) in enumerate(((-66, 150), (-22, 176), (22, 168), (64, 140))):
        rrect(c, dx - 21, -L + 10, 42, L + 40, 21); fillstroke(c, SKIN, 7, a)
    # pollice
    c.save(); c.translate(-92, 60); c.rotate(-0.7); rrect(c, -22, -110, 44, 140, 22); fillstroke(c, SKIN, 7, a); c.restore()
    rrect(c, -95, 10, 190, 170, 62); fillstroke(c, SKIN, 7, a)
    c.move_to(-50, 70); c.curve_to(-20, 100, 30, 100, 60, 60); c.set_source_rgba(*hexc(INK, a*0.35)); c.set_line_width(5); c.stroke()
    c.restore()

def thermo(c, x, y, h, level, a=1.0, col=RED, label=None, sc=1.0):
    """termometro verticale: (x, y) = centro del bulbo"""
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.scale(sc, sc)
    rrect(c, -30, -h, 60, h + 10, 30); c.set_source_rgba(1, 1, 1, 0.92*a); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(8); c.stroke()
    c.arc(0, 0, 50, 0, 2*math.pi); fillstroke(c, col, 8, a)
    lv = clamp(level)
    if lv > 0.01:
        rrect(c, -16, -h*lv + 6, 32, h*lv, 16); c.set_source_rgba(*hexc(col, a)); c.fill()
    for i in range(1, 6):
        yy = -h*i/6
        c.move_to(18, yy); c.line_to(30, yy); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(4); c.stroke()
    c.restore()

def energy_bar(c, x, y, w, h, frac, a=1.0, col=GREEN):
    """barra dell'energia (batteria verticale): (x, y) = centro in basso"""
    if a <= 0.01: return
    rrect(c, x - w/2, y - h, w, h, 22); c.set_source_rgba(1, 1, 1, 0.1*a); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(8); c.stroke()
    rrect(c, x - w*0.22, y - h - 22, w*0.44, 24, 8); fillstroke(c, '#c8ccd6', 6, a)
    f = clamp(frac)
    if f > 0.001:
        hh = max(10, (h - 20)*f)
        rrect(c, x - w/2 + 10, y - 10 - hh, w - 20, hh, 14); c.set_source_rgba(*hexc(col, a)); c.fill()

def grain(c, x, y, r, heat, a=1.0, t=0.0, seed=3):
    """granello di metallo ruvido; heat 1 = bianco-giallo incandescente, 0 = grigio freddo"""
    if a <= 0.01 or r < 0.5: return
    if heat > 0.02:
        glow(c, x, y, r*(3.2 + 0.3*math.sin(t*23)), GOLD if heat > 0.5 else '#ff5a1f', a*heat)
    rr = random.Random(seed); n = 19
    c.new_path()
    for i in range(n):
        an = i/n*2*math.pi; rad = r*rr.uniform(0.78, 1.12)
        px, py = x + rad*math.cos(an), y + rad*math.sin(an)
        (c.move_to if i == 0 else c.line_to)(px, py)
    c.close_path()
    hcol = [(0.0, (0.45, 0.45, 0.48)), (0.35, (0.55, 0.12, 0.06)), (0.6, (0.95, 0.3, 0.05)), (0.85, (1.0, 0.75, 0.2)), (1.0, (1.0, 0.97, 0.8))]
    for (h0, c0), (h1, c1) in zip(hcol, hcol[1:]):
        if h0 <= heat <= h1:
            k = (heat - h0)/(h1 - h0); col = tuple(lerp(p, q, k) for p, q in zip(c0, c1)); break
    else: col = hcol[-1][1]
    rg = cairo.RadialGradient(x - r*0.25, y - r*0.25, 0, x, y, r*1.1)
    core = tuple(lerp(q, 1.0, 0.75*heat) for q in col); edge = tuple(q*(0.75 + 0.2*heat) for q in col)
    rg.add_color_stop_rgba(0, *core, a); rg.add_color_stop_rgba(0.55, *col, a); rg.add_color_stop_rgba(1, *edge, a)
    c.set_source(rg); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(max(3, r*0.05)); c.stroke()

def droplet(c, x, y, s, a=1.0):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(0, -60); c.curve_to(18, -28, 40, -4, 40, 20); c.curve_to(40, 44, 22, 60, 0, 60); c.curve_to(-22, 60, -40, 44, -40, 20); c.curve_to(-40, -4, -18, -28, 0, -60); c.close_path()
    fillstroke(c, WATER, 6/s if s > 0 else 6, a)
    c.arc(-14, 22, 9, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.6*a); c.fill()
    c.restore()

def steam(c, x, y, t, a, n=3, spread=60, hgt=170):
    if a <= 0.01: return
    for i in range(n):
        ph = (t*0.9 + i/n) % 1
        xx = x + (i - (n - 1)/2)*spread
        c.move_to(xx, y)
        for k in range(1, 9):
            yy = y - hgt*k/8*(0.4 + 0.6*ph); c.line_to(xx + 14*math.sin(k*1.3 + t*4 + i), yy)
        c.set_source_rgba(1, 1, 1, 0.5*a*(1 - ph)); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def pot(c, x, y, a=1.0, t=0.0):
    if a <= 0.01: return
    steam(c, x, y - 140, t, a, 3, 80, 190)
    # manici
    for sx in (-1, 1):
        rrect(c, x + sx*190 - 34, y - 100, 68, 30, 14); fillstroke(c, '#3a4258', 6, a)
    rrect(c, x - 175, y - 140, 350, 230, 30); fillstroke(c, '#b8c0cc', 8, a)
    c.save(); c.translate(x, y - 140); c.scale(1, 0.22); c.arc(0, 0, 160, 0, 2*math.pi); c.restore()
    c.set_source_rgba(*hexc(WATER, a)); c.fill()
    c.move_to(x - 140, y - 70); c.line_to(x - 140, y + 60); c.set_source_rgba(1, 1, 1, 0.35*a); c.set_line_width(14); c.stroke()

def bucket(c, x, y, a=1.0):
    if a <= 0.01: return
    c.move_to(x - 190, y - 160); c.line_to(x + 190, y - 160); c.line_to(x + 150, y + 160); c.line_to(x - 150, y + 160); c.close_path()
    fillstroke(c, '#d04848', 8, a)
    c.save(); c.translate(x, y - 160); c.scale(1, 0.2); c.arc(0, 0, 190, 0, 2*math.pi); c.restore()
    c.set_source_rgba(*hexc(WATER, a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
    for yy in (-60, 60):
        c.move_to(x - 178 + (yy + 160)*0.1, y + yy); c.line_to(x + 178 - (yy + 160)*0.1, y + yy)
        c.set_source_rgba(*hexc(INK, 0.25*a)); c.set_line_width(5); c.stroke()

# ---------- scena 1: stellina accesa, la mano, la domanda (0 - 11.35)
GX, GY, TX, TY = 460, 1150, 600, 520
def burn1(t): return 0.05 + 0.10*seg(t, 0, 11.4)
def bp1(t):
    f = burn1(t)*0.58
    return (lerp(TX, GX, f), lerp(TY, GY, f))
def s_intro(c, t):
    a = seg(t, 0.0, 0.3)
    bp = bp1(t)
    hits = []
    # mano aperta che entra (3.76 - 7.12)
    ha = fade(t, 3.7, 7.0, 0.35)
    hx = lerp(1250, 800, eout(seg(t, 3.7, 4.4))) + lerp(0, 420, eio(seg(t, 7.0, 7.5)))
    open_hand(c, hx, 900, ha, -38, 0.9)
    sparkler(c, GX, GY, TX, TY, burn1(t), a, 1.0, t)
    sparks(c, bp1, t, 240, 1.0, a, seed=1, hits=hits)
    fist(c, GX - 20, GY + 40, a, 10)
    # le scintille che toccano le dita: puntini che si spengono subito
    if ha > 0.3:
        for k in range(6):
            ph = (t*2.6 + k*0.37) % 1
            rr = random.Random(int(t*2.6 + k*0.37)*31 + k)
            px, py = hx - 150 + rr.uniform(-40, 50), 760 + rr.uniform(-60, 120)
            r_ = 9*(1 - ph)
            if r_ > 0.5:
                glow(c, px, py, 26*(1 - ph), GOLD, ha*(1 - ph))
                c.arc(px, py, r_, 0, 2*math.pi); c.set_source_rgba(1, 0.95, 0.75, ha*(1 - ph)); c.fill()
        pa = seg(t, 5.92, 6.15)*(1 - seg(t, 6.9, 7.1))
        if pa > 0.01:
            for i, (dx, dy) in enumerate(((-210, -120), (-120, -230))):
                s = eback(seg(t, 5.92 + i*0.15, 6.2 + i*0.15))
                c.save(); c.translate(hx + dx, 900 + dy); c.scale(s, s); c.rotate(-0.2 + 0.4*i)
                text(c, "PIC!", 0, 0, 52, fill=YELLOW, sw=14, alpha=pa); c.restore()
    # termometro: oltre 1000 gradi
    ta = fade(t, 2.55, 3.7, 0.25)
    if ta > 0.01:
        lv = eout(seg(t, 2.6, 3.3))
        thermo(c, 880, 1030, 380, lv*0.96, ta, RED)
        s = eback(seg(t, 2.75, 3.05))
        c.save(); c.translate(860, 540); c.scale(s, s); text(c, "+1000°C", 0, 0, 96, fill=RED, sw=20, alpha=ta); c.restore()

# ---------- scena 2: zoom su un granello (11.35 - 18.7)
def s_zoom(c, t):
    a = seg(t, 11.35, 11.7)
    if a < 0.01: return
    # lente che si apre dal punto che brucia
    k = eio(seg(t, 11.35, 12.0))
    R0 = lerp(60, 530, k); cx, cy = lerp(650, 540, k), lerp(620, 885, k)
    c.save(); c.arc(cx, cy, R0, 0, 2*math.pi); c.clip()
    c.set_source_rgba(0.02, 0.03, 0.1, 0.92*a); c.paint()
    # scie di scintille sottili sullo sfondo della lente
    sparks(c, lambda te: (540 - 900, 860 + 300), t, 60, 2.4, 0.35*a, seed=7)
    # il granello
    shrink = eio(seg(t, 17.62, 18.4))
    r = lerp(130, 10, shrink)
    gx, gy = 540 + 10*math.sin(t*3), 860 + 8*math.cos(t*2.3)
    trail = 1 - shrink
    if trail > 0.01:
        lg = cairo.LinearGradient(gx - 520, gy + 260, gx, gy)
        lg.add_color_stop_rgba(0, 1, 0.75, 0.3, 0); lg.add_color_stop_rgba(1, 1, 0.85, 0.4, 0.55*a*trail)
        c.move_to(gx - 520, gy + 260); c.line_to(gx, gy); c.set_source(lg); c.set_line_width(r*0.8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    grain(c, gx, gy, r, 1.0, a, t)
    # fiammelle intorno: brucia nell'aria
    fa = seg(t, 15.4, 15.8)*(1 - shrink)
    for i in range(8):
        an = i/8*2*math.pi + t*1.7
        L = r*(1.3 + 0.25*math.sin(t*11 + i))
        glow(c, gx + L*math.cos(an), gy + L*math.sin(an), r*0.45, '#ff8a1f', fa*0.9)
    if 15.4 < t < 17.6:
        s = eback(seg(t, 15.45, 15.75))
        pill(c, "OSSIGENO", gx + 200, gy - 200, 40, BLUE, alpha=fade(t, 15.45, 17.3, 0.2), scale=s)
        pill(c, "OSSIGENO", gx - 190, gy + 210, 40, BLUE, alpha=fade(t, 15.6, 17.3, 0.2), scale=eback(seg(t, 15.6, 15.9)))
    # caldissimo: termometro
    ta = fade(t, 16.7, 17.55, 0.2)
    if ta > 0.01: thermo(c, 830, 1130, 300, 0.95*eout(seg(t, 16.72, 17.2)), ta, RED)
    # ma minuscolo: il polpastrello gigante a confronto
    fa2 = seg(t, 17.65, 18.0)
    if fa2 > 0.01:
        c.save(); c.translate(lerp(1300, 880, eout(seg(t, 17.65, 18.2))), 870)
        c.arc(0, 0, 330, 0, 2*math.pi); fillstroke(c, SKIN, 9, fa2)
        for i in range(6):
            c.arc(40, 0, 60 + i*42, math.pi*0.65, math.pi*1.35); c.set_source_rgba(*hexc(INK, 0.22*fa2)); c.set_line_width(6); c.stroke()
        c.restore()
        pill(c, "IL TUO DITO", 790, 1240, 40, WHITE, fg=INK, alpha=fa2, scale=eback(seg(t, 17.8, 18.1)))
        arrow(c, 400, 690, 515, 835, YELLOW, w=12, alpha=fa2, head=30)
        pill(c, "SCINTILLA", 340, 640, 40, YELLOW, fg=INK, alpha=fa2, scale=eback(seg(t, 17.75, 18.05)))
    c.restore()
    c.arc(cx, cy, R0, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(18); c.stroke()
    c.arc(cx, cy, R0, 0, 2*math.pi); c.set_source_rgba(*hexc('#c8ccd6', a)); c.set_line_width(9); c.stroke()
    if k < 0.98:
        # manico della lente
        an = math.radians(50)
        x1, y1 = cx + R0*math.cos(an), cy + R0*math.sin(an)
        c.move_to(x1, y1); c.line_to(x1 + 140*(1 - k), y1 + 140*(1 - k)); c.set_source_rgba(*hexc(INK, a*(1 - k))); c.set_line_width(40); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

# ---------- scena 3: temperatura ≠ calore, si raffredda subito (18.7 - 25.55)
def s_energy(c, t):
    a = seg(t, 18.7, 19.0)
    if a < 0.01: return
    cool = eio(seg(t, 24.05, 25.2))
    heat = 1 - cool*0.92
    gx, gy = 540, 640
    grain(c, gx, gy, 62, heat, a, t)
    # termometro (temperatura) e barra (energia)
    s1 = eback(seg(t, 18.85, 19.2)); s2 = eback(seg(t, 19.6, 19.95))
    thermo(c, 300, 1250, 380, lerp(0.95, 0.12, cool)*eout(seg(t, 18.9, 19.4)), a, RED, sc=s1)
    pill(c, "TEMPERATURA", 300, 1335, 38, RED, alpha=a, scale=s1)
    ea = seg(t, 19.6, 19.9)
    energy_bar(c, 780, 1290, 170, 440, 0.04*(1 - cool)*eout(seg(t, 21.0, 21.6)) if t > 20.8 else 0, ea, GREEN)
    pill(c, "CALORE", 780, 1335, 38, GREEN, fg=INK, alpha=ea, scale=s2)
    if t < 20.85:
        ne = fade(t, 19.84, 20.6, 0.2)
        if ne > 0.01:
            s = eback(seg(t, 19.84, 20.1)); c.save(); c.translate(540, 1060); c.scale(s, s)
            text(c, "≠", 0, 0, 170, fill=YELLOW, sw=22, alpha=ne); c.restore()
    pa = fade(t, 22.7, 23.9, 0.2)
    if pa > 0.01:
        arrow(c, 780, 760, 780, 1220, GREEN, w=12, alpha=pa, head=30)
        pill(c, "QUASI ZERO!", 780, 720, 42, GREEN, fg=INK, alpha=pa, scale=eback(seg(t, 22.72, 23.0)))
    # si raffredda in un attimo: cronometro veloce
    ca = fade(t, 24.0, 25.3, 0.2)
    if ca > 0.01:
        c.save(); c.translate(800, 600)
        c.arc(0, 0, 70, 0, 2*math.pi); fillstroke(c, WHITE, 8, ca)
        an = -math.pi/2 + 2*math.pi*eout(seg(t, 24.05, 25.0))
        c.move_to(0, 0); c.line_to(52*math.cos(an), 52*math.sin(an)); c.set_source_rgba(*hexc(RED, ca)); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        rrect(c, -16, -100, 32, 26, 8); fillstroke(c, WHITE, 6, ca)
        c.restore()

# ---------- scena 4: schizzo d'acqua bollente contro pentola intera (25.55 - 29.0)
def s_pot(c, t):
    a = seg(t, 25.55, 25.85)
    if a < 0.01: return
    s = eback(seg(t, 25.6, 26.0))
    droplet(c, 270, 860, 1.25*s, a)
    pill(c, "100°C", 270, 1010, 40, RED, alpha=a, scale=s)
    pa = seg(t, 27.45, 27.75); ps = eback(seg(t, 27.48, 27.9))
    if pa > 0.01:
        c.save(); c.translate(760, 930); c.scale(ps*1.12, ps*1.12); c.translate(-760, -930)
        pot(c, 760, 930, pa, t)
        c.restore()
        pill(c, "100°C", 760, 1075, 40, RED, alpha=pa, scale=ps)
    # energia: barre piccola e grande
    ea = seg(t, 26.4, 26.7)
    energy_bar(c, 270, 1350, 140, 220, 0.06*eout(seg(t, 26.5, 27.0)), ea, GREEN)
    if pa > 0.01: energy_bar(c, 760, 1350, 140, 220, eout(seg(t, 27.8, 28.5)), pa, GREEN)
    vs = seg(t, 27.3, 27.6)
    if vs > 0.01: text(c, "VS", 505, 900, 80, fill=YELLOW, sw=18, alpha=vs)

# ---------- scena 5: il filo resta rovente → nel secchio d'acqua (29.0 - 35.35)
def s_safety(c, t):
    a = seg(t, 29.0, 29.3)
    if a < 0.01: return
    gx, gy, tx, ty = 470, 1180, 610, 440
    Cx, Cy = (gx + tx)/2, (gy + ty)/2
    k = eio(seg(t, 33.6, 34.35))
    bka = seg(t, 33.4, 33.7)
    if bka > 0.01:
        bucket(c, 560, 1190 + 60*(1 - eback(seg(t, 33.4, 33.8))), bka)
    ember = 1 - seg(t, 34.35, 34.9)
    # la mano lascia la stellina e va via
    fa = a*(1 - seg(t, 33.45, 33.75))
    fist(c, gx - 20 - 300*eio(seg(t, 33.45, 33.9)), gy + 40 + 300*eio(seg(t, 33.45, 33.9)), fa, 10)
    def draw(alpha):
        c.save(); c.translate(lerp(Cx, 575, k), lerp(Cy, 870, k)); c.rotate(math.pi*k*0.94); c.translate(-Cx, -Cy)
        sparkler(c, gx, gy, tx, ty, 1.0, a*alpha, 0.0, t, ember)
        # filo rovente: bagliore lungo la parte bruciata
        if ember > 0.01:
            p0 = (tx, ty); p1 = (lerp(tx, gx, 0.58), lerp(ty, gy, 0.58))
            lg = cairo.LinearGradient(*p0, *p1)
            lg.add_color_stop_rgba(0, 1, 0.3, 0.05, 0.35*ember*a*alpha); lg.add_color_stop_rgba(1, 1, 0.45, 0.1, 0.95*ember*a*alpha)
            c.move_to(*p0); c.line_to(*p1); c.set_source(lg); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            c.move_to(*p0); c.line_to(*p1); c.set_source_rgba(1, 0.85, 0.5, 0.9*ember*a*alpha); c.set_line_width(7); c.stroke()
        c.restore()
    if k < 0.01: draw(1.0)
    else:
        c.save(); c.rectangle(0, 0, W, 1030); c.clip(); draw(1.0); c.restore()
        c.save(); c.rectangle(0, 1030, W, H); c.clip(); draw(0.3); c.restore()
    # avviso
    wa = fade(t, 29.92, 33.5, 0.2)
    if wa > 0.01:
        s = eback(seg(t, 29.95, 30.3))*(1 + 0.04*math.sin(t*8))
        c.save(); c.translate(850, 620); c.scale(s, s)
        c.move_to(0, -95); c.line_to(100, 80); c.line_to(-100, 80); c.close_path(); fillstroke(c, YELLOW, 9, wa)
        text(c, "!", 0, 18, 110, fill=INK, alpha=wa); c.restore()
        ra = fade(t, 30.5, 33.4, 0.2)
        if ra > 0.01:
            c.save(); c.translate(lerp(tx, gx, 0.29), lerp(ty, gy, 0.29)); c.rotate(math.atan2(gy - ty, gx - tx))
            c.scale(1, 0.32); c.arc(0, 0, 300 + 10*math.sin(t*9), 0, 2*math.pi); c.restore()
            c.set_source_rgba(*hexc(RED, ra)); c.set_line_width(10); c.stroke()
    # vapore e "TSSS" quando entra nell'acqua
    sa = fade(t, 34.3, 35.6, 0.25)
    if sa > 0.01:
        steam(c, 560, 1010, t, sa, 4, 60, 220)
        s = eback(seg(t, 34.35, 34.7)); c.save(); c.translate(850, 860); c.scale(s, s); c.rotate(-0.12)
        text(c, "TSSS!", 0, 0, 70, fill=WHITE, sw=16, alpha=sa); c.restore()
    if t > 34.9: check(c, 260, 860, seg(t, 34.9, 35.1), 1.4)

# ---------- scena 6: finale festoso (35.35 - outro)
def s_final(c, t):
    a = seg(t, 35.3, 35.6)
    if a < 0.01: return
    gx, gy, tx, ty = 470, 1150, 600, 520
    def bp(te): f = (0.1 + 0.05*seg(te, 35.3, 38.6))*0.58; return (lerp(tx, gx, f), lerp(ty, gy, f))
    sparkler(c, gx, gy, tx, ty, 0.1 + 0.05*seg(t, 35.3, 38.6), a, 1.0, t)
    sparks(c, bp, t, 260, 1.0, a, seed=9, t0=35.2)
    fist(c, gx - 20, gy + 40, a, 8)

# ---------- UI
WORDS = [w for w in json.load(open('words.json')) if not (w[0].startswith('[') or w[0].endswith(']'))]
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 7.1 < t < 11.35: return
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
    pill(c, "#16", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 7.17, 9.0, 0.2)
    if a > 0:
        s = eback(seg(t, 7.17, 7.47)); c.save(); c.translate(540, 340); c.scale(s, s); text(c, "PERCHÉ NON SCOTTANO?", 0, 0, 74, fill=YELLOW, sw=18, alpha=a); c.restore()
    a = 1 - seg(t, 11.15, 11.35)
    if t > 7.17 and a > 0:
        rv = seg(t, 10.12, 10.32)
        for (s_, y, t0, right) in (("SCINTILLE FREDDE", 1420, 7.36, False), ("C'È UN TRUCCO", 1565, 8.68, True)):
            if t < t0: continue
            vote = 0.06*math.sin(t*9 + y)*fade(t, 9.3, 10.0, 0.15)
            col = BLUE if rv < 0.5 else (GREEN if right else '#5a6275')
            pill(c, s_, 540, y, 50, col, fg=WHITE if (rv < 0.5 or not right) else INK, alpha=a,
                 scale=eback(seg(t, t0, t0 + 0.3))*(1 + vote + (0.1*math.sin(math.pi*seg(t, 11.4, 11.8)) if right else 0)), pad=34)
            if rv > 0: (check if right else xmark)(c, 930, y, a*rv, 0.7)
    label(c, t, "STELLINA DI CAPODANNO", 0.1, 2.5, WHITE, size=50)
    label(c, t, "EPPURE SULLA MANO…", 3.76, 5.85, WHITE, size=52)
    label(c, t, "…PUNGONO APPENA!", 5.9, 7.15, YELLOW, size=54)
    label(c, t, "QUASI TUTTI SBAGLIANO…", 9.04, 10.1, WHITE, size=50)
    label(c, t, "NON SONO FREDDE!", 10.12, 11.38, RED, fg=WHITE, size=56)
    label(c, t, "IL TRUCCO È LA TAGLIA!", 11.4, 13.16, YELLOW, size=54)
    label(c, t, "UN GRANELLO DI METALLO", 13.2, 15.42, WHITE, size=50)
    label(c, t, "CHE BRUCIA NELL'ARIA", 15.45, 16.7, ORANGE, fg=WHITE, size=52)
    label(c, t, "CALDISSIMO…", 16.72, 17.6, RED, fg=WHITE, size=56)
    label(c, t, "…MA MINUSCOLO!", 17.62, 18.7, YELLOW, size=56)
    label(c, t, "TEMPERATURA ≠ CALORE", 18.72, 20.85, YELLOW, size=52)
    label(c, t, "POCHISSIMA ENERGIA", 20.88, 23.95, GREEN, size=52)
    label(c, t, "SI RAFFREDDA IN UN ATTIMO", 23.96, 25.56, BLUE, fg=WHITE, size=46)
    label(c, t, "SCHIZZO D'ACQUA BOLLENTE…", 25.6, 27.45, WATER, fg=WHITE, size=44)
    label(c, t, "…CONTRO UNA PENTOLA!", 27.48, 29.0, WHITE, size=50)
    label(c, t, "LA PUNTA E IL FILO SCOTTANO!", 29.92, 32.33, RED, fg=WHITE, size=42)
    label(c, t, "ANCHE DA SPENTI", 32.36, 33.52, RED, fg=WHITE, size=52)
    label(c, t, "ALLA FINE: NELL'ACQUA!", 33.56, 35.33, WATER, fg=WHITE, size=50)
    if t > 35.36:
        pill(c, "SÌ, LO SAPEVO", 290, 345, 44, BLUE, scale=eback(seg(t, 35.38, 35.68)))
        pill(c, "NO, NON LO SAPEVO", 780, 345, 44, ORANGE, scale=eback(seg(t, 35.56, 35.86)))
def scene(c, fn, t, a, zoom, cx=540, cy=900):
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-cx, -cy)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); backdrop(c, t)
    T = [(s_intro, -1, 12.0), (s_zoom, 11.35, 18.7), (s_energy, 18.7, 25.55), (s_pot, 25.55, 29.0), (s_safety, 29.0, 35.33), (s_final, 35.33, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.25))*(1 - seg(t, b_, b_ + 0.25))
        if al <= 0: continue
        if fn is s_intro: scene(c, fn, t, al, 0.94 + 0.06*eback(seg(t, 0, 0.5)) + 0.05*seg(t, 0.5, 11.4), 540, 900)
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
