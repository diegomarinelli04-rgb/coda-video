import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 41.3, 38.0
R = random.Random(9)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
CRANE, DERR, MINI, STEEL, CONC = '#ffc21a', '#ff7a2e', '#22c7b8', '#c3cfdd', '#9aa3b2'

# ---------- sfondo (una volta): cielo al tramonto, stelle, città lontana
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.LinearGradient(0, 0, 0, H)
for st, col in ((0, '#0f1440'), (0.38, '#2c2f73'), (0.66, '#7a4a8c'), (0.86, '#e07a5f'), (1, '#f4a261')): g.add_color_stop_rgb(st, *rgb(col))
b.set_source(g); b.paint()
STARS = [(R.uniform(0, W), R.uniform(0, 900), R.uniform(1.5, 3.6), R.uniform(0, 6)) for _ in range(70)]
for k in range(3):
    x = -40; col = ('#3a2f6e', '#2a2258', '#1b1640')[k]; base = 1560 + k*120
    while x < W + 40:
        w = R.uniform(70, 150); h = R.uniform(120, 420) - k*40
        b.rectangle(x, base - h, w, H - base + h); b.set_source_rgb(*rgb(col)); b.fill()
        if k == 2:
            for yy in range(int(base - h + 20), H, 34):
                for xx in range(int(x + 14), int(x + w - 14), 28):
                    if R.random() < 0.22: b.rectangle(xx, yy, 12, 16); b.set_source_rgba(1, 0.85, 0.45, 0.55); b.fill()
        x += w + R.uniform(4, 20)
def bg_stars(c, t):
    for x, y, r, p in STARS:
        c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(1, 0.97, 0.85, 0.25 + 0.5*(0.5 + 0.5*math.sin(t*1.8 + p))); c.fill()

def glow(c, x, y, r, col, a):
    if a <= 0.01: return
    g = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(col)
    g.add_color_stop_rgba(0, *k, 0.6*a); g.add_color_stop_rgba(0.4, *k, 0.22*a); g.add_color_stop_rgba(1, *k, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2*math.pi); c.fill()
