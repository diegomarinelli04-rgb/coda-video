import sys, os
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, KIT)
from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 35.55, 32.25
R = random.Random(15)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
CYAN = '#3fd0ff'; STEEL = '#7d8794'; GLASS = '#9fe3ff'; HEAD = '#fff2b0'

# ---------- sfondo: abitacolo di notte, luci della strada che scorrono
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.LinearGradient(0, 0, 0, H)
for st, col in ((0, '#070d24'), (0.5, '#0d1636'), (1, '#161233')): g.add_color_stop_rgb(st, *rgb(col))
b.set_source(g); b.paint()
for _ in range(10):
    x, y, r = R.uniform(0, W), R.uniform(0, H), R.uniform(120, 260)
    gg = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(R.choice((CYAN, '#7a5cff', '#ff8a1f')))
    gg.add_color_stop_rgba(0, *k, 0.06); gg.add_color_stop_rgba(1, *k, 0)
    b.set_source(gg); b.arc(x, y, r, 0, 2*math.pi); b.fill()
BOKEH = [(R.uniform(0, W), R.uniform(0, H), R.uniform(10, 34), R.uniform(30, 90), R.choice(('#ffb347', '#ffd23f', '#ff6b6b', '#9fd8ff'))) for _ in range(22)]
def bokeh(c, t):
    for x, y, r, sp, col in BOKEH:
        xx = (x - t*sp) % (W + 80) - 40
        gg = cairo.RadialGradient(xx, y, 0, xx, y, r); k = rgb(col)
        gg.add_color_stop_rgba(0, *k, 0.14); gg.add_color_stop_rgba(0.7, *k, 0.07); gg.add_color_stop_rgba(1, *k, 0)
        c.set_source(gg); c.arc(xx, y, r, 0, 2*math.pi); c.fill()

def glow(c, x, y, r, col, a):
    if a <= 0.01: return
    g = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(col)
    g.add_color_stop_rgba(0, *k, 0.75*a); g.add_color_stop_rgba(0.35, *k, 0.25*a); g.add_color_stop_rgba(1, *k, 0)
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
def sun(c, x, y, s, a):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s)
    for i in range(8):
        an = i*math.pi/4 + 0.2
        c.move_to(52*math.cos(an), 52*math.sin(an)); c.line_to(74*math.cos(an), 74*math.sin(an))
    c.set_source_rgba(*hexc(YELLOW, a)); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.arc(0, 0, 38, 0, 2*math.pi); fillstroke(c, YELLOW, 7, a); c.restore()
def moon(c, x, y, s, a):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.push_group()
    c.arc(0, 0, 48, 0, 2*math.pi); c.set_source_rgba(*hexc('#dfe6ff')); c.fill()
    c.set_operator(cairo.OPERATOR_CLEAR); c.arc(24, -16, 42, 0, 2*math.pi); c.fill()
    c.pop_group_to_source(); c.paint_with_alpha(a)
    c.restore()

# ---------- specchietto visto di fronte
def headlights(c, cx, cy, sc, glare, a):
    """auto dietro (nel riflesso) con due fari; glare 0..1 = abbagliamento"""
    c.save(); c.translate(cx, cy); c.scale(sc, sc)
    rrect(c, -150, -40, 300, 120, 30); c.set_source_rgba(0.13, 0.16, 0.27, a); c.fill()
    rrect(c, -100, -95, 200, 70, 22); c.set_source_rgba(0.09, 0.11, 0.2, a); c.fill()
    for sx in (-95, 95):
        glow(c, sx, 20, 40 + 260*glare, HEAD, a*(0.5 + 0.5*glare))
        c.arc(sx, 20, 26, 0, 2*math.pi); c.set_source_rgba(1, 0.97, 0.8, a); c.fill()
    if glare > 0.05:
        for sx in (-95, 95):
            for i in range(8):
                an = i*math.pi/4 + 0.4
                L = (90 + 50*(i % 2))*glare
                c.move_to(sx + 30*math.cos(an), 20 + 30*math.sin(an)); c.line_to(sx + (30 + L)*math.cos(an), 20 + (30 + L)*math.sin(an))
            c.set_source_rgba(1, 0.97, 0.8, 0.55*a*glare); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()
