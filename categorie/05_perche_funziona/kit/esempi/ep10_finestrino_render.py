import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 43.8, 40.5
R = random.Random(10)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
AIR, PANE, FRAME, CABIN, SKY = '#7cc8ff', '#bfe9ff', '#8d99ae', '#f3e9da', '#0d1d52'

# ---------- sfondo generico (dietro le dissolvenze)
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.LinearGradient(0, 0, 0, H)
for st, col in ((0, '#0f1440'), (1, '#1d2a6b')): g.add_color_stop_rgb(st, *rgb(col))
b.set_source(g); b.paint()

def glow(c, x, y, r, col, a):
    if a <= 0.01: return
    g = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(col)
    g.add_color_stop_rgba(0, *k, 0.6*a); g.add_color_stop_rgba(0.4, *k, 0.22*a); g.add_color_stop_rgba(1, *k, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2*math.pi); c.fill()
def fillstroke(c, col, lw=7, a=1):
    c.set_source_rgba(*hexc(col, a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(lw); c.stroke()
def gradfill(c, x0, y0, x1, y1, cols, lw=7, a=1):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for i, k in enumerate(cols): g.add_color_stop_rgba(i/(len(cols) - 1), *rgb(k), a)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(lw); c.stroke()
def xmark(c, x, y, a, s=1.0):
    for cc, w in ((INK, 26), (RED, 14)):
        c.set_source_rgba(*hexc(cc, a)); c.set_line_width(w*s); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x - 40*s, y - 36*s); c.line_to(x + 40*s, y + 36*s); c.move_to(x + 40*s, y - 36*s); c.line_to(x - 40*s, y + 36*s); c.stroke()
def star(c, x, y, r, rot, col=YELLOW, a=1):
    c.save(); c.translate(x, y); c.rotate(rot); c.new_path()
    for q in range(10):
        rr = r if q % 2 == 0 else r*0.4; an = q*math.pi/5 - math.pi/2; c.line_to(rr*math.cos(an), rr*math.sin(an))
    c.close_path(); fillstroke(c, col, 5, a); c.restore()

# ---------- vista frontale del finestrino (scene 1 e finale)
WX, WY = 540, 840                    # centro del finestrino
HX, HY = 540, 1140                   # il buchino
CLOUDS = [(R.uniform(0, 1), R.uniform(0.55, 0.95), R.uniform(70, 130)) for _ in range(9)]
def cabin_wall(c):
    g = cairo.LinearGradient(0, 0, W, 0)
    for st, col in ((0, '#d9cfbf'), (0.5, '#f3ebdd'), (1, '#d4c9b8')): g.add_color_stop_rgb(st, *rgb(col))
    c.set_source(g); c.paint()
    for yy in (230, 1560):                                      # giunture dei pannelli
        c.rectangle(0, yy, W, 6); c.set_source_rgba(0, 0, 0, 0.08); c.fill()
def window_front(c, t, frost=0.0):
    # cornice in plastica
    rrect(c, WX - 300, WY - 420, 600, 840, 270); gradfill(c, WX - 300, 0, WX + 300, 0, ('#cfc5b4', '#fbf6ee', '#cfc5b4'), 8)
    rrect(c, WX - 262, WY - 382, 524, 764, 240); gradfill(c, 0, WY - 382, 0, WY + 382, ('#e9e1d3', '#c9bfae'), 5)
    # apertura: cielo
    OW, OH, OR_ = 440, 660, 205
    c.save(); rrect(c, WX - OW/2, WY - OH/2, OW, OH, OR_); c.clip()
    g = cairo.LinearGradient(0, WY - OH/2, 0, WY + OH/2)
    for st, col in ((0, '#1f4fb8'), (0.55, '#5fa8f0'), (1, '#cfe8ff')): g.add_color_stop_rgb(st, *rgb(col))
    c.set_source(g); c.paint()
    # sole
    glow(c, WX + 120, WY - 200, 160, '#fff3b0', 0.9); c.arc(WX + 120, WY - 200, 34, 0, 2*math.pi); c.set_source_rgb(1, 0.97, 0.8); c.fill()
    # nuvole che scorrono
    for x0, yk, s in CLOUDS:
        x = WX - OW/2 - 200 + ((x0*900 - t*45) % 900); y = WY - OH/2 + yk*OH
        for dx, dy, r in ((0, 0, 1), (0.8, -0.35, 0.75), (-0.8, -0.2, 0.7), (1.5, 0.05, 0.55)):
            c.arc(x + dx*s*0.6, y + dy*s*0.6, r*s*0.55, 0, 2*math.pi)
        c.set_source_rgba(1, 1, 1, 0.92); c.fill()
    # ala
    c.new_path(); c.move_to(WX - OW/2 - 20, WY + 150); c.line_to(WX + 40, WY + 40); c.line_to(WX + 70, WY + 62); c.line_to(WX - OW/2 - 20, WY + 300); c.close_path()
    gradfill(c, 0, WY + 40, 0, WY + 300, ('#f2f5f9', '#aeb8c6'), 6)
    rrect(c, WX + 36, WY - 30, 22, 100, 8); fillstroke(c, '#e84a5f', 5)          # winglet
    # tendina abbassata un po'
    rrect(c, WX - OW/2, WY - OH/2 - 40, OW, 120, 10); gradfill(c, 0, WY - OH/2, 0, WY - OH/2 + 80, ('#efe9df', '#d8d0c2'), 5)
    rrect(c, WX - 40, WY - OH/2 + 62, 80, 14, 7); c.set_source_rgba(0, 0, 0, 0.25); c.fill()
    # brina attorno al buchino
    if frost > 0.01:
        rr = random.Random(5)
        for _ in range(60):
            an = rr.uniform(0, 2*math.pi); d = rr.uniform(14, 62)
            c.arc(HX + d*math.cos(an), HY + d*math.sin(an)*0.8, rr.uniform(1.5, 4.5), 0, 2*math.pi)
        c.set_source_rgba(1, 1, 1, 0.85*frost); c.fill()
    # riflesso sul vetro interno
    c.new_path(); c.move_to(WX - 170, WY - 160); c.line_to(WX - 90, WY - 250); c.line_to(WX - 40, WY - 250); c.line_to(WX - 120, WY - 160); c.close_path()
    c.set_source_rgba(1, 1, 1, 0.18); c.fill()
    c.restore()
    # contorno apertura
    rrect(c, WX - OW/2, WY - OH/2, OW, OH, OR_); c.set_source_rgba(*hexc(INK)); c.set_line_width(7); c.stroke()
    # il buchino
    c.arc(HX, HY, 11, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.7); c.fill()
    c.arc(HX, HY, 7.5, 0, 2*math.pi); c.set_source_rgb(*rgb('#1a2140')); c.fill()

def s_intro(c, t):
    cabin_wall(c)
    window_front(c, t)
    # cerchio che evidenzia il buchino
    ra = fade(t, 0.85, 7.3, 0.25)
    if ra > 0.01:
        s = eback(seg(t, 0.85, 1.2))
        c.arc(HX, HY, (46 + 5*math.sin(t*7))*s, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, ra)); c.set_line_width(16); c.stroke()
        c.arc(HX, HY, (46 + 5*math.sin(t*7))*s, 0, 2*math.pi); c.set_source_rgba(*hexc(YELLOW, ra)); c.set_line_width(9); c.stroke()
        aa = fade(t, 1.0, 2.9, 0.2)
        if aa > 0.01: arrow(c, 870, 1330, 600, 1180, YELLOW, w=22, alpha=aa, head=50)
    q = fade(t, 3.0, 5.6, 0.2)
    if q > 0.01:
        s = eback(seg(t, 3.0, 3.3))*(1 + 0.06*math.sin(t*7)); c.save(); c.translate(860, 640); c.scale(s, s); text(c, "?", 0, 0, 200, fill=YELLOW, sw=22, alpha=q); c.restore()