def fillstroke(c, col, lw=7, a=1):
    c.set_source_rgba(*hexc(col, a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(lw); c.stroke()
def gradstroke(c, x0, y0, x1, y1, cols, lw=7, a=1):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for i, k in enumerate(cols): g.add_color_stop_rgba(i/(len(cols) - 1), *rgb(k), a)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(lw); c.stroke()
def bars(c, segs, col, lw, a=1):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for cc, w in ((INK, lw + 7), (col, lw)):
        c.set_source_rgba(*hexc(cc, a)); c.set_line_width(w)
        for (x0, y0, x1, y1) in segs: c.move_to(x0, y0); c.line_to(x1, y1)
        c.stroke()
def line(c, x0, y0, x1, y1, col=INK, w=4, a=1):
    c.move_to(x0, y0); c.line_to(x1, y1); c.set_source_rgba(*hexc(col, a)); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
def hookblock(c, x, y, s=1, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -16, -6, 32, 30, 7); fillstroke(c, '#ff4d5e', 5, a)
    c.new_path(); c.arc(0, 38, 13, -0.3, math.pi + 0.9); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
    c.restore()

# ---------- pezzi della gru a torre (coordinate locali, unità = px a scala 1)
SEC = 80; MW = 56
def mast_segs(y0, y1, w=MW):
    s = [(-w/2, y0, -w/2, y1), (w/2, y0, w/2, y1)]
    n = max(1, int(round((y0 - y1)/(w*0.9)))); h = (y0 - y1)/n
    for i in range(n):
        ya, yb_ = y0 - i*h, y0 - (i + 1)*h
        s.append((-w/2, ya, w/2, yb_) if i % 2 == 0 else (w/2, ya, -w/2, yb_)); s.append((-w/2, yb_, w/2, yb_))
    return s
def jib_segs(x0, x1, yb_, h0, h1, step=44):
    s = [(x0, yb_, x1, yb_), (x0, yb_ - h0, x1, yb_ - h1)]
    n = max(1, int(abs(x1 - x0)/step)); d = (x1 - x0)/n
    for i in range(n + 1):
        x = x0 + i*d; hh = lerp(h0, h1, i/n)
        s.append((x, yb_, x, yb_ - hh))
        if i < n: s.append((x, yb_ - hh, x + d, yb_))
    return s
def section(c, x, y, s=1, col=CRANE, a=1):
    """un pezzo di torre, (x, y) = centro del lato basso"""
    c.save(); c.translate(x, y); c.scale(s, s); bars(c, mast_segs(0, -SEC), col, 7, a); c.restore()
def crane_top(c, jib=400, cj=170, trolley=300, drop=120, a=1, show_jib=True, show_cab=True, cab_col=CRANE, show_hook=True):
    """parte alta (rotazione, cabina, punta, braccio, controbraccio) con origine sul piano di rotazione"""
    pts = {}
    if show_cab:
        rrect(c, -50, -30, 100, 30, 6); fillstroke(c, '#5d6b80', 6, a)
        bars(c, [(-30, -30, 0, -120), (30, -30, 0, -120), (-22, -60, 22, -60), (-12, -90, 12, -90)], cab_col, 7, a)
        # controbraccio + contrappeso
        bars(c, jib_segs(-50, -cj, -14, 26, 22, 40), cab_col, 6, a)
        c.rectangle(-cj + 4, -10, 62, 64); gradstroke(c, -cj, -10, -cj + 60, 54, ('#c9ced8', CONC, '#6f7787'), 6, a)
        line(c, -cj + 4, 12, -cj + 66, 12, INK, 4, a); line(c, -cj + 4, 32, -cj + 66, 32, INK, 4, a)
        line(c, 0, -120, -cj + 30, -38, INK, 4, a)
        # cabina
        rrect(c, 26, -2, 52, 46, 8); fillstroke(c, cab_col, 6, a)
        rrect(c, 36, 6, 34, 22, 5); c.set_source_rgba(0.6, 0.9, 1, 0.9*a); c.fill()
    if show_jib:
        bars(c, jib_segs(50, jib, -14, 40, 18), cab_col, 6, a)
        line(c, 0, -120, jib*0.62, -14 - lerp(40, 18, (jib*0.62 - 50)/(jib - 50)), INK, 4, a)
        # carrello, cavo, gancio
        rrect(c, trolley - 20, -16, 40, 16, 5); fillstroke(c, '#5d6b80', 4, a)
        if show_hook: line(c, trolley, -4, trolley, drop, INK, 4, a); hookblock(c, trolley, drop, 0.9, a)
        pts['hook'] = (trolley, drop + 40)
    return pts
def tcrane(c, x, yb_, s, n, lift=0, a=1, **kw):
    c.save(); c.translate(x, yb_); c.scale(s, s)
    if n > 0: bars(c, mast_segs(0, -n*SEC), kw.pop('mast_col', CRANE), 7, a)
    else: kw.pop('mast_col', None)
    yt = -n*SEC - lift
    c.translate(0, yt); p = crane_top(c, a=a, **kw); c.restore()
    return {k: (x + s*v[0], yb_ + s*(yt + v[1])) for k, v in p.items()}

# ---------- gru più piccole (a braccio inclinato, tipo derrick)
DL = 250
def derrick(c, x, yb_, s, ang, col, a=1, parts=('base', 'post', 'boom'), drop_to=None):
    """ang in gradi: 0 = braccio verso destra, 180 = verso sinistra"""
    c.save(); c.translate(x, yb_); c.scale(s, s)
    if 'post' in parts:
        bars(c, mast_segs(-24, -160, 30), col, 6, a)
        bars(c, [(-48, -24, 0, -160), (48, -24, 0, -160)], col, 5, a)
    if 'base' in parts:
        rrect(c, -60, -28, 120, 28, 8); gradstroke(c, 0, -28, 0, 0, ('#7d889a', '#5d6b80', '#3f4a5c'), 6, a)
    tip = None
    if 'boom' in parts:
        r = math.radians(ang); ux, uy = math.cos(r), -math.sin(r); px, py = -uy, ux
        x0, y0 = 0, -46; x1, y1 = x0 + DL*ux, y0 + DL*uy
        w0, w1 = 16, 5; segs = [(x0 + px*w0, y0 + py*w0, x1 + px*w1, y1 + py*w1), (x0 - px*w0, y0 - py*w0, x1 - px*w1, y1 - py*w1)]
        for i in range(7):
            k0, k1 = i/7, (i + 1)/7; wa, wb = lerp(w0, w1, k0), lerp(w0, w1, k1); sg = 1 if i % 2 else -1
            segs.append((x0 + DL*ux*k0 + sg*px*wa, y0 + DL*uy*k0 + sg*py*wa, x0 + DL*ux*k1 - sg*px*wb, y0 + DL*uy*k1 - sg*py*wb))
        bars(c, segs, col, 5, a)
        line(c, 0, -160, x1, y1, INK, 4, a)
        c.arc(x0, y0, 9, 0, 2*math.pi); fillstroke(c, '#5d6b80', 4, a)
        tip = (x + s*x1, yb_ + s*y1)
    c.restore()
    if tip and drop_to:
        line(c, tip[0], tip[1], drop_to[0], drop_to[1], INK, 4, a); hookblock(c, drop_to[0], drop_to[1] - 30, 0.8*s, a)
    return tip
def aim(x, s, tx, pivot=None):
    k = clamp((tx - x)/(s*DL), -0.96, 0.96); return math.degrees(math.acos(k))

def building(c, x0, x1, ytop, yb_=H + 40, seed=3, lit_t=None, cut=None):
    c.rectangle(x0, ytop, x1 - x0, yb_ - ytop); gradstroke(c, x0, 0, x1, 0, ('#33407a', '#26306a', '#1a2152'), 8)
    rr = random.Random(seed)
    for yy in range(int(ytop + 40), int(yb_), 62):
        for xx in range(int(x0 + 26), int(x1 - 40), 56):
            on = rr.random(); ph = rr.uniform(0, 6)
            al = 0.85 if on < 0.45 else 0.18
            if lit_t is not None and on < 0.45: al = 0.55 + 0.4*(0.5 + 0.5*math.sin(lit_t*2 + ph))
            c.rectangle(xx, yy, 32, 40); c.set_source_rgba(1, 0.86, 0.45, al) if on < 0.45 else c.set_source_rgba(0.6, 0.75, 1, al); c.fill()
    rrect(c, x0 - 16, ytop - 18, x1 - x0 + 32, 26, 6); fillstroke(c, '#46538f', 6)

def heli(c, x, y, s, t, a=1):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.push_group()
    c.new_path(); c.move_to(40, -6); c.line_to(210, -22); c.line_to(214, 4); c.line_to(40, 26); c.close_path(); fillstroke(c, '#e84a5f', 6)
    c.move_to(196, -20); c.line_to(214, -62); c.line_to(228, -60); c.line_to(214, -6); c.close_path(); fillstroke(c, '#e84a5f', 6)
    c.save(); c.scale(1.35, 1); c.arc(0, 0, 62, 0, 2*math.pi); c.restore(); fillstroke(c, '#ff6b7d', 7)
    c.new_path(); c.arc(-30, -8, 34, math.pi*0.9, math.pi*1.95); c.close_path(); c.set_source_rgba(0.65, 0.9, 1, 0.95); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.set_line_width(5); c.stroke()
    line(c, -40, 62, 60, 62, INK, 7); line(c, -20, 48, -26, 62, INK, 6); line(c, 30, 48, 36, 62, INK, 6)
    line(c, 0, -62, 0, -80, INK, 8)
    sp = (t*28) % 2 - 1
    c.save(); c.translate(0, -84); c.scale(1, 0.18)
    c.arc(0, 0, 170, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.14); c.fill(); c.restore()
    line(c, -170*sp, -84, 170*sp, -84, INK, 9); line(c, -170*sp, -84, 170*sp, -84, '#dfe7f1', 4)
    c.arc(214, -40, 18, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.25); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

def xmark(c, x, y, a, s=1.0):
    for cc, w in ((INK, 26), (RED, 14)):
        c.set_source_rgba(*hexc(cc, a)); c.set_line_width(w*s); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x - 40*s, y - 36*s); c.line_to(x + 40*s, y + 36*s); c.move_to(x + 40*s, y - 36*s); c.line_to(x - 40*s, y + 36*s); c.stroke()
def tick(c, x, y, s, a=1):
    if s <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s); c.arc(0, 0, 60, 0, 2*math.pi); fillstroke(c, GREEN, 8, a)
    c.move_to(-28, 2); c.line_to(-7, 24); c.line_to(30, -22); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke(); c.restore()

