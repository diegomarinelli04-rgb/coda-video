import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 39.5, 36.2
R = random.Random(11)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
def smooth(x): x = clamp(x); return x*x*(3 - 2*x)
GLASS, CORK, CORK_D, CORK_N, WIRE, GOLD, WINE = '#1f6b45', '#c98f57', '#8a5a2b', '#e6b77f', '#dfe3ea', '#f2c84b', '#f5d77a'

# ---------- sfondo festivo: viola notte con luci dorate sfocate
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.LinearGradient(0, 0, 0, H)
for st, col in ((0, '#0e0a26'), (0.55, '#23103a'), (1, '#3a1440')): g.add_color_stop_rgb(st, *rgb(col))
b.set_source(g); b.paint()
for _ in range(26):
    x, y, r = R.uniform(0, W), R.uniform(0, H), R.uniform(30, 110)
    gg = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(R.choice(('#ffd36b', '#ffb347', '#ffe9a8', '#ff8fb1')))
    a = R.uniform(0.05, 0.16)
    gg.add_color_stop_rgba(0, *k, a); gg.add_color_stop_rgba(0.7, *k, a*0.6); gg.add_color_stop_rgba(1, *k, 0)
    b.set_source(gg); b.arc(x, y, r, 0, 2*math.pi); b.fill()
TWINK = [(R.uniform(0, W), R.uniform(0, H), R.uniform(0, 6), R.uniform(1.5, 3.5)) for _ in range(40)]
def twinkle(c, t):
    for x, y, ph, r in TWINK:
        a = 0.5 + 0.5*math.sin(t*2.2 + ph)
        c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(1, 0.92, 0.7, 0.55*a); c.fill()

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
def dim_arrow(c, x0, x1, y, s, a, col=YELLOW):
    if a <= 0.01: return
    for cc, w in ((INK, 12), (col, 6)):
        c.set_source_rgba(*hexc(cc, a)); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x0, y); c.line_to(x1, y)
        for xx, d in ((x0, 1), (x1, -1)):
            c.move_to(xx + d*22, y - 16); c.line_to(xx, y); c.line_to(xx + d*22, y + 16)
            c.move_to(xx, y - 26); c.line_to(xx, y + 26)
        c.stroke()
    text(c, s, x1 + 40, y, 60, fill=col, sw=14, alpha=a, anchor='l')

# ---------- il tappo (profilo variabile: cilindro → schiacciato → fungo)
CYL = dict(cap_h=240, cap_hw=155, rnd=14, taper=1, stem_len=240, stem_hw=155, flare=0)
SPECK = [(R.uniform(-0.93, 0.93), R.uniform(0.02, 0.8), R.uniform(3, 8), R.random()) for _ in range(230)]
def hw_at(P, y):
    ch, L = P['cap_h'], P['cap_h'] + P['stem_len']
    if y < ch - P['taper']:
        r = P['rnd']; w = P['cap_hw']
        if y < r: return (w - r) + math.sqrt(max(0, r*r - (r - y)**2))
        return w
    if y < ch:
        k = smooth((y - (ch - P['taper']))/P['taper']); return lerp(P['cap_hw'], P['stem_hw'], k)
    v = (y - ch)/P['stem_len']
    w = P['stem_hw'] + (135 - P['stem_hw'])*P['flare']*smooth((v - 0.35)/0.65)**1.4
    rb = 10                                              # spigolo in basso arrotondato
    if y > L - rb: w = (w - rb) + math.sqrt(max(0, rb*rb - (y - (L - rb))**2))
    return w