def mirror_front(c, cx, cy, t, a, glare, dim=0.0, lever=0.0, xs=1.0):
    """dim: 0 = giorno (riflesso forte), 1 = notte (riflesso debole). lever 0..1 posizione levetta"""
    if a <= 0.01 or xs <= 0.01: return
    c.save(); c.translate(cx, cy); c.scale(xs, 1)
    # attacco al parabrezza
    rrect(c, -34, -300, 68, 190, 24); fillstroke(c, '#2a3246', 8, a)
    Wm, Hm = 820, 300
    rrect(c, -Wm/2 - 22, -Hm/2 - 22, Wm + 44, Hm + 44, 70); fillstroke(c, '#1c2233', 9, a)
    rrect(c, -Wm/2, -Hm/2, Wm, Hm, 54); c.save(); c.clip()
    # riflesso: lunotto, strada di notte, auto che segue
    gg = cairo.LinearGradient(0, -Hm/2, 0, Hm/2)
    gg.add_color_stop_rgba(0, 0.1, 0.14, 0.3, a); gg.add_color_stop_rgba(1, 0.05, 0.06, 0.14, a)
    c.set_source(gg); c.paint()
    c.move_to(-Wm/2, 60); c.line_to(Wm/2, 60); c.line_to(Wm/2, Hm/2); c.line_to(-Wm/2, Hm/2); c.close_path()
    c.set_source_rgba(0.13, 0.13, 0.2, a); c.fill()
    for i in range(5):
        x = -260 + i*130 + ((t*60) % 130)
        c.move_to(x - 10, 95); c.line_to(x + 30, 95); c.set_source_rgba(1, 1, 1, 0.25*a); c.set_line_width(6); c.stroke()
    headlights(c, 0 + 6*math.sin(t*1.3), 40, 0.95, glare, a)
    # cornice del lunotto (dentro l'abitacolo)
    c.set_source_rgba(0.04, 0.05, 0.1, a); c.set_line_width(70); rrect(c, -Wm/2 + 10, -Hm/2 + 10, Wm - 20, Hm - 20, 50); c.stroke()
    # notte: tutto più scuro
    if dim > 0.01: c.set_source_rgba(0.02, 0.02, 0.06, 0.82*dim*a); c.paint()
    # riflesso del vetro
    c.move_to(-Wm/2 + 80, -Hm/2); c.line_to(-Wm/2 + 200, -Hm/2); c.line_to(-Wm/2 + 40, Hm/2); c.line_to(-Wm/2 - 80, Hm/2); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.07*a); c.fill()
    c.restore()
    rrect(c, -Wm/2, -Hm/2, Wm, Hm, 54); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
    # levetta sotto al centro
    c.save(); c.translate(0, Hm/2 + 22); c.rotate(lerp(0.0, 0.0, lever))
    ly = lerp(0, 26, lever)
    rrect(c, -46, -6 + ly*0.2, 92, 54 + ly, 16); fillstroke(c, '#3a4258', 7, a)
    c.move_to(-26, 30 + ly); c.line_to(26, 30 + ly); c.set_source_rgba(1, 1, 1, 0.35*a); c.set_line_width(5); c.stroke()
    c.restore()
    c.restore()