# ---------- scena 1: la gru in cima al grattacielo + domanda
def s_intro(c, t):
    building(c, 330, 750, 900, seed=4)
    tr = 300 + 60*math.sin(t*0.9); dr = 150 + 30*math.sin(t*1.3)
    tcrane(c, 480, 892, 1.0, 4, trolley=tr, drop=dr, jib=410)
    q = fade(t, 3.84, 5.0, 0.2)
    if q > 0.01:
        s = eback(seg(t, 3.84, 4.14))*(1 + 0.06*math.sin(t*7)); c.save(); c.translate(230, 640); c.scale(s, s); text(c, "?", 0, 0, 200, fill=YELLOW, sw=22, alpha=q); c.restore()
    # elicottero: arriva, viene bocciato, se ne va
    if t > 7.6:
        k = eout(seg(t, 7.6, 8.5)); kk = eio(seg(t, 9.55, 10.0))
        hx = lerp(-260, 185, k) + lerp(0, -700, kk); hy = 770 + 10*math.sin(t*5) - 120*kk
        heli(c, hx, hy, 0.8, t)
        xa = seg(t, 8.88, 9.05)*(1 - seg(t, 9.5, 9.6))
        if xa > 0: xmark(c, hx + 30, hy, xa, 1.6*eback(seg(t, 8.88, 9.1)))
    p = seg(t, 9.36, 9.6)*(1 - seg(t, 9.85, 10.0))
    if p > 0.01:
        glow(c, 480, 620, 300, GREEN, p*0.6)

