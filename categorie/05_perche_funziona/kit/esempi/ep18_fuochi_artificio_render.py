import sys, os
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, KIT)
from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 40.0, 36.7
R = random.Random(18)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
def mixc(h1, h2, k):
    a, b = rgb(h1), rgb(h2); return '#%02x%02x%02x' % tuple(int(255*lerp(p, q, clamp(k))) for p, q in zip(a, b))
SR_ = '#ff3b4a'; NA = '#ffd23f'; BA = '#3dff8a'; CU = '#3d86ff'; SHELLC = '#b9824e'
FIRE = [SR_, NA, BA, CU]

# ---------- sfondo: cielo di Capodanno con skyline
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.LinearGradient(0, 0, 0, H)
for st, col in ((0, '#04061a'), (0.6, '#0b1030'), (1, '#1b1236')): g.add_color_stop_rgb(st, *rgb(col))
b.set_source(g); b.paint()
for _ in range(8):
    x, y, r = R.uniform(0, W), R.uniform(0, H*0.8), R.uniform(150, 300)
    gg = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(R.choice(('#7a5cff', '#ff3b8a', '#3fd0ff')))
    gg.add_color_stop_rgba(0, *k, 0.05); gg.add_color_stop_rgba(1, *k, 0)
    b.set_source(gg); b.arc(x, y, r, 0, 2*math.pi); b.fill()
# skyline
x = -20
while x < W + 20:
    w = R.uniform(70, 150); h = R.uniform(120, 330)
    b.rectangle(x, H - h, w, h); b.set_source_rgb(*rgb('#070917')); b.fill()
    for wy in range(int(H - h + 24), H - 20, 38):
        for wx in range(int(x + 14), int(x + w - 18), 30):
            if R.random() < 0.28:
                b.rectangle(wx, wy, 12, 16); b.set_source_rgba(1, 0.82, 0.45, R.uniform(0.25, 0.6)); b.fill()
    x += w + R.uniform(0, 12)
STARS = [(R.uniform(0, W), R.uniform(0, H*0.72), R.uniform(1.2, 3.0), R.uniform(0, 6.28)) for _ in range(70)]
def backdrop(c, t):
    for x, y, r, ph in STARS:
        a = 0.3 + 0.3*math.sin(t*2.0 + ph)
        c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, a*0.6); c.fill()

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

# ---------- fuochi d'artificio: particelle senza stato (dipendono solo da t)
def rocket(c, x0, cx, cy, t, t0, a=1.0, dur=0.6):
    if not (t0 - dur <= t < t0) or a <= 0.01: return
    k = eout(seg(t, t0 - dur, t0))
    hx, hy = lerp(x0, cx, k), lerp(1780, cy, k)
    k2 = eout(seg(t - 0.14, t0 - dur, t0)); tx, ty = lerp(x0, cx, k2), lerp(1780, cy, k2)
    lg = cairo.LinearGradient(tx, ty, hx, hy); lg.add_color_stop_rgba(0, 1, 0.8, 0.5, 0); lg.add_color_stop_rgba(1, 1, 0.9, 0.7, 0.9*a)
    c.move_to(tx, ty); c.line_to(hx, hy); c.set_source(lg); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    glow(c, hx, hy, 34, '#ffd9a0', a)

