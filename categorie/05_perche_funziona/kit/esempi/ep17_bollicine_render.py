import sys, os
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, KIT)
from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 41.6, 38.45
R = random.Random(17)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
WINE = '#f2cf6b'; WINE2 = '#d9a93c'; GLASS = '#cfe9ff'; CARB = '#3a3f52'; OXY = '#ff4d5e'; FIB = '#e9dcc4'

# ---------- sfondo: notte di Capodanno, stelle e luci calde sfocate
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.LinearGradient(0, 0, 0, H)
for st, col in ((0, '#0a0820'), (0.55, '#151033'), (1, '#24112e')): g.add_color_stop_rgb(st, *rgb(col))
b.set_source(g); b.paint()
for _ in range(9):
    x, y, r = R.uniform(0, W), R.uniform(0, H), R.uniform(140, 280)
    gg = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(R.choice(('#ffcf5a', '#ff8a1f', '#c9a7ff')))
    gg.add_color_stop_rgba(0, *k, 0.06); gg.add_color_stop_rgba(1, *k, 0)
    b.set_source(gg); b.arc(x, y, r, 0, 2*math.pi); b.fill()
STARS = [(R.uniform(0, W), R.uniform(0, H*0.75), R.uniform(1.2, 3.2), R.uniform(0, 6.28)) for _ in range(70)]
BOKEH = [(R.uniform(0, W), R.uniform(0, H), R.uniform(10, 36), R.uniform(8, 26), R.choice(('#ffd23f', '#ffb347', '#fff1b8', '#c9a7ff'))) for _ in range(22)]
def backdrop(c, t):
    for x, y, r, ph in STARS:
        a = 0.35 + 0.35*math.sin(t*2.2 + ph)
        c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, a*0.6); c.fill()
    for x, y, r, sp, col in BOKEH:
        yy = (y - t*sp) % (H + 80) - 40
        gg = cairo.RadialGradient(x, yy, 0, x, yy, r); k = rgb(col)
        gg.add_color_stop_rgba(0, *k, 0.13); gg.add_color_stop_rgba(0.7, *k, 0.06); gg.add_color_stop_rgba(1, *k, 0)
        c.set_source(gg); c.arc(x, yy, r, 0, 2*math.pi); c.fill()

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
def ring(c, x, y, r, col, a, lw=9):
    if a <= 0.01: return
    c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(lw + 8); c.stroke()
    c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(*hexc(col, a)); c.set_line_width(lw); c.stroke()

def bubble(c, x, y, r, a=1.0, outline=None):
    if a <= 0.01 or r < 0.6: return
    if outline is None: outline = r > 11
    if outline:
        c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, 0.9*a)); c.set_line_width(max(3, r*0.16) + 4); c.stroke()
    c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.22*a); c.fill_preserve()
    c.set_source_rgba(1, 1, 1, 0.95*a); c.set_line_width(max(2.2, r*0.16)); c.stroke()
    if r > 3:
        c.arc(x - r*0.35, y - r*0.35, r*0.24, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.95*a); c.fill()

def co2(c, x, y, ang, a=1.0, s=1.0):
    """molecola di anidride carbonica: O = C = O"""
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    for dx, r, col in ((-17, 10, OXY), (17, 10, OXY), (0, 11, CARB)):
        c.arc(dx, 0, r, 0, 2*math.pi); fillstroke(c, col, 4, a)
        c.arc(dx - r*0.3, -r*0.3, r*0.28, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.5*a); c.fill()
    c.restore()

# ---------- il calice (coordinate fisse)
CX, TOP, BOT, RIM = 540, 430, 1150, 150
LIQ = 530
def hw(u):
    u = clamp(u)
    return RIM*(1 + 0.2*math.sin(math.pi*u*0.85))*max(0.0, 1 - u**3.2)**0.5
def ypos(u): return TOP + u*(BOT - TOP)
def bowl_path(c, inset=0.0):
    us = [i/60 for i in range(61)]
    c.new_path()
    for i, u in enumerate(us):
        x, y = CX - max(0, hw(u) - inset), ypos(u)
        (c.move_to if i == 0 else c.line_to)(x, y)
    for u in reversed(us): c.line_to(CX + max(0, hw(u) - inset), ypos(u))
    c.close_path()
def u_at(y): return clamp((y - TOP)/(BOT - TOP))
def sites_default():
    return [(0.40, -1, 0.14, 0.0), (0.62, 1, 0.12, 0.3), (0.80, -1, 0.15, 0.6), (0.50, 1, 0.17, 0.1), (0.93, 0, 0.11, 0.45), (0.72, -1, 0.16, 0.2)]