# ---------- scena 2: come cresce (pistone + nuovo pezzo di torre)
S2, X2, Y2 = 2.2, 500, 1760
def s_climb(c, t):
    s = S2; sec = SEC*s; n = 3
    lift = sec*eio(seg(t, 13.75, 15.55))
    ytm = Y2 - n*sec                                      # cima della torre esistente
    # tetto dell'edificio in basso
    c.rectangle(-20, Y2 - 6, W + 40, 600); gradstroke(c, 0, Y2, 0, Y2 + 400, ('#3a4889', '#1a2152'), 8)
    # il nuovo pezzo: sale appeso a destra (15.0–16.3), poi scivola nello spazio vuoto (16.45–17.95)
    secx = lerp(900, X2, eio(seg(t, 16.45, 17.95))); secb = lerp(2150, ytm, eio(seg(t, 15.0, 16.3)))
    tr = (secx - X2)/s if t > 14.9 else 330
    tcrane(c, X2, Y2, s, n, lift=lift/s, trolley=tr, drop=200, jib=520, cj=200, show_hook=t < 14.9)
    # telaio di sollevamento (arancione) attorno al pezzo più alto, sale insieme alla testa
    fy0 = ytm + sec - lift; fy1 = ytm - lift - 10
    hi = fade(t, 13.5, 18.4, 0.25)
    for sx in (-1, 1):
        xx = X2 + sx*(MW*s/2 + 26)
        rrect(c, xx - 15, fy1, 30, fy0 - fy1, 8); fillstroke(c, ORANGE, 6)
        # pistone: cilindro sul telaio, stelo lucido fino al gradino fisso sulla torre
        cyl_top = fy0 - 90; rod_end = ytm + sec + 50
        rrect(c, xx + sx*30 - 13, cyl_top, 26, 80, 7); fillstroke(c, '#4a586e', 5)
        c.rectangle(xx + sx*30 - 5, fy0 - 10, 10, rod_end - (fy0 - 10)); gradstroke(c, xx + sx*30 - 5, 0, xx + sx*30 + 5, 0, ('#ffffff', '#c3cfdd', '#7d8aa0'), 3)
        rrect(c, xx + sx*30 - 18, rod_end, 36, 16, 5); fillstroke(c, '#4a586e', 4)
        if hi > 0.01:
            c.rectangle(xx + sx*30 - 8, fy0 - 10, 16, rod_end - (fy0 - 10)); c.set_source_rgba(*hexc(YELLOW, 0.35*hi*(0.6 + 0.4*math.sin(t*9)))); c.fill()
    rrect(c, X2 - MW*s/2 - 40, fy1 - 12, MW*s + 80, 22, 6); fillstroke(c, ORANGE, 6)
    # spazio vuoto evidenziato
    ga = seg(t, 15.3, 15.6)*(1 - seg(t, 17.9, 18.2))
    if ga > 0.01 and lift > 5:
        c.rectangle(X2 - MW*s/2, ytm - lift + 4, MW*s, lift - 8); c.set_source_rgba(*hexc(BLUE, 0.30*ga*(0.75 + 0.25*math.sin(t*8)))); c.fill()
    if t > 14.9:
        ins = t >= 17.95
        sy_ = ytm - lift
        if not ins:
            top = secb - sec
            line(c, secx, sy_, secx, top - 30, INK, 4)
            if top - sy_ > 90: hookblock(c, secx, top - 70, 0.9)
            line(c, secx, top - 30, secx - MW*s/2 + 4, top + 6, INK, 4); line(c, secx, top - 30, secx + MW*s/2 - 4, top + 6, INK, 4)
        glow(c, X2, ytm - sec/2, 210, YELLOW, 0.55*seg(t, 17.95, 18.1)*(1 - seg(t, 18.3, 18.8)))
        c.save(); c.translate(secx, secb); c.scale(s, s); bars(c, mast_segs(0, -SEC), '#fff07a' if not ins else CRANE, 7); c.restore()
        if ins and t < 18.6:
            k = seg(t, 17.95, 18.35)
            for q in range(8):
                an = q*math.pi/4 + 0.3; r0 = 70 + 70*k
                c.move_to(X2 + r0*math.cos(an), ytm - sec/2 + r0*math.sin(an)); c.line_to(X2 + (r0 + 34)*math.cos(an), ytm - sec/2 + (r0 + 34)*math.sin(an))
                c.set_source_rgba(*hexc(YELLOW, 1 - k)); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    # freccia "su" durante la spinta
    ua = fade(t, 13.75, 15.5, 0.2)
    if ua > 0.01: arrow(c, 300, 960 - lift, 300, 740 - lift, GREEN, w=26, alpha=ua, head=58)