def burst(c, cx, cy, t, t0, col, n=60, R_=330, seed=0, a=1.0, life=2.1, whiten=0.0, x0=None, roc=True, sc=1.0):
    if a <= 0.01: return
    c.save(); c.set_operator(cairo.OPERATOR_ADD); c.set_line_cap(cairo.LINE_CAP_ROUND)
    if roc: rocket(c, cx if x0 is None else x0, cx, cy, t, t0, a)
    age = t - t0
    if 0 <= age <= life:
        colw = mixc(col, '#ffffff', whiten)
        if age < 0.3: glow(c, cx, cy, R_*0.75*(0.6 + age*2), mixc(colw, '#ffffff', 0.4), (1 - age/0.3)*0.9*a)
        fall = 1 - seg(age, life*0.55, life)
        for i in range(n):
            rr = random.Random(seed*7919 + i*31)
            ang = 2*math.pi*i/n + rr.uniform(-0.09, 0.09); sp = R_*rr.uniform(0.72, 1.05)
            def P(q):
                e = 1 - math.exp(-3.2*q); return cx + sp*e*math.cos(ang), cy + sp*e*math.sin(ang) + 80*q*q
            p2 = P(age); p1 = P(max(0, age - 0.22))
            tw = 1.0 if age < life*0.5 else 0.55 + 0.45*math.sin(age*45 + i*1.7)
            al = fall*a*tw
            for lw, aa, cc in ((11*sc, 0.22, colw), (4.6*sc, 0.95, colw)):
                c.set_source_rgba(*hexc(cc, aa*al)); c.set_line_width(lw); c.move_to(*p1); c.line_to(*p2); c.stroke()
            c.arc(p2[0], p2[1], 3.4*sc, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.9*al); c.fill()
    c.restore()

def badge(c, x, y, sym, col, a=1.0, s=1.0, r=62):
    if a <= 0.01 or s <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.arc(0, 0, r, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, 0.92*a)); c.fill_preserve(); c.set_source_rgba(*hexc(col, a)); c.set_line_width(9); c.stroke()
    text(c, sym, 0, 2, r*1.0, fill=col, alpha=a)
    c.restore()

# ---------- scena 1: cielo di fuochi, la domanda (0 - 8.6)
INTRO = [(-0.35, 300, 600, SR_), (0.15, 790, 520, BA), (1.55, 560, 760, CU), (2.5, 250, 470, NA), (3.3, 830, 720, SR_),
         (4.2, 520, 520, BA), (5.1, 260, 760, CU), (5.9, 800, 500, NA), (6.8, 540, 640, SR_), (7.6, 300, 520, BA)]
def s_intro(c, t):
    for i, (t0, x, y, col) in enumerate(INTRO):
        burst(c, x, y, t, t0, col, 56, 250, seed=i + 1, x0=x + (i % 3 - 1)*60)

# ---------- scena 2: dentro il guscio (8.6 - 15.3)
SX, SY, SRAD = 540, 860, 300
STAR_POS = []
for i in range(14):
    an = i/14*2*math.pi - math.pi/2
    STAR_POS.append((SX + 0.76*SRAD*math.cos(an), SY + 0.76*SRAD*math.sin(an), FIRE[i % 4], ('Sr', 'Na', 'Ba', 'Cu')[i % 4]))