def s_intro(c, t):
    CY = 820
    a = seg(t, 0.0, 0.35)
    wig = 0.0
    if 0.4 < t < 1.6: wig = 0.5 + 0.5*math.sin((t - 0.4)*14)
    glare = 0.9 + 0.1*math.sin(t*5)
    yy = CY + 40*(1 - eback(seg(t, 0, 0.5)))
    mirror_front(c, 540, yy, t, a, glare, 0, wig)
    # cerchio attorno alla levetta
    la = fade(t, 0.35, 2.4, 0.25)
    if la > 0.01:
        r = 90 + 10*math.sin(t*8)
        c.arc(540, yy + 200, r, 0, 2*math.pi); c.set_source_rgba(*hexc(YELLOW, la)); c.set_line_width(10); c.stroke()
        arrow(c, 820, yy + 330, 645, yy + 230, YELLOW, w=12, alpha=la, head=30)
        pill(c, "LEVETTA", 850, yy + 380, 40, YELLOW, fg=INK, alpha=la, scale=eback(seg(t, 0.5, 0.8)))
    q = fade(t, 3.9, 5.4, 0.2)
    if q > 0.01:
        s = eback(seg(t, 3.9, 4.2))*(1 + 0.06*math.sin(t*7))
        c.save(); c.translate(915, 560); c.scale(s, s); text(c, "?", 0, 0, 170, fill=YELLOW, sw=22, alpha=q); c.restore()

# ---------- specchietto visto di lato (cuneo)
def rot(p, o, an):
    x, y = p[0] - o[0], p[1] - o[1]
    return (o[0] + x*math.cos(an) - y*math.sin(an), o[1] + x*math.sin(an) + y*math.cos(an))
def wedge_pts(cx, cy, h, ttop, tbot, an=0.0, piv=None):
    """faccia posteriore verticale a x=cx (prima della rotazione); faccia anteriore inclinata (più spesso in alto)"""
    bt, bb = (cx, cy - h/2), (cx, cy + h/2)
    ft, fb = (cx - ttop, cy - h/2), (cx - tbot, cy + h/2)
    piv = piv or (cx - (ttop + tbot)/4, cy)
    return [rot(p, piv, an) for p in (bt, bb, fb, ft)]
def draw_wedge(c, P, a, silver_glow=0.0, front_glow=0.0, t=0.0):
    bt, bb, fb, ft = P
    # vetro
    c.new_path(); c.move_to(*bt); c.line_to(*bb); c.line_to(*fb); c.line_to(*ft); c.close_path()
    gg = cairo.LinearGradient(ft[0], ft[1], bb[0], bb[1])
    gg.add_color_stop_rgba(0, 0.62, 0.89, 1, 0.55*a); gg.add_color_stop_rgba(1, 0.35, 0.7, 0.95, 0.45*a)
    c.set_source(gg); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
    # strato argentato dietro
    nx, ny = bt[1] - bb[1], bb[0] - bt[0]; L = math.hypot(nx, ny); nx, ny = -nx/L, -ny/L   # normale verso l'esterno (dietro)
    d = 22
    c.new_path(); c.move_to(*bt); c.line_to(*bb); c.line_to(bb[0] + nx*d, bb[1] + ny*d); c.line_to(bt[0] + nx*d, bt[1] + ny*d); c.close_path()
    sg = cairo.LinearGradient(bt[0], bt[1], bb[0], bb[1])
    off = (t*0.3) % 1
    for s, col in ((0, '#9aa4b3'), (0.25, '#f4f7fb'), (0.5, '#aab3c0'), (0.75, '#ffffff'), (1, '#8d97a6')):
        sg.add_color_stop_rgba(clamp((s + off) % 1.0001), *rgb(col), a)
    c.set_source(sg); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(6); c.stroke()
    if silver_glow > 0.01:
        c.move_to(*bt); c.line_to(*bb); c.set_source_rgba(1, 1, 1, 0.9*silver_glow*a); c.set_line_width(16); c.stroke()
    if front_glow > 0.01:
        c.move_to(*ft); c.line_to(*fb); c.set_source_rgba(*hexc(CYAN, 0.95*front_glow*a)); c.set_line_width(14); c.stroke()
        c.move_to(*ft); c.line_to(*fb); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(4); c.stroke()