# ---------- scena 3: sul tetto, gru sempre più piccole
RY, BX0, BX1 = 1180, 140, 850
XB, XD, XM = 380, 640, 790       # gru grande, derrick arancione, mini derrick
SD, SM = 1.2, 0.8
def lift_path(t, t0, t1, p0, p1, top):
    k = seg(t, t0, t1)
    if k < 0.3: q = eio(k/0.3); return (p0[0], lerp(p0[1], top, q))
    if k < 0.65: q = eio((k - 0.3)/0.35); return (lerp(p0[0], p1[0], q), top)
    q = eio((k - 0.65)/0.35); return (p1[0], lerp(top, p1[1], q))
def piece_jib(c, x, y, s=1, col=CRANE, L=360):
    c.save(); c.translate(x, y); c.scale(s, s); bars(c, jib_segs(-L/2, L/2, 30, 34, 34), col, 6); c.restore()
    line(c, x, y, x - L*s/2 + 10, y + 2*s, INK, 3); line(c, x, y, x + L*s/2 - 10, y + 2*s, INK, 3)
def piece_top(c, x, y, s=1):
    c.save(); c.translate(x, y + 150); c.scale(s, s); crane_top(c, jib=60, cj=170, show_jib=False); c.restore()
def piece_mast(c, x, y, n, s=1, col=CRANE):
    c.save(); c.translate(x, y + n*SEC*s + 10); c.scale(s, s); bars(c, mast_segs(0, -n*SEC), col, 7); c.restore()
