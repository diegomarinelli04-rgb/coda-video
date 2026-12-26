import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 35.9, 32.57
R = random.Random(13)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
def smooth(x): x = clamp(x); return x*x*(3 - 2*x)
def mixc(a, b, k): return tuple(lerp(x, y, k) for x, y in zip(rgb(a), rgb(b)))
CAPC, INKC, AIR, CYAN = '#2f6bff', '#1e3fd8', '#bfe9ff', '#3fd0ff'
BARREL = '#dfeaf7'

# ---------- sfondo: quaderno a quadretti di notte
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.LinearGradient(0, 0, 0, H)
for st, col in ((0, '#0a1230'), (0.6, '#0f1a3d'), (1, '#16173f')): g.add_color_stop_rgb(st, *rgb(col))
b.set_source(g); b.paint()
for x in range(0, W + 1, 60):
    b.move_to(x + 0.5, 0); b.line_to(x + 0.5, H)
for y in range(0, H + 1, 60):
    b.move_to(0, y + 0.5); b.line_to(W, y + 0.5)
b.set_source_rgba(0.55, 0.7, 1, 0.07); b.set_line_width(2); b.stroke()
b.move_to(130, 0); b.line_to(130, H); b.set_source_rgba(1, 0.35, 0.45, 0.12); b.set_line_width(4); b.stroke()
for _ in range(14):
    x, y, r = R.uniform(0, W), R.uniform(0, H), R.uniform(80, 200)
    gg = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(R.choice((CAPC, CYAN, '#7a5cff')))
    gg.add_color_stop_rgba(0, *k, 0.07); gg.add_color_stop_rgba(1, *k, 0)
    b.set_source(gg); b.arc(x, y, r, 0, 2*math.pi); b.fill()
DUST = [(R.uniform(0, W), R.uniform(0, H), R.uniform(0, 6), R.uniform(1.5, 3)) for _ in range(30)]
def dust(c, t):
    for x, y, ph, r in DUST:
        a = 0.5 + 0.5*math.sin(t*1.7 + ph)
        c.arc(x, (y - t*12) % H, r, 0, 2*math.pi); c.set_source_rgba(0.8, 0.9, 1, 0.3*a); c.fill()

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
def check(c, x, y, a, s=1.0):
    for cc, w in ((INK, 26), (GREEN, 14)):
        c.set_source_rgba(*hexc(cc, a)); c.set_line_width(w*s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(x - 36*s, y); c.line_to(x - 10*s, y + 28*s); c.line_to(x + 40*s, y - 30*s); c.stroke()
def ring(c, x, y, r, col, a, lw=8):
    if a <= 0.01: return
    c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(lw + 8); c.stroke()
    c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(*hexc(col, a)); c.set_line_width(lw); c.stroke()

# ---------- la penna (coordinate locali: punta verso +y, lunghezza ~940)
class XF:
    def __init__(s, cx, cy, sc, th): s.cx, s.cy, s.sc, s.th = cx, cy, sc, th
    def __call__(s, x, y):
        co, si = math.cos(s.th), math.sin(s.th)
        return s.cx + s.sc*(x*co - y*si), s.cy + s.sc*(x*si + y*co)
    def apply(s, c): c.translate(s.cx, s.cy); c.rotate(s.th); c.scale(s.sc, s.sc)
HOLE_SIDE = (40, -60)      # buchino sul fianco
CAP_TOP = (0, 505)         # buchino del tappo (tappo infilato sulla punta)
def cap_shape(c, y0, y1, w=108):
    # tappo: aperto a y0, chiuso e arrotondato a y1 (y1 > y0)
    c.new_path(); c.move_to(-w/2, y0); c.line_to(-w/2, y1 - w*0.35)
    c.curve_to(-w/2, y1 - 4, -w*0.2, y1, 0, y1); c.curve_to(w*0.2, y1, w/2, y1 - 4, w/2, y1 - w*0.35)
    c.line_to(w/2, y0); c.close_path()
def draw_cap_local(c, y0, y1, hole_glow=0.0, a=1.0):
    cap_shape(c, y0, y1); fillstroke(c, CAPC, 8, a)
    # riflesso
    c.move_to(-34, y0 + 20); c.line_to(-34, y1 - 60); c.set_source_rgba(1, 1, 1, 0.35*a); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    # clip
    rrect(c, 46, y0 + 30, 26, (y1 - y0)*0.62, 12); fillstroke(c, CAPC, 6, a)
    # buchino in cima
    c.save(); c.translate(0, y1 - 3); c.scale(1, 0.55)
    c.arc(0, 0, 15, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, a)); c.fill(); c.restore()
    if hole_glow > 0.01: glow(c, 0, y1, 90, YELLOW, hole_glow*a)
