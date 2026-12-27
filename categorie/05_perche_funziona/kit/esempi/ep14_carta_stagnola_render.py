import sys, os
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, KIT)
from helpers import *
from outro import draw_outro
from encode import ENC
import numpy as np
DUR, OUTRO = 36.2, 32.9
R = random.Random(14)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
CYAN = '#3fd0ff'; STEEL = '#7d8794'

# ---------- sfondo: cucina di notte (piastrelle)
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.LinearGradient(0, 0, 0, H)
for st, col in ((0, '#0c1630'), (0.55, '#122040'), (1, '#1a1838')): g.add_color_stop_rgb(st, *rgb(col))
b.set_source(g); b.paint()
for y in range(0, H + 1, 90):
    for x in range(0 if (y//90) % 2 == 0 else -45, W + 90, 90):
        rrect(b, x + 4, y + 4, 82, 82, 10); b.set_source_rgba(0.6, 0.75, 1, 0.035); b.fill()
for _ in range(12):
    x, y, r = R.uniform(0, W), R.uniform(0, H), R.uniform(90, 220)
    gg = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(R.choice((CYAN, '#9fb3d1', '#7a5cff')))
    gg.add_color_stop_rgba(0, *k, 0.07); gg.add_color_stop_rgba(1, *k, 0)
    b.set_source(gg); b.arc(x, y, r, 0, 2*math.pi); b.fill()
DUST = [(R.uniform(0, W), R.uniform(0, H), R.uniform(0, 6), R.uniform(1.5, 3)) for _ in range(30)]
def dust(c, t):
    for x, y, ph, r in DUST:
        a = 0.5 + 0.5*math.sin(t*1.7 + ph)
        c.arc(x, (y - t*12) % H, r, 0, 2*math.pi); c.set_source_rgba(0.85, 0.9, 1, 0.28*a); c.fill()

# ---------- texture: opaco (grana fine)
MS = 256
MATTE = cairo.ImageSurface(cairo.FORMAT_ARGB32, MS, MS)
_st = MATTE.get_stride()
rng = np.random.default_rng(14)
v = rng.normal(0, 1, (MS//2, MS//2)); v = np.kron(v, np.ones((2, 2)))
v = (v + np.roll(v, 1, 0) + np.roll(v, 1, 1))/3
gv = np.clip(150 + 16*v, 120, 185).astype(np.uint8)
arr = np.frombuffer(MATTE.get_data(), np.uint8).reshape(MS, _st)
img = np.zeros((MS, MS, 4), np.uint8); img[..., 0] = np.clip(gv.astype(int) + 6, 0, 255); img[..., 1] = gv; img[..., 2] = np.clip(gv.astype(int) - 4, 0, 255); img[..., 3] = 255
arr[:, :MS*4] = img.reshape(MS, MS*4); MATTE.mark_dirty()
MPAT = cairo.SurfacePattern(MATTE); MPAT.set_extend(cairo.EXTEND_REPEAT)

def shiny_src(x, y, w, h, t, a=1.0):
    g = cairo.LinearGradient(x, y, x + w, y + h)
    off = (t*0.25) % 1
    stops = [(0, '#8d97a6'), (0.18, '#e9eef5'), (0.3, '#a7b0bd'), (0.47, '#ffffff'), (0.6, '#b3bcc8'), (0.78, '#f2f6fb'), (1, '#909aa8')]
    for s, col in stops: g.add_color_stop_rgba(clamp((s + off) % 1.0001), *rgb(col), a)
    return g
def sparkle(c, x, y, s, a):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(0, -30); c.curve_to(4, -4, 4, -4, 30, 0); c.curve_to(4, 4, 4, 4, 0, 30); c.curve_to(-4, 4, -4, 4, -30, 0); c.curve_to(-4, -4, -4, -4, 0, -30)
    c.set_source_rgba(1, 1, 1, a); c.fill(); c.restore()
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

def foil_rect(c, x, y, w, h, t, face='shiny', a=1.0, crinkle=0.0):
    """foglio visto di faccia (path deformato leggermente)"""
    c.new_path()
    n = 8
    pts = []
    for i in range(n + 1): pts.append((x + w*i/n, y + crinkle*6*math.sin(i*2.1)))
    for i in range(n + 1): pts.append((x + w, y + h*i/n))
    for i in range(n, -1, -1): pts.append((x + w*i/n, y + h + crinkle*6*math.sin(i*1.7 + 1)))
    for i in range(n, -1, -1): pts.append((x + crinkle*5*math.sin(i*2.5), y + h*i/n))
    c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path()
    if face == 'shiny': c.set_source(shiny_src(x, y, w, h, t, a))
    else:
        c.save(); c.clip_preserve(); c.set_source(MPAT); c.paint_with_alpha(a); c.restore()
        c.set_source_rgba(0, 0, 0, 0)
    c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(6); c.stroke()

# ---------- scena 1: rotolo, foglio che gira sopra la teglia, la domanda
def tray(c, x, y, a=1.0):
    rrect(c, x - 300, y - 70, 600, 150, 30); fillstroke(c, '#3b4252', 8, a)
    rrect(c, x - 265, y - 60, 530, 110, 22); c.set_source_rgba(*hexc('#e8893a', a)); c.fill()
    for i in range(6):
        c.move_to(x - 240 + i*95, y - 40); c.curve_to(x - 210 + i*95, y - 58, x - 180 + i*95, y - 22, x - 150 + i*95, y - 42)
    c.set_source_rgba(*hexc('#c74a2a', a)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    for i in range(9):
        c.arc(x - 230 + i*57, y + 12 + 10*math.sin(i*2.3), 9, 0, 2*math.pi)
    c.set_source_rgba(*hexc('#ffe08a', a)); c.fill()
def roll(c, x, y, w, a=1.0):
    rrect(c, x - w/2, y - 70, w, 140, 30); c.set_source(shiny_src(x - w/2, y - 70, w, 140, 0.0, a)); c.fill_preserve()
    c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
    c.save(); c.translate(x - w/2 + 6, y); c.scale(0.4, 1); c.arc(0, 0, 70, 0, 2*math.pi); c.set_source_rgba(*hexc('#c9a272', a)); c.fill_preserve()
    c.set_source_rgba(*hexc(INK, a)); c.set_line_width(12); c.stroke(); c.arc(0, 0, 32, 0, 2*math.pi); c.set_source_rgba(*hexc('#5a4630', a)); c.fill(); c.restore()
def s_intro(c, t):
    TY = 1120
    ta = eout(seg(t, 0.05, 0.5))
    tray(c, 540, TY + 60*(1 - ta), ta)
    ra = seg(t, 0.0, 0.3)*(1 - seg(t, 1.3, 1.6))
    if ra > 0.01:
        ry = 520 - 200*(1 - eback(seg(t, 0, 0.45)))
        L = 360*eout(seg(t, 0.35, 1.25))
        if t < 1.38: foil_rect(c, 280, ry + 40, 520, L, t, 'shiny', ra)
        roll(c, 540, ry, 600, ra)
    # foglio staccato che gira sopra la teglia
    if t >= 1.38:
        k = eout(seg(t, 1.38, 1.9))
        cy = lerp(740, 800, k)
        spin = 1.0 if t < 6.08 else 0.0
        if t < 6.08: phi = (t - 1.38)*2.3
        else:
            p0 = (6.08 - 1.38)*2.3; p1 = math.ceil(p0/(2*math.pi))*2*math.pi
            phi = lerp(p0, p1, eout(seg(t, 6.08, 6.9)))
        cs = math.cos(phi); sy = max(0.04, abs(cs))
        # ombra sulla teglia
        c.save(); c.translate(540, TY - 80); c.scale(1, 0.18); c.arc(0, 0, 260*(0.7 + 0.3*sy), 0, 2*math.pi); c.set_source_rgba(0, 0, 0, 0.25); c.fill(); c.restore()
        c.save(); c.translate(540, cy); c.scale(1, sy)
        face = 'shiny' if cs > 0 else 'matte'
        foil_rect(c, -260, -190, 520, 380, t, face, 1.0, crinkle=1.0)
        c.restore()
        # etichette sui lati
        la = fade(t, 1.6, 7.6, 0.25)
        if la > 0.01:
            nm = "LUCIDO" if cs > 0 else "OPACO"
            pill(c, nm, 540, cy - 190*sy - 70, 44, WHITE if cs > 0 else '#a3a8ae', fg=INK, alpha=la*clamp(sy*2))
        if t < 6.08 and cs > 0:
            for i, (dx, dy) in enumerate(((-150, -80), (170, 40), (40, -120))):
                sparkle(c, 540 + dx, cy + dy*sy, 0.9 + 0.3*math.sin(t*6 + i), 0.9*clamp(sy*2)*abs(math.sin(t*3 + i*2)))
    q = fade(t, 3.6, 6.0, 0.2)
    if q > 0.01:
        s = eback(seg(t, 3.6, 3.9))*(1 + 0.06*math.sin(t*7))
        c.save(); c.translate(900, 600); c.scale(s, s); text(c, "?", 0, 0, 180, fill=YELLOW, sw=22, alpha=q); c.restore()

# ---------- scena 2: più sottile di un capello → da solo si strappa
def s_thin(c, t):
    a = seg(t, 7.66, 7.95)*(1 - seg(t, 9.95, 10.2))
    if a > 0.01:
        sl = eout(seg(t, 7.66, 8.2))
        # lente
        c.save(); c.arc(540, 820, 400, 0, 2*math.pi); c.set_source_rgba(0.08, 0.13, 0.28, 0.9*a); c.fill_preserve()
        c.set_source_rgba(*hexc(INK, a)); c.set_line_width(26); c.stroke_preserve(); c.set_source_rgba(*hexc('#c9d3e2', a)); c.set_line_width(12); c.stroke()
        c.arc(540, 820, 392, 0, 2*math.pi); c.clip()
        # capello (sezione laterale, spesso)
        hx = lerp(-400, 0, sl)
        c.rectangle(100 + hx, 640, 900, 170); c.set_source_rgba(*hexc('#7a4a2a', a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
        for i in range(12):
            x0 = 120 + hx + i*75
            c.move_to(x0, 648); c.curve_to(x0 + 30, 690, x0 + 30, 760, x0 + 10, 802)
        c.set_source_rgba(*hexc('#9b6740', a)); c.set_line_width(5); c.stroke()
        # foglio (sottilissimo)
        fx = lerp(400, 0, sl)
        c.rectangle(80 + fx, 905, 920, 36); c.set_source(shiny_src(80 + fx, 905, 920, 36, t, a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(6); c.stroke()
        c.restore()
        pa = seg(t, 8.0, 8.3)*a
        pill(c, "CAPELLO", 540, 590, 42, '#c98a5a', fg=INK, alpha=pa, scale=eback(seg(t, 8.0, 8.3)))
        pill(c, "FOGLIO", 540, 1010, 42, WHITE, fg=INK, alpha=seg(t, 8.5, 8.8)*a, scale=eback(seg(t, 8.5, 8.8)))
        # quota spessore
        qa = seg(t, 9.0, 9.3)*a
        if qa > 0.01:
            for (y0, y1, col) in ((640, 810, '#ffb27a'), (905, 941, YELLOW)):
                c.move_to(880, y0); c.line_to(880, y1); c.set_source_rgba(*hexc(col, qa)); c.set_line_width(8); c.stroke()
                for yy in (y0, y1): c.move_to(860, yy); c.line_to(900, yy); c.stroke()
    # rulli singolo foglio → strappo
    ra = seg(t, 10.0, 10.3)*(1 - seg(t, 12.4, 12.62))
    if ra > 0.01:
        CX, CY, RR = 540, 820, 140
        rot = (t - 10)*3.0
        tear = seg(t, 11.44, 11.6)
        # foglio in ingresso
        feed = (t - 10.0)*260
        c.rectangle(-40, CY - 8, CX + 40, 16); c.set_source(shiny_src(0, CY - 8, CX, 16, t, ra)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, ra)); c.set_line_width(4); c.stroke()
        # foglio in uscita (si strappa)
        if t < 11.44:
            L = min(480, feed)
            c.rectangle(CX, CY - 5, L, 10); c.set_source(shiny_src(CX, CY - 5, L, 10, t, ra)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, ra)); c.set_line_width(4); c.stroke()
        else:
            for i in range(6):
                k = seg(t, 11.44, 12.4)
                px = CX + 80 + i*70 + 60*k*(i - 2); py = CY + 300*k*k*(0.6 + 0.15*i) - 60*k*math.sin(i)
                c.save(); c.translate(px, py); c.rotate(k*(i - 2.5)*1.3)
                c.move_to(-30, -6); c.line_to(-8, -12); c.line_to(12, -4); c.line_to(32, -9); c.line_to(28, 6); c.line_to(4, 12); c.line_to(-20, 5); c.close_path()
                c.set_source(shiny_src(-30, -12, 60, 24, t, ra*(1 - k*0.5))); c.fill_preserve(); c.set_source_rgba(*hexc(INK, ra*(1 - k*0.5))); c.set_line_width(3); c.stroke(); c.restore()
        for sg in (-1, 1):
            cy = CY + sg*(RR + 6)
            c.arc(CX, cy, RR, 0, 2*math.pi)
            gg = cairo.RadialGradient(CX - 40, cy - 40, 10, CX, cy, RR)
            gg.add_color_stop_rgba(0, 0.93, 0.95, 0.98, ra); gg.add_color_stop_rgba(1, 0.45, 0.5, 0.58, ra)
            c.set_source(gg); c.fill_preserve(); c.set_source_rgba(*hexc(INK, ra)); c.set_line_width(8); c.stroke()
            for k in range(3):
                an = -sg*rot + k*2*math.pi/3
                c.move_to(CX + 30*math.cos(an), cy + 30*math.sin(an)); c.line_to(CX + (RR - 25)*math.cos(an), cy + (RR - 25)*math.sin(an))
            c.set_source_rgba(1, 1, 1, 0.45*ra); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
            c.arc(CX, cy, 26, 0, 2*math.pi); fillstroke(c, STEEL, 6, ra)
        ba = fade(t, 11.44, 12.3, 0.12)
        if ba > 0.01:
            s = eback(seg(t, 11.44, 11.7)); c.save(); c.translate(820, 640); c.rotate(-0.12); c.scale(s, s)
            text(c, "STRAPPO!", 0, 0, 84, fill=RED, sw=18, alpha=ba); c.restore()

# ---------- scena 3: due fogli insieme tra i rulli
MCX, MCY, MR = 540, 750, 150
def mill(c, t, a):
    rot = max(0, t - 14.2)*2.4
    for sg in (-1, 1):
        cy = MCY + sg*(MR + 20)
        c.arc(MCX, cy, MR + 16, 0, 2*math.pi); c.set_source_rgba(*hexc('#2a3246', a)); c.fill()
        c.arc(MCX, cy, MR, 0, 2*math.pi)
        gg = cairo.RadialGradient(MCX - 50, cy - 50, 10, MCX, cy, MR)
        gg.add_color_stop_rgba(0, 1, 1, 1, a); gg.add_color_stop_rgba(0.5, 0.78, 0.83, 0.9, a); gg.add_color_stop_rgba(1, 0.42, 0.47, 0.56, a)
        c.set_source(gg); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(8); c.stroke()
        for k in range(4):
            an = -sg*rot + k*math.pi/2
            c.move_to(MCX + 34*math.cos(an), cy + 34*math.sin(an)); c.line_to(MCX + (MR - 26)*math.cos(an), cy + (MR - 26)*math.sin(an))
        c.set_source_rgba(1, 1, 1, 0.5*a); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.arc(MCX, cy, 28, 0, 2*math.pi); fillstroke(c, STEEL, 6, a)
        sp = fade(t, 16.4, 20.3, 0.3)
        if sp > 0.01:
            for k in range(3):
                an = 0.3*k - 1.2 - sg*0.4 + 0.2*math.sin(t*2 + k)
                sparkle(c, MCX + (MR - 40)*math.cos(an) - 20, cy + sg*0 + (MR - 40)*math.sin(an)*0.6, 0.7, sp*a*abs(math.sin(t*3 + k)))
def sheet_bar(c, x0, x1, ytop, th, outer, t, a, sep=0.0):
    """foglio in sezione: outer = 'top' o 'bottom' (faccia verso il rullo)"""
    if x1 <= x0 + 1: return
    c.rectangle(x0, ytop, x1 - x0, th); c.set_source_rgba(*hexc('#b9c1cc', a)); c.fill()
    hl = fade(t, 15.84, 99, 0.3)   # evidenziazione facce lucide
    ml = fade(t, 20.37, 99, 0.3)   # evidenziazione facce opache
    yo = ytop if outer == 'top' else ytop + th
    yi = ytop + th if outer == 'top' else ytop
    c.move_to(x0, yo); c.line_to(x1, yo); c.set_source_rgba(*rgb(lerp_col('#dfe5ee', '#ffffff', hl)), a); c.set_line_width(5 + 5*hl); c.stroke()
    c.move_to(x0, yi); c.line_to(x1, yi); c.set_source_rgba(*rgb(lerp_col('#9aa2ad', '#6b7079', ml)), a); c.set_line_width(4 + 4*ml); c.stroke()
    c.rectangle(x0, ytop, x1 - x0, th); c.set_source_rgba(*hexc(INK, a*0.8)); c.set_line_width(3); c.stroke()
def lerp_col(a_, b_, k):
    A, B = rgb(a_), rgb(b_); return '#%02x%02x%02x' % tuple(int(255*lerp(x, y, k)) for x, y in zip(A, B))
def s_mill(c, t):
    a = seg(t, 12.55, 12.85)
    if a < 0.01: return
    # foglio 1 (sotto) entra, foglio 2 (sopra) arriva a 13.0
    TH0, TH1 = 26, 13
    s1 = eout(seg(t, 12.6, 13.2)); s2 = eout(seg(t, 13.0, 13.8))
    feed = max(0, t - 14.24)*300
    xin_end = MCX - 30
    # ingresso (spessi)
    y2 = lerp(MCY - 180, MCY - TH0, s2)
    sheet_bar(c, lerp(-600, -40, s1), xin_end, MCY, TH0, 'bottom', t, a)
    sheet_bar(c, lerp(-600, -40, s2), xin_end, y2, TH0, 'top', t, a)
    # uscita (sottili), separati dopo 20.37
    out_end = min(W + 40, MCX + 30 + feed)
    sep = 70*eio(seg(t, 20.37, 21.0))
    if feed > 0:
        x0 = MCX + 30
        # tratto che si divide: solo dopo x>760
        sheet_bar(c, x0, out_end, MCY - TH1 - sep*0, TH1, 'top', t, a) if sep < 1 else None
        sheet_bar(c, x0, out_end, MCY, TH1, 'bottom', t, a) if sep < 1 else None
        if sep >= 1:
            for (yb, outer, sg) in ((MCY - TH1, 'top', -1), (MCY, 'bottom', 1)):
                pts = []
                for i in range(41):
                    x = lerp(x0, out_end, i/40); off = sg*sep*smoothstep(seg(x, 720, 900))
                    pts.append((x, yb + off))
                c.new_path(); c.move_to(*pts[0])
                for p in pts[1:]: c.line_to(*p)
                for p in reversed(pts): c.line_to(p[0], p[1] + TH1)
                c.close_path(); c.set_source_rgba(*hexc('#b9c1cc', a)); c.fill()
                yo = 0 if outer == 'top' else TH1; yi = TH1 - yo
                c.new_path(); c.move_to(pts[0][0], pts[0][1] + yo)
                for p in pts[1:]: c.line_to(p[0], p[1] + yo)
                c.set_source_rgba(1, 1, 1, a); c.set_line_width(10); c.stroke()
                c.new_path(); c.move_to(pts[0][0], pts[0][1] + yi)
                for p in pts[1:]: c.line_to(p[0], p[1] + yi)
                c.set_source_rgba(*hexc('#6b7079', a)); c.set_line_width(8); c.stroke()
    mill(c, t, a)
    # pannelli in basso: faccia lucida / faccia opaca
    PY = 1205
    pa = fade(t, 15.84, 99, 0.3)
    if pa > 0.01:
        s = eback(seg(t, 15.84, 16.2))
        c.save(); c.translate(300, PY); c.scale(s, s); foil_rect(c, -190, -110, 380, 220, t, 'shiny', pa)
        for i, (dx, dy) in enumerate(((-110, -50), (90, 30), (20, -70))):
            sparkle(c, dx, dy, 0.9, pa*abs(math.sin(t*3 + i*2)))
        c.restore()
        pill(c, "LUCIDO", 300, PY + 150, 42, WHITE, fg=INK, alpha=pa, scale=s)
        if t > 16.2:
            aa = seg(t, 16.2, 16.5)
            arrow(c, 380, MCY - 50, 330, PY - 130, WHITE, w=11, alpha=aa*0.9, head=28)
    ma = fade(t, 20.37, 99, 0.3)
    if ma > 0.01:
        s = eback(seg(t, 20.37, 20.73))
        c.save(); c.translate(780, PY); c.scale(s, s); foil_rect(c, -190, -110, 380, 220, t, 'matte', ma); c.restore()
        pill(c, "OPACO", 780, PY + 150, 42, '#a3a8ae', fg=INK, alpha=ma, scale=s)
        if t > 20.9:
            aa = seg(t, 20.9, 21.2)
            arrow(c, 880, MCY + 40, 800, PY - 130, '#c4c9d0', w=11, alpha=aa*0.9, head=28)
def smoothstep(x): x = clamp(x); return x*x*(3 - 2*x)

# ---------- scena 4: non è stagno, è alluminio
def tile(c, x, y, sym, name, num, col, a, s):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -150, -170, 300, 340, 34); fillstroke(c, col, 9, a)
    text(c, str(num), -95, -120, 42, fill=INK, alpha=a)
    import helpers; helpers.FONT = "DejaVu Serif"; text(c, sym, 0, -5, 150, fill=INK, alpha=a); helpers.FONT = "Poppins"
    text(c, name, 0, 115, 38, fill=INK, alpha=a)
    c.restore()
def s_metal(c, t):
    a = seg(t, 22.9, 23.2)
    if a < 0.01: return
    s1 = eback(seg(t, 24.4, 24.75)); tile(c, 300, 820, "Sn", "STAGNO", 50, '#b9c6d6', a*seg(t, 24.4, 24.6), s1)
    if t > 24.9: xmark(c, 300, 820, seg(t, 24.9, 25.1), 2.2)
    s2 = eback(seg(t, 25.36, 25.72)); tile(c, 780, 820, "Al", "ALLUMINIO", 13, '#e6ecf4', a*seg(t, 25.36, 25.56), s2)
    if t > 25.75:
        glow(c, 780, 820, 260, CYAN, 0.6*seg(t, 25.75, 26.0))
        check(c, 880, 1000, seg(t, 25.75, 25.95), 1.4)
    # rotolo che scende all'inizio
    ra = fade(t, 22.95, 24.3, 0.2)
    if ra > 0.01:
        roll(c, 540, 820 + 30*math.sin(t*2), 520, ra)
        q = eback(seg(t, 23.7, 24.0))
        c.save(); c.translate(540, 600); c.scale(q, q); text(c, "STAGNO?", 0, 0, 84, fill=YELLOW, sw=18, alpha=ra*seg(t, 23.7, 23.9)); c.restore()

# ---------- scena 5: eccezione antiaderente
def s_box(c, t):
    a = seg(t, 26.45, 26.75)
    if a < 0.01: return
    s = eback(seg(t, 26.45, 26.85))
    c.save(); c.translate(540, 820); c.scale(s, s); c.rotate(-0.05 + 0.03*math.sin(t*1.5))
    # scatola lunga
    c.new_path(); c.move_to(-380, -90); c.line_to(-330, -150); c.line_to(420, -150); c.line_to(370, -90); c.close_path(); fillstroke(c, '#2a6fd6', 8, a)
    c.new_path(); c.move_to(370, -90); c.line_to(420, -150); c.line_to(420, 70); c.line_to(370, 130); c.close_path(); fillstroke(c, '#1d4fa0', 8, a)
    rrect(c, -380, -90, 750, 220, 10); fillstroke(c, '#3b86f0', 8, a)
    # finestra con il rotolo
    rrect(c, -340, -60, 270, 160, 14); c.set_source(shiny_src(-340, -60, 270, 160, t, a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(6); c.stroke()
    text(c, "ALLUMINIO", 120, -25, 50, fill=WHITE, sw=10, alpha=a)
    text(c, "ANTIADERENTE", 120, 50, 54, fill=YELLOW, sw=12, alpha=a)
    c.restore()
    # avviso: lato giusto
    la = fade(t, 28.8, 30.3, 0.2)
    if la > 0.01:
        sc = eback(seg(t, 28.8, 29.1))
        c.save(); c.translate(540, 1140); c.scale(sc, sc)
        rrect(c, -330, -80, 660, 160, 34); fillstroke(c, '#10204a', 7, la)
        # icona occhio
        c.save(); c.translate(-230, 0); c.move_to(-60, 0); c.curve_to(-30, -45, 30, -45, 60, 0); c.curve_to(30, 45, -30, 45, -60, 0); c.close_path()
        c.set_source_rgba(1, 1, 1, la); c.fill(); c.arc(0, 0, 22, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, la)); c.fill(); c.restore()
        text(c, "QUAL È IL LATO", 70, -26, 46, fill=WHITE, sw=8, alpha=la)
        text(c, "PER IL CIBO?", 70, 32, 46, fill=YELLOW, sw=8, alpha=la)
        c.restore()
    if t > 30.3:
        fa = seg(t, 30.3, 30.6)
        foil_rect(c, 200, 1000, 300, 200, t, 'shiny', fa); foil_rect(c, 580, 1000, 300, 200, t, 'matte', fa)
        text(c, "=", 540, 1100, 140, fill=GREEN, sw=18, alpha=fa)

# ---------- UI
WORDS = [w for w in json.load(open('words.json')) if not (w[0].startswith('[') or w[0].endswith(']'))]
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 2.6 < t < 7.66: return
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
    pill(c, "#14", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 1.36, 4.5, 0.2)
    if a > 0:
        s = eback(seg(t, 1.36, 1.66)); c.save(); c.translate(540, 340); c.scale(s, s); text(c, "QUALE LATO?", 0, 0, 96, fill=YELLOW, sw=20, alpha=a); c.restore()
    a = 1 - seg(t, 7.45, 7.66)
    if t > 2.64 and a > 0:
        rv = seg(t, 6.2, 6.4)
        for (s_, y, t0) in (("LUCIDO VERSO IL CIBO", 1420, 2.64), ("LUCIDO VERSO FUORI", 1565, 3.52)):
            if t < t0: continue
            vote = 0.06*math.sin(t*9 + y)*fade(t, 4.6, 6.0, 0.2)
            col = BLUE if rv < 0.5 else GREEN
            pill(c, s_, 540, y, 50, col, fg=WHITE if rv < 0.5 else INK, alpha=a,
                 scale=eback(seg(t, t0, t0 + 0.3))*(1 + vote + 0.1*math.sin(math.pi*seg(t, 6.2, 6.6))), pad=34)
            if rv > 0: check(c, 905, y, a*rv, 0.75)
    label(c, t, "CARTA STAGNOLA", 0.1, 1.34, WHITE, size=54)
    label(c, t, "QUASI TUTTI SBAGLIANO…", 4.6, 6.06, WHITE, size=50)
    label(c, t, "NON CAMBIA NIENTE!", 6.08, 7.66, GREEN, size=54)
    label(c, t, "PIÙ SOTTILE DI UN CAPELLO", 7.68, 10.04, WHITE, size=48)
    label(c, t, "DA SOLO SI STRAPPEREBBE", 10.08, 12.56, RED, WHITE, size=48)
    label(c, t, "ULTIMO PASSAGGIO…", 12.6, 14.2, WHITE, size=52)
    label(c, t, "2 FOGLI INSIEME!", 14.24, 15.8, YELLOW, size=56)
    label(c, t, "CONTRO I RULLI: LUCIDO", 15.84, 20.33, WHITE, size=48)
    label(c, t, "TRA LORO: OPACO", 20.37, 22.9, '#a3a8ae', size=52)
    label(c, t, "NON È NEMMENO STAGNO…", 23.72, 25.36, WHITE, size=50)
    label(c, t, "È ALLUMINIO!", 25.4, 26.44, CYAN, size=56)
    label(c, t, "UNICA ECCEZIONE", 26.48, 28.76, ORANGE, size=52)
    label(c, t, "LEGGI LA CONFEZIONE", 28.8, 30.4, YELLOW, size=52)
    if t > 30.44:
        pill(c, "IO LO SAPEVO", 300, 345, 46, BLUE, scale=eback(seg(t, 30.46, 30.76)))
        pill(c, "NON LO SAPEVO", 790, 345, 46, ORANGE, scale=eback(seg(t, 30.64, 30.94)))
def scene(c, fn, t, a, zoom, cx=540, cy=900):
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-cx, -cy)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); dust(c, t)
    T = [(s_intro, -1, 7.5), (s_thin, 7.5, 12.5), (s_mill, 12.5, 22.75), (s_metal, 22.75, 26.3), (s_box, 26.3, 99)]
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
