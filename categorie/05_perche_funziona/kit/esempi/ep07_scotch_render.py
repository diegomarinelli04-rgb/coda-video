from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 37.4, 34.1
R = random.Random(7)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
TAPE, PAPER, GOLD, PURPLE, GLUE = '#ffe9a8', '#d8344a', '#ffcf4a', '#9b6bff', '#ffc94d'

# ---------- sfondo (una volta): sera calda, luci sfocate dorate
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.RadialGradient(540, 860, 80, 540, 900, 1300)
g.add_color_stop_rgb(0, *rgb('#4c1d43')); g.add_color_stop_rgb(1, *rgb('#12071a')); b.set_source(g); b.paint()
for _ in range(26):
    x, y, r = R.uniform(0, W), R.uniform(0, H), R.uniform(30, 95)
    col = R.choice(((1, .8, .35), (1, .45, .45), (1, .95, .8)))
    gg = cairo.RadialGradient(x, y, 0, x, y, r); gg.add_color_stop_rgba(0, *col, 0.08); gg.add_color_stop_rgba(1, *col, 0)
    b.set_source(gg); b.arc(x, y, r, 0, 2*math.pi); b.fill()
SPARK = [(R.uniform(0, W), R.uniform(0, H), R.uniform(2, 4.5), R.uniform(0, 6)) for _ in range(40)]
def bg_spark(c, t):
    for x, y, r, p in SPARK:
        a = 0.12 + 0.18*(0.5 + 0.5*math.sin(t*1.7 + p))
        c.arc(x, (y - 12*t) % H, r, 0, 2*math.pi); c.set_source_rgba(1, 0.85, 0.5, a); c.fill()

def glow(c, x, y, r, col, a):
    if a <= 0.01: return
    g = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(col)
    g.add_color_stop_rgba(0, *k, 0.6*a); g.add_color_stop_rgba(0.4, *k, 0.22*a); g.add_color_stop_rgba(1, *k, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2*math.pi); c.fill()