# ---------- sezione del finestrino (scena centrale)
Y0, Y1 = 560, 1220                    # vetri
OX0, OX1 = 400, 440                   # strato esterno
MX0, MX1 = 520, 546                   # strato di mezzo
IX0, IX1 = 610, 622                   # strato interno
HOLE0, HOLE1 = 1180, 1206             # buchino nel vetro di mezzo
HC = ((MX0 + MX1)/2, (HOLE0 + HOLE1)/2)
OUT_P = [(R.uniform(30, 360), R.uniform(250, 1850), R.uniform(0, 6), R.uniform(0.3, 0.6)) for _ in range(18)]
CAB_P = [(R.uniform(650, 1075), R.uniform(250, 1850), R.uniform(0, 6), R.uniform(0.7, 1.4), R.random()) for _ in range(200)]
GAP2_P = [(R.uniform(556, 600), R.uniform(580, 1160), R.uniform(0, 6), R.uniform(0.7, 1.3)) for _ in range(14)]
FLOW_P = []
for i in range(36):
    FLOW_P.append(((R.uniform(558, 602), R.uniform(600, 1200)), (R.uniform(452, 508), R.uniform(580, 1205)), 22.95 + i*0.034, R.uniform(0, 6), R.uniform(0.7, 1.3)))
DROPS = [(R.uniform(447, 470), R.uniform(600, 1190), R.uniform(5, 10), 31.68 + i*0.07) for i in range(16)]
def jit(x, y, t, ph, sp, amp=6):
    return x + amp*math.sin(t*sp*3 + ph), y + amp*math.cos(t*sp*2.3 + ph*1.3)