def isect(p, d, a_, b_):
    """raggio p + s*d con il segmento a_-b_ → (s, punto) o None"""
    ex, ey = b_[0] - a_[0], b_[1] - a_[1]
    den = d[0]*ey - d[1]*ex
    if abs(den) < 1e-9: return None
    s = ((a_[0] - p[0])*ey - (a_[1] - p[1])*ex)/den
    u = ((a_[0] - p[0])*d[1] - (a_[1] - p[1])*d[0])/den
    if s <= 0 or u < 0 or u > 1: return None
    return s, (p[0] + s*d[0], p[1] + s*d[1])
def reflect(d, a_, b_):
    ex, ey = b_[0] - a_[0], b_[1] - a_[1]; L = math.hypot(ex, ey); nx, ny = -ey/L, ex/L
    k = d[0]*nx + d[1]*ny
    return (d[0] - 2*k*nx, d[1] - 2*k*ny)
def beam(c, pts, col, w, a, prog=1.0, dash=None):
    """polilinea disegnata fino a prog (0..1 della lunghezza)"""
    if a <= 0.01 or prog <= 0: return
    Ls = [math.hypot(pts[i+1][0] - pts[i][0], pts[i+1][1] - pts[i][1]) for i in range(len(pts) - 1)]
    tot = sum(Ls); rem = tot*prog
    path = [pts[0]]
    for i, L in enumerate(Ls):
        if rem >= L: path.append(pts[i+1]); rem -= L
        else:
            k = rem/L if L else 0; path.append((lerp(pts[i][0], pts[i+1][0], k), lerp(pts[i][1], pts[i+1][1], k))); break
    for cc, lw, al in ((col, w*3.2, 0.18), (INK, w + 8, 1.0), (col, w, 1.0)):
        if dash: c.set_dash(dash)
        c.new_path(); c.move_to(*path[0])
        for p in path[1:]: c.line_to(*p)
        c.set_source_rgba(*hexc(cc, a*al)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        c.set_dash([])
    # punta di freccia sull'ultimo tratto
    if len(path) >= 2 and prog > 0.05:
        (x1, y1), (x2, y2) = path[-2], path[-1]
        if math.hypot(x2 - x1, y2 - y1) > 30: arrow(c, x1 + (x2 - x1)*0.9, y1 + (y2 - y1)*0.9, x2, y2, col, w=max(4, w*0.6), alpha=a, head=max(22, w*2.2))

# scena 2: anatomia del cuneo (grande, al centro)
AX, AY, AH, ATT, ATB = 650, 900, 680, 210, 64
def s_anatomy(c, t):
    a = seg(t, 6.1, 6.5)
    if a < 0.01: return
    gs = eout(seg(t, 6.1, 6.7))
    P = wedge_pts(AX, AY, AH*gs, ATT*gs, ATB*gs)
    sg = fade(t, 9.4, 12.84, 0.3); fg = fade(t, 12.88, 99, 0.3)
    draw_wedge(c, P, a, sg, fg, t)
    bt, bb, fb, ft = P
    # spessore: SPESSO in alto, SOTTILE in basso
    qa = fade(t, 8.12, 9.4, 0.2)
    if qa > 0.01:
        for (p1, p2, nm, dy) in ((ft, bt, "SPESSO", -70), (fb, bb, "SOTTILE", 70)):
            y = p1[1] + dy*0.55
            c.move_to(p1[0], y); c.line_to(p2[0], y); c.set_source_rgba(*hexc(YELLOW, qa)); c.set_line_width(8); c.stroke()
            for xx in (p1[0], p2[0]): c.move_to(xx, y - 18); c.line_to(xx, y + 18); c.stroke()
            pill(c, nm, (p1[0] + p2[0])/2 - 230, y, 40, YELLOW, fg=INK, alpha=qa, scale=eback(seg(t, 8.12 + (0 if dy < 0 else 0.2), 8.42 + (0 if dy < 0 else 0.2))))
    # raggio forte (dietro)
    src = (40, 560)
    if t > 9.6:
        tgt = ((bt[0] + bb[0])/2, AY - 120)
        d = (tgt[0] - src[0], tgt[1] - src[1]); L = math.hypot(*d); d = (d[0]/L, d[1]/L)
        hit = isect(src, d, bt, bb)
        if hit:
            r = reflect(d, bt, bb); end = (hit[1][0] + r[0]*900, hit[1][1] + r[1]*900)
            ba = fade(t, 9.6, 12.84, 0.25)
            beam(c, [src, hit[1], end], YELLOW, 22, ba, eio(seg(t, 9.9, 11.2)))
            if t > 11.0: pill(c, "QUASI TUTTA LA LUCE", 330, 1180, 42, YELLOW, fg=INK, alpha=ba*seg(t, 11.0, 11.2), scale=eback(seg(t, 11.0, 11.3)))
    # raggio debole (davanti)
    if t > 13.6:
        tgt = ((ft[0] + fb[0])/2, AY - 120)
        d = (tgt[0] - src[0], tgt[1] - src[1]); L = math.hypot(*d); d = (d[0]/L, d[1]/L)
        hit = isect(src, d, fb, ft)
        if hit:
            r = reflect(d, fb, ft); end = (hit[1][0] + r[0]*900, hit[1][1] + r[1]*900)
            ba = fade(t, 13.6, 99, 0.25)
            beam(c, [src, hit[1]], YELLOW, 22, ba*0.5, eio(seg(t, 13.6, 14.2)))
            if t > 14.2: beam(c, [hit[1], end], GLASS, 5, ba, eio(seg(t, 14.2, 15.0)))
        pa = seg(t, 15.4, 15.6)
        if pa > 0.01:
            s = eback(seg(t, 15.4, 15.75))
            c.save(); c.translate(300, 1170); c.scale(s, s)
            text(c, "4%", 0, 0, 170, fill=CYAN, sw=22, alpha=pa)
            c.restore()
            # barra 4% su 100%
            rrect(c, 120, 1290, 360, 44, 22); c.set_source_rgba(1, 1, 1, 0.12*pa); c.fill_preserve(); c.set_source_rgba(*hexc(INK, pa)); c.set_line_width(5); c.stroke()
            rrect(c, 120, 1290, max(22, 360*0.04*eout(seg(t, 15.5, 16.0))), 44, 22); c.set_source_rgba(*hexc(CYAN, pa)); c.fill()

def s_flip(c, t):
    """5.64-6.4: lo specchietto di fronte ruota e si vede di lato"""
    k = eio(seg(t, 5.64, 6.3))
    xs = math.cos(k*math.pi/2)
    if xs > 0.02: mirror_front(c, 540, 820, t, 1.0, 0.9, 0, 0, xs)

# scena 3: schema completo (occhio, fari, soffitto)
MX, MY, MH, MTT, MTB = 870, 870, 400, 170, 40
PIV = (MX - 34, MY)
EYE = (250, 1000)
SRC = (40, 790)
ROOF = 520
TILT = math.atan((MTT - MTB)/MH)          # inclinazione: di notte la faccia davanti diventa verticale
def head(c, x, y, a, squint=0.0):
    c.save(); c.translate(x, y)
    c.arc(-40, 30, 120, 0, 2*math.pi); fillstroke(c, '#f2c29b', 8, a)
    # capelli
    c.new_path(); c.arc(-40, 30, 120, math.pi*1.0, math.pi*1.75); c.line_to(-40, 30); c.close_path(); fillstroke(c, '#4a2f22', 7, a)
    # naso
    c.move_to(76, 10); c.line_to(98, 54); c.line_to(72, 60); fillstroke(c, '#f2c29b', 7, a)
    # occhio
    h = lerp(14, 2, squint)
    c.save(); c.translate(0, -0); c.scale(1, h/14); c.arc(0, 0, 14, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, a)); c.fill(); c.restore()
    c.restore()