def fillstroke(c, col, lw=7, a=1):
    c.set_source_rgba(*hexc(col, a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(lw); c.stroke()
def star(c, x, y, r, col, a=1):
    c.new_path()
    for k in range(10):
        an = -math.pi/2 + k*math.pi/5; rr = r if k % 2 == 0 else r*0.45
        c.line_to(x + rr*math.cos(an), y + rr*math.sin(an))
    c.close_path(); c.set_source_rgba(*hexc(col, a)); c.fill()

# ---------- scena 1: il regalo e lo scotch
BX0, BX1, BY0, BY1, SEAM = 250, 770, 780, 1160, 510
def strip(c, p0, p1, w=66, a=1.0, zig=False):
    dx, dy = p1[0] - p0[0], p1[1] - p0[1]; L = math.hypot(dx, dy)
    if L < 2: return
    c.save(); c.translate(*p0); c.rotate(math.atan2(dy, dx))
    c.new_path(); c.move_to(0, -w/2); c.line_to(L, -w/2)
    if zig:
        for k in range(7): c.line_to(L + (8 if k % 2 == 0 else 0), -w/2 + (k + 1)*w/7)
    else: c.line_to(L, w/2)
    c.line_to(0, w/2); c.close_path()
    c.set_source_rgba(*hexc(TAPE, 0.62*a)); c.fill_preserve()
    c.set_source_rgba(*hexc(INK, 0.85*a)); c.set_line_width(5); c.stroke()
    c.move_to(8, -w/2 + 12); c.line_to(L - 12, -w/2 + 12); c.set_source_rgba(1, 1, 1, 0.55*a); c.set_line_width(5); c.stroke()
    c.restore()
def roll(c, x, y, ro, ri, spin, a=1.0):
    c.arc(x, y, ro, 0, 2*math.pi); c.set_source_rgba(*hexc(TAPE, 0.85*a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(8); c.stroke()
    for k in range(3):
        c.arc(x, y, ri + (ro - ri)*(k + 1)/4, 0, 2*math.pi); c.set_source_rgba(0.75, 0.55, 0.2, 0.35*a); c.set_line_width(3); c.stroke()
    c.arc(x, y, ri, 0, 2*math.pi); c.set_source_rgba(*hexc('#c98a3c', a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
    c.arc(x, y, ri - 16, 0, 2*math.pi); c.set_source_rgba(*hexc('#2a1030', a)); c.fill()
    c.arc(x, y, ro - 14, spin, spin + 0.9); c.set_source_rgba(1, 1, 1, 0.6*a); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
def gift(c, t):
    # facce
    c.move_to(BX0, BY0); c.line_to(BX1, BY0); c.line_to(BX1 + 90, BY0 - 85); c.line_to(BX0 + 90, BY0 - 85); c.close_path(); fillstroke(c, '#ef5a6c', 7)
    c.move_to(BX1, BY0); c.line_to(BX1 + 90, BY0 - 85); c.line_to(BX1 + 90, BY1 - 85); c.line_to(BX1, BY1); c.close_path(); fillstroke(c, '#a3203a', 7)
    c.rectangle(BX0, BY0, BX1 - BX0, BY1 - BY0); fillstroke(c, PAPER, 7)
    c.save(); c.rectangle(BX0, BY0, BX1 - BX0, BY1 - BY0); c.clip()
    for i in range(6):
        for j in range(5):
            star(c, BX0 + 40 + i*95 + (j % 2)*45, BY0 + 50 + j*80, 16, GOLD, 0.8)
    c.restore()
    # lembo della carta: aperto all'inizio, chiuso dallo scotch
    k = eout(seg(t, 1.75, 2.15))
    lift = 46*(1 - k)
    c.move_to(SEAM, BY0); c.line_to(SEAM + 8 + lift*0.3, BY0); c.line_to(SEAM + 8 + lift, (BY0 + BY1)/2); c.line_to(SEAM + 8 + lift*0.3, BY1); c.line_to(SEAM, BY1); c.close_path()
    c.set_source_rgba(0, 0, 0, 0.35); c.fill()
    c.move_to(SEAM, BY0); c.line_to(SEAM, BY1); c.set_source_rgba(*hexc(INK)); c.set_line_width(6); c.stroke()
    c.move_to(SEAM - 4, BY0 + 6); c.line_to(SEAM - 4 + lift, (BY0 + BY1)/2); c.line_to(SEAM - 4, BY1 - 6)
    c.set_source_rgba(1, 0.75, 0.8, 0.8); c.set_line_width(4); c.stroke()
RX, RY = 860, 560
def hook(c, t):
    gift(c, t)
    spin = -4*eout(seg(t, 0.3, 1.45))
    roll(c, RX, RY, 105, 58, spin)
    p0 = (RX - 20, RY + 103)
    tgt = (SEAM + 120, 905)
    if t < 1.5:
        k = eout(seg(t, 0.3, 1.4)); strip(c, p0, (lerp(p0[0], tgt[0], k), lerp(p0[1], tgt[1], k)), zig=False)
    else:
        k = eio(seg(t, 1.5, 2.05))
        a0 = (lerp(p0[0], SEAM - 150, k), lerp(p0[1], 960, k)); a1 = (lerp(tgt[0], SEAM + 150, k), lerp(tgt[1], 960, k))
        sq = 1 - 0.1*math.sin(math.pi*seg(t, 2.05, 2.35))
        strip(c, a0, a1, w=66*sq, zig=True)
        sp = seg(t, 2.05, 2.6)
        if 0 < sp < 1:
            for q in range(8):
                an = q*math.pi/4; r0 = 170 + 70*sp
                c.move_to(SEAM + r0*math.cos(an), 960 + 0.55*r0*math.sin(an)); c.line_to(SEAM + (r0 + 40)*math.cos(an), 960 + 0.55*(r0 + 40)*math.sin(an))
                c.set_source_rgba(*hexc(YELLOW, 1 - sp)); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    # punto di domanda che pulsa sullo scotch
    qa = fade(t, 2.9, 7.95, 0.25)
    if qa > 0.01:
        s = eback(seg(t, 2.9, 3.2))*(1 + 0.06*math.sin(t*7))
        c.save(); c.translate(SEAM + 230, 720); c.scale(s, s); text(c, "?", 0, 0, 170, fill=YELLOW, sw=20, alpha=qa); c.restore()

# ---------- scena 2: lo scotch in sezione
FX0, FX1 = 120, 960
def section(c, t):
    y0 = 760
    pill(c, "PELLICOLA", 540, 640, 38, '#cfe8ff', fg=INK, scale=eback(seg(t, 9.6, 9.9)), pad=22)
    rrect(c, FX0, y0 - 70, FX1 - FX0, 70, 18); c.set_source_rgba(0.85, 0.93, 1, 0.55); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.set_line_width(7); c.stroke()
    c.move_to(FX0 + 30, y0 - 50); c.line_to(FX1 - 30, y0 - 50); c.set_source_rgba(1, 1, 1, 0.6); c.set_line_width(6); c.stroke()
    # adesivo: gelatina che ondeggia (metà solido metà liquido)
    k = seg(t, 9.9, 10.5)
    th = 150*eout(k)
    wob = 1 + 2*fade(t, 12.2, 14.5, 0.3)
    c.new_path(); c.move_to(FX0 + 12, y0)
    N = 40
    for j in range(N + 1):
        x = FX0 + 12 + (FX1 - FX0 - 24)*j/N
        yy = y0 + th + 9*wob*math.sin(j*0.55 + t*2.2)*k + (26*math.exp(-((x - 540)/70)**2)*max(0, math.sin(t*2.0))*fade(t, 12.2, 14.5, 0.3))
        c.line_to(x, yy)
    c.line_to(FX1 - 12, y0); c.close_path()
    gg = cairo.LinearGradient(0, y0, 0, y0 + th + 20); gg.add_color_stop_rgba(0, *rgb(GLUE), 0.95); gg.add_color_stop_rgba(1, *rgb('#ff9f2e'), 0.95)
    c.set_source(gg); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.set_line_width(7); c.stroke()
    # catene di molecole che si muovono piano
    if k > 0.5:
        c.save(); c.rectangle(FX0 + 16, y0 + 4, FX1 - FX0 - 32, th - 14); c.clip()
        for q in range(9):
            cx = FX0 + 70 + q*92 + 14*math.sin(t*0.9 + q); cy = y0 + th*0.5 + 22*math.sin(t*0.7 + q*1.7)
            c.new_path()
            for s in range(9):
                c.line_to(cx - 48 + s*12, cy + 12*math.sin(s*1.3 + t*1.5 + q))
            c.set_source_rgba(0.55, 0.25, 0.05, 0.55); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.restore()
    if t > 10.3:
        pill(c, "ADESIVO", 540, y0 + th + 85, 40, ORANGE, scale=eback(seg(t, 10.3, 10.6)), pad=24)
    # goccia d'acqua che evapora? no: icona "non asciuga mai" (sole barrato)
    da = fade(t, 11.1, 12.15, 0.2)
    if da > 0.01:
        c.save(); c.translate(540, 1170)
        for q in range(8):
            an = q*math.pi/4; c.move_to(62*math.cos(an), 62*math.sin(an)); c.line_to(84*math.cos(an), 84*math.sin(an))
        c.set_source_rgba(*hexc(YELLOW, da)); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.arc(0, 0, 46, 0, 2*math.pi); c.set_source_rgba(*hexc(YELLOW, da)); c.fill()
        c.move_to(-90, -90); c.line_to(90, 90); c.set_source_rgba(*hexc(RED, da)); c.set_line_width(16); c.stroke()
        c.restore()
    # cursore solido <-> liquido
    sa = seg(t, 12.25, 12.55)
    if sa > 0.01:
        y = 1190; c.save()
        rrect(c, 230, y - 14, 620, 28, 14); c.set_source_rgba(1, 1, 1, 0.25*sa); c.fill()
        text(c, "SOLIDO", 230, y - 62, 40, fill=BLUE, sw=10, alpha=sa); text(c, "LIQUIDO", 850, y - 62, 40, fill=ORANGE, sw=10, alpha=sa)
        px = 540 + 70*math.sin(t*3.2)*(1 - seg(t, 13.6, 14.2))
        c.arc(px, y, 30*eback(seg(t, 12.25, 12.6)), 0, 2*math.pi); fillstroke(c, GLUE, 6, sa)
        c.restore()

# ---------- scena 3: al microscopio
CP = (540, 860); CR = 390
def surf(x): return 175 + 55*math.sin(x/43 + 1.0) + 32*math.sin(x/21 + 2.3) + 7*math.sin(x/9.5 + 0.4)
XS = [-CR + 2*CR*j/160 for j in range(161)]
YMIN = min(surf(x) for x in XS)
def fillk(t): return 0.72*eio(seg(t, 15.6, 18.0)) + 0.27*eio(seg(t, 22.9, 24.0))
def bot(x, t): k = fillk(t); return YMIN + k*(surf(x) - YMIN)
BONDX = [-CR + 24 + 15*j for j in range(int((2*CR - 48)/15))]
BH = {x: R.uniform(0, 1) for x in BONDX}
def contacts(t): return [x for x in BONDX if surf(x) - bot(x, t) < 16]
def micro(c, t):
    cx, cy = CP
    c.save(); c.translate(cx, cy)
    glow(c, 0, 0, CR*1.35, '#ffb347', 0.3)
    c.save(); c.arc(0, 0, CR, 0, 2*math.pi); c.clip()
    c.set_source_rgb(*rgb('#1b0f2e')); c.paint()
    # superficie della carta, ruvida
    c.new_path(); c.move_to(-CR, CR)
    for x in XS: c.line_to(x, surf(x))
    c.line_to(CR, CR); c.close_path()
    gp = cairo.LinearGradient(0, YMIN, 0, CR); gp.add_color_stop_rgb(0, *rgb('#e64a5d')); gp.add_color_stop_rgb(1, *rgb('#8f1d33'))
    c.set_source(gp); c.fill_preserve(); c.set_source_rgba(*hexc('#5a0f22')); c.set_line_width(5); c.stroke()
    for q in range(14):
        yy = 240 + q*12; c.move_to(-CR, yy)
        for x in XS[::8]: c.line_to(x, yy + 6*math.sin(x/23 + q))
        c.set_source_rgba(1, 1, 1, 0.08); c.set_line_width(3); c.stroke()
    # nastro che scende e preme
    off = -330*(1 - eout(seg(t, 14.65, 15.35))) + 14*fillk(t)
    ft = YMIN - 85 + off
    k = fillk(t)
    c.new_path(); c.move_to(-CR, ft)
    for x in XS: c.line_to(x, bot(x, t) + min(0, off))
    c.line_to(CR, ft); c.close_path()
    gg = cairo.LinearGradient(0, ft, 0, YMIN + 120); gg.add_color_stop_rgba(0, *rgb(GLUE), 1); gg.add_color_stop_rgba(1, *rgb('#ff9f2e'), 1)
    c.set_source(gg); c.fill_preserve(); c.set_source_rgba(*hexc('#b35a00')); c.set_line_width(4); c.stroke()
    c.rectangle(-CR, ft - 100, 2*CR, 100); c.set_source_rgba(0.85, 0.93, 1, 0.75); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.set_line_width(6); c.stroke()
    # frecce "premi"
    for (t0, t1) in ((14.6, 15.6), (22.7, 24.0)):
        pa = fade(t, t0, t1, 0.2)
        if pa > 0.01:
            for dx in (-200, 0, 200):
                arrow(c, dx, ft - 260 + 25*math.sin(t*10), dx, ft - 115 + 15*math.sin(t*10), RED, w=14, alpha=pa, head=34)
    # legami: minuscole attrazioni dove la colla tocca la carta
    ba = seg(t, 18.3, 18.6)
    if ba > 0.01:
        for x in contacts(t):
            ap = seg(t, 18.4 + BH[x]*1.8, 18.6 + BH[x]*1.8) if t < 22.8 else 1
            a = ba*ap*(0.65 + 0.35*math.sin(t*9 + BH[x]*20))
            if a <= 0.01: continue
            y = surf(x)
            y -= 6
            c.arc(x, y, 22, 0, 2*math.pi); c.set_source_rgba(1, 1, 0.6, 0.22*a); c.fill()
            c.move_to(x - 2, y - 20); c.line_to(x + 7, y - 5); c.line_to(x - 7, y + 4); c.line_to(x + 2, y + 20)
            c.set_source_rgba(*hexc(INK, a)); c.set_line_width(10); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
            c.set_source_rgba(1, 0.95, 0.45, a); c.set_line_width(5); c.stroke()
    # etichette dentro la lente
    ta = seg(t, 15.35, 15.6)*(1 - seg(t, 18.1, 18.3))
    if ta > 0.01:
        pill(c, "PELLICOLA", -170, ft - 50, 30, '#cfe8ff', fg=INK, alpha=ta, pad=16)
        pill(c, "ADESIVO", 180, ft + 35, 30, ORANGE, fg=INK, alpha=ta, pad=16)
        pill(c, "CARTA", 60, 325, 32, '#ffd6dc', fg=INK, alpha=ta, pad=16)
    la = fade(t, 15.7, 18.2, 0.25)
    if la > 0.01:
        vx = max(XS, key=lambda x: surf(x) if abs(x) < 250 else 0)
        text(c, "ARIA", vx, surf(vx) - 30, 30, fill='#bfa8ff', sw=8, alpha=la*(1 - seg(t, 16.8, 17.6)))
    c.restore()
    c.arc(0, 0, CR, 0, 2*math.pi); c.set_source_rgba(*hexc(INK)); c.set_line_width(16); c.stroke()
    c.arc(0, 0, CR - 6, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(6); c.stroke()
    c.new_path(); c.arc(0, 0, CR - 45, math.radians(205), math.radians(245)); c.set_source_rgba(1, 1, 1, 0.4); c.set_line_width(20); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()
    pill(c, "ZOOM ×1000", 870, 540, 34, WHITE, fg=INK, scale=eback(seg(t, 14.8, 15.1)), pad=20, rot=0.12)
    # misuratore della presa
    ma = seg(t, 22.7, 23.0)
    if ma > 0.01:
        fr = len(contacts(t))/len(BONDX)
        y = 1330
        text(c, "PRESA", 230, y, 44, fill=WHITE, sw=12, alpha=ma)
        rrect(c, 340, y - 26, 500, 52, 26); c.set_source_rgba(1, 1, 1, 0.2*ma); c.fill()
        rrect(c, 340, y - 26, 500*max(0.08, fr), 52, 26); c.set_source_rgba(*hexc(GREEN if fr > 0.6 else ORANGE, ma)); c.fill()
        rrect(c, 340, y - 26, 500, 52, 26); c.set_source_rgba(*hexc(INK, ma)); c.set_line_width(6); c.stroke()

# ---------- scena 4: nel vuoto
def bell_jar(c, t):
    c.rectangle(180, 1235, 720, 55); fillstroke(c, '#7d8aa3', 7)
    # tubo + manometro
    c.move_to(900, 1262); c.line_to(985, 1262); c.line_to(985, 1100); c.set_source_rgba(*hexc(INK)); c.set_line_width(30); c.stroke()
    c.move_to(900, 1262); c.line_to(985, 1262); c.line_to(985, 1100); c.set_source_rgba(*hexc('#9aa6bd')); c.set_line_width(18); c.stroke()
    c.arc(985, 1045, 58, 0, 2*math.pi); fillstroke(c, WHITE, 7)
    an = lerp(-0.4, -2.6, eio(seg(t, 25.8, 27.2)))
    c.move_to(985, 1045); c.line_to(985 + 44*math.cos(an), 1045 + 44*math.sin(an)); c.set_source_rgba(*hexc(RED)); c.set_line_width(7); c.stroke()
    text(c, "0", 948, 1072, 26, fill=INK)
    # aria che viene risucchiata
    for q in range(26):
        rr = random.Random(q); x0, y0 = rr.uniform(270, 810), rr.uniform(650, 1200)
        k = eio(seg(t, 25.8 + rr.uniform(0, 0.6), 26.8 + rr.uniform(0, 0.6)))
        if k >= 1: continue
        x = lerp(x0 + 10*math.sin(t*3 + q), 880, k); y = lerp(y0 + 10*math.cos(t*3 + q), 1250, k)
        c.arc(x, y, 9, 0, 2*math.pi); c.set_source_rgba(0.75, 0.9, 1, 0.6*(1 - k)); c.fill()
    # rotolo che si srotola + lampi
    spin = 3.2*(t - 25.4)
    roll(c, 540, 800, 120, 66, spin)
    L = 150 + 230*eout(seg(t, 25.6, 28.8))
    strip(c, (657, 790), (690, 790 + L), w=60)
    xa = seg(t, 27.4, 27.6)
    if xa > 0.01:
        fx, fy = 660, 800
        fl = 0.55 + 0.45*abs(math.sin(t*23)*math.sin(t*7.3))
        glow(c, fx, fy, 230, PURPLE, xa*fl)
        glow(c, fx, fy, 90, '#e9dcff', xa*fl)
        for q in range(12):
            an = q*2*math.pi/12 + 0.2; ph = (t*2.2 + q*0.13) % 1
            r0 = 60 + ph*420
            c.new_path()
            for s in range(14):
                rr = r0 + s*9; w = 10*math.sin(s*1.6 + t*20)
                c.line_to(fx + rr*math.cos(an) - w*math.sin(an), fy + rr*math.sin(an) + w*math.cos(an))
            c.set_source_rgba(0.85, 0.75, 1, xa*(1 - ph)); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    # campana di vetro
    c.new_path(); c.move_to(220, 1235); c.line_to(220, 800); c.curve_to(220, 520, 860, 520, 860, 800); c.line_to(860, 1235)
    c.set_source_rgba(0.8, 0.9, 1, 0.08); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.set_line_width(13); c.stroke()
    c.new_path(); c.move_to(220, 1235); c.line_to(220, 800); c.curve_to(220, 520, 860, 520, 860, 800); c.line_to(860, 1235)
    c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(4); c.stroke()
    c.new_path(); c.move_to(275, 1150); c.line_to(275, 820); c.curve_to(275, 700, 330, 640, 400, 615); c.set_source_rgba(1, 1, 1, 0.35); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    pill(c, "VUOTO", 985, 950, 34, BLUE, scale=eback(seg(t, 25.9, 26.2)), pad=20)

# ---------- scena 5: la radiografia
def xray(c, t):
    c.save()
    rrect(c, 250, 520, 580, 760, 26); c.set_source_rgb(*rgb('#071226')); c.fill_preserve()
    c.set_source_rgba(*hexc(INK)); c.set_line_width(10); c.stroke()
    c.save(); rrect(c, 250, 520, 580, 760, 26); c.clip()
    g = cairo.RadialGradient(540, 900, 50, 540, 900, 500); g.add_color_stop_rgba(0, 0.35, 0.55, 0.9, 0.35); g.add_color_stop_rgba(1, 0.1, 0.2, 0.4, 0)
    c.set_source(g); c.paint()
    rv = eout(seg(t, 29.2, 30.2))
    # dito (tessuto morbido) con le pieghe delle articolazioni
    c.new_path(); c.move_to(420, 1300); c.line_to(424, 820); c.curve_to(426, 760, 436, 700, 440, 670)
    c.curve_to(452, 560, 628, 560, 640, 670); c.curve_to(644, 700, 654, 760, 656, 820); c.line_to(660, 1300); c.close_path()
    c.set_source_rgba(0.75, 0.85, 1, 0.30*rv); c.fill_preserve(); c.set_source_rgba(0.85, 0.92, 1, 0.5*rv); c.set_line_width(5); c.stroke()
    for yy in (806, 1001):
        c.move_to(428, yy); c.curve_to(470, yy + 10, 610, yy + 10, 652, yy); c.set_source_rgba(0.85, 0.92, 1, 0.25*rv); c.set_line_width(4); c.stroke()
    # ossa: falange distale, media, prossimale
    def bone(y0, y1, w, tip=False, k=1.0):
        a = 0.92*k; hr = w/2
        c.new_path()
        if tip:
            c.move_to(540 - 0.34*w, y0 + 10); c.curve_to(540 - 0.5*w, y0 - 14, 540 + 0.5*w, y0 - 14, 540 + 0.34*w, y0 + 10)
        else:
            c.move_to(540 - hr, y0 + hr*0.55); c.curve_to(540 - hr, y0 - hr*0.5, 540 + hr, y0 - hr*0.5, 540 + hr, y0 + hr*0.55)
        c.curve_to(540 + 0.26*w, y0 + 0.35*(y1 - y0), 540 + 0.26*w, y0 + 0.65*(y1 - y0), 540 + hr, y1 - hr*0.5)
        c.curve_to(540 + hr, y1 + hr*0.35, 540 - hr, y1 + hr*0.35, 540 - hr, y1 - hr*0.5)
        c.curve_to(540 - 0.26*w, y0 + 0.65*(y1 - y0), 540 - 0.26*w, y0 + 0.35*(y1 - y0), 540 - (0.34*w if tip else hr), y0 + (10 if tip else hr*0.55))
        c.close_path()
        g2 = cairo.LinearGradient(540 - hr, 0, 540 + hr, 0)
        g2.add_color_stop_rgba(0, 0.8, 0.9, 1, a*0.8); g2.add_color_stop_rgba(0.5, 1, 1, 1, a); g2.add_color_stop_rgba(1, 0.8, 0.9, 1, a*0.8)
        c.set_source(g2); c.fill()
    for i, (y0, y1, w0) in enumerate(((632, 780, 70), (818, 985, 84), (1022, 1290, 96))):
        k = seg(t, 29.3 + i*0.25, 29.8 + i*0.25)
        if k > 0: bone(y0, y1, w0, tip=(i == 0), k=k)
    # scansione
    sy = 520 + 760*seg(t, 29.1, 30.4)
    if 29.1 < t < 30.4:
        c.rectangle(250, sy - 6, 580, 12); c.set_source_rgba(0.6, 0.9, 1, 0.7); c.fill()
    c.restore()
    c.restore()
    s = eback(seg(t, 30.3, 30.6))
    if s > 0.01:
        c.save(); c.translate(780, 1225); c.rotate(-0.2); c.scale(s, s)
        roll(c, 0, 0, 70, 38, t*0.8)
        c.restore()

def final(c, t): xray(c, t)

# ---------- UI
WORDS = json.load(open('words.json')); CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 4.1 < t < 9.3: return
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
def xmark(c, x, y, a, s=1.0):
    c.set_source_rgba(*hexc(RED, a)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - 40*s, y - 36*s); c.line_to(x + 40*s, y + 36*s); c.move_to(x + 40*s, y - 36*s); c.line_to(x - 40*s, y + 36*s); c.stroke()
def ui(c, t):
    pill(c, "PERCHÉ FUNZIONA?", 470, 190, 50, ORANGE, scale=eback(seg(t, 0, 0.35)))
    pill(c, "#07", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 2.85, 7.75, 0.2)
    if a > 0:
        s = eback(seg(t, 2.85, 3.15)); c.save(); c.translate(540, 335); c.scale(s, s); text(c, "COME FA AD ATTACCARE?", 0, 0, 64, fill=YELLOW, sw=18, alpha=a); c.restore()
    a = 1 - seg(t, 9.1, 9.36)
    if t > 4.5 and a > 0:
        for (s_, y, t0, xt) in (("COLLA CHE SI ASCIUGA", 1420, 4.62, 8.0), ("VENTOSE MICROSCOPICHE", 1565, 6.5, 8.25)):
            if t < t0: continue
            rv = seg(t, xt, xt + 0.2)
            pill(c, s_, 540, y, 46, BLUE if y < 1500 else GREEN, fg=WHITE if y < 1500 else INK, alpha=a*(1 - 0.55*rv), scale=eback(seg(t, t0, t0 + 0.3)), pad=30)
            if rv > 0: xmark(c, 540, y, a*rv, 1.05)
    label(c, t, "INCARTI I REGALI…", 0.1, 2.8, WHITE)
    label(c, t, "NESSUNA DELLE DUE!", 7.85, 9.3, RED, WHITE)
    label(c, t, "COLLA CHE NON SI ASCIUGA", 9.4, 12.15, ORANGE, size=48)
    label(c, t, "MEZZO SOLIDO, MEZZO LIQUIDO", 12.2, 14.55, YELLOW, size=46)
    label(c, t, "PREMI…", 14.6, 15.55, RED, WHITE)
    label(c, t, "COLA NELLE VALLI", 15.6, 18.2, ORANGE)
    label(c, t, "MINUSCOLE FORZE ELETTRICHE", 18.28, 20.75, YELLOW, size=46)
    label(c, t, "TRA LE MOLECOLE", 20.8, 22.64, WHITE)
    label(c, t, "PIÙ PREMI…", 22.68, 23.6, RED, WHITE)
    label(c, t, "…PIÙ ATTACCA!", 23.62, 25.3, GREEN)
    label(c, t, "NEL VUOTO…", 25.72, 27.42, BLUE, WHITE)
    label(c, t, "RAGGI X!", 27.45, 29.0, PURPLE, WHITE, size=64)
    label(c, t, "LA RADIOGRAFIA DI UN DITO!", 29.05, 31.62, YELLOW, size=46)
    if t > 27.6:
        pill(c, "UCLA · NATURE 2008", 540, 1345, 30, WHITE, fg=INK, alpha=1 - seg(t, 31.5, 31.7), scale=eback(seg(t, 27.6, 27.9)), pad=20)
    if t > 31.68:
        pill(c, "IO LO SAPEVO", 300, 335, 46, BLUE, scale=eback(seg(t, 31.68, 31.98)))
        pill(c, "NON LO SAPEVO", 790, 335, 46, ORANGE, scale=eback(seg(t, 31.83, 32.13)))
def scene(c, fn, t, a, zoom):
    if a <= 0: return
    c.save(); c.translate(540, 880); c.scale(zoom, zoom); c.translate(-540, -880)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); bg_spark(c, t)
    T = [(hook, -1, 9.36), (section, 9.36, 14.6), (micro, 14.6, 25.4), (bell_jar, 25.4, 29.05), (final, 29.05, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.25))*(1 - seg(t, b_, b_ + 0.25))
        z = 0.82 + 0.18*eback(seg(t, 0, 0.5)) if a < 0 else 0.88 + 0.12*eout(seg(t, a, a + 0.45))
        if a < 0: z *= (1 - 0.1*eio(seg(t, 4.0, 4.45))) * (1 + 0.3*eio(seg(t, 8.9, 9.6)))
        scene(c, fn, t, al, z)
    ui(c, t); draw_outro(c, t, OUTRO); captions(c, t); sf.flush()
if __name__ == '__main__':
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if sys.argv[1] == 'stills':
        for tt in map(float, sys.argv[2:]): frame(tt, sf); sf.write_to_png(f'still_{tt:05.2f}.png')
    else:
        p = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-',*ENC,sys.argv[2]], stdin=subprocess.PIPE)
        for i in range(int(DUR*FPS)): frame(i/FPS, sf); p.stdin.write(bytes(sf.get_data()))
        p.stdin.close(); sys.exit(p.wait())