GRAINS = [(R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(3, 7)) for _ in range(140)]
TE = 14.52
def s_shell(c, t):
    a = seg(t, 8.6, 8.9)
    if a < 0.01: return
    if t < TE:
        s = eback(seg(t, 8.6, 9.0))
        c.save(); c.translate(SX, SY); c.scale(s, s); c.translate(-SX, -SY)
        # miccia
        fb = seg(t, 13.75, TE)
        fy0, fy1 = SY - SRAD - 140, SY - SRAD + 4
        fy = lerp(fy0, fy1, fb)
        c.move_to(SX, fy); c.line_to(SX, fy1); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(20); c.stroke()
        c.move_to(SX, fy); c.line_to(SX, fy1); c.set_source_rgba(*hexc('#d9c39a', a)); c.set_line_width(10); c.stroke()
        if fb > 0:
            glow(c, SX, fy, 70 + 10*math.sin(t*40), '#ffb347', a); c.arc(SX, fy, 10, 0, 2*math.pi); c.set_source_rgba(1, 1, 0.9, a); c.fill()
        # guscio chiuso
        c.arc(SX, SY, SRAD, 0, 2*math.pi); fillstroke(c, SHELLC, 10, a)
        rg = cairo.RadialGradient(SX - 110, SY - 120, 10, SX, SY, SRAD)
        rg.add_color_stop_rgba(0, 1, 1, 1, 0.28*a); rg.add_color_stop_rgba(1, 0, 0, 0, 0.25*a)
        c.arc(SX, SY, SRAD - 5, 0, 2*math.pi); c.set_source(rg); c.fill()
        # spaccato: si apre dall'alto in basso
        rv = eio(seg(t, 8.95, 9.75))
        if rv > 0:
            c.save(); c.rectangle(0, 0, W, SY - SRAD + 2*SRAD*rv); c.clip()
            c.arc(SX, SY, SRAD - 22, 0, 2*math.pi); c.set_source_rgba(*hexc('#211c26', a)); c.fill()
            c.arc(SX, SY, SRAD - 22, 0, 2*math.pi); c.set_source_rgba(*hexc('#8a5a2e', a)); c.set_line_width(10); c.stroke()
            # polvere nera al centro
            for gx, gy, gr in GRAINS:
                d = math.hypot(gx, gy)
                if d > 1: continue
                c.arc(SX + gx*SRAD*0.5, SY + gy*SRAD*0.5, gr, 0, 2*math.pi); c.set_source_rgba(0.35, 0.33, 0.38, a); c.fill()
            # stelle
            pulse = fade(t, 11.4, 12.4, 0.15)
            for i, (x, y, col, sym) in enumerate(STAR_POS):
                r = 36*(1 + 0.18*pulse*math.sin(math.pi*seg(t, 11.42 + i*0.03, 11.9 + i*0.03)))
                c.arc(x, y, r, 0, 2*math.pi); fillstroke(c, mixc(col, '#2a2a2a', 0.15), 6, a)
                c.arc(x - 10, y - 10, 9, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.35*a); c.fill()
                sa = seg(t, 12.55 + i*0.06, 12.8 + i*0.06)
                if sa > 0: text(c, sym, x, y + 2, 30, fill=WHITE, sw=7, alpha=a*sa)
            c.restore()
            if rv < 1:
                yy = SY - SRAD + 2*SRAD*rv; hw = math.sqrt(max(0, SRAD**2 - (yy - SY)**2))
                c.move_to(SX - hw - 30, yy); c.line_to(SX + hw + 30, yy); c.set_source_rgba(1, 1, 1, 0.9*a); c.set_line_width(5); c.stroke()
        c.restore()
        # frecce e cartellini
        pa = fade(t, 11.42, 13.7, 0.2)
        if pa > 0:
            x, y = STAR_POS[2][0], STAR_POS[2][1]
            arrow(c, 930, 520, x + 30, y - 30, YELLOW, w=12, alpha=pa, head=30)
            pill(c, "STELLE", 900, 470, 46, YELLOW, fg=INK, alpha=pa, scale=eback(seg(t, 11.42, 11.72)))
        pb = fade(t, 9.95, 11.4, 0.2)
        if pb > 0:
            arrow(c, 190, 1290, SX - 60, SY + 60, WHITE, w=12, alpha=pb, head=30)
            pill(c, "POLVERE DA SPARO", 300, 1330, 40, WHITE, fg=INK, alpha=pb, scale=eback(seg(t, 9.95, 10.25)))
    else:
        # esplosione: pezzi del guscio + stelle accese
        age = t - TE
        for i in range(10):
            an = i/10*2*math.pi + 0.2; d = 520*(1 - math.exp(-3*age))
            fa = a*(1 - seg(age, 0.25, 0.7))
            if fa <= 0.01: continue
            c.save(); c.translate(SX + d*math.cos(an), SY + d*math.sin(an) + 200*age*age); c.rotate(an + age*5)
            c.arc(0, 0, SRAD, -0.25, 0.25); c.arc_negative(0, 0, SRAD - 26, 0.25, -0.25); c.close_path()
            c.translate(-SRAD, 0); fillstroke(c, SHELLC, 6, fa); c.restore()
        for k, col in enumerate(FIRE):
            burst(c, SX, SY, t, TE + 0.02*k, col, 18, 470, seed=40 + k, roc=False, sc=1.3)
        if age < 0.35: glow(c, SX, SY, 700*(0.5 + age), '#fff6dd', (1 - age/0.35)*a)
        ba = fade(t, TE + 0.02, 15.1, 0.15)
        if ba > 0:
            s = eback(seg(t, TE, TE + 0.3)); c.save(); c.translate(540, 1180); c.scale(s, s); c.rotate(-0.08)
            text(c, "BOOM!", 0, 0, 130, fill=YELLOW, sw=24, alpha=ba); c.restore()