def cork(c, cx, top, P, a=1.0):
    if a <= 0.01: return
    L = P['cap_h'] + P['stem_len']
    ys = [L*i/90 for i in range(91)]
    def path():
        c.new_path(); c.move_to(cx, top)
        for y in ys: c.line_to(cx + hw_at(P, y), top + y)
        for y in reversed(ys): c.line_to(cx - hw_at(P, y), top + y)
        c.close_path()
    path()
    g = cairo.LinearGradient(cx - 170, 0, cx + 170, 0)
    for st, col in ((0, '#a8723f'), (0.35, '#dba56c'), (0.6, CORK), (1, '#9a6534')): g.add_color_stop_rgba(st, *rgb(col), a)
    c.set_source(g); c.fill()
    c.save(); path(); c.clip()
    # granuli del sughero agglomerato
    for u, v, r, k in SPECK:
        y = v*L; x = cx + u*hw_at(P, y)
        c.arc(x, top + y, r, 0, 2*math.pi)
        c.set_source_rgba(*(rgb(CORK_D) if k < 0.6 else rgb('#f0c896')), (0.55 if k < 0.6 else 0.6)*a); c.fill()
    # due dischi di sughero naturale in fondo (quelli che toccano il vino)
    d0 = L - 80
    c.rectangle(cx - 200, top + d0, 400, 90); c.set_source_rgba(*rgb(CORK_N), a); c.fill()
    for yy in range(int(d0) + 10, int(L), 12):
        c.move_to(cx - 200, top + yy); c.line_to(cx + 200, top + yy + 3)
    c.set_source_rgba(*rgb('#b98450'), 0.5*a); c.set_line_width(2); c.stroke()
    c.move_to(cx - 200, top + d0); c.line_to(cx + 200, top + d0); c.move_to(cx - 200, top + d0 + 40); c.line_to(cx + 200, top + d0 + 40)
    c.set_source_rgba(*rgb('#7d4f25'), 0.8*a); c.set_line_width(4); c.stroke()
    c.restore()
    path(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()

# ---------- la bottiglia (sezione del collo)
LIP = 980
def x_out(y):
    if y < LIP + 55: return 128
    if y < 1480: return 120
    return lerp(120, 330, smooth((y - 1480)/300))
def x_in(y):
    if y < 1480: return 88
    return lerp(88, 298, smooth((y - 1470)/300))
LEVEL = 1290
BUB = [(R.uniform(-1, 1), R.uniform(0, 1000), R.uniform(60, 160), R.uniform(4, 10), R.uniform(0, 6)) for _ in range(70)]
def bottle_back(c, t, off, bub=1.0):
    ys = [LIP + i*12 for i in range(120)]
    c.new_path(); c.move_to(540 - x_in(LIP), LIP + off)
    for y in ys: c.line_to(540 + x_in(y), y + off)
    for y in reversed(ys): c.line_to(540 - x_in(y), y + off)
    c.close_path(); c.set_source_rgba(0.05, 0.12, 0.09, 0.55); c.fill()
    # spumante
    c.new_path(); yl = LEVEL + 6*math.sin(t*3)
    pts = [y for y in ys if y > yl]
    c.move_to(540 - x_in(yl), yl + off)
    for y in [yl] + pts: c.line_to(540 + x_in(y), y + off)
    for y in reversed([yl] + pts): c.line_to(540 - x_in(y), y + off)
    c.close_path()
    g = cairo.LinearGradient(0, yl + off, 0, yl + off + 700)
    for st, col in ((0, '#fff1b8'), (0.3, WINE), (1, '#c99a2e')): g.add_color_stop_rgba(st, *rgb(col), 0.85)
    c.set_source(g); c.fill()
    if bub > 0.01:
        for u, ph, sp, r, wp in BUB:
            y = 2400 - ((t*sp*bub + ph) % (2400 - yl - 20))
            x = 540 + u*(x_in(y) - 18) + 6*math.sin(t*4 + wp)
            c.arc(x, y + off, r, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.75*bub); c.fill_preserve()
            c.set_source_rgba(1, 1, 1, 0.9*bub); c.set_line_width(1.5); c.stroke()
def bottle_front(c, off):
    ys = [LIP + i*10 for i in range(150)]
    for sgn in (-1, 1):
        c.new_path()
        c.move_to(540 + sgn*x_in(LIP), LIP + off)
        for y in ys:
            xo = x_out(y)
            if y < LIP + 14: xo = lerp(x_in(LIP) + 10, 128, smooth((y - LIP)/14))
            c.line_to(540 + sgn*xo, y + off)
        for y in reversed(ys): c.line_to(540 + sgn*x_in(y), y + off)
        c.close_path()
        g = cairo.LinearGradient(540 + sgn*90, 0, 540 + sgn*330, 0)
        for st, col in ((0, '#2f8a5c'), (0.4, GLASS), (1, '#0f3d27')): g.add_color_stop_rgba(st, *rgb(col), 0.93)
        c.set_source(g); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.set_line_width(6); c.stroke()
    # riflesso sul vetro
    c.move_to(540 - 104, LIP + 70 + off); c.line_to(540 - 104, 1440 + off)
    c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

# ---------- la gabbietta
def cage(c, cx, top, P, prog, a=1.0):
    if prog <= 0.01 or a <= 0.01: return
    w = P['cap_hw']; ch = P['cap_h']
    s = eback(seg(prog, 0, 0.3))
    c.save(); c.translate(cx, top + 4); c.scale(s, s)
    c.save(); c.scale(1, 0.25); c.arc(0, 0, 100, 0, 2*math.pi); c.restore()
    gradfill(c, -100, 0, 100, 0, ('#b8860b', GOLD, '#fff2b0', GOLD, '#a87a10'), 5, a)
    c.restore()
    k = seg(prog, 0.3, 0.8)
    for sgn in (-1, 1):
        pts = [(cx + sgn*w*0.5, top + 8), (cx + sgn*(w + 6), top + ch*0.45), (cx + sgn*(w + 4), top + ch - 6), (cx + sgn*134, LIP + 72)]
        tot = len(pts) - 1; upto = k*tot
        for cc, lw in ((INK, 12), (WIRE, 6)):
            c.new_path(); c.move_to(*pts[0])
            for i in range(1, len(pts)):
                if upto >= i: c.line_to(*pts[i])
                elif upto > i - 1:
                    f = upto - (i - 1); c.line_to(lerp(pts[i-1][0], pts[i][0], f), lerp(pts[i-1][1], pts[i][1], f)); break
            c.set_source_rgba(*hexc(cc, a)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    r = seg(prog, 0.7, 1.0)
    if r > 0.01:
        for cc, lw in ((INK, 12), (WIRE, 6)):
            c.move_to(cx - 134, LIP + 72); c.line_to(cx - 134 + 268*r, LIP + 72)
            c.set_source_rgba(*hexc(cc, a)); c.set_line_width(lw); c.stroke()
        if r > 0.95:
            for cc, lw in ((INK, 11), (WIRE, 5)):
                c.new_path(); c.arc(cx + 156, LIP + 80, 16, 0, 2*math.pi); c.set_source_rgba(*hexc(cc, a)); c.set_line_width(lw); c.stroke()

def metal(c, x, y, w, h, lw=6):
    rrect(c, x, y, w, h, 14); gradfill(c, x, 0, x + w, 0, ('#6b7588', '#c3cad6', '#8892a5', '#5b6476'), lw)

# ---------- stato del tappo nella scena della bottiglia
MUSH = dict(cap_h=170, cap_hw=165, rnd=78, taper=26, stem_len=240, stem_hw=88, flare=0)
def bottle_state(t):
    P = dict(CYL); top = 500
    sq = eio(seg(t, 12.0, 13.2)); P['cap_hw'] = P['stem_hw'] = lerp(155, 88, sq)
    push = eio(seg(t, 14.48, 15.6)); top = lerp(500, 740, push)
    rel = eback(seg(t, 15.95, 16.35)) if t > 15.95 else 0
    if t > 15.95: P['cap_hw'] = lerp(88, 155, rel); P['taper'] = 28
    pr = eio(seg(t, 16.9, 17.9))
    if pr > 0:
        P['cap_h'] = lerp(240, 170, pr); P['rnd'] = lerp(14, 78, pr); P['cap_hw'] = lerp(155, 165, pr); top = 1220 - 240 - P['cap_h']
    return P, top
def jaws(c, t):
    a = seg(t, 11.56, 11.8)*(1 - seg(t, 16.0, 16.3))
    if a <= 0.01: return
    inn = eout(seg(t, 11.56, 11.95)); sq = eio(seg(t, 12.0, 13.2)); out = eio(seg(t, 15.7, 16.1))
    gap = lerp(lerp(470, 155, inn), 88, sq); gap = lerp(gap, 470, out)
    c.push_group()
    metal(c, 540 - gap - 330, 520, 330, 450); metal(c, 540 + gap, 520, 330, 450)
    for sgn in (-1, 1):
        for yy in (600, 745, 890):
            c.move_to(540 + sgn*(gap + 40), yy); c.line_to(540 + sgn*(gap + 290), yy); c.set_source_rgba(0, 0, 0, 0.25); c.set_line_width(5); c.stroke()
    c.pop_group_to_source(); c.paint_with_alpha(a)
    aa = fade(t, 12.0, 13.25, 0.15)
    if aa > 0.01:
        for sgn in (-1, 1):
            o = 12*math.sin(t*14)
            arrow(c, 540 + sgn*(gap + 300 + o), 1050, 540 + sgn*(gap + 120 + o), 1050, ORANGE, w=18, alpha=aa, head=40)
def plunger(c, t, top):
    a = seg(t, 13.9, 14.1)*(1 - seg(t, 15.75, 16.0))
    if a > 0.01:
        y = lerp(-80, 500, eout(seg(t, 13.9, 14.3))) if t < 14.48 else top
        y = lerp(y, -80, eio(seg(t, 15.6, 16.0)))
        c.push_group(); metal(c, 540 - 60, -200, 120, y - 30 + 200); metal(c, 540 - 120, y - 46, 240, 46)
        c.pop_group_to_source(); c.paint_with_alpha(a)
        pa = fade(t, 14.48, 15.5, 0.15)
        if pa > 0.01: arrow(c, 760, 380, 760, 640 + 8*math.sin(t*12), ORANGE, w=22, alpha=pa, head=50)
    # pressa per la testa
    a = seg(t, 16.5, 16.75)*(1 - seg(t, 18.1, 18.35))
    if a > 0.01:
        pr = eio(seg(t, 16.9, 17.9))
        y = lerp(-60, 740, eout(seg(t, 16.5, 16.9))) if t < 16.9 else lerp(740, 810, pr)
        y = lerp(y, -60, eio(seg(t, 17.95, 18.35)))
        c.push_group(); metal(c, 540 - 50, -200, 100, y - 30 + 200); metal(c, 540 - 200, y - 50, 400, 50)
        c.pop_group_to_source(); c.paint_with_alpha(a)
        pa = fade(t, 16.9, 17.9, 0.15)
        if pa > 0.01:
            for sgn in (-1, 1): arrow(c, 540 + sgn*270, y - 150, 540 + sgn*270, y + 20 + 6*math.sin(t*12), ORANGE, w=18, alpha=pa, head=40)
def tyre(c, x, y, s, a):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s); c.rotate(-0.4 + 0.15*math.sin(1.0))
    c.arc(0, 0, 92, 0, 2*math.pi); fillstroke(c, '#26282e', 7, a)
    for i in range(16):
        an = i*math.pi/8; c.move_to(78*math.cos(an), 78*math.sin(an)); c.line_to(92*math.cos(an), 92*math.sin(an))
    c.set_source_rgba(0.5, 0.52, 0.58, a); c.set_line_width(6); c.stroke()
    c.arc(0, 0, 52, 0, 2*math.pi); gradfill(c, -52, -52, 52, 52, ('#e9edf3', '#9aa3b2'), 5, a)
    for i in range(5):
        an = i*2*math.pi/5; c.arc(26*math.cos(an), 26*math.sin(an), 7, 0, 2*math.pi); c.set_source_rgba(0.35, 0.37, 0.43, a); c.fill()
    c.arc(0, 0, 12, 0, 2*math.pi); fillstroke(c, '#c7cdd8', 4, a)
    c.restore()

SPRAY = [(R.uniform(-1, 1), R.uniform(0.6, 1.4), R.uniform(5, 16), R.uniform(0, 0.25)) for _ in range(70)]
def bottle_scene(c, t):
    off = 900*(1 - eout(seg(t, 9.56, 10.2))) if t < 10.2 else 0
    P, top = bottle_state(t)
    bub = seg(t, 21.8, 22.4)
    if off < 899: bottle_back(c, t, off, bub)
    # tappo che salta via
    pop = seg(t, 27.2, 27.6)
    if pop > 0: top = lerp(top, -900, pop**2)
    sc = eback(seg(t, 6.24, 6.6))
    if sc > 0.01:
        c.save(); c.translate(540, top + 240); c.scale(sc, sc); c.translate(-540, -(top + 240))
        cork(c, 540, top, P); c.restore()
    if off < 899: bottle_front(c, off)
    # spruzzo di schiuma
    if 27.2 < t < 28.2:
        for u, sp, r, d in SPRAY:
            k = t - 27.2 - d
            if k <= 0: continue
            x = 540 + u*90 + u*380*k*sp; y = LIP - 900*sp*k + 900*k*k
            c.arc(x, y, r*(1 - 0.3*k), 0, 2*math.pi); c.set_source_rgba(1, 0.97, 0.85, 0.85*(1 - seg(k, 0.5, 0.9))); c.fill()
    jaws(c, t); plunger(c, t, top)
    cage(c, 540, top, P, seg(t, 18.5, 19.95), 1 - seg(t, 26.92, 27.12))
    # misure
    dim_arrow(c, 540 - 155, 540 + 155, 458, "31 MM", fade(t, 8.08, 11.5, 0.25))
    dim_arrow(c, 540 - 88, 540 + 88, 458, "17 MM", fade(t, 12.92, 14.2, 0.25), col=GREEN)
    la = fade(t, 10.25, 11.5, 0.25)
    if la > 0.01:
        c.set_dash([18, 14])
        for xx in (540 - 88, 540 + 88):
            c.move_to(xx, 985); c.line_to(xx, 480); c.set_source_rgba(*hexc(RED, la)); c.set_line_width(7); c.stroke()
        c.set_dash([])
        for sgn in (-1, 1): arrow(c, 540 + sgn*240, 760, 540 + sgn*165, 760, RED, w=14, alpha=la, head=30)
    # ecco la testa del fungo
    ga = fade(t, 20.08, 21.7, 0.25)
    if ga > 0.01:
        glow(c, 540, top + 80, 300, YELLOW, 0.7*ga*(0.8 + 0.2*math.sin(t*6)))
        for i, (dx, dy, r) in enumerate(((-210, -40, 30), (215, -10, 24), (190, -120, 18))):
            s = eback(seg(t, 20.1 + i*0.1, 20.4 + i*0.1))
            if s > 0.01: star(c, 540 + dx, top + 60 + dy, r*s, t + i, a=ga)
    # pressione
    pa = fade(t, 22.24, 26.95, 0.3)
    if pa > 0.01:
        for i, x in enumerate((505, 540, 575)):
            o = 10*math.sin(t*9 + i*1.7)
            arrow(c, x, 1440 + o, x, 1262 + o, ORANGE, w=12, alpha=pa, head=28)
    ba = fade(t, 24.16, 26.95, 0.25)
    if ba > 0.01:
        s = eback(seg(t, 24.16, 24.5))*(1 + 0.04*math.sin(t*8))
        c.save(); c.translate(205, 1110); c.scale(s, s); text(c, "6 BAR", 0, 0, 86, fill=ORANGE, sw=18, alpha=ba); c.restore()
    ta = fade(t, 25.04, 26.95, 0.25)
    if ta > 0.01:
        s = eback(seg(t, 25.04, 25.4)); tyre(c, 875, 1060, 1.25*s, ta)
        c.save(); c.translate(875, 1245); c.scale(s, s); text(c, "× 3", 0, 0, 84, fill=WHITE, sw=18, alpha=ta); c.restore()

# ---------- tappi liberi: il gambo che si riallarga (o no)
def free_scene(c, t):
    fall = eback(seg(t, 27.75, 28.2))
    split = eio(seg(t, 29.8, 30.3))
    fl = eio(seg(t, 28.52, 29.6))
    P = dict(MUSH); P['flare'] = fl
    x1 = lerp(540, 300, split); s1 = lerp(1.0, 0.82, split)
    cy = lerp(-700, 840, fall)
    glow(c, x1, cy, 380, '#ffd36b', 0.25)
    c.save(); c.translate(x1, cy); c.scale(s1, s1); cork(c, 0, -205, P); c.restore()
    ra = fade(t, 28.52, 29.75, 0.2)
    if ra > 0.01:
        for sgn in (-1, 1): arrow(c, 540 + sgn*105, 1010, 540 + sgn*(175 + 70*fl), 1010, GREEN, w=16, alpha=ra, head=36)
    a2 = seg(t, 30.0, 30.3)
    if a2 > 0.01:
        Q = dict(MUSH); Q['flare'] = 0.1 + 0.06*math.sin(t*10)*fade(t, 31.8, 32.8, 0.2)
        s2 = 0.82*eback(seg(t, 30.0, 30.35))
        glow(c, 780, 840, 380, '#ff9a5a', 0.22*a2)
        c.save(); c.translate(780, 840); c.scale(s2, s2); cork(c, 0, -205, Q, a2); c.restore()
    pill(c, "POCHI MESI", 300, 560, 44, GREEN, fg=INK, scale=eback(seg(t, 29.9, 30.2)))
    pill(c, "TANTI ANNI", 780, 560, 44, ORANGE, fg=INK, scale=eback(seg(t, 30.1, 30.4)))
    wa = fade(t, 31.8, 32.8, 0.2)
    if wa > 0.01:
        o = 10*abs(math.sin(t*9))
        for sgn in (-1, 1): arrow(c, 780 + sgn*80, 1000, 780 + sgn*(115 + o), 1000, RED, w=12, alpha=wa, head=28)
    fa = seg(t, 32.88, 33.3)
    if fa > 0.01:
        for i, (x, y, r) in enumerate(((130, 700, 34), (950, 680, 30), (540, 640, 26), (180, 1120, 22), (920, 1110, 26))):
            s = eback(seg(t, 32.9 + i*0.1, 33.25 + i*0.1))
            if s > 0.01: star(c, x, y + 8*math.sin(t*3 + i), r*s, t*0.8 + i)

# ---------- intro: la bottiglia chiusa
def s_intro(c, t):
    bottle_back(c, t, 0, 0.6)
    cork(c, 540, 1220 - 240 - 170, MUSH)
    bottle_front(c, 0)
    cage(c, 540, 1220 - 410, MUSH, 1.0)
    ra = fade(t, 0.3, 1.7, 0.25)
    if ra > 0.01:
        s = eback(seg(t, 0.3, 0.6))
        c.save(); c.translate(540, 895); c.scale(1.0, 0.62)
        c.arc(0, 0, (245 + 8*math.sin(t*7))*s, 0, 2*math.pi); c.restore()
        c.set_source_rgba(*hexc(INK, ra)); c.set_line_width(16); c.stroke_preserve(); c.set_source_rgba(*hexc(YELLOW, ra)); c.set_line_width(9); c.stroke()
    q = fade(t, 2.84, 6.0, 0.2)
    if q > 0.01:
        s = eback(seg(t, 2.84, 3.14))*(1 + 0.06*math.sin(t*7)); c.save(); c.translate(870, 720); c.scale(s, s); text(c, "?", 0, 0, 200, fill=YELLOW, sw=22, alpha=q); c.restore()

# ---------- UI
WORDS = [w for w in json.load(open('words.json')) if not (w[0].startswith('[') or w[0].endswith(']'))]
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 1.85 < t < 6.2: return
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
    pill(c, "#11", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 1.76, 4.4, 0.2)
    if a > 0:
        s = eback(seg(t, 1.76, 2.06)); c.save(); c.translate(540, 340); c.scale(s, s); text(c, "NASCE COSÌ?", 0, 0, 96, fill=YELLOW, sw=20, alpha=a); c.restore()
    a = 1 - seg(t, 5.95, 6.2)
    if t > 1.92 and a > 0:
        for (s_, y, t0, good) in (("NASCE GIÀ A FUNGO", 1420, 1.92, 0), ("LO DIVENTA", 1565, 3.6, 1)):
            if t < t0: continue
            rv = seg(t, 4.6, 4.8)
            pill(c, s_, 540, y, 50, BLUE if not good else GREEN, fg=WHITE if not good else INK, alpha=a*(1 - (0.0 if good else 0.5)*rv), scale=eback(seg(t, t0, t0 + 0.3))*(1 + 0.1*math.sin(math.pi*seg(t, 4.9, 5.3))*good), pad=34)
            if rv > 0 and not good: xmark(c, 540, y, a*rv, 0.9)
    label(c, t, "IL TAPPO DELLO SPUMANTE", 0.1, 1.74, WHITE, size=52)
    label(c, t, "QUASI TUTTI SBAGLIANO!", 4.6, 6.2, RED, WHITE, size=52)
    label(c, t, "ALL'INIZIO È UN CILINDRO!", 6.24, 8.04, WHITE, size=50)
    label(c, t, "LARGO 31 MILLIMETRI", 8.08, 9.52, WHITE, size=52)
    label(c, t, "PIÙ LARGO DEL COLLO!", 9.56, 11.52, ORANGE)
    label(c, t, "LA MACCHINA LO SCHIACCIA", 11.56, 12.88, WHITE, size=50)
    label(c, t, "FINO A 17 MILLIMETRI", 12.92, 14.2, GREEN, size=52)
    label(c, t, "DENTRO SOLO PER METÀ", 14.24, 16.36, WHITE, size=52)
    label(c, t, "LA PARTE FUORI VIENE PRESSATA", 16.4, 18.44, WHITE, size=44)
    label(c, t, "…E CHIUSA CON LA GABBIETTA", 18.48, 20.04, YELLOW, size=46)
    label(c, t, "ECCO LA TESTA DEL FUNGO!", 20.08, 21.72, GREEN, size=50)
    label(c, t, "DENTRO: ANIDRIDE CARBONICA", 21.76, 24.12, WHITE, size=46)
    label(c, t, "SPINGE A CIRCA 6 BAR!", 24.16, 25.0, ORANGE, size=52)
    label(c, t, "3 VOLTE UNA GOMMA DELL'AUTO", 25.04, 26.9, ORANGE, size=44)
    label(c, t, "QUANDO STAPPI…", 26.92, 28.5, WHITE)
    label(c, t, "IL GAMBO SI RIALLARGA", 28.52, 29.76, GREEN, size=52)
    label(c, t, "PIÙ ANNI CHIUSO…", 29.8, 31.76, ORANGE)
    label(c, t, "…MENO SI RIALLARGA", 31.8, 32.84, RED, WHITE)
    label(c, t, "SALUTE!", 32.88, 33.66, YELLOW)
    if t > 33.68:
        pill(c, "IO LO SAPEVO", 300, 345, 46, BLUE, scale=eback(seg(t, 33.7, 34.0)))
        pill(c, "NON LO SAPEVO", 790, 345, 46, ORANGE, scale=eback(seg(t, 33.88, 34.18)))
def scene(c, fn, t, a, zoom, cx=540, cy=900):
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-cx, -cy)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); twinkle(c, t)
    T = [(s_intro, -1, 6.2), (bottle_scene, 6.2, 27.72), (free_scene, 27.72, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.25))*(1 - seg(t, b_, b_ + 0.25))
        if al <= 0: continue
        if fn is s_intro: scene(c, fn, t, al, 0.92 + 0.2*eback(seg(t, 0, 0.5)) + 0.06*seg(t, 0.5, 6.2), 540, 950)
        elif fn is bottle_scene:
            z = lerp(1.0, 0.86, eio(seg(t, 21.76, 22.5)))
            z = lerp(z, 1.0, eio(seg(t, 26.95, 27.4)))
            scene(c, fn, t, al, z*(0.95 + 0.05*eout(seg(t, 6.2, 6.8))), 540, 900)
        else: scene(c, fn, t, al, 1.0 + 0.04*seg(t, 27.7, 36.2))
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