def pen(c, xf, t, cap_on=True, ink_top=-250, cut=0.0, side_glow=0.0, cap_glow=0.0, plug=0.0, a=1.0):
    if a <= 0.01: return
    c.save(); xf.apply(c); c.push_group()
    # tappo di coda
    rrect(c, -36, -478, 72, 60, 18); fillstroke(c, CAPC, 7)
    # cono anteriore + punta in ottone
    c.new_path(); c.move_to(-46, 300); c.line_to(-17, 405); c.line_to(17, 405); c.line_to(46, 300); c.close_path()
    c.set_source_rgba(*rgb(BARREL), 0.9); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.set_line_width(7); c.stroke()
    c.new_path(); c.move_to(-15, 400); c.line_to(-6, 462); c.line_to(6, 462); c.line_to(15, 400); c.close_path(); fillstroke(c, '#d9b15a', 5)
    c.arc(0, 466, 7, 0, 2*math.pi); fillstroke(c, '#c9ced8', 3)
    # fusto trasparente esagonale
    rrect(c, -46, -430, 92, 734, 10)
    c.set_source_rgba(*rgb(BARREL), 0.55 + 0.25*(1 - cut)); c.fill()
    # refill: tubicino con inchiostro
    rrect(c, -13, -415, 26, 760, 8); c.set_source_rgba(1, 1, 1, 0.75); c.fill_preserve(); c.set_source_rgba(*hexc(INK, 0.8)); c.set_line_width(4); c.stroke()
    it = clamp(ink_top, -410, 330)
    rrect(c, -9, it, 18, 352 - it, 6); c.set_source_rgba(*rgb(INKC), 1); c.fill()
    # facce dell'esagono e contorno
    for x in (-16, 16):
        c.move_to(x, -425); c.line_to(x, 298); c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(4); c.stroke()
    rrect(c, -46, -430, 92, 734, 10); c.set_source_rgba(*hexc(INK)); c.set_line_width(8); c.stroke()
    c.move_to(-30, -400); c.line_to(-30, 280); c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    # buchino sul fianco
    hx, hy = HOLE_SIDE
    if side_glow > 0.01: glow(c, hx, hy, 80, YELLOW, side_glow)
    c.save(); c.translate(hx - 6, hy); c.scale(0.55, 1); c.arc(0, 0, 13, 0, 2*math.pi); c.set_source_rgba(*hexc(INK)); c.fill(); c.restore()
    if plug > 0.01:
        c.save(); c.translate(hx - 4, hy); s = eback(clamp(plug)); c.scale(s, s)
        c.arc(0, 0, 24, 0, 2*math.pi); fillstroke(c, RED, 5); c.restore()
    if cap_on: draw_cap_local(c, 230, 505, cap_glow)
    c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()

# ---------- scena 1: la penna col tappo, la domanda
def s_intro(c, t):
    pop = eback(seg(t, 0.05, 0.5))
    wob = 0.06*math.sin(t*2.2)*(1 - seg(t, 1.0, 2.0))
    xf = XF(540, 950 + 30*(1 - pop), 0.8*pop, math.pi + wob)
    hg = fade(t, 0.5, 7.2, 0.3)*(0.75 + 0.25*math.sin(t*7))
    pen(c, xf, t, cap_on=True, cap_glow=hg)
    hx, hy = xf(*CAP_TOP)
    ra = fade(t, 0.55, 7.2, 0.25)
    if ra > 0.01:
        rr = 70 + 8*math.sin(t*6)
        ring(c, hx, hy, rr, YELLOW, ra)
        arrow(c, hx + 250, hy - 40, hx + rr + 18, hy - 6, YELLOW, w=14, alpha=ra*seg(t, 0.7, 0.95), head=34)
    q = fade(t, 2.28, 7.2, 0.2)
    if q > 0.01:
        s = eback(seg(t, 2.28, 2.58))*(1 + 0.06*math.sin(t*7))
        c.save(); c.translate(860, 900); c.scale(s, s); text(c, "?", 0, 0, 200, fill=YELLOW, sw=22, alpha=q); c.restore()