# ---------- scena 3: l'atomo e l'elettrone che salta (15.3 - 22.85)
NX, NY = 540, 820
ORB = (150, 255, 360)
JUMPS = [(18.06, 18.6, 1), (19.38, 19.95, -1), (20.6, 20.95, 1), (21.45, 21.85, -1)]
def e_radius(t):
    r = ORB[0]
    for t0, t1, d in JUMPS:
        k = eio(seg(t, t0, t1))
        if t >= t0: r = lerp(ORB[0], ORB[2], k) if d > 0 else lerp(ORB[2], ORB[0], k)
    return r
def e_pos(t):
    r = e_radius(t); an = t*2.3*(150/r)**0.5
    return NX + r*math.cos(an), NY + r*math.sin(an)
PHOTONS = [19.95, 21.85]
def flame(c, x, y, s, t, a, ph=0):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s*(1 + 0.08*math.sin(t*13 + ph)))
    for col, k in (('#ff5a1f', 1.0), ('#ffb347', 0.68), ('#fff2b0', 0.38)):
        c.save(); c.scale(k, k)
        c.move_to(0, -170); c.curve_to(30 + 10*math.sin(t*9 + ph), -100, 80, -50, 80, 10); c.curve_to(80, 60, 40, 90, 0, 90)
        c.curve_to(-40, 90, -80, 60, -80, 10); c.curve_to(-80, -50, -30 - 10*math.sin(t*11 + ph), -100, 0, -170); c.close_path()
        c.restore()
        if col == '#ff5a1f': fillstroke(c, col, 7/k, a)
        else: c.set_source_rgba(*hexc(col, a)); c.fill()
    c.restore()