def roofscene(c, t):
    building(c, BX0, BX1, RY, seed=7)
    # --- pozzo dell'ascensore in sezione (compare verso la fine)
    ca = seg(t, 30.9, 31.3)
    if ca > 0.01:
        c.push_group()
        c.rectangle(230, RY + 8, 180, H); c.set_source_rgb(*rgb('#0d1233')); c.fill()
        for xx in (246, 394): line(c, xx, RY + 8, xx, H, '#5d6b80', 6)
        c.pop_group_to_source(); c.paint_with_alpha(ca)
    # --- locale macchine dell'ascensore sul tetto
    ha = seg(t, 30.9, 31.3)
    if ha > 0.01:
        c.push_group()
        rrect(c, 205, RY - 210, 230, 214, 10); fillstroke(c, '#46538f', 7)
        text(c, "ASCENSORE", 320, RY - 178, 30, fill=WHITE, sw=8)
        c.pop_group_to_source(); c.paint_with_alpha(ha)
    # cabina
    if ca > 0.01:
        dn = eio(seg(t, 33.95, 35.4))*900
        cy = RY - 150 + dn
        dc = eio(seg(t, 33.55, 33.9))                          # porte che si chiudono
        c.push_group()
        rrect(c, 240, cy, 160, 150, 8); fillstroke(c, '#c3cfdd', 6)
        rrect(c, 254, cy + 12, 132, 126, 6); c.set_source_rgb(*rgb('#eef3f9')); c.fill()
        c.pop_group_to_source(); c.paint_with_alpha(ca)
        # pezzi della mini gru dentro la cabina (dopo il salto)
        if t > 33.2:
            for i, (dx, col) in enumerate(((-38, MINI), (0, '#5d6b80'), (40, MINI))):
                k = seg(t, 33.2 + i*0.1, 33.6 + i*0.1)
                if k >= 1:
                    rrect(c, 320 + dx - 16, cy + 76 - (i % 2)*20, 32, 60 + (i % 2)*20, 6); fillstroke(c, col, 4)
        for sgn in (-1, 1):
            w = 66*dc
            if w > 1:
                x = 320 - w if sgn < 0 else 320
                c.rectangle(x, cy + 12, w, 126); fillstroke(c, '#9aa7b8', 4)
        if t > 33.95:
            al = fade(t, 33.95, 35.3, 0.15)
            if al > 0.01: arrow(c, 520, 1250, 520, 1520, YELLOW, w=26, alpha=al, head=58)
    # --- gru grande (gialla): si smonta 24.3 → 26.4
    jib_on = t < 24.3; top_on = t < 25.25; mast_on = t < 25.95
    SLEW = RY - 6 - 3*SEC
    DEL = ((20.1, 20.95, 'base', XD, RY - 6 - 28*SD), (21.15, 22.0, 'post', XD, RY - 6 - 160*SD), (22.2, 23.05, 'boom', XD + 125*SD, RY - 6 - 46*SD - 40))
    tr, dr, carry = 300, 120, None
    for t0, t1, nm, px, ptop in DEL:
        if t0 - 0.25 <= t < t1 + 0.25:
            tr = px - XB
            k = eio(seg(t, t0, t1)); back = eio(seg(t, t1, t1 + 0.25)); arr = eio(seg(t, t0 - 0.25, t0))
            dfin = ptop - SLEW - 40
            dr = lerp(lerp(120, -30, arr), dfin, k) if t < t1 else lerp(dfin, 60, back)
            if t < t1: carry = (nm, px, SLEW + dr + 40, seg(t, t0 - 0.25, t0))
    if t >= 23.3: tr, dr = 260, 60
    if top_on:
        tcrane(c, XB, RY - 6, 1.0, 3, trolley=tr, drop=dr, jib=420, show_jib=jib_on)
    elif mast_on:
        c.save(); c.translate(XB, RY - 6); bars(c, mast_segs(0, -3*SEC), CRANE, 7); c.restore()
    if carry:
        nm, px, hy, al = carry
        if nm == 'base':
            c.save(); c.translate(px, hy); c.scale(SD, SD); rrect(c, -60, 0, 120, 28, 8); gradstroke(c, 0, 0, 0, 28, ('#7d889a', '#5d6b80', '#3f4a5c'), 6, al); c.restore()
        elif nm == 'post':
            c.save(); c.translate(px, hy); c.scale(SD, SD); bars(c, mast_segs(136, 0, 30), DERR, 6, al); bars(c, [(-48, 136, 0, 0), (48, 136, 0, 0)], DERR, 5, al); c.restore()
        else:
            piece_jib(c, px, hy, SD, DERR, L=DL)
    # --- derrick arancione: arriva a pezzi (20.1–23.1), poi smonta la gialla
    parts = [p for p, t1 in (('base', 20.95), ('post', 22.0), ('boom', 23.05)) if t >= t1]
    dangle, drop = 60, None
    if t >= 23.05:
        dangle = lerp(0, aim(XD, SD, XD - 120), eio(seg(t, 23.05, 23.6)))
    # carichi in volo agganciati al derrick
    load = None
    if 24.3 <= t < 25.25:
        p = lift_path(t, 24.3, 25.25, (XB + 230, RY - 6 - 3*SEC - 30), (900, 1750), RY - 520); load = ('jib', p)
    elif 25.25 <= t < 25.95:
        p = lift_path(t, 25.25, 25.95, (XB, RY - 6 - 3*SEC - 150), (900, 1750), RY - 560); load = ('top', p)
    elif 25.95 <= t < 26.45:
        p = lift_path(t, 25.95, 26.45, (XB, RY - 6 - 3*SEC - 20), (900, 1850), RY - 600); load = ('mast', p)
    if 23.6 <= t < 24.3:
        k = eio(seg(t, 23.7, 24.25)); drop = (lerp(XD - 120, XB + 230, k), lerp(RY - 420, RY - 6 - 3*SEC - 30, k))
    if load: drop = load[1]
    if drop: dangle = aim(XD, SD, drop[0])
    if 26.45 <= t < 27.0: dangle = lerp(aim(XD, SD, 900), 70, eio(seg(t, 26.45, 26.95)))
    # --- mini derrick (teal): arriva 26.4, poi smonta l'arancione 27.2 → 29.1
    if t < 27.75 and parts:
        pp = [p for p in parts if p != 'boom' or t < 27.2]
        derrick(c, XD, RY - 6, SD, dangle, DERR, parts=pp, drop_to=drop if (drop and 'boom' in pp) else None)
    if load:
        nm, (lx, ly) = load
        if nm == 'jib': piece_jib(c, lx, ly, 1.0, L=360)
        elif nm == 'top': piece_top(c, lx, ly)
        else: piece_mast(c, lx, ly, 3)
        if ly > RY - 40 and lx > 880:
            arrow(c, 905, RY + 40, 905, RY + 220, YELLOW, w=20, alpha=0.9, head=44)
    # mini derrick
    if t >= 26.45:
        ms = eback(seg(t, 26.45, 26.8)); mparts = ('base', 'post', 'boom')
        mload = None; mang = 120
        if 27.2 <= t < 27.75:
            p = lift_path(t, 27.2, 27.75, (XD + 90, RY - 6 - 160*SD), (900, 1750), RY - 420); mload = ('boom', p)
        elif 27.75 <= t < 28.55:
            p = lift_path(t, 27.75, 28.55, (XD, RY - 6 - 160*SD - 10), (900, 1750), RY - 420); mload = ('post', p)
        if mload: mang = aim(XM, SM, mload[1][0])
        elif 28.55 <= t < 29.3: mang = lerp(aim(XM, SM, 900), 110, eio(seg(t, 28.55, 29.1)))
        # salto dei pezzi nell'ascensore (33.2)
        if t < 33.2:
            c.save(); c.translate(XM, RY - 6); c.scale(ms, ms); c.translate(-XM, -(RY - 6))
            derrick(c, XM, RY - 6, SM, mang, MINI, drop_to=mload[1] if mload else None)
            c.restore()
        else:
            for i, (nm, w_, h_, col) in enumerate((('boom', 40, 150, MINI), ('base', 90, 30, '#5d6b80'), ('post', 34, 120, MINI))):
                k = seg(t, 33.2 + i*0.1, 33.6 + i*0.1)
                if k >= 1: continue
                x = lerp(XM + (i - 1)*50, 320 + (i - 1)*40, k); y = lerp(RY - 70, RY - 60, k) - 260*math.sin(math.pi*k)
                c.save(); c.translate(x, y); c.rotate(k*math.pi*1.5*(1 if i % 2 else -1)); rrect(c, -w_/2*0.6, -h_/2*0.6, w_*0.6, h_*0.6, 6); fillstroke(c, col, 5); c.restore()
            sp = seg(t, 33.2, 33.5)
            if 0 < sp < 1:
                for q in range(8):
                    an = q*math.pi/4; r0 = 40 + 60*sp
                    c.move_to(XM + r0*math.cos(an), RY - 90 + r0*math.sin(an)); c.line_to(XM + (r0 + 30)*math.cos(an), RY - 90 + (r0 + 30)*math.sin(an))
                    c.set_source_rgba(*hexc(YELLOW, 1 - sp)); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        if mload:
            nm, (lx, ly) = mload
            if nm == 'boom': piece_jib(c, lx, ly, 0.6, DERR, L=250)
            else:
                c.save(); c.translate(lx, ly + 30); c.scale(0.8, 0.8)
                rrect(c, -60, 120, 120, 28, 8); fillstroke(c, '#5d6b80', 5); bars(c, mast_segs(120, -10, 30), DERR, 6); c.restore()
            if ly > RY - 40 and lx > 880: arrow(c, 905, RY + 40, 905, RY + 220, YELLOW, w=20, alpha=0.9, head=44)
    # --- matrioska
    if 29.25 < t < 31.3:
        a = fade(t, 29.3, 30.95, 0.2)
        for i, (x, s, col) in enumerate(((290, 1.0, CRANE), (560, 0.78, DERR), (775, 0.58, MINI))):
            sc = eback(seg(t, 29.32 + i*0.18, 29.62 + i*0.18))*(1 + 0.04*math.sin(t*8 + i))
            if sc > 0.01: doll(c, x, 760 + (1 - s)*90, s*sc*1.05, col, a)