# ---------- scena 2: il tappo va di traverso → l'aria passa dal buco
AIRP = [(R.uniform(-1, 1), R.uniform(0, 1), R.uniform(0.7, 1.2)) for _ in range(46)]
def section_cap(c, x, y, s, a=1.0, hole_glow=0.0):
    """tappo in sezione: si vede il canale interno e il buco in cima (verso -y)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    w, y0, y1 = 108, 150, -150
    # pareti
    c.new_path(); c.move_to(-w/2, y0); c.line_to(-w/2, y1 + 40); c.curve_to(-w/2, y1 + 4, -w*0.25, y1, -14, y1)
    c.line_to(-14, y1 + 22); c.curve_to(-30, y1 + 26, -w/2 + 18, y1 + 40, -w/2 + 18, y1 + 60); c.line_to(-w/2 + 18, y0); c.close_path()
    fillstroke(c, CAPC, 6, a)
    c.new_path(); c.move_to(w/2, y0); c.line_to(w/2, y1 + 40); c.curve_to(w/2, y1 + 4, w*0.25, y1, 14, y1)
    c.line_to(14, y1 + 22); c.curve_to(30, y1 + 26, w/2 - 18, y1 + 40, w/2 - 18, y1 + 60); c.line_to(w/2 - 18, y0); c.close_path()
    fillstroke(c, CAPC, 6, a)
    if hole_glow > 0.01: glow(c, 0, y1, 70, YELLOW, hole_glow*a)
    c.restore()
def s_airway(c, t):
    TX, TW = 540, 146         # tubo (trachea, schematica)
    top, bot = 470, 1340
    tin = eout(seg(t, 7.6, 8.1))
    if tin < 0.01: return
    c.save(); c.translate(0, 80*(1 - tin))
    for sg in (-1, 1):
        x0 = TX + sg*(TW/2 + 28)
        rrect(c, x0 - 28, top, 56, bot - top, 28); fillstroke(c, '#ff9fb2', 7, tin)
        for k in range(9):
            yy = top + 40 + k*(bot - top - 80)/8
            c.move_to(x0 - 20, yy); c.line_to(x0 + 20, yy); c.set_source_rgba(*hexc('#e2607c', tin)); c.set_line_width(5); c.stroke()
    ta = fade(t, 8.3, 16.0, 0.3)
    if ta > 0.01:
        c.save(); c.translate(TX - 200, 1250); c.rotate(-math.pi/2); text(c, "TRACHEA", 0, 0, 34, fill='#ffc4d0', sw=8, alpha=ta*0.85); c.restore()
    # il tappo cade dentro e si incastra
    CY = 800
    drop = eout(seg(t, 8.12, 9.0)); bounce = 10*math.sin(seg(t, 9.0, 9.4)*math.pi)
    cy = lerp(300, CY, drop) + bounce
    hg = fade(t, 10.08, 12.0, 0.3)*(0.8 + 0.2*math.sin(t*8))
    # aria: sale dal basso; prima del buco si ferma sotto il tappo
    flow = seg(t, 10.08, 10.5)
    for u, ph, sp in AIRP:
        k = (ph + t*0.32*sp) % 1
        y = bot - 40 - k*(bot - top - 60)
        x = TX + u*(TW/2 - 20)
        if y < cy + 150:  # sotto il tappo o oltre
            if flow < 0.5: y = cy + 160 + 25*abs(math.sin(t*3 + ph*9)); x = TX + u*(TW/2 - 20)
            elif y > cy - 150: x = TX + u*12  # passa nel canale del tappo
        if y < top + 10: continue
        aa = 0.85*tin*(1 if t > 9.4 else seg(t, 8.6, 9.4))
        c.arc(x, y, 9*sp, 0, 2*math.pi); c.set_source_rgba(*rgb(AIR), aa); c.fill()
    section_cap(c, TX, cy, 1.35, 1, hg)
    if flow > 0.5:
        fa = fade(t, 10.2, 15.9, 0.3)
        for i in range(3):
            ph = (t*1.4 + i/3) % 1
            arrow(c, TX, cy - 210 - 150*ph, TX, cy - 260 - 150*ph, CYAN, w=12, alpha=fa*(1 - ph), head=30)
    # blocco prima del buco
    ba = fade(t, 9.1, 10.04, 0.15)
    if ba > 0.01:
        s = eback(seg(t, 9.1, 9.35)); c.save(); c.translate(TX + 260, cy + 200); c.scale(s, s)
        text(c, "?", 0, 0, 120, fill=RED, sw=18, alpha=ba); c.restore()
    c.restore()
    # contatore 8 L/min
    ma = fade(t, 11.96, 13.8, 0.2)
    if ma > 0.01:
        n = int(round(8*eio(seg(t, 12.0, 12.8))))
        s = eback(seg(t, 11.96, 12.26)); c.save(); c.translate(860, 1080); c.scale(s, s)
        rrect(c, -150, -105, 300, 210, 40); fillstroke(c, '#10204a', 7, ma)
        text(c, f"{n}", 0, -22, 120, fill=YELLOW, sw=16, alpha=ma)
        text(c, "LITRI/MIN", 0, 66, 40, fill=WHITE, sw=10, alpha=ma); c.restore()
    # scudo della norma
    sa = fade(t, 13.84, 16.1, 0.2)
    if sa > 0.01:
        s = eback(seg(t, 13.84, 14.2)); c.save(); c.translate(850, 1060); c.scale(s, s); c.rotate(0.08*math.sin(t*2))
        c.new_path(); c.move_to(0, -170); c.curve_to(70, -130, 130, -140, 150, -140); c.line_to(150, 10)
        c.curve_to(150, 100, 60, 160, 0, 190); c.curve_to(-60, 160, -150, 100, -150, 10); c.line_to(-150, -140)
        c.curve_to(-130, -140, -70, -130, 0, -170); c.close_path(); fillstroke(c, GREEN, 9, sa)
        text(c, "ISO", 0, -50, 62, fill=INK, alpha=sa); text(c, "11540", 0, 22, 58, fill=INK, alpha=sa)
        check(c, 0, 105, sa*seg(t, 14.8, 15.0), 0.8)
        c.restore()

# ---------- scena 3: il buchino sul fianco, si scrive
def wxf(t):
    mv = eio(seg(t, 20.4, 24.4))
    stuck = 6*math.sin(t*38)*fade(t, 26.0, 26.9, 0.1)
    base = lerp(470, 700, mv)
    wr = fade(t, 20.5, 24.3, 0.2)
    return XF(base + 14*math.sin(t*9)*wr + stuck, 860 + 9*math.sin(t*13.5)*wr - 5*abs(math.sin(t*4.2))*wr, 0.82, 0.3)
def tip(t):
    return wxf(t)(0, 470)
PAPER_Y = 1255
def s_side(c, t):
    ein = eout(seg(t, 16.4, 17.0))
    # foglio
    pa = seg(t, 19.9, 20.4)
    if pa > 0.01:
        c.save(); c.translate(0, 60*(1 - pa))
        rrect(c, 150, PAPER_Y - 20, 780, 170, 14); fillstroke(c, '#f5f1e6', 7, pa)
        for k in range(2):
            c.move_to(170, PAPER_Y + 50 + k*55); c.line_to(910, PAPER_Y + 50 + k*55); c.set_source_rgba(0.55, 0.7, 0.95, 0.5*pa); c.set_line_width(3); c.stroke()
        c.restore()
    # scritta a mano (traccia della punta)
    if t > 20.5:
        pts = []; tt = 20.5; tend = min(t, 24.6)
        while tt <= tend:
            x, y = tip(tt); pts.append((x, y + 8*math.sin(tt*9.5)*0.0)); tt += 1/60
        if len(pts) > 1:
            c.new_path(); c.move_to(*pts[0])
            for p in pts[1:]: c.line_to(*p)
            c.set_source_rgba(*rgb(INKC), 1); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        if t > 24.6:  # punta secca: solo graffi
            x, y = tip(t); a = fade(t, 24.7, 27.0, 0.2)
            for k in range(4):
                c.move_to(x - 30 - k*24, y + 4*math.sin(k*3)); c.line_to(x - 42 - k*24, y + 4*math.sin(k*3 + 1))
            c.set_source_rgba(0.55, 0.58, 0.66, 0.7*a); c.set_line_width(5); c.stroke()
    xf = wxf(t)
    xf.cx += 600*(1 - ein)
    ink = lerp(-250, -120, eio(seg(t, 20.4, 24.3)))
    sg = fade(t, 16.6, 19.9, 0.3)*(0.75 + 0.25*math.sin(t*7))
    plug = seg(t, 24.26, 24.5)
    pen(c, xf, t, cap_on=False, ink_top=ink, side_glow=sg, plug=plug*(1 - seg(t, 27.0, 27.1)))
    hx, hy = xf(*HOLE_SIDE)
    ra = fade(t, 16.76, 19.9, 0.25)
    if ra > 0.01:
        rr = 56 + 6*math.sin(t*6); ring(c, hx, hy, rr, YELLOW, ra)
        arrow(c, hx + 230, hy - 120, hx + rr + 14, hy - 14, YELLOW, w=14, alpha=ra, head=34)
    # aria che entra dal buchino
    aa = fade(t, 22.28, 24.2, 0.2)
    if aa > 0.01:
        for i in range(4):
            ph = (t*1.3 + i/4) % 1
            d = 220 - 170*ph
            c.arc(hx + d*math.cos(-0.5), hy + d*math.sin(-0.5), 14*(1 - 0.4*ph), 0, 2*math.pi)
            c.set_source_rgba(*rgb(AIR), aa*(0.3 + 0.7*math.sin(math.pi*ph))); c.fill()
        arrow(c, hx + 190, hy - 100, hx + 40, hy - 18, CYAN, w=13, alpha=aa, head=32)
        # bollicine dentro il fusto verso l'inchiostro
        ix, iy = xf(0, ink)
        for i in range(5):
            ph = (t*0.9 + i/5) % 1
            px, py = lerp(hx - 20, ix, ph), lerp(hy, iy - 20, ph)
            c.arc(px, py, 9, 0, 2*math.pi); c.set_source_rgba(*rgb(AIR), aa*0.9); c.fill()
        ga = fade(t, 22.9, 24.2, 0.2)
        if ga > 0.01: pill(c, "ARIA", ix + 150, iy - 120, 40, CYAN, fg=INK, alpha=ga, scale=eback(seg(t, 22.9, 23.2)))
    # inchiostro che esce
    oa = fade(t, 20.5, 22.24, 0.2)
    if oa > 0.01:
        x, y = tip(t)
        arrow(c, x - 10, y - 160, x - 10, y - 40, INKC, w=13, alpha=oa, head=32)
    # vuoto
    va = fade(t, 24.4, 27.0, 0.2)
    if va > 0.01:
        ix, iy = xf(0, -120)
        s = eback(seg(t, 24.4, 24.7))
        c.save(); c.translate(ix + 220, iy - 140); c.scale(s, s)
        pill(c, "VUOTO", 0, 0, 46, RED, fg=WHITE, alpha=va); c.restore()
        arrow(c, ix + 130, iy - 115, ix + 30, iy - 30, RED, w=12, alpha=va, head=30)
    ba = fade(t, 25.84, 27.0, 0.15)
    if ba > 0.01:
        x, y = tip(t); s = eback(seg(t, 25.84, 26.1))
        c.save(); c.translate(x + 120, y - 70); c.rotate(-0.12); c.scale(s, s)
        text(c, "STOP!", 0, 0, 86, fill=RED, sw=18, alpha=ba); c.restore()

# ---------- scena 4: due buchini, due lavori
def s_final(c, t):
    s = eback(seg(t, 27.1, 27.5))
    if s < 0.02: return
    xf = XF(470, 880, 0.78*s, math.pi + 0.04*math.sin(t*1.8))
    pen(c, xf, t, cap_on=True, cap_glow=0.8, side_glow=0.0)
    cx_, cy_ = xf(*CAP_TOP); sx, sy = xf(*HOLE_SIDE)
    a1 = seg(t, 28.0, 28.25)
    if a1 > 0.01:
        ring(c, cx_, cy_, 56, GREEN, a1)
        arrow(c, cx_ + 300, cy_ + 50, cx_ + 64, cy_ + 8, GREEN, w=13, alpha=a1, head=32)
        pill(c, "SICUREZZA", cx_ + 330, cy_ + 110, 44, GREEN, fg=INK, alpha=a1, scale=eback(seg(t, 28.0, 28.3)))
    a2 = seg(t, 28.84, 29.1)
    if a2 > 0.01:
        ring(c, sx, sy, 48, BLUE, a2)
        arrow(c, sx + 300, sy + 90, sx + 56, sy + 14, BLUE, w=13, alpha=a2, head=32)
        pill(c, "INCHIOSTRO", sx + 320, sy + 150, 44, BLUE, fg=WHITE, alpha=a2, scale=eback(seg(t, 28.84, 29.14)))

# ---------- UI
WORDS = [w for w in json.load(open('words.json')) if not (w[0].startswith('[') or w[0].endswith(']'))]
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 2.25 < t < 8.1: return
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
    pill(c, "#13", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 2.28, 5.0, 0.2)
    if a > 0:
        s = eback(seg(t, 2.28, 2.58)); c.save(); c.translate(540, 340); c.scale(s, s); text(c, "A COSA SERVE?", 0, 0, 92, fill=YELLOW, sw=20, alpha=a); c.restore()
    a = 1 - seg(t, 7.9, 8.12)
    if t > 2.44 and a > 0:
        rv = seg(t, 7.28, 7.48)
        for (s_, y, t0, good) in (("ALL'INCHIOSTRO", 1420, 2.44, 0), ("A SALVARTI LA VITA", 1565, 3.92, 1)):
            if t < t0: continue
            vote = (1 - good)*0.07*math.sin(t*9)*fade(t, 5.24, 7.1, 0.2)
            pill(c, s_, 540, y, 52, BLUE if not good else GREEN, fg=WHITE if not good else INK, alpha=a*(1 - (0.0 if good else 0.5)*rv),
                 scale=eback(seg(t, t0, t0 + 0.3))*(1 + vote + 0.1*math.sin(math.pi*seg(t, 7.45, 7.85))*good), pad=34)
            if rv > 0 and not good: xmark(c, 540, y, a*rv, 0.9)
    label(c, t, "IL TAPPO DELLA PENNA", 0.1, 2.2, WHITE, size=52)
    label(c, t, "QUASI TUTTI DICONO…", 5.24, 7.24, WHITE, size=52)
    label(c, t, "SBAGLIATO!", 7.28, 8.1, RED, WHITE)
    label(c, t, "SE VA DI TRAVERSO…", 8.12, 10.04, WHITE, size=52)
    label(c, t, "DAL BUCO PASSA ARIA!", 10.08, 11.92, CYAN, size=54)
    label(c, t, "ALMENO 8 LITRI AL MINUTO", 11.96, 13.8, YELLOW, size=50)
    label(c, t, "LO CHIEDE UNA NORMA DI SICUREZZA", 13.84, 16.4, GREEN, size=40)
    label(c, t, "E IL BUCHINO SUL FIANCO?", 16.44, 18.34, WHITE, size=50)
    label(c, t, "QUESTO È PER L'INCHIOSTRO", 18.38, 20.36, BLUE, WHITE, size=48)
    label(c, t, "MENTRE SCRIVI ESCE…", 20.4, 22.26, WHITE, size=52)
    label(c, t, "…E AL SUO POSTO ENTRA ARIA", 22.28, 24.2, CYAN, size=48)
    label(c, t, "SENZA ARIA SI CREA IL VUOTO", 24.24, 25.82, RED, WHITE, size=46)
    label(c, t, "LA PENNA SI BLOCCA!", 25.84, 27.08, RED, WHITE, size=52)
    label(c, t, "2 BUCHINI, 2 LAVORI DIVERSI", 27.12, 30.1, YELLOW, size=48)
    if t > 30.12:
        pill(c, "IO LO SAPEVO", 300, 345, 46, BLUE, scale=eback(seg(t, 30.14, 30.44)))
        pill(c, "NON LO SAPEVO", 790, 345, 46, ORANGE, scale=eback(seg(t, 30.32, 30.62)))
def scene(c, fn, t, a, zoom, cx=540, cy=900):
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-cx, -cy)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); dust(c, t)
    T = [(s_intro, -1, 7.5), (s_airway, 7.5, 16.4), (s_side, 16.4, 27.08), (s_final, 27.08, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.25))*(1 - seg(t, b_, b_ + 0.25))
        if al <= 0: continue
        if fn is s_intro: scene(c, fn, t, al, 0.94 + 0.06*eback(seg(t, 0, 0.5)) + 0.05*seg(t, 0.5, 7.5), 540, 900)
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