def s_atom(c, t):
    a = seg(t, 15.3, 15.6)
    if a < 0.01: return
    # fiamme sotto: il calore
    fa = a*(1 - seg(t, 19.2, 19.6))
    if fa > 0.01:
        rise = eout(seg(t, 15.3, 15.8))
        for i, dx in enumerate((-150, 0, 150)):
            flame(c, NX + dx, 1330 + 150*(1 - rise), 0.95 if dx else 1.2, t, fa, i*2)
        for i in range(3):
            ph = (t*1.1 + i/3) % 1; yy = 1150 - 260*ph; xx = NX + (i - 1)*120
            c.move_to(xx, yy)
            for k in range(1, 7): c.line_to(xx + 16*math.sin(k*1.4 + t*5), yy - k*14)
            c.set_source_rgba(1, 0.6, 0.25, 0.55*fa*(1 - ph)); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        pill(c, "CALORE", 870, 1240, 44, ORANGE, alpha=fade(t, 15.38, 18.0, 0.2), scale=eback(seg(t, 15.38, 15.7)))
    # orbite
    for i, r in enumerate(ORB):
        c.arc(NX, NY, r, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, (0.22 if i != 1 else 0.12)*a); c.set_line_width(4)
        c.set_dash([14, 14]); c.stroke(); c.set_dash([])
    # nucleo
    rr = random.Random(4)
    for i in range(11):
        an = rr.uniform(0, 6.28); d = rr.uniform(0, 34)
        c.arc(NX + d*math.cos(an), NY + d*math.sin(an), 24, 0, 2*math.pi); fillstroke(c, ('#ff6b6b', '#c8ccd6')[i % 2], 5, a)
    # fotoni: onda di luce che parte quando l'elettrone ricade
    for k, tp in enumerate(PHOTONS):
        age = t - tp
        if 0 <= age < 1.4:
            ex, ey = e_pos(tp)
            an = math.atan2(ey - NY, ex - NX)
            d0 = 40 + 900*age; Lw = 260
            pa = a*(1 - seg(age, 0.9, 1.4))
            c.save(); c.set_operator(cairo.OPERATOR_ADD)
            for lw, al in ((22, 0.25), (8, 1.0)):
                c.new_path()
                for j in range(41):
                    q = j/40; dd = d0 - Lw*q
                    if dd < 0: break
                    amp = 26*math.sin(math.pi*q)
                    px = ex + dd*math.cos(an) - amp*math.sin(dd/22)*math.sin(an)
                    py = ey + dd*math.sin(an) + amp*math.sin(dd/22)*math.cos(an)
                    (c.move_to if j == 0 else c.line_to)(px, py)
                c.set_source_rgba(*hexc(SR_, al*pa)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            c.restore()
            glow(c, ex, ey, 160*(1 - seg(age, 0, 0.5)), SR_, pa)
    # luce: tutto l'atomo si illumina
    la = fade(t, 22.16, 22.6, 0.2)
    if la > 0: glow(c, NX, NY, 520, SR_, 0.7*la)
    # elettrone
    ex, ey = e_pos(t)
    kick = fade(t, 16.0, 16.3, 0.25) + fade(t, 17.95, 18.3, 0.2)
    jumping = any(t0 <= t < t1 for t0, t1, d in JUMPS if d > 0)
    glow(c, ex, ey, 70 + 50*kick + (40 if jumping else 0), '#7fe3ff', a)
    c.arc(ex, ey, 26, 0, 2*math.pi); fillstroke(c, '#4dd2ff', 6, a)
    text(c, "–", ex, ey - 2, 40, fill=INK, alpha=a)
    ea = fade(t, 16.6, 17.95, 0.2)
    if ea > 0:
        pill(c, "ELETTRONE", 300, 1180, 44, '#4dd2ff', fg=INK, alpha=ea, scale=eback(seg(t, 16.6, 16.9)))
        arrow(c, 330, 1120, ex - 30*math.copysign(1, ex - 330), ey + 34, '#4dd2ff', w=10, alpha=ea, head=26)
    # livelli: su = più energia
    ua = fade(t, 18.06, 19.3, 0.2)
    if ua > 0:
        arrow(c, 960, 860, 960, 520, YELLOW, w=14, alpha=ua, head=32)
        text(c, "+", 960, 930, 80, fill=YELLOW, sw=16, alpha=ua)
    da = fade(t, 19.4, 22.1, 0.2)
    if da > 0:
        arrow(c, 960, 520, 960, 860, SR_, w=14, alpha=da, head=32)

# ---------- scena 4: ogni metallo, il suo colore (22.85 - 28.95)
EL = [(24.88, 290, 660, SR_, 'Sr', 'STRONZIO', 'ROSSO'), (25.96, 790, 660, NA, 'Na', 'SODIO', 'GIALLO'),
      (27.04, 290, 1150, BA, 'Ba', 'BARIO', 'VERDE'), (28.08, 790, 1150, CU, 'Cu', 'RAME', 'BLU')]
def s_colors(c, t):
    a = seg(t, 22.85, 23.15)
    if a < 0.01: return
    for i, (t0, x, y, col, sym, name, cname) in enumerate(EL):
        for rep in range(3):
            burst(c, x, y, t, t0 + rep*1.35, col, 46, 210, seed=60 + i*5 + rep, a=a, roc=(rep == 0), x0=x, life=1.6)
        s = eback(seg(t, t0 - 0.02, t0 + 0.3))
        badge(c, x, y, sym, col if t >= t0 else '#8890a6', a, s if t >= t0 - 0.02 else 0)
        pill(c, f"{name} = {cname}", x, y + 140, 34, col, fg=INK if col in (NA, BA) else WHITE, alpha=a*seg(t, t0 + 0.1, t0 + 0.3), scale=eback(seg(t, t0 + 0.1, t0 + 0.4)))
    # anteprima: 4 cerchi grigi prima che arrivino i colori
    for i, (t0, x, y, col, sym, name, cname) in enumerate(EL):
        if t < t0:
            s = eback(seg(t, 23.05 + i*0.1, 23.35 + i*0.1))
            badge(c, x, y, "?", '#8890a6', a*(1 - seg(t, t0 - 0.05, t0)), s)

# ---------- scena 5: il blu è il più difficile (28.95 - 33.4)
def s_blue(c, t):
    a = seg(t, 28.95, 29.25)
    if a < 0.01: return
    wh = eio(seg(t, 31.7, 32.6))
    for rep in range(4):
        t0 = 29.05 + rep*1.05
        burst(c, 480, 760, t, t0, CU, 64, 300, seed=90 + rep, a=a, roc=False, whiten=wh if t0 > 31.0 else 0.0, life=1.8)
    badge(c, 480, 760, "Cu", mixc(CU, '#ffffff', wh), a, eback(seg(t, 29.0, 29.35)))
    # termometro: la fiamma si scalda troppo
    ta = fade(t, 30.6, 33.3, 0.25)
    if ta > 0.01:
        lv = lerp(0.35, 0.97, eout(seg(t, 30.65, 31.7)))
        x, y, h = 900, 1290, 420
        c.save()
        rrect(c, x - 30, y - h, 60, h + 10, 30); c.set_source_rgba(1, 1, 1, 0.92*ta); c.fill_preserve(); c.set_source_rgba(*hexc(INK, ta)); c.set_line_width(8); c.stroke()
        c.arc(x, y, 50, 0, 2*math.pi); fillstroke(c, RED, 8, ta)
        rrect(c, x - 16, y - h*lv + 6, 32, h*lv, 16); c.set_source_rgba(*hexc(RED, ta)); c.fill()
        c.restore()
        if t > 31.6:
            s = eback(seg(t, 31.6, 31.9)); c.save(); c.translate(900, 790); c.scale(s, s)
            c.move_to(0, -80); c.line_to(86, 66); c.line_to(-86, 66); c.close_path(); fillstroke(c, YELLOW, 8, ta)
            text(c, "!", 0, 14, 92, fill=INK, alpha=ta); c.restore()
    # blu → bianco: due campioni
    sa = fade(t, 32.2, 33.3, 0.2)
    if sa > 0:
        s = eback(seg(t, 32.2, 32.5))
        c.save(); c.translate(480, 1180); c.scale(s, s)
        rrect(c, -230, -50, 170, 100, 30); fillstroke(c, CU, 7, sa)
        arrow(c, -40, 0, 50, 0, WHITE, w=12, alpha=sa, head=28)
        rrect(c, 70, -50, 170, 100, 30); fillstroke(c, '#f4f6ff', 7, sa)
        c.restore()

# ---------- scena 6: finale festoso (33.4 - outro)
FIN = [(33.35, 280, 640, SR_), (33.6, 800, 560, BA), (33.95, 540, 820, NA), (34.3, 300, 500, CU), (34.65, 780, 760, SR_),
       (35.0, 540, 560, BA), (35.35, 260, 780, NA), (35.7, 820, 520, CU), (36.05, 540, 700, SR_)]
def s_final(c, t):
    a = seg(t, 33.35, 33.6)
    if a < 0.01: return
    for i, (t0, x, y, col) in enumerate(FIN):
        burst(c, x, y, t, t0, col, 56, 260, seed=120 + i, a=a, x0=x + (i % 3 - 1)*70)
    wa = fade(t, 33.55, 99, 0.2)
    if wa > 0:
        s = eback(seg(t, 33.55, 33.85))
        c.save(); c.translate(540, 1640); c.scale(s, s)
        e = text_ext(c, "I BOTTI? GUARDALI DA LONTANO", 38)
        w_ = e.width + 140; rrect(c, -w_/2, -38, w_, 76, 38); fillstroke(c, '#1b1f3a', 6, wa)
        c.move_to(-w_/2 + 50, -24); c.line_to(-w_/2 + 76, 22); c.line_to(-w_/2 + 24, 22); c.close_path(); fillstroke(c, YELLOW, 4, wa)
        text(c, "!", -w_/2 + 50, 6, 30, fill=INK, alpha=wa)
        text(c, "I BOTTI? GUARDALI DA LONTANO", 35, 0, 38, fill=WHITE, alpha=wa)
        c.restore()

# ---------- UI
WORDS = [w for w in json.load(open('words.json')) if not (w[0].startswith('[') or w[0].endswith(']'))]
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 2.0 < t < 8.6: return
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
    pill(c, "#18", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 2.0, 4.3, 0.2)
    if a > 0:
        s = eback(seg(t, 2.0, 2.3)); c.save(); c.translate(540, 340); c.scale(s, s); text(c, "DA DOVE VIENE IL COLORE?", 0, 0, 68, fill=YELLOW, sw=18, alpha=a); c.restore()
    a = 1 - seg(t, 8.4, 8.6)
    if t > 2.24 and a > 0:
        rv = seg(t, 7.52, 7.72)
        for (s_, y, t0, right) in (("POLVERI COLORATE", 1420, 2.24, False), ("METALLO", 1565, 3.44, True)):
            if t < t0: continue
            vote = (0.07*math.sin(t*9)*fade(t, 4.55, 6.3, 0.15)) if not right else 0
            col = BLUE if rv < 0.5 else (GREEN if right else '#5a6275')
            pill(c, s_, 540, y, 54, col, fg=WHITE if (rv < 0.5 or not right) else INK, alpha=a,
                 scale=eback(seg(t, t0, t0 + 0.3))*(1 + vote + (0.12*math.sin(math.pi*seg(t, 7.75, 8.15)) if right else 0)), pad=38)
            if rv > 0: (check if right else xmark)(c, 930, y, a*rv, 0.7)
    label(c, t, "FUOCHI D'ARTIFICIO", 0.1, 1.95, WHITE, size=54)
    label(c, t, "QUASI TUTTI DICONO…", 4.52, 6.4, WHITE, size=52)
    label(c, t, "E INVECE…", 6.44, 7.5, WHITE, size=56)
    label(c, t, "È METALLO!", 7.52, 8.66, GREEN, size=60)
    label(c, t, "DENTRO IL GUSCIO", 8.69, 11.38, WHITE, size=54)
    label(c, t, "PALLINE CHIAMATE STELLE", 11.41, 12.5, YELLOW, size=50)
    label(c, t, "FATTE CON SALI DI METALLI", 12.52, 14.18, ORANGE, fg=WHITE, size=48)
    label(c, t, "QUANDO ESPLODONO…", 14.2, 15.33, RED, fg=WHITE, size=54)
    label(c, t, "IL CALORE…", 15.36, 16.55, ORANGE, fg=WHITE, size=56)
    label(c, t, "…SPINGE GLI ELETTRONI", 16.58, 18.02, '#4dd2ff', size=52)
    label(c, t, "SALTANO PIÙ IN ALTO!", 18.04, 19.33, YELLOW, size=54)
    label(c, t, "RICADENDO…", 19.36, 20.85, WHITE, size=56)
    label(c, t, "…RESTITUISCONO L'ENERGIA", 20.88, 22.12, WHITE, size=48)
    label(c, t, "SOTTO FORMA DI LUCE!", 22.14, 22.86, SR_, fg=WHITE, size=54)
    label(c, t, "OGNI METALLO, IL SUO COLORE", 22.88, 28.93, WHITE, size=46)
    label(c, t, "IL BLU È IL PIÙ DIFFICILE", 28.96, 30.58, CU, fg=WHITE, size=50)
    label(c, t, "FIAMMA TROPPO CALDA…", 30.6, 32.14, RED, fg=WHITE, size=52)
    label(c, t, "…DIVENTA BIANCO!", 32.16, 33.4, WHITE, size=56)
    if t > 34.12:
        pill(c, "SÌ, LO SAPEVO", 290, 345, 44, BLUE, scale=eback(seg(t, 34.14, 34.44)))
        pill(c, "NO, NON LO SAPEVO", 780, 345, 44, ORANGE, scale=eback(seg(t, 34.32, 34.62)))
def scene(c, fn, t, a, zoom, cx=540, cy=900):
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-cx, -cy)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); backdrop(c, t)
    T = [(s_intro, -1, 8.6), (s_shell, 8.6, 15.3), (s_atom, 15.3, 22.85), (s_colors, 22.85, 28.95), (s_blue, 28.95, 33.4), (s_final, 33.4, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.25))*(1 - seg(t, b_, b_ + 0.25))
        if al <= 0: continue
        if fn is s_intro: scene(c, fn, t, al, 0.94 + 0.06*eback(seg(t, 0, 0.5)) + 0.04*seg(t, 0.5, 8.6), 540, 900)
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