def doll(c, x, y, s, col, a=1):
    c.save(); c.translate(x, y); c.scale(s, s); c.push_group()
    c.new_path(); c.move_to(0, -190)
    c.curve_to(70, -190, 82, -120, 66, -82); c.curve_to(118, -40, 124, 120, 92, 160); c.curve_to(60, 186, -60, 186, -92, 160)
    c.curve_to(-124, 120, -118, -40, -66, -82); c.curve_to(-82, -120, -70, -190, 0, -190); c.close_path(); fillstroke(c, col, 8)
    c.arc(0, -118, 50, 0, 2*math.pi); fillstroke(c, '#ffe0c7', 6)
    for sx in (-18, 18): c.arc(sx, -124, 7, 0, 2*math.pi); c.set_source_rgb(*rgb(INK)); c.fill()
    for sx in (-30, 30): c.arc(sx, -104, 10, 0, 2*math.pi); c.set_source_rgba(1, 0.45, 0.45, 0.6); c.fill()
    c.new_path(); c.arc(0, -108, 16, 0.3, math.pi - 0.3); c.set_source_rgb(*rgb(INK)); c.set_line_width(5); c.stroke()
    c.save(); c.scale(1, 1.15); c.arc(0, 50, 62, 0, 2*math.pi); c.restore(); fillstroke(c, '#fff6e6', 6)
    for q in range(5):
        an = q*2*math.pi/5 - math.pi/2; c.arc(26*math.cos(an), 54 + 26*math.sin(an), 15, 0, 2*math.pi); c.set_source_rgb(*rgb(RED)); c.fill()
    c.arc(0, 54, 12, 0, 2*math.pi); c.set_source_rgb(*rgb(YELLOW)); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