def car_frame(c, a, night):
    # tetto + lunotto
    c.move_to(0, ROOF); c.line_to(980, ROOF); c.set_source_rgba(*hexc('#2a3246', a)); c.set_line_width(26); c.stroke()
    c.move_to(0, ROOF); c.line_to(980, ROOF); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(5); c.stroke()
    rrect(c, -40, 600, 120, 330, 24); c.set_source_rgba(0.08, 0.1, 0.2, a); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
    # attacco specchietto al tetto
    c.move_to(MX - 30, ROOF); c.line_to(PIV[0] + 20, MY - 60); c.set_source_rgba(*hexc('#2a3246', a)); c.set_line_width(26); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
def s_diagram(c, t):
    a = seg(t, 16.84, 17.14)
    if a < 0.01: return
    night = seg(t, 18.92, 19.4)
    car_frame(c, a, night)
    # lunotto: sole o fari
    if night < 1: sun(c, 120, 360, 0.9, a*(1 - night))
    if night > 0: moon(c, 120, 360, 1.0, a*night)
    glare_src = night*(0.8 + 0.2*math.sin(t*5))
    for dy in (0, 70):
        if night > 0: glow(c, 30, SRC[1] - 20 + dy, 70 + 120*night, HEAD, a*night)
        c.arc(30, SRC[1] - 20 + dy, 18, 0, 2*math.pi); c.set_source_rgba(1, 0.97, 0.8, a*(0.3 + 0.7*night)); c.fill()
    # rotazione dello specchio (levetta 19.92-20.56, si inclina 21.1-21.8)
    an = TILT*eio(seg(t, 21.1, 21.8))
    P = wedge_pts(MX, MY, MH, MTT, MTB, an, PIV)
    bt, bb, fb, ft = P
    # levetta
    lv = eio(seg(t, 19.92, 20.4))
    lp = rot(((bb[0] + fb[0])/2 - 10, bb[1] + 10), PIV, 0)
    c.save(); c.translate(*lp); c.rotate(lerp(0.35, -0.55, lv))
    rrect(c, -14, 0, 28, 74, 12); fillstroke(c, '#3a4258', 6, a); c.restore()
    if 19.9 < t < 21.0:
        la = fade(t, 19.9, 20.75, 0.15)
        c.arc(lp[0], lp[1] + 40, 70 + 8*math.sin(t*10), 0, 2*math.pi); c.set_source_rgba(*hexc(YELLOW, la)); c.set_line_width(9); c.stroke()
    draw_wedge(c, P, a, 0, fade(t, 24.16, 26.9, 0.3), t)
    # raggi
    d = (EYE[0] - SRC[0], 0)
    # mira: in giorno il riflesso dietro arriva all'occhio
    tgt = (MX, (SRC[1] + EYE[1])/2 - 20)
    d = (tgt[0] - SRC[0], tgt[1] - SRC[1]); L = math.hypot(*d); d = (d[0]/L, d[1]/L)
    hb = isect(SRC, d, bt, bb); hf = isect(SRC, d, fb, ft)
    strong_col = YELLOW
    if hb:
        r = reflect(d, bt, bb)
        # fine del raggio: tetto o occhio/bordo
        end = (hb[1][0] + r[0]*1400, hb[1][1] + r[1]*1400)
        if r[1] < 0:
            s = (ROOF + 14 - hb[1][1])/r[1]; end = (hb[1][0] + r[0]*s, ROOF + 14)
        else:
            s = (EYE[0] + 20 - hb[1][0])/r[0]; end = (EYE[0] + 20, hb[1][1] + r[1]*s)
        sa = fade(t, 17.2, 99, 0.25)
        beam(c, [SRC, hb[1], end], strong_col, 20, sa, eio(seg(t, 17.2, 18.1)) if t < 21.1 else 1.0)
        # spruzzo di luce sul soffitto
        if end[1] <= ROOF + 20: glow(c, end[0], end[1], 110, HEAD, 0.8*seg(t, 21.6, 21.9))
    if hf and t > 24.16:
        r = reflect(d, fb, ft)
        s = (EYE[0] + 20 - hf[1][0])/r[0]; end = (EYE[0] + 20, hf[1][1] + r[1]*s)
        beam(c, [hf[1], end], GLASS, 6, seg(t, 24.16, 24.4), eio(seg(t, 24.2, 25.0)))
    # vista: dall'occhio verso il soffitto (tratteggio)
    va = fade(t, 22.4, 24.1, 0.25)
    if va > 0.01 and hb:
        e0 = (EYE[0] + 30, EYE[1] - 10); vd = (MX - e0[0], (bt[1] + bb[1])/2 + 40 - e0[1]); L = math.hypot(*vd); vd = (vd[0]/L, vd[1]/L)
        hv = isect(e0, vd, bt, bb)
        if hv:
            rv_ = reflect(vd, bt, bb)
            if rv_[1] < 0:
                s = (ROOF + 14 - hv[1][1])/rv_[1]; ce = (hv[1][0] + rv_[0]*s, ROOF + 14)
                c.set_dash([18, 16]); c.move_to(*e0); c.line_to(*hv[1]); c.line_to(*ce)
                c.set_source_rgba(1, 1, 1, 0.75*va); c.set_line_width(6); c.stroke(); c.set_dash([])
        pill(c, "SOFFITTO: BUIO", 600, ROOF - 62, 40, '#2a3246', fg=WHITE, alpha=va, scale=eback(seg(t, 22.48, 22.8)))
    # occhio + abbagliamento
    sq = seg(t, 19.2, 19.5)*(1 - seg(t, 21.5, 21.9))
    if sq > 0.01: glow(c, EYE[0] + 10, EYE[1], 170, HEAD, sq*(0.8 + 0.2*math.sin(t*12)))
    head(c, EYE[0], EYE[1], a, sq)
    if sq > 0.3: pill(c, "ABBAGLIATO!", 300, 1240, 44, RED, fg=WHITE, alpha=sq, scale=eback(seg(t, 19.25, 19.55)))
    ok = fade(t, 26.96, 99, 0.25)*0 + seg(t, 25.2, 25.5)
    if ok > 0.01: pill(c, "SOLO IL 4%", 300, 1240, 44, CYAN, fg=INK, alpha=ok, scale=eback(seg(t, 25.2, 25.5)))
    # etichette GIORNO / NOTTE
    if t < 19.0: pill(c, "GIORNO", 120, 450, 36, YELLOW, fg=INK, alpha=a*(1 - night))
    else: pill(c, "NOTTE", 120, 450, 36, '#dfe6ff', fg=INK, alpha=a*night)