def line_(c, x0, y0, x1, y1):
    c.move_to(x0, y0); c.line_to(x1, y1); c.set_source_rgba(*hexc(INK, 0.5)); c.set_line_width(3); c.stroke()
def dot(c, x, y, a=1, r=9, col=AIR):
    c.arc(x, y, r, 0, 2*math.pi); fillstroke(c, col, 3, a)
def pane(c, x0, x1, col=PANE, a=1, bulge=0.0, hole=False, hi=None, hia=0):
    if hi and hia > 0.01:
        c.rectangle(x0 - 16, Y0, x1 - x0 + 32, Y1 - Y0); c.set_source_rgba(*hexc(hi, 0.45*hia)); c.fill()
    def body(ya, yb):
        c.new_path(); c.move_to(x0, ya)
        if bulge:
            d = (yb - ya)/3; k = bulge*1.33
            c.curve_to(x0 - k, ya + d, x0 - k, yb - d, x0, yb)
            c.line_to(x1, yb); c.curve_to(x1 - k, yb - d, x1 - k, ya + d, x1, ya)
        else:
            c.line_to(x0, yb); c.line_to(x1, yb); c.line_to(x1, ya)
        c.close_path(); c.set_source_rgba(*hexc(col, 0.82*a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(5); c.stroke()
    if hole:
        body(Y0, HOLE0); body(HOLE1, Y1)
    else:
        body(Y0, Y1)
    c.new_path(); c.move_to(x0 + 5, Y0 + 30); c.line_to(x0 + 5, Y0 + 220); c.set_source_rgba(1, 1, 1, 0.6*a); c.set_line_width(3); c.stroke()
def section_scene(c, t):
    # fuori: cielo alto, scuro
    g = cairo.LinearGradient(0, 0, 0, H)
    for st, col in ((0, '#050b2e'), (0.6, SKY), (1, '#1d3c8f')): g.add_color_stop_rgb(st, *rgb(col))
    c.rectangle(-300, -300, OX0 + 300, H + 600); c.set_source(g); c.fill()
    # gelo fuori
    fr = fade(t, 11.6, 14.8, 0.4)
    if fr > 0.01:
        c.rectangle(-300, -300, OX0 + 300, H + 600); c.set_source_rgba(0.6, 0.85, 1, 0.14*fr); c.fill()
    # dentro: cabina calda
    g = cairo.LinearGradient(MX1, 0, W + 300, 0)
    for st, col in ((0, '#f7efe3'), (1, '#e7d9c4')): g.add_color_stop_rgb(st, *rgb(col))
    c.rectangle(MX1, -300, W + 300 - MX1, H + 600); c.set_source(g); c.fill()
    # intercapedini
    c.rectangle(OX1, Y0, MX0 - OX1, Y1 - Y0); c.set_source_rgba(0.75, 0.85, 1, 0.35); c.fill()
    c.rectangle(MX1, Y0 - 30, IX0 - MX1, Y1 - Y0 + 60); c.set_source_rgb(*rgb('#f7efe3')); c.fill()
    # particelle d'aria
    for x, y, ph, sp in OUT_P:
        dot(c, x + 10*math.sin(t*sp + ph), y + 14*math.cos(t*sp*0.8 + ph), 0.9)
    for x, y, ph, sp, k in CAB_P:
        if k < 0.3: a = 1
        else:
            ta = 15.95 + (k - 0.3)/0.7*1.2; a = seg(t, ta, ta + 0.15)
        if a > 0.01:
            s = eback(a) if a < 1 else 1
            px, py = jit(x, y, t, ph, sp, 8 + 5*seg(t, 16, 17))
            dot(c, px, py, 1, 9*s)
    for x, y, ph, sp in GAP2_P:
        px, py = jit(x, y, t, ph, sp, 5); dot(c, px, py)
    for (sx, sy), (ex, ey), ts, ph, sp in FLOW_P:
        k = seg(t, ts, ts + 0.55)
        if k <= 0: px, py = jit(sx, sy, t, ph, sp, 5)
        elif k < 0.45:
            q = eio(k/0.45); px, py = lerp(sx, HC[0] + 14, q), lerp(sy, HC[1], q)
        elif k < 0.6:
            q = (k - 0.45)/0.15; px, py = lerp(HC[0] + 14, HC[0] - 16, q), HC[1]
        else:
            q = eout((k - 0.6)/0.4); px, py = lerp(HC[0] - 16, ex, q), lerp(HC[1], ey, q)
            if k >= 1: px, py = jit(ex, ey, t, ph, sp, 5)
        dot(c, px, py)
    # parete della fusoliera sopra e sotto il finestrino (lamiera → isolante → rivestimento)
    for ya, yb in ((-400, Y0 - 90), (Y1 + 90, H + 400)):
        c.rectangle(OX0 - 30, ya, 330, yb - ya); gradfill(c, OX0 - 30, 0, OX0 + 300, 0, ('#8d99ae', '#b9c2cf', '#e3d8c6', '#efe5d5'), 6)
        for xx in (OX0, OX0 + 260): line_(c, xx, ya, xx, yb)
    # telaio che sigilla esterno + mezzo, supporto del vetro interno
    for ya, yb in ((Y0 - 90, Y0), (Y1, Y1 + 90)):
        c.rectangle(OX0 - 30, ya, MX1 - OX0 + 60, yb - ya); gradfill(c, 0, ya, 0, yb, ('#aab4c4', FRAME, '#6b768a'), 6)
    for ya, yb in ((Y0 - 90, Y0 - 40), (Y1 + 40, Y1 + 90)):
        c.rectangle(IX0 - 6, ya, OX0 + 300 - IX0 + 6, yb - ya); gradfill(c, 0, ya, 0, yb, ('#efe7da', '#d8ccb9'), 5)
    # vetri che entrano uno alla volta
    hi_o = fade(t, 24.16, 27.8, 0.3); hi_m = fade(t, 27.88, 30.85, 0.3); hi_h = fade(t, 20.96, 24.1, 0.25)
    bul = 9*eio(seg(t, 24.4, 25.1))*(1 - eio(seg(t, 27.6, 28.2)))
    for x0, x1, t0, kw in ((OX0, OX1, 7.7, dict(bulge=bul, hi=GREEN, hia=hi_o)), (MX0, MX1, 8.1, dict(hole=True, hi=BLUE, hia=hi_m)), (IX0, IX1, 8.5, {})):
        s = eback(seg(t, t0, t0 + 0.35))
        if s <= 0.01: continue
        c.save(); c.translate((x0 + x1)/2, (Y0 + Y1)/2); c.scale(1, s); c.translate(-(x0 + x1)/2, -(Y0 + Y1)/2)
        pane(c, x0, x1, a=min(1, s), **kw); c.restore()
    # nebbia/umidità nell'intercapedine
    fg = seg(t, 30.95, 31.4)*(1 - seg(t, 32.9, 33.8))
    if fg > 0.01:
        c.rectangle(OX1, Y0, MX0 - OX1, Y1 - Y0); c.set_source_rgba(1, 1, 1, 0.6*fg); c.fill()
        c.rectangle(OX0, Y0, OX1 - OX0, Y1 - Y0); c.set_source_rgba(1, 1, 1, 0.45*fg); c.fill()
    for x, y, r, ts in DROPS:
        a = seg(t, 30.95, 31.3)
        if a <= 0.01: continue
        k = seg(t, ts, ts + 1.0)
        if k >= 1: continue
        if k < 0.6:
            q = eio(k/0.6); px, py = lerp(x, HC[0] - 14, q), lerp(y, HC[1], q)
        else:
            q = (k - 0.6)/0.4; px, py = lerp(HC[0] - 14, HC[0] + 60 + r*4, q), HC[1] - 30*q
        al = a*(1 - seg(k, 0.8, 1.0))
        c.save(); c.translate(px, py); c.new_path(); c.move_to(0, -r*1.6); c.curve_to(r, -r*0.4, r, r, 0, r); c.curve_to(-r, r, -r, -r*0.4, 0, -r*1.6); c.close_path()
        fillstroke(c, '#4da3ff', 3, al); c.restore()
    # buchino evidenziato
    if hi_h > 0.01 or fade(t, 30.95, 34.3) > 0.01:
        a = max(hi_h, fade(t, 30.95, 34.3))
        c.arc(HC[0], HC[1], 34 + 4*math.sin(t*8), 0, 2*math.pi); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(13); c.stroke()
        c.arc(HC[0], HC[1], 34 + 4*math.sin(t*8), 0, 2*math.pi); c.set_source_rgba(*hexc(YELLOW, a)); c.set_line_width(7); c.stroke()
    # etichette dei vetri (in alto, finché non c'è lo zoom)
    la = fade(t, 7.75, 20.6, 0.3)
    if la > 0.01:
        for s_, x, xp, t0 in (("ESTERNO", 280, (OX0 + OX1)/2, 7.7), ("MEZZO", 533, (MX0 + MX1)/2, 8.1), ("INTERNO", 790, (IX0 + IX1)/2, 8.5)):
            a = la*seg(t, t0, t0 + 0.25)
            if a <= 0.01: continue
            for cc, w in ((INK, 9), (YELLOW, 4)):
                c.move_to(x + (0 if x == 533 else (60 if x < 500 else -60)), 452); c.line_to(xp, Y0 + 40); c.set_source_rgba(*hexc(cc, a)); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            c.arc(xp, Y0 + 40, 8, 0, 2*math.pi); fillstroke(c, YELLOW, 4, a)
            text(c, s_, x, 440, 36, fill=WHITE, sw=11, alpha=a)
    # termometro e quota
    ta = fade(t, 10.1, 14.8, 0.3)
    if ta > 0.01:
        text(c, "10.000 M", 190, 640, 52, fill=WHITE, sw=12, alpha=ta*seg(t, 10.1, 10.4))
        lvl = lerp(0.7, 0.08, eio(seg(t, 11.6, 12.5)))
        rrect(c, 170, 720, 40, 300, 20); fillstroke(c, '#ffffff', 6, ta)
        c.rectangle(180, 1010 - 270*lvl, 20, 270*lvl + 20); c.set_source_rgba(*hexc(BLUE if t > 11.9 else RED, ta)); c.fill()
        c.arc(190, 1050, 38, 0, 2*math.pi); fillstroke(c, BLUE if t > 11.9 else RED, 6, ta)
        a2 = ta*seg(t, 11.6, 11.9)
        if a2 > 0.01:
            s = eback(seg(t, 11.6, 11.9)); c.save(); c.translate(190, 1150); c.scale(s, s); text(c, "-50°C", 0, 0, 60, fill=BLUE, stroke=INK, sw=14, alpha=a2); c.restore()
    # frecce: l'aria della cabina spinge
    pa = fade(t, 17.5, 20.85, 0.25) + fade(t, 24.16, 27.8, 0.25)
    if pa > 0.01:
        for i, y in enumerate((720, 900, 1080)):
            off = 14*math.sin(t*7 + i)
            arrow(c, 960 + off, y, 690 + off, y, ORANGE, w=28, alpha=min(1, pa), head=60)
    ga = fade(t, 24.3, 27.8, 0.25)
    if ga > 0.01:
        for i, y in enumerate((700, 890, 1080)):
            off = 5*math.sin(t*7 + i)
            arrow(c, 510 + off, y, 452 + off - bul, y, GREEN, w=14, alpha=ga, head=30)
    # zZz e scudo sul vetro di mezzo
    for i, t0 in enumerate((28.7, 29.0, 29.3)):
        k = seg(t, t0, t0 + 1.6)
        if 0 < k < 1:
            text(c, "z", 600 + 40*k + i*18, 700 - 160*k - i*10, 46 + i*10, fill=BLUE, sw=10, alpha=1 - seg(k, 0.7, 1))
    sa = fade(t, 30.0, 30.85, 0.2)
    if sa > 0.01:
        s = eback(seg(t, 30.0, 30.3))
        c.save(); c.translate(533, 860); c.scale(s, s); c.new_path()
        c.move_to(0, -80); c.curve_to(40, -60, 60, -62, 66, -62); c.curve_to(70, 10, 50, 60, 0, 86); c.curve_to(-50, 60, -70, 10, -66, -62); c.curve_to(-60, -62, -40, -60, 0, -80); c.close_path()
        fillstroke(c, BLUE, 7, sa)
        c.move_to(-26, 2); c.line_to(-6, 24); c.line_to(28, -20); c.set_source_rgba(*hexc(WHITE, sa)); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
        c.restore()
    # bagliore verde: l'esterno regge tutto
    if hi_o > 0.01: glow(c, OX0, 890, 220, GREEN, 0.5*hi_o*(0.8 + 0.2*math.sin(t*6)))

# ---------- scena finale
def s_final(c, t):
    cabin_wall(c)
    window_front(c, t, frost=seg(t, 34.6, 35.4))
    k = seg(t, 35.5, 36.0)
    glow(c, HX, HY, 200, YELLOW, 0.6*k*(0.8 + 0.2*math.sin(t*5)))
    for i, (dx, dy, r) in enumerate(((-110, -60, 34), (100, -90, 26), (120, 60, 22))):
        s = eback(seg(t, 35.5 + i*0.12, 35.85 + i*0.12))
        if s > 0.01: star(c, HX + dx, HY + dy, r*s, t*0.8 + i)

# ---------- UI
WORDS = [w for w in json.load(open('words.json')) if not w[0].endswith(']')]
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 2.9 < t < 7.45: return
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
    pill(c, "#10", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 2.96, 5.9, 0.2)
    if a > 0:
        s = eback(seg(t, 2.96, 3.26)); c.save(); c.translate(540, 340); c.scale(s, s); text(c, "A COSA SERVE?", 0, 0, 92, fill=YELLOW, sw=20, alpha=a); c.restore()
    a = 1 - seg(t, 7.2, 7.45)
    if t > 3.2 and a > 0:
        for (s_, y, t0, good) in (("È UN DIFETTO", 1420, 3.2, 0), ("SERVE A QUALCOSA", 1565, 4.56, 1)):
            if t < t0: continue
            rv = seg(t, 6.0, 6.2)
            pill(c, s_, 540, y, 50, BLUE if not good else GREEN, fg=WHITE if not good else INK, alpha=a*(1 - (0.0 if good else 0.5)*rv), scale=eback(seg(t, t0, t0 + 0.3))*(1 + 0.1*math.sin(math.pi*seg(t, 6.3, 6.7))*good), pad=34)
            if rv > 0 and not good: xmark(c, 540, y, a*rv, 0.9)
    label(c, t, "IL BUCHINO NEL FINESTRINO", 0.1, 2.9, WHITE, size=50)
    label(c, t, "SERVE, ECCOME!", 6.0, 7.45, GREEN)
    label(c, t, "IL FINESTRINO HA 3 STRATI", 7.52, 9.52, WHITE, size=50)
    label(c, t, "FUORI: 10.000 METRI", 9.56, 11.55, WHITE, size=52)
    label(c, t, "MENO 50 GRADI!", 11.6, 13.0, BLUE, WHITE)
    label(c, t, "ARIA SOTTILISSIMA", 13.04, 14.8, WHITE)
    label(c, t, "DENTRO: CABINA PRESSURIZZATA", 14.84, 17.08, ORANGE, size=44)
    label(c, t, "L'ARIA SPINGE SUL FINESTRINO", 17.12, 19.48, ORANGE, size=44)
    label(c, t, "CENTINAIA DI CHILI!", 19.52, 20.92, RED, WHITE)
    label(c, t, "BUCHINO NELLO STRATO DI MEZZO", 20.96, 22.92, YELLOW, size=42)
    label(c, t, "FA PASSARE L'ARIA", 22.96, 24.12, YELLOW)
    label(c, t, "TUTTA LA SPINTA SULL'ESTERNO", 24.16, 26.68, GREEN, size=44)
    label(c, t, "IL PIÙ ROBUSTO!", 26.72, 27.84, GREEN)
    label(c, t, "QUELLO DI MEZZO RIPOSA…", 27.88, 29.56, BLUE, WHITE, size=48)
    label(c, t, "…PRONTO COME RISERVA", 29.6, 30.88, BLUE, WHITE, size=48)
    label(c, t, "FA USCIRE L'UMIDITÀ", 30.92, 32.88, BLUE, WHITE, size=52)
    label(c, t, "NIENTE APPANNATO!", 32.92, 34.6, GREEN)
    label(c, t, "TI PROTEGGE!", 35.52, 37.8, GREEN)
    if t > 37.84:
        pill(c, "IO LO SAPEVO", 300, 345, 46, BLUE, scale=eback(seg(t, 37.86, 38.16)))
        pill(c, "NON LO SAPEVO", 790, 345, 46, ORANGE, scale=eback(seg(t, 38.04, 38.34)))
def scene(c, fn, t, a, zoom, cx=540, cy=900):
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-cx, -cy)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint()
    T = [(s_intro, -1, 7.45), (section_scene, 7.45, 34.5), (s_final, 34.5, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.25))*(1 - seg(t, b_, b_ + 0.25))
        if al <= 0: continue
        if fn is s_intro: scene(c, fn, t, al, 0.82 + 0.18*eback(seg(t, 0, 0.5)) + 0.05*seg(t, 0.5, 7.4))
        elif fn is section_scene:
            z = lerp(1.0, 1.22, eio(seg(t, 20.9, 21.6)))*1.0
            z = lerp(z, 1.0, eio(seg(t, 33.9, 34.5)))
            scene(c, fn, t, al, z*(0.94 + 0.06*eout(seg(t, 7.45, 8.0))), 560, 1100)
        else: scene(c, fn, t, al, 1.0 + 0.04*seg(t, 34.5, 40.5))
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