# ---------- scena finale: il grattacielo finito, senza gru
def s_final(c, t):
    building(c, 330, 750, 900, seed=4, lit_t=t)
    k = seg(t, 35.5, 36.0)
    glow(c, 540, 860, 260, YELLOW, 0.6*k*(0.8 + 0.2*math.sin(t*5)))
    s = eback(seg(t, 35.5, 35.85))
    if s > 0.01:
        c.save(); c.translate(540, 800); c.rotate(t*0.8); c.scale(s, s)
        c.new_path()
        for q in range(10):
            r = 60 if q % 2 == 0 else 24; an = q*math.pi/5 - math.pi/2; c.line_to(r*math.cos(an), r*math.sin(an))
        c.close_path(); fillstroke(c, YELLOW, 6); c.restore()

# ---------- UI
WORDS = json.load(open('words.json')); CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 5.0 < t < 9.95: return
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
    pill(c, "#09", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 2.56, 4.95, 0.2)
    if a > 0:
        s = eback(seg(t, 2.56, 2.86)); c.save(); c.translate(540, 340); c.scale(s, s); text(c, "COME SCENDE?", 0, 0, 92, fill=YELLOW, sw=20, alpha=a); c.restore()
    a = 1 - seg(t, 9.75, 10.0)
    if t > 5.2 and a > 0:
        for (s_, y, t0, good) in (("CON UN ELICOTTERO", 1420, 5.2, 0), ("CON UN'ALTRA GRU", 1565, 6.48, 1)):
            if t < t0: continue
            rv = seg(t, 8.88, 9.08)
            pill(c, s_, 540, y, 50, BLUE if not good else GREEN, fg=WHITE if not good else INK, alpha=a*(1 - (0.0 if good else 0.5)*rv), scale=eback(seg(t, t0, t0 + 0.3))*(1 + 0.1*math.sin(math.pi*seg(t, 9.36, 9.76))*good), pad=34)
            if rv > 0 and not good: xmark(c, 540, y, a*rv, 0.9)
    label(c, t, "IN CIMA A UN GRATTACIELO", 0.1, 2.5, WHITE, size=50)
    label(c, t, "L'ELICOTTERO? QUASI MAI!", 7.84, 10.0, RED, WHITE, size=52)
    label(c, t, "MA COME È ARRIVATA LASSÙ?", 10.08, 12.35, YELLOW, size=50)
    label(c, t, "CRESCE DA SOLA!", 12.4, 13.5, GREEN)
    label(c, t, "UN PISTONE LA SPINGE SU", 13.52, 15.85, ORANGE, size=50)
    label(c, t, "+ UN PEZZO DI TORRE", 15.9, 18.75, YELLOW)
    label(c, t, "PER SCENDERE…", 18.88, 20.05, WHITE)
    label(c, t, "SOLLEVA UNA GRU PIÙ PICCOLA", 20.08, 23.55, DERR, size=46)
    label(c, t, "LA PICCOLA SMONTA LA GRANDE", 23.64, 26.35, GREEN, size=46)
    label(c, t, "E UNA ANCORA PIÙ PICCOLA…", 26.43, 29.25, MINI, size=48)
    label(c, t, "COME UNA MATRIOSKA!", 29.3, 31.15, YELLOW)
    label(c, t, "L'ULTIMA SCENDE IN ASCENSORE!", 31.24, 35.3, GREEN, size=44)
    if t > 35.36:
        pill(c, "IO LO SAPEVO", 300, 345, 46, BLUE, scale=eback(seg(t, 35.38, 35.68)))
        pill(c, "NON LO SAPEVO", 790, 345, 46, ORANGE, scale=eback(seg(t, 35.56, 35.86)))
def scene(c, fn, t, a, zoom, cx=540, cy=900):
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-cx, -cy)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); bg_stars(c, t)
    T = [(s_intro, -1, 10.0), (s_climb, 10.0, 18.75), (roofscene, 18.75, 35.3), (s_final, 35.3, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.22))*(1 - seg(t, b_, b_ + 0.22))
        z = 0.82 + 0.18*eback(seg(t, 0, 0.5)) if a < 0 else 1.0
        if fn is roofscene: scene(c, fn, t, al, 1.2, 480, 1000)
        else: scene(c, fn, t, al, z)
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