def s_final(c, t):
    a = seg(t, 26.96, 27.3)
    if a < 0.01: return
    glare = lerp(0.9, 0.0, eout(seg(t, 27.1, 27.9)))
    mirror_front(c, 540, 800 + 30*(1 - eback(seg(t, 26.96, 27.4))), t, a, glare, eio(seg(t, 27.1, 27.9))*0.85, 1.0)
    ma = seg(t, 27.5, 27.8)
    moon(c, 905, 560, 0.9*eback(seg(t, 27.5, 27.85)), ma)
    if t > 28.0:
        check(c, 540, 1150, seg(t, 28.0, 28.2), 1.6)

# ---------- UI
WORDS = [w for w in json.load(open('words.json')) if not (w[0].startswith('[') or w[0].endswith(']'))]
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 2.6 < t < 5.62: return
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
    pill(c, "#15", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 1.52, 4.3, 0.2)
    if a > 0:
        s = eback(seg(t, 1.52, 1.82)); c.save(); c.translate(540, 340); c.scale(s, s); text(c, "A COSA SERVE?", 0, 0, 92, fill=YELLOW, sw=20, alpha=a); c.restore()
    a = 1 - seg(t, 5.42, 5.62)
    if t > 2.6 and a > 0:
        rv = seg(t, 5.0, 5.2)
        for (s_, y, t0, right) in (("SERVE A REGOLARLO", 1420, 2.6, False), ("TRUCCO PER LA NOTTE", 1565, 3.76, True)):
            if t < t0: continue
            vote = 0.06*math.sin(t*9 + y)*fade(t, 4.4, 4.98, 0.15)
            col = BLUE if rv < 0.5 else (GREEN if right else '#5a6275')
            pill(c, s_, 540, y, 50, col, fg=WHITE if (rv < 0.5 or not right) else INK, alpha=a,
                 scale=eback(seg(t, t0, t0 + 0.3))*(1 + vote + (0.1*math.sin(math.pi*seg(t, 5.0, 5.4)) if right else 0)), pad=34)
            if rv > 0: (check if right else xmark)(c, 930, y, a*rv, 0.7)
    label(c, t, "SPECCHIETTO RETROVISORE", 0.1, 1.5, WHITE, size=50)
    label(c, t, "QUASI TUTTI SBAGLIANO…", 4.34, 5.62, WHITE, size=50)
    label(c, t, "VISTO DI LATO…", 5.66, 8.1, WHITE, size=54)
    label(c, t, "È UN CUNEO!", 8.12, 9.38, YELLOW, size=58)
    label(c, t, "DIETRO: SPECCHIO VERO", 9.4, 12.84, WHITE, size=50)
    label(c, t, "DAVANTI: SOLO VETRO", 12.88, 16.8, CYAN, size=52)
    label(c, t, "DI GIORNO: RIFLESSO FORTE", 16.84, 18.9, YELLOW, size=46)
    label(c, t, "DI NOTTE: TIRI LA LEVETTA", 18.92, 21.3, '#dfe6ff', size=46)
    label(c, t, "LO SPECCHIO SI INCLINA", 21.32, 24.12, WHITE, size=48)
    label(c, t, "A TE: SOLO IL RIFLESSO DEBOLE", 24.16, 26.92, CYAN, size=42)
    label(c, t, "NIENTE ABBAGLIAMENTO!", 26.96, 29.6, GREEN, size=50)
    if t > 29.66:
        pill(c, "IO LO SAPEVO", 300, 345, 46, BLUE, scale=eback(seg(t, 29.68, 29.98)))
        pill(c, "NON LO SAPEVO", 790, 345, 46, ORANGE, scale=eback(seg(t, 29.86, 30.16)))
def scene(c, fn, t, a, zoom, cx=540, cy=900):
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-cx, -cy)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); bokeh(c, t)
    nd = seg(t, 18.92, 19.4)*(1 - seg(t, 26.9, 27.3))
    if nd > 0.01: c.set_source_rgba(0, 0, 0.03, 0.45*nd); c.paint()
    T = [(s_intro, -1, 5.62), (s_flip, 5.62, 6.35), (s_anatomy, 6.0, 16.8), (s_diagram, 16.8, 26.92), (s_final, 26.92, 99)]
    for fn, a, b_ in T:
        if fn is s_flip:
            if 5.62 <= t < 6.35: scene(c, fn, t, 1.0, 1.0)
            continue
        al = (1 if a < 0 else seg(t, a, a + 0.25))*(1 - seg(t, b_, b_ + 0.25))
        if fn is s_intro: al = 1 - seg(t, 5.6, 5.64)
        if al <= 0: continue
        if fn is s_intro: scene(c, fn, t, al, 0.94 + 0.06*eback(seg(t, 0, 0.5)) + 0.05*seg(t, 0.5, 5.6), 540, 900)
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