def site_xy(u, side):
    if side == 0: return CX, ypos(u) - 8
    return CX + side*(hw(u) - 20), ypos(u)
def trains(c, t, sites, a=1.0, t0=-9.0, grow=1.0):
    for (u, side, P, ph) in sites:
        x0, y0 = site_xy(u, side)
        top_ = LIQ + 8
        k0 = int(math.floor((t - 2.2 - ph)/P)); k1 = int(math.floor((t - ph)/P))
        for k in range(k0, k1 + 1):
            te = k*P + ph
            if te < t0 or te > t: continue
            ag = t - te
            y = y0 - (55*ag + 300*ag*ag)
            if y < top_: continue
            r = (3.6 + 9.5*ag)*grow
            x = x0 + 2.5*math.sin(ag*9 + k)
            if side != 0:  # le bolle restano dentro il calice
                lim = hw(u_at(y)) - r - 6
                x = CX + max(-lim, min(lim, x - CX))
            bubble(c, x, y, r, a*seg(ag, 0, 0.05), outline=False)
def flute(c, t, a=1.0, sites=None, surface=True, marks=0.0, t0=-9.0):
    if a <= 0.01: return
    # stelo e base
    c.move_to(CX, BOT - 20); c.line_to(CX, 1330); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(30); c.stroke()
    c.move_to(CX, BOT - 20); c.line_to(CX, 1330); c.set_source_rgba(*hexc(GLASS, 0.75*a)); c.set_line_width(16); c.stroke()
    c.save(); c.translate(CX, 1338); c.scale(1, 0.16); c.arc(0, 0, 160, 0, 2*math.pi); c.restore()
    c.set_source_rgba(*hexc(GLASS, 0.75*a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(8); c.stroke()
    # vino
    c.save(); bowl_path(c, 6); c.clip()
    c.set_source_rgba(1, 1, 1, 0.07*a); c.paint()
    lg = cairo.LinearGradient(0, LIQ, 0, BOT)
    lg.add_color_stop_rgba(0, *rgb(WINE), 0.9*a); lg.add_color_stop_rgba(1, *rgb(WINE2), 0.95*a)
    c.rectangle(0, LIQ, W, H); c.set_source(lg); c.fill()
    # segni incisi sul fondo
    if marks > 0.01:
        for i in range(10):
            an = i/10*2*math.pi; mx, my = CX + 38*math.cos(an), ypos(0.93) - 4 + 9*math.sin(an)
            if marks*10 > i:
                c.save(); c.translate(mx, my)
                for k in range(3):
                    c.move_to(-6, 0); c.line_to(6, 0); c.set_source_rgba(1, 1, 1, 0.95*a); c.set_line_width(3); c.stroke(); c.rotate(math.pi/3)
                c.restore()
    if sites: trains(c, t, sites, a, t0)
    if surface:
        c.move_to(0, LIQ); c.line_to(W, LIQ); c.set_source_rgba(1, 0.97, 0.85, 0.9*a); c.set_line_width(6); c.stroke()
        rr = random.Random(3)
        for i in range(26):
            fx = CX - hw(u_at(LIQ)) + 10 + i*(2*hw(u_at(LIQ)) - 20)/25
            r_ = rr.uniform(4, 9)*(0.85 + 0.15*math.sin(t*3 + i))
            bubble(c, fx, LIQ - 2 + rr.uniform(-3, 3), r_, a*0.9, outline=False)
    c.restore()
    # vetro: contorno e riflesso
    bowl_path(c); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(14); c.stroke()
    bowl_path(c); c.set_source_rgba(*hexc(GLASS, 0.85*a)); c.set_line_width(6); c.stroke()
    c.move_to(CX - hw(0.12) + 30, ypos(0.12))
    for i in range(1, 12):
        u = 0.12 + i*0.05; c.line_to(CX - hw(u) + 30, ypos(u))
    c.set_source_rgba(1, 1, 1, 0.45*a); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

# ---------- lente di ingrandimento (scene 2-4)
LX, LY, LR = 540, 860, 440
def lens_open(t):
    return eio(seg(t, 8.45, 9.1))*(1 - eio(seg(t, 27.62, 27.95)))
WALL = 300  # bordo del vetro dentro la lente
MOL = [(R.uniform(LX - 380, LX + 380), R.uniform(LY - 380, LY + 380), R.uniform(0, 6.28), R.uniform(0.6, 1.3), R.uniform(0, 6.28)) for _ in range(30)]
def mol_pos(i, t):
    x0, y0, ph, sp, an = MOL[i]
    x = x0 + 26*math.sin(t*sp*1.3 + ph) + 14*math.sin(t*sp*2.9 + ph*2)
    y = y0 + 22*math.cos(t*sp*1.1 + ph*1.7) + 12*math.sin(t*sp*3.3 + ph)
    return x, y, an + t*sp*1.5
GROUP = [1, 5, 9, 13, 17, 21, 25]
GC = (560, 780)
# fibra (pelucchio): curva di Bézier attaccata al vetro
F0, F1, F2, F3 = (WALL - 4, 1130), (470, 1140), (570, 1050), (640, 890)
def fib(s):
    m = 1 - s
    x = m**3*F0[0] + 3*m*m*s*F1[0] + 3*m*s*s*F2[0] + s**3*F3[0]
    y = m**3*F0[1] + 3*m*m*s*F1[1] + 3*m*s*s*F2[1] + s**3*F3[1]
    return x, y
def fib_dir(s):
    a_, b_ = fib(max(0, s - 0.01)), fib(min(1, s + 0.01))
    return math.atan2(b_[1] - a_[1], b_[0] - a_[0])
TIPX, TIPY = fib(1.0)
def pocket_end(t):
    return lerp(0.62, 1.0, eio(seg(t, 22.2, 23.6)))
def draw_fiber(c, t, a, s_end=1.0):
    if a <= 0.01: return
    pts = [fib(i/40*s_end) for i in range(41)]
    for col, lw in ((INK, 84), (FIB, 68)):
        c.new_path(); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*hexc(col, a)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_BUTT); c.stroke()
    # canale interno (cavo)
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.set_source_rgba(*hexc('#c9b48e', a)); c.set_line_width(30); c.stroke()
    # piccoli segni della fibra
    for i in range(1, 9):
        s = i/9*s_end; x, y = fib(s); an = fib_dir(s) + math.pi/2
        c.move_to(x + 32*math.cos(an), y + 32*math.sin(an)); c.line_to(x + 21*math.cos(an), y + 21*math.sin(an))
        c.set_source_rgba(*hexc(INK, 0.35*a)); c.set_line_width(4); c.stroke()
def draw_pocket(c, t, a, s0=0.38, s1=0.62, bulge=0.0):
    if a <= 0.01: return
    pts = [fib(lerp(s0, s1, i/24)) for i in range(25)]
    w = 28 + 16*bulge
    for col, lw, al in ((INK, w + 8, 0.7), ('#ffffff', w, 0.95)):
        c.new_path(); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*hexc(col, al*a)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
DET = [23.64 + 0.9*i for i in range(2)] + [25.15 + 0.3*i for i in range(9)]   # bolle che si staccano
def tip_bubble(t):
    """raggio della bolla che si sta gonfiando in punta"""
    for i, d in enumerate(DET):
        st = DET[i - 1] if i > 0 else 23.2
        if st <= t < d: return 34*eio(seg(t, st + 0.05, d)) if i < 2 else 26*seg(t, st, d)
    return 0.0

# ---------- scena 1: calice, bolle in fila, la domanda (0 - 8.5)
S1 = sites_default()
def s_intro(c, t):
    flute(c, t, 1.0, S1)
    # stesso punto
    ra = fade(t, 2.6, 4.15, 0.2)
    if ra > 0.01:
        u, side, P, ph = S1[1]; x0, y0 = site_xy(u, side)
        ring(c, x0 - 4, y0, 34 + 6*math.sin(t*9), YELLOW, ra, 8)
        arrow(c, x0 + 210, y0 + 170, x0 + 40, y0 + 30, YELLOW, w=12, alpha=ra, head=30)
        u2, side2, _, _ = S1[0]; x2, y2 = site_xy(u2, side2)
        ring(c, x2 + 4, y2, 34 + 6*math.sin(t*9 + 1), YELLOW, seg(t, 3.1, 3.3)*ra, 8)

# ---------- scene 2-4: dentro la lente
def s_lens(c, t):
    k = lens_open(t)
    if k <= 0.01: return
    R0 = lerp(30, LR, k); cx, cy = lerp(620, LX, k), lerp(820, LY, k)
    c.save(); c.arc(cx, cy, R0, 0, 2*math.pi); c.clip()
    lg = cairo.LinearGradient(0, LY - LR, 0, LY + LR)
    lg.add_color_stop_rgb(0, *rgb('#f7da86')); lg.add_color_stop_rgb(1, *rgb('#e2b44c'))
    c.set_source(lg); c.paint()
    rr = random.Random(8)
    for i in range(40):  # granelli di luce nel vino
        x, y = rr.uniform(LX - LR, LX + LR), (rr.uniform(LY - LR, LY + LR) - t*12) % (2*LR) + LY - LR
        c.arc(x, y, rr.uniform(1.5, 3), 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.25); c.fill()
    # vetro a sinistra (da 14.0)
    wa = eout(seg(t, 14.0, 14.5))
    wx = lerp(LX - LR - 60, WALL, wa)
    if wa > 0.01:
        gl = cairo.LinearGradient(wx - 200, 0, wx, 0)
        gl.add_color_stop_rgba(0, *rgb('#a9d8ff'), 0.95); gl.add_color_stop_rgba(1, *rgb('#e8f6ff'), 0.95)
        c.rectangle(0, 0, wx, H); c.set_source(gl); c.fill()
        c.move_to(wx, 0); c.line_to(wx, H); c.set_source_rgba(*hexc(INK, 1)); c.set_line_width(8); c.stroke()
        # luccichio che scorre sul bordo liscio
        gy = LY - LR + ((t - 14.3)*420) % (2*LR)
        if t < 16.2:
            gg = cairo.RadialGradient(wx - 8, gy, 0, wx - 8, gy, 60)
            gg.add_color_stop_rgba(0, 1, 1, 1, 0.9); gg.add_color_stop_rgba(1, 1, 1, 1, 0)
            c.set_source(gg); c.arc(wx - 8, gy, 60, 0, 2*math.pi); c.fill()
        # una bollicina prova a nascere sul vetro e sparisce
        pb = seg(t, 14.75, 15.15)*(1 - seg(t, 15.3, 15.7))
        if pb > 0.01: bubble(c, wx + 22, 700, 20*pb, 1.0)
        if 15.3 < t < 16.0:
            pa = fade(t, 15.35, 15.75, 0.15); s = eback(seg(t, 15.35, 15.6))
            c.save(); c.translate(wx + 120, 620); c.scale(s, s); text(c, "PUF!", 0, 0, 52, fill=WHITE, sw=14, alpha=pa); c.restore()
    # molecole di gas
    ma = seg(t, 8.6, 9.0)
    for i in range(len(MOL)):
        x, y, an = mol_pos(i, t)
        al = ma
        if i in GROUP:
            j = GROUP.index(i); gx, gy = GC[0] + 62*math.cos(j/7*2*math.pi + t), GC[1] + 62*math.sin(j/7*2*math.pi + t)
            pull = eio(seg(t, 10.5, 11.6))*(1 - eout(seg(t, 12.05, 12.6)))
            x, y = lerp(x, gx, pull), lerp(y, gy, pull)
        # dal 21.6 il gas entra nella sacca d'aria
        if t > 21.55 and i % 2 == 0:
            st = 21.6 + (i % 12)*0.12
            q = eio(seg(t, st, st + 0.8))
            ps = lerp(0.42, pocket_end(t), (i % 5)/4)
            px, py = fib(min(ps, 0.98))
            x, y = lerp(x, px, q), lerp(y, py, q); al *= 1 - seg(q, 0.85, 1.0)
        # tornano a riempire durante le bolle a raffica
        if t > 24.0 and i % 2 == 0:
            al = ma*seg(t, 24.0 + (i % 7)*0.1, 24.4 + (i % 7)*0.1)*(0.6 + 0.4*math.sin(t*5 + i))
            if t > 25.1:
                ph = (t*1.6 + i*0.37) % 1.0
                sx, sy = MOL[i][0], MOL[i][1]
                x, y = lerp(sx, TIPX - 30, eio(ph)), lerp(sy, TIPY + 20, eio(ph)); al = ma*(1 - ph)*0.9
        if wa > 0.01 and not (t > 21.55 and i % 2 == 0 and t < 24.0):
            x = lerp(x, (wx + 60) + (x - (LX - LR + 40))/(2*LR - 80)*(LX + LR - 60 - (wx + 60)), wa)
        co2(c, x, y, an, al, 1.45)
    # fibra (da 16.0)
    fa = seg(t, 16.0, 16.15)
    grow = eout(seg(t, 16.0, 16.6))
    if fa > 0.01:
        draw_fiber(c, t, fa, max(0.02, grow))
        pa = seg(t, 19.84, 20.1)
        if pa > 0.01:
            pe = pocket_end(t)
            bulge = 0.4*math.sin(math.pi*seg(t, 22.9, 23.6))
            draw_pocket(c, t, pa, 0.38, lerp(0.38, 0.62, eout(seg(t, 19.84, 20.4))) if t < 22.2 else pe, bulge)
    # il gruppo prova a fare la bolla da solo e si sfalda
    ba = seg(t, 11.55, 11.75)*(1 - seg(t, 12.0, 12.1))
    if ba > 0.01:
        r_ = 100 + 5*math.sin(t*30)
        c.arc(*GC, r_, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.9*ba); c.set_line_width(9); c.set_dash([22, 14]); c.stroke(); c.set_dash([])
    if 12.05 < t < 13.0:
        xa = fade(t, 12.08, 12.7, 0.2); xmark(c, GC[0] + 150, GC[1] - 110, xa, 0.9)
    # appiglio: gancio che lampeggia
    ha = fade(t, 12.64, 13.9, 0.2)
    if ha > 0.01:
        s = eback(seg(t, 12.66, 12.95)); c.save(); c.translate(560, 980); c.scale(s, s)
        for col, lw in ((INK, 34), (YELLOW, 18)):
            c.new_path(); c.move_to(0, -120); c.line_to(0, 30); c.arc(-55, 30, 55, 0, math.pi*0.9)
            c.set_source_rgba(*hexc(col, ha)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.arc(0, -130, 22, 0, 2*math.pi); fillstroke(c, YELLOW, 8, ha)
        c.restore()
    # strofinaccio (18.2 - 19.8)
    ta = fade(t, 18.2, 19.75, 0.25)
    if ta > 0.01:
        wig = 40*math.sin(t*9)*seg(t, 18.3, 18.6)
        c.save(); c.translate(760 + wig, 560 - 120*(1 - eout(seg(t, 18.2, 18.55)))); c.rotate(-0.15)
        rrect(c, -130, -80, 260, 160, 22); fillstroke(c, WHITE, 7, ta)
        c.save(); rrect(c, -130, -80, 260, 160, 22); c.clip()
        for i in range(-3, 4):
            c.rectangle(i*44 - 11, -80, 22, 160); c.set_source_rgba(*hexc(BLUE, 0.75*ta)); c.fill()
            c.rectangle(-130, i*44 - 11, 260, 22); c.set_source_rgba(*hexc(BLUE, 0.45*ta)); c.fill()
        c.restore()
        rrect(c, -130, -80, 260, 160, 22); c.set_source_rgba(*hexc(INK, ta)); c.set_line_width(7); c.stroke()
        for i in range(6):  # pelucchi che cadono
            ph = (t*0.9 + i/6) % 1
            fx, fy = -100 + i*40, 90 + ph*160
            c.move_to(fx, fy); c.curve_to(fx + 10, fy + 10, fx - 8, fy + 18, fx + 4, fy + 28)
            c.set_source_rgba(*hexc(FIB, ta*(1 - ph))); c.set_line_width(5); c.stroke()
        c.restore()
    # bolla in punta: si gonfia, si stacca, sale
    if t > 23.2 and t < 27.9:
        r_ = tip_bubble(t)
        an = fib_dir(1.0)
        if r_ > 0.5:
            bx, by = TIPX + (r_ - 4)*math.cos(an), TIPY + (r_ - 4)*math.sin(an)
            bubble(c, bx, by, r_, 1.0)
        for i, d in enumerate(DET):
            ag = t - d
            if ag < 0 or ag > 1.6: continue
            r0 = 34 if i < 2 else 26
            bx = TIPX + r0*math.cos(an) + 6*math.sin(ag*7 + i)
            by = TIPY + r0*math.sin(an) - (120*ag + 380*ag*ag)
            bubble(c, bx, by, r0 + 18*ag, 1.0)
        # sempre da lì
        sa = fade(t, 26.72, 27.6, 0.15)
        if sa > 0.01: ring(c, TIPX, TIPY, 60 + 6*math.sin(t*10), YELLOW, sa, 8)
        # cronometro: ~30 al secondo
        ca = fade(t, 25.15, 26.7, 0.2)
        if ca > 0.01:
            c.save(); c.translate(380, 640); s = eback(seg(t, 25.15, 25.45)); c.scale(s, s)
            c.arc(0, 0, 70, 0, 2*math.pi); fillstroke(c, WHITE, 8, ca)
            an2 = -math.pi/2 + 2*math.pi*seg(t, 25.2, 26.2)
            c.move_to(0, 0); c.line_to(52*math.cos(an2), 52*math.sin(an2)); c.set_source_rgba(*hexc(RED, ca)); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            rrect(c, -16, -100, 32, 26, 8); fillstroke(c, WHITE, 6, ca)
            c.restore()
            pill(c, "1 SECONDO", 380, 760, 36, WHITE, fg=INK, alpha=ca, scale=eback(seg(t, 25.25, 25.55)))
    # etichette dentro la lente
    if 16.0 < t < 18.2:
        pill(c, "PELUCCHIO", 700, 1110, 40, FIB, fg=INK, alpha=fade(t, 16.4, 17.95, 0.2), scale=eback(seg(t, 16.4, 16.7)))
    pa = fade(t, 20.0, 21.5, 0.2)
    if pa > 0.01:
        x, y = fib(0.5)
        arrow(c, x + 60, y - 190, x + 8, y - 40, WHITE, w=12, alpha=pa, head=30)
        pill(c, "ARIA", x + 70, y - 235, 42, WHITE, fg=INK, alpha=pa, scale=eback(seg(t, 20.0, 20.3)))
    c.restore()
    c.arc(cx, cy, R0, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, 1)); c.set_line_width(18); c.stroke()
    c.arc(cx, cy, R0, 0, 2*math.pi); c.set_source_rgba(*hexc('#c8ccd6', 1)); c.set_line_width(9); c.stroke()
    if k < 0.98:
        an = math.radians(50)
        x1, y1 = cx + R0*math.cos(an), cy + R0*math.sin(an)
        c.move_to(x1, y1); c.line_to(x1 + 140*(1 - k), y1 + 140*(1 - k)); c.set_source_rgba(*hexc(INK, 1 - k)); c.set_line_width(40); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

# ---------- scena 5: salendo diventa più grande (27.7 - 29.65)
def s_grow(c, t):
    a = seg(t, 27.75, 28.0)
    if a < 0.01: return
    x0, y0, x1, y1 = 300, 420, 780, 1360
    rrect(c, x0, y0, x1 - x0, y1 - y0, 50); c.save(); c.clip()
    lg = cairo.LinearGradient(0, y0, 0, y1); lg.add_color_stop_rgba(0, *rgb('#f7da86'), a); lg.add_color_stop_rgba(1, *rgb('#e2b44c'), a)
    c.set_source(lg); c.paint()
    # vetro sul fondo con la fibra
    c.rectangle(x0, 1300, x1 - x0, 80); c.set_source_rgba(*hexc('#cfe9ff', a)); c.fill()
    c.move_to(x0, 1300); c.line_to(x1, 1300); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
    c.move_to(520, 1300); c.curve_to(520, 1270, 545, 1260, 540, 1235); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(20); c.stroke()
    c.move_to(520, 1300); c.curve_to(520, 1270, 545, 1260, 540, 1235); c.set_source_rgba(*hexc(FIB, a)); c.set_line_width(11); c.stroke()
    P = 0.13
    for k in range(int((t - 3)/P), int(t/P) + 1):
        te = k*P
        if te > t: continue
        ag = t - te
        y = 1225 - (90*ag + 260*ag*ag)
        if y < y0 - 60: continue
        r = 7 + 26*clamp((1225 - y)/800)
        bubble(c, 540 + 4*math.sin(ag*6 + k), y, r, a)
    c.restore()
    rrect(c, x0, y0, x1 - x0, y1 - y0, 50); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(12); c.stroke()
    ga = seg(t, 28.0, 28.3)
    if ga > 0.01:
        arrow(c, 880, 1250, 880, 560, GREEN, w=14, alpha=ga, head=36)
        pill(c, "PICCOLA", 880, 1300, 34, WHITE, fg=INK, alpha=ga, scale=eback(seg(t, 28.0, 28.3)))
        pill(c, "GRANDE", 880, 500, 40, GREEN, fg=INK, alpha=seg(t, 28.85, 29.05), scale=eback(seg(t, 28.85, 29.15)))

# ---------- scena 6: calici con segni incisi sul fondo (29.65 - 33.35)
SITES_ETCH = [(0.93, 0, 0.11, 0.0)] + [(0.93, 0, 0.13, 0.05*i) for i in range(1, 4)]
def s_etch(c, t):
    a = seg(t, 29.65, 29.95)
    if a < 0.01: return
    z = 1.0 + 0.08*eio(seg(t, 30.0, 30.9))
    c.save(); c.translate(540, 1050); c.scale(z, z); c.translate(-540, -1050)
    marks = seg(t, 31.0, 31.9)
    sites = [(u, s_, P, ph) for (u, s_, P, ph) in SITES_ETCH] if t > 31.9 else []
    flute(c, t, a, None, True, marks)
    # colonna ordinata dai segni
    if t > 31.95:
        c.save(); bowl_path(c, 6); c.clip()
        for i in range(10):
            an = i/10*2*math.pi; mx, my = CX + 38*math.cos(an), ypos(0.93) - 4 + 9*math.sin(an)
            P = 0.16; ph = i*0.037
            for k in range(int((t - 2.2 - ph)/P), int((t - ph)/P) + 1):
                te = k*P + ph
                if te < 31.95 or te > t: continue
                ag = t - te; y = my - (55*ag + 300*ag*ag)
                if y < LIQ + 8: continue
                bubble(c, mx*(1 - 0.25*seg(ag, 0, 1.2)) + CX*0.25*seg(ag, 0, 1.2), y, 2.4 + 7.5*ag, a, outline=False)
        c.restore()
    # raggio laser che incide
    la = fade(t, 30.95, 31.95, 0.12)
    if la > 0.01:
        an = 2*math.pi*seg(t, 31.0, 31.9)
        mx, my = CX + 38*math.cos(an), ypos(0.93) - 4 + 9*math.sin(an)
        for col, lw, al in ((RED, 22, 0.25), (RED, 9, 0.8), ('#ffe0e0', 3, 1.0)):
            c.move_to(mx, 470); c.line_to(mx, my); c.set_source_rgba(*hexc(col, al*la)); c.set_line_width(lw); c.stroke()
        gg = cairo.RadialGradient(mx, my, 0, mx, my, 40); gg.add_color_stop_rgba(0, 1, 0.9, 0.9, la); gg.add_color_stop_rgba(1, 1, 0.3, 0.3, 0)
        c.set_source(gg); c.arc(mx, my, 40, 0, 2*math.pi); c.fill()
    c.restore()
    if 31.95 < t < 33.35:
        sa = fade(t, 32.0, 33.1, 0.2)
        z = 1.08; ring(c, 540, 1050 + (ypos(0.93) - 4 - 1050)*z, 70, YELLOW, sa, 8)

# ---------- scena 7: finale (33.35 - outro)
S7 = sites_default() + [(0.93, 0, 0.12, 0.2)]
def s_final(c, t):
    a = seg(t, 33.35, 33.65)
    if a < 0.01: return
    flute(c, t, a, S7, True, 1.0)
    # festa: coriandoli dorati
    rr = random.Random(77)
    for i in range(40):
        x0 = rr.uniform(0, W); sp = rr.uniform(140, 260); ph = rr.uniform(0, 1)
        y = -40 + ((t - 33.35)*sp + ph*80) % (H + 80) if t > 33.35 else -100
        if y > 1700: continue
        c.save(); c.translate(x0 + 30*math.sin(t*2 + i), y); c.rotate(t*3 + i)
        c.rectangle(-9, -5, 18, 10); c.set_source_rgba(*hexc(rr.choice((YELLOW, ORANGE, '#c9a7ff', GREEN, WHITE)), 0.85*a)); c.fill(); c.restore()

# ---------- UI
WORDS = [w for w in json.load(open('words.json')) if not (w[0].startswith('[') or w[0].endswith(']'))]
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 4.25 < t < 8.5 or 33.3 < t < 35.9: return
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
def buttons(c, t, t_in, t_out, reveal=None):
    a = 1 - seg(t, t_out - 0.2, t_out)
    if t < t_in or a <= 0: return
    rv = seg(t, reveal, reveal + 0.2) if reveal else 0
    for (s_, y, t0, right) in (("NEL VINO", 1420, t_in, False), ("SUL BICCHIERE", 1565, t_in + (1.52 if reveal is None else 0.15), True)):
        if t < t0: continue
        vote = 0.06*math.sin(t*9 + y)*fade(t, 6.9, 8.2, 0.15) if reveal is None else 0
        col = BLUE if rv < 0.5 else (GREEN if right else '#5a6275')
        pill(c, s_, 540, y, 54, col, fg=WHITE if (rv < 0.5 or not right) else INK, alpha=a,
             scale=eback(seg(t, t0, t0 + 0.3))*(1 + vote + (0.1*math.sin(math.pi*seg(t, reveal, reveal + 0.4)) if (right and reveal) else 0)), pad=36)
        if rv > 0: (check if right else xmark)(c, 940, y, a*rv, 0.7)
def ui(c, t):
    pill(c, "PERCHÉ FUNZIONA?", 470, 190, 50, ORANGE, scale=eback(seg(t, 0, 0.35)))
    pill(c, "#17", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 4.3, 6.62, 0.2)
    if a > 0:
        s = eback(seg(t, 4.3, 4.6)); c.save(); c.translate(540, 340); c.scale(s, s); text(c, "DOVE NASCONO?", 0, 0, 84, fill=YELLOW, sw=18, alpha=a); c.restore()
    buttons(c, t, 4.32, 8.5)
    buttons(c, t, 33.36, 35.9, reveal=34.4)
    label(c, t, "LE BOLLICINE DELLO SPUMANTE", 0.1, 2.62, WHITE, size=46)
    label(c, t, "SEMPRE DALLO STESSO PUNTO!", 2.64, 4.3, YELLOW, size=48)
    label(c, t, "QUASI TUTTI SBAGLIANO…", 6.86, 8.5, WHITE, size=50)
    label(c, t, "GAS SCIOLTO NEL VINO", 8.56, 10.46, WHITE, size=52)
    label(c, t, "DA SOLO… NIENTE BOLLA!", 10.48, 12.62, RED, fg=WHITE, size=52)
    label(c, t, "SERVE UN APPIGLIO", 12.64, 14.02, YELLOW, size=54)
    label(c, t, "IL VETRO È TROPPO LISCIO", 14.04, 16.0, BLUE, fg=WHITE, size=50)
    label(c, t, "UN MINUSCOLO PELUCCHIO", 16.04, 18.18, FIB, size=50)
    label(c, t, "DALLO STROFINACCIO", 18.2, 19.82, WHITE, size=52)
    label(c, t, "CON DENTRO UNA SACCA D'ARIA", 19.84, 21.58, WHITE, size=44)
    label(c, t, "IL GAS CI ENTRA…", 21.6, 22.92, WHITE, size=54)
    label(c, t, "…E LA GONFIA", 22.94, 23.62, YELLOW, size=54)
    label(c, t, "LA BOLLA SI STACCA!", 23.64, 25.14, GREEN, size=54)
    label(c, t, "CIRCA 30 AL SECONDO", 25.16, 26.7, ORANGE, fg=WHITE, size=52)
    label(c, t, "SEMPRE DA LÌ", 26.72, 27.74, YELLOW, size=56)
    label(c, t, "SALENDO DIVENTA PIÙ GRANDE", 27.76, 29.66, GREEN, size=46)
    label(c, t, "PER QUESTO ALCUNI CALICI…", 29.68, 31.26, WHITE, size=48)
    label(c, t, "…HANNO SEGNI INCISI SUL FONDO", 31.28, 33.34, YELLOW, size=42)
    label(c, t, "NASCONO SUL BICCHIERE!", 33.36, 35.9, GREEN, size=50)
    if t > 35.92:
        pill(c, "SÌ, LO SAPEVO", 290, 345, 44, BLUE, scale=eback(seg(t, 35.94, 36.24)))
        pill(c, "NO, NON LO SAPEVO", 780, 345, 44, ORANGE, scale=eback(seg(t, 36.1, 36.4)))
def scene(c, fn, t, a, zoom, cx=540, cy=900):
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-cx, -cy)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); backdrop(c, t)
    T = [(s_intro, -1, 9.0), (s_lens, 8.45, 27.95), (s_grow, 27.72, 29.66), (s_etch, 29.62, 33.35), (s_final, 33.33, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.25))*(1 - seg(t, b_, b_ + 0.25))
        if fn is s_lens: al = 1 if 8.45 < t < 28.0 else 0
        if al <= 0: continue
        if fn is s_intro: scene(c, fn, t, al, 0.94 + 0.06*eback(seg(t, 0, 0.5)) + 0.04*seg(t, 0.5, 8.5), 540, 880)
        elif fn is s_lens: scene(c, fn, t, al, 1.0, 540, 880)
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
