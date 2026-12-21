from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 36.6, 33.3
R = random.Random(8)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
TAPEY, TEAL, STEEL, WOOD = '#ffd93b', '#17a89a', '#c3cfdd', '#d99a55'

# ---------- sfondo (una volta): carta da progetto blu con griglia
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.RadialGradient(540, 860, 80, 540, 900, 1300)
g.add_color_stop_rgb(0, *rgb('#1f4f8a')); g.add_color_stop_rgb(1, *rgb('#081631')); b.set_source(g); b.paint()
for k in range(0, 40):
    big = k % 5 == 0
    b.set_source_rgba(1, 1, 1, 0.085 if big else 0.035); b.set_line_width(3 if big else 2)
    b.move_to(k*54, 0); b.line_to(k*54, H); b.stroke(); b.move_to(0, k*54 + 12); b.line_to(W, k*54 + 12); b.stroke()
DUST = [(R.uniform(0, W), R.uniform(0, H), R.uniform(2, 4.5), R.uniform(0, 6)) for _ in range(36)]
def bg_dust(c, t):
    for x, y, r, p in DUST:
        c.arc(x + 10*math.sin(t*0.6 + p), (y - 14*t) % H, r, 0, 2*math.pi); c.set_source_rgba(1, 0.95, 0.7, 0.10 + 0.16*(0.5 + 0.5*math.sin(t*1.7 + p))); c.fill()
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

# ---------- il nastro col gancio (vista di fronte, in scala: T = 1 mm = spessore del gancio)
# zx = x dello zero della scala; e = 0 gancio dentro, 1 gancio fuori (si sposta esattamente di T)
def tape(c, zx, e, y0, T, HB, drop, xr=1300, lw=7):
    xb = zx + T                                   # il nastro inizia a 1 mm: manca proprio lo spessore del gancio
    c.rectangle(xb, y0, xr - xb, HB); gradstroke(c, 0, y0, 0, y0 + HB, ('#ffe87a', TAPEY, '#f2b91f'), lw)
    n = 1
    while zx + n*T < xr:
        x = zx + n*T; L = 0.40*HB if n % 10 == 0 else (0.30*HB if n % 5 == 0 else 0.20*HB)
        if n > 1:
            c.move_to(x, y0 + lw/2); c.line_to(x, y0 + L); c.set_source_rgba(*hexc(INK)); c.set_line_width(max(2.5, T*0.11)); c.set_line_cap(cairo.LINE_CAP_BUTT); c.stroke()
        if n % 10 == 0: text(c, str(n//10), x + T*0.9, y0 + 0.40*HB, 0.30*HB, fill=RED if n == 100 else INK)
        n += 1
    # gancio: placca + labbro
    xl = zx - e*T; hp0 = y0 + 0.46*HB; hp1 = y0 + 0.94*HB; PL = 8.6*T
    c.new_path(); c.move_to(xl, y0 + 4); c.line_to(xl + T, y0 + 4); c.line_to(xl + T, hp0); c.line_to(xl + PL - 18, hp0)
    c.curve_to(xl + PL, hp0, xl + PL, hp1, xl + PL - 18, hp1); c.line_to(xl + T, hp1); c.line_to(xl + T, y0 + HB + drop); c.line_to(xl, y0 + HB + drop); c.close_path()
    gradstroke(c, xl, hp0, xl + PL*0.5, hp1 + 40, ('#f3f7fc', STEEL, '#93a3b8'), lw)
    c.rectangle(xl + T*0.22, y0 + 14, T*0.16, HB + drop - 30); c.set_source_rgba(1, 1, 1, 0.7); c.fill()
    # rivetti (fissi al nastro) nelle asole (fisse al gancio)
    r = min(0.44*T, 0.15*HB); ym = (hp0 + hp1)/2
    for q in (3.2, 6.0):
        rc = zx + q*T; s0 = rc - r - e*T; s1 = rc + r + T - e*T
        rrect(c, s0 - 4, ym - r - 4, s1 - s0 + 8, 2*r + 8, r + 4); c.set_source_rgba(*hexc('#4a586e')); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.set_line_width(max(2.5, lw*0.55)); c.stroke()
        c.arc(rc, ym, r, 0, 2*math.pi); gradstroke(c, rc - r, ym - r, rc + r, ym + r, ('#fff0c4', '#d9a13a', '#8f6114'), max(2.5, lw*0.55))
        c.arc(rc - r*0.3, ym - r*0.3, r*0.25, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.8); c.fill()
    return xl
def case(c, x, y, s, spin=0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.new_path(); c.move_to(-200, 210); c.line_to(-200, -60); c.curve_to(-200, -210, -110, -220, 0, -220); c.curve_to(150, -220, 215, -140, 215, 0); c.line_to(215, 150); c.curve_to(215, 200, 200, 210, 160, 210); c.close_path()
    gradstroke(c, -150, -220, 150, 210, ('#2fd0bf', TEAL, '#0c6f68'), 10)
    c.arc(5, -15, 135, 0, 2*math.pi); fillstroke(c, '#0b2a3a', 8)
    c.arc(5, -15, 112, 0, 2*math.pi); fillstroke(c, WHITE, 6)
    text(c, "WHY", 5, -15, 78, fill=TEAL)
    c.new_path(); c.arc(5, -15, 124, spin, spin + 0.8); c.set_source_rgba(1, 1, 1, 0.5); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    rrect(c, -228, 20, 46, 110, 16); fillstroke(c, ORANGE, 7)
    c.restore()

# ---------- scena 1: il metro e il gancio che balla
def jig(t):
    a = fade(t, 1.4, 6.15, 0.15)
    return a*(0.5 + 0.5*math.sin(t*2*math.pi*3.4))
HZ = 200
def hook(c, t):
    k = eio(seg(t, 0.15, 1.05)); z = eio(seg(t, 2.45, 3.0))
    c.save(); fx, fy = lerp(540, 330, z), lerp(880, 930, z); s = lerp(1, 1.55, z)
    c.translate(lerp(540, 470, z), lerp(880, 900, z)); c.scale(s, s); c.translate(-fx, -fy)
    zx = lerp(560, HZ, k); e = jig(t)
    c.save(); c.translate(0, 0)
    tape(c, zx, e, 890, 21, 120, 82, xr=700, lw=6)
    case(c, 800, 800, 1.0, spin=-9*k)
    # bocchetta: labbro sotto cui esce il nastro
    rrect(c, 590, 880, 40, 140, 12); fillstroke(c, '#0c6f68', 6)
    c.restore()
    # segni di movimento
    m = fade(t, 1.4, 6.0, 0.15)
    if m > 0.01:
        for sgn in (-1, 1):
            for q in range(2):
                x = zx + 5 + sgn*(46 + q*22 + 6*math.sin(t*21)); h = 34 - q*10
                if sgn > 0: continue
                c.new_path(); c.arc(x + 60, 1050, 60 + h*0.2, math.pi - 0.5, math.pi + 0.5); c.set_source_rgba(*hexc(YELLOW, m*(1 - q*0.35))); c.set_line_width(8); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        arrow(c, zx + 20, 1128, zx - 42, 1128, YELLOW, w=9, alpha=m, head=22); arrow(c, zx - 20, 1128, zx + 62, 1128, YELLOW, w=9, alpha=m, head=22)
    c.restore()
    q = fade(t, 3.55, 5.9, 0.2)
    if q > 0.01:
        s = eback(seg(t, 3.55, 3.85))*(1 + 0.06*math.sin(t*7)); c.save(); c.translate(560, 570); c.scale(s, s); text(c, "?", 0, 0, 190, fill=YELLOW, sw=22, alpha=q); c.restore()
    p = seg(t, 6.0, 6.25)*(1 - seg(t, 6.95, 7.1))
    if p > 0.01:
        glow(c, 540, 560, 260, GREEN, p*0.7)
        s = eback(seg(t, 6.0, 6.3)); c.save(); c.translate(540, 560); c.scale(s, s)
        c.arc(0, 0, 92, 0, 2*math.pi); fillstroke(c, GREEN, 9, p)
        c.move_to(-42, 2); c.line_to(-10, 36); c.line_to(46, -34); c.set_source_rgba(*hexc(INK, p)); c.set_line_width(20); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke(); c.restore()

# ---------- scena 2: gioco = spessore
def bracket(c, x0, x1, y, col, a, up=True):
    d = 26 if up else -26
    for cc, w in ((INK, 17), (col, 9)):
        c.new_path(); c.move_to(x0, y + d); c.line_to(x0, y); c.line_to(x1, y); c.line_to(x1, y + d)
        c.set_source_rgba(*hexc(cc, a)); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_MITER); c.stroke()
def play(c, t):
    T, zx, y0, HB, drop = 74, 330, 720, 290, 170
    if t < 9.1: e = 0.5 - 0.5*math.cos(2*math.pi*seg(t, 7.35, 8.55)*1.5) if t < 8.55 else 1.0
    else: e = 1.0
    xl = tape(c, zx, e, y0, T, HB, drop, lw=8)
    pill(c, "ZOOM", 930, 560, 36, WHITE, fg=INK, scale=eback(seg(t, 7.3, 7.6)), pad=22, rot=0.1)
    ga = seg(t, 8.45, 8.7)
    if ga > 0.01:                                  # il gioco: fessura tra gancio e nastro
        pu = 0.75 + 0.25*math.sin(t*8)
        c.rectangle(zx, y0 + 6, T, 0.46*HB - 10); c.set_source_rgba(*hexc(BLUE, 0.85*ga*pu)); c.fill()
        bracket(c, zx + 3, zx + T - 3, y0 - 38, BLUE, ga)
        pill(c, "QUANTO SI MUOVE", zx + T/2 + 90, y0 - 105, 38, BLUE, scale=eback(seg(t, 8.48, 8.8)), pad=22)
    sa = seg(t, 9.3, 9.55)
    if sa > 0.01:                                  # lo spessore del gancio
        bracket(c, zx - T + 3, zx - 3, y0 + HB + drop + 40, ORANGE, sa, up=False)
        pill(c, "QUANTO È SPESSO", zx - T/2 + 105, y0 + HB + drop + 105, 38, ORANGE, fg=INK, scale=eback(seg(t, 9.3, 9.6)), pad=22)
        k = eio(seg(t, 10.05, 10.75)); arc = -150*math.sin(math.pi*k)
        x = lerp(zx - T, zx, k); yy = lerp(y0 + 30, y0 + 6, k) + arc; hh = 0.46*HB - 10
        c.rectangle(x + 2, yy, T - 4, hh); c.set_source_rgba(*hexc(ORANGE, 0.95*sa)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, sa)); c.set_line_width(6); c.stroke()
    ma = seg(t, 10.75, 10.95)
    if ma > 0.01:
        glow(c, zx + T/2, y0 + 60, 230, GREEN, 0.8*ma*(1 - 0.5*seg(t, 11, 11.8)))
    s = eback(seg(t, 11.35, 11.65))
    if s > 0.01:
        c.save(); c.translate(790, 1185); c.scale(s, s); text(c, "≈ 1 mm" if False else "1 mm", 0, 0, 130, fill=YELLOW, sw=22); text(c, "CIRCA", 0, -100, 46, fill=WHITE, sw=12); c.restore()

# ---------- scene 3 e 4: misura esterna / interna
T3, Y3, HB3, DR3 = 46, 740, 230, 150
def plank(c, x, y, h, xr=1300):
    c.rectangle(x, y, xr - x, h); gradstroke(c, 0, y, 0, y + h, ('#eab273', WOOD, '#a96a2c'), 8)
    c.save(); c.rectangle(x, y, xr - x, h); c.clip()
    for q in range(6):
        c.new_path(); yy = y + h*(q + 0.6)/6
        for j in range(26): c.line_to(x + j*44, yy + 7*math.sin(j*0.5 + q*1.9) + 3*math.sin(j*1.3 + q))
        c.set_source_rgba(0.42, 0.22, 0.06, 0.35); c.set_line_width(4); c.stroke()
    for ex, ey in ((x + 330, y + h*0.42), (x + 640, y + h*0.7)):
        for rr in (26, 15, 6): c.save(); c.translate(ex, ey); c.scale(1.7, 1); c.arc(0, 0, rr, 0, 2*math.pi); c.restore(); c.set_source_rgba(0.42, 0.22, 0.06, 0.45); c.set_line_width(4); c.stroke()
    c.restore()
def zeroline(c, x, y0, y1, ok, a):
    if a <= 0.01: return
    col = GREEN if ok > 0.5 else RED
    for cc, w in ((INK, 15), (col, 8)):
        c.set_source_rgba(*hexc(cc, a)); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_BUTT); c.set_dash([26, 14]); c.move_to(x, y0); c.line_to(x, y1); c.stroke(); c.set_dash([])
    s = 1 + 0.25*math.sin(math.pi*seg(ok, 0.5, 1))
    c.save(); c.translate(x, y0 - 44); c.scale(s, s); c.arc(0, 0, 50, 0, 2*math.pi); fillstroke(c, col, 8, a); text(c, "0", 0, 0, 64, fill=INK if ok > 0.5 else WHITE, alpha=a); c.restore()
def outside(c, t, k=None, full=True):
    P = 400
    k = eio(seg(t, 14.3, 15.5)) if k is None else k
    inn = 1 - eout(seg(t, 12.55, 13.4)) if full else 0
    zx = P - T3*(1 - k) - 420*inn*0
    plank(c, P, Y3 + HB3 + 4, 250)
    c.save(); c.translate(0, -300*inn)
    tape(c, zx, k, Y3, T3, HB3, DR3)
    c.restore()
    if full:
        za = seg(t, 13.5, 13.8); zeroline(c, zx, 620, 1330, seg(t, 15.3, 15.7), za)
        pa = fade(t, 14.1, 15.5, 0.2)
        if pa > 0.01: arrow(c, 640 + 60*k, 640, 880 + 60*k, 640, ORANGE, w=26, alpha=pa, head=58)
        pill(c, "ASSE", 760, Y3 + HB3 + 130, 44, WHITE, fg=INK, scale=eback(seg(t, 13.5, 13.8)), pad=24)
        if t > 16.9:                               # freccia al bordo interno
            a = seg(t, 16.95, 17.2); arrow(c, P + 190, 1290, P + 22, 1160, GREEN, w=16, alpha=a, head=40)
            pill(c, "BORDO INTERNO", P + 300, 1320, 40, GREEN, fg=INK, scale=eback(seg(t, 17.0, 17.3)), pad=24)
def wall(c, x, y0=470, y1=1370):
    c.save(); c.rectangle(-400, y0, x + 400, y1 - y0); c.clip()
    c.set_source_rgb(*rgb('#e9ded0')); c.paint()
    bh = 74; row = 0; y = y0
    while y < y1:
        off = 0 if row % 2 else -75
        for j in range(-3, 6):
            bx = x - 150*(j + 1) + off + (75 if row % 2 else 75)
            rrect(c, bx + 5, y + 5, 140, bh - 10, 8); c.set_source_rgb(*rgb(('#c8553d', '#b94a34', '#d2634a')[(row*2 + j) % 3])); c.fill()
        y += bh; row += 1
    c.restore()
    c.move_to(x, y0); c.line_to(x, y1); c.set_source_rgba(*hexc(INK)); c.set_line_width(9); c.stroke()
def inside(c, t, k=None, full=True):
    Wx = 330
    k = eio(seg(t, 18.9, 20.35)) if k is None else k
    inn = 1 - eout(seg(t, 17.95, 18.75)) if full else 0
    zx = Wx + T3*(1 - k)
    wall(c, Wx, 470 if full else 520, 1370 if full else 1300)
    c.save(); c.translate(420*inn, 0); tape(c, zx, 1 - k, Y3, T3, HB3, DR3); c.restore()
    if full:
        za = seg(t, 18.75, 19.0); zeroline(c, zx, 620, 1330, seg(t, 20.2, 20.6), za)
        pa = fade(t, 18.4, 20.4, 0.2)
        if pa > 0.01: arrow(c, 940 - 70*k, 640, 700 - 70*k, 640, BLUE, w=26, alpha=pa, head=58)
        pill(c, "MURO", 160, 1240, 44, WHITE, fg=INK, scale=eback(seg(t, 18.7, 19.0)), pad=24)
        if t > 21.6:
            a = seg(t, 21.7, 21.95); arrow(c, Wx + 230, 1290, Wx + 22, 1160, GREEN, w=16, alpha=a, head=40)
            pill(c, "BORDO ESTERNO", Wx + 340, 1320, 40, GREEN, fg=INK, scale=eback(seg(t, 21.75, 22.05)), pad=24)

# ---------- scena 5: riepilogo
def tick(c, x, y, s, a=1):
    if s <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s); c.arc(0, 0, 60, 0, 2*math.pi); fillstroke(c, GREEN, 8, a)
    c.move_to(-28, 2); c.line_to(-7, 24); c.line_to(30, -22); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke(); c.restore()
def recap(c, t):
    for i, (fn, s_, col, t0) in enumerate(((outside, "AGGANCI E TIRI", ORANGE, 22.55), (inside, "APPOGGI E SPINGI", BLUE, 22.8))):
        y = 460 + i*460; s = eback(seg(t, t0, t0 + 0.35))
        if s <= 0.01: continue
        c.save(); c.translate(540, y + 200); c.scale(s, s); c.translate(-540, -y - 200)
        rrect(c, 90, y, 900, 400, 40); c.set_source_rgb(*rgb('#123a68')); c.fill_preserve(); c.save(); c.clip()
        c.translate(90, y - 512); c.scale(0.8, 0.8); fn(c, t, k=1.0, full=False)
        zx = 400 if i == 0 else 330
        for cc, w in ((INK, 15), (GREEN, 8)):
            c.set_source_rgba(*hexc(cc)); c.set_line_width(w); c.set_dash([26, 14]); c.move_to(zx, 560); c.line_to(zx, 1290); c.stroke(); c.set_dash([])
        c.restore()
        rrect(c, 90, y, 900, 400, 40); c.set_source_rgba(*hexc(INK)); c.set_line_width(9); c.stroke()
        pill(c, s_, 560, y + 8, 40, col, fg=INK if i == 0 else WHITE, pad=26)
        c.restore()
        tick(c, 930, y + 335, eback(seg(t, 23.95 + i*0.15, 24.25 + i*0.15)))

# ---------- scena 6: la fessura (gancio visto di fronte)
def nail(c, x, y, s, a=1):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.arc(0, 0, 46, 0, 2*math.pi); gradstroke(c, -46, -46, 46, 46, ('#ffffff', '#aab6c6', '#5f6d82'), 7, a)
    for q in range(-1, 2):
        c.move_to(-22, q*15 - 6); c.line_to(22, q*15 + 6)
    c.set_source_rgba(0.2, 0.27, 0.36, 0.35*a); c.set_line_width(4); c.stroke(); c.restore()
def slot(c, t):
    x0, x1, y0, y1 = 300, 780, 640, 1180
    # nastro in sezione (curvo) sopra il gancio
    c.new_path(); c.move_to(250, 600); c.curve_to(400, 680, 680, 680, 830, 600); c.set_source_rgba(*hexc(INK)); c.set_line_width(40); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.new_path(); c.move_to(250, 600); c.curve_to(400, 680, 680, 680, 830, 600); c.set_source_rgba(*hexc(TAPEY)); c.set_line_width(24); c.stroke()
    def lip():
        c.new_path(); c.move_to(x0, y0 + 30); c.curve_to(x0 + 90, y0 + 58, x1 - 90, y0 + 58, x1, y0 + 30); c.line_to(x1, y1 - 60)
        c.curve_to(x1, y1, x1 - 30, y1, x1 - 60, y1)
        n = 14; xa, xb = x1 - 60, 540 + 34        # bordo seghettato
        for q in range(n): c.line_to(lerp(xa, xb, (q + 0.5)/n), y1 - 14); c.line_to(lerp(xa, xb, (q + 1)/n), y1)
        c.line_to(574, 960); c.arc_negative(540, 960, 34, 0, math.pi); c.line_to(506, y1)
        xa, xb = 506, x0 + 60
        for q in range(n): c.line_to(lerp(xa, xb, (q + 0.5)/n), y1 - 14); c.line_to(lerp(xa, xb, (q + 1)/n), y1)
        c.curve_to(x0 + 30, y1, x0, y1, x0, y1 - 60); c.close_path()
    lip(); gradstroke(c, x0, y0, x1, y1, ('#f3f7fc', STEEL, '#8595ab'), 9)
    c.move_to(x0 + 34, y0 + 90); c.line_to(x0 + 34, y1 - 90); c.set_source_rgba(1, 1, 1, 0.7); c.set_line_width(14); c.stroke()
    ha = fade(t, 25.1, 27.05, 0.2)
    if ha > 0.01:
        pu = 0.6 + 0.4*math.sin(t*9)
        c.new_path(); c.move_to(506, y1 + 4); c.line_to(506, 960); c.arc(540, 960, 34, math.pi, 0); c.line_to(574, y1 + 4); c.set_source_rgba(*hexc(YELLOW, ha*pu)); c.set_line_width(16); c.stroke()
        arrow(c, 800, 1330, 610, 1150, YELLOW, w=18, alpha=ha, head=44)
    na = seg(t, 26.5, 26.65)
    if na > 0.01:
        k = eout(seg(t, 26.5, 27.05)); nail(c, 540, lerp(1390, 965, k), 1.25, na)
        sp = seg(t, 27.0, 27.4)
        if 0 < sp < 1:
            for q in range(8):
                an = q*math.pi/4 + 0.2; r0 = 80 + 60*sp
                c.move_to(540 + r0*math.cos(an), 965 + r0*math.sin(an)); c.line_to(540 + (r0 + 36)*math.cos(an), 965 + (r0 + 36)*math.sin(an)); c.set_source_rgba(*hexc(YELLOW, 1 - sp)); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

# ---------- scena 7: il cerchio perfetto
CC, RR = (540, 885), 335
A0 = -0.55
def circle(c, t):
    rrect(c, 110, 455, 860, 860, 34); gradstroke(c, 110, 455, 970, 1315, ('#f0c48c', '#e0aa68', '#c98d4a'), 10)
    c.save(); rrect(c, 110, 455, 860, 860, 34); c.clip()
    for q in range(11):
        c.new_path()
        for j in range(24): c.line_to(100 + j*40, 480 + q*78 + 9*math.sin(j*0.42 + q*2.1) + 4*math.sin(j*1.1 + q))
        c.set_source_rgba(0.45, 0.25, 0.08, 0.22); c.set_line_width(4); c.stroke()
    c.restore()
    k = eio(seg(t, 27.75, 29.35)); an = A0 + 2*math.pi*k
    if k > 0:
        c.new_path(); c.arc(*CC, RR, A0, an); c.set_source_rgba(*hexc('#27324a')); c.set_line_width(13); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    out = seg(t, 29.75, 30.1)                      # il metro se ne va e il cerchio sorride
    sm = eback(seg(t, 30.05, 30.45))
    if sm > 0.01:
        c.save(); c.translate(*CC); c.scale(sm, sm)
        c.arc(0, 0, RR - 8, 0, 2*math.pi); c.set_source_rgba(1, 0.84, 0.22, 0.9*min(1, sm)); c.fill()
        bl = 0.12 if (t % 1.7) < 0.12 else 1
        for sx in (-115, 115):
            c.save(); c.translate(sx, -80); c.scale(1, bl); c.arc(0, 0, 38, 0, 2*math.pi); c.restore(); c.set_source_rgba(*hexc('#27324a')); c.fill()
            if bl == 1: c.arc(sx + 12, -94, 12, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 1); c.fill()
            c.arc(sx*1.75, 40, 34, 0, 2*math.pi); c.set_source_rgba(1, 0.45, 0.4, 0.55); c.fill()
        c.new_path(); c.arc(0, 40, 160, 0.35, math.pi - 0.35); c.set_source_rgba(*hexc('#27324a')); c.set_line_width(20); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke(); c.restore()
        c.new_path(); c.arc(*CC, RR, 0, 2*math.pi); c.set_source_rgba(*hexc('#27324a')); c.set_line_width(13); c.stroke()
    if out < 1:
        c.save(); c.translate(*CC); c.rotate(an)
        c.push_group(); L = RR + 150
        c.rectangle(18, -48, L - 18, 96); gradstroke(c, 0, -48, 0, 48, ('#ffe87a', TAPEY, '#f2b91f'), 7)
        for q in range(1, 48):
            x = q*10; h = 34 if q % 10 == 0 else (24 if q % 5 == 0 else 15)
            if x > 60: c.move_to(x, -45); c.line_to(x, -45 + h); c.set_source_rgba(*hexc(INK)); c.set_line_width(2.6); c.set_line_cap(cairo.LINE_CAP_BUTT); c.stroke()
        rrect(c, 4, -40, 96, 80, 10); gradstroke(c, 0, -40, 60, 40, ('#f3f7fc', STEEL, '#93a3b8'), 6)
        for q in (-18, 18): c.arc(70, q, 9, 0, 2*math.pi); fillstroke(c, '#d9a13a', 3)
        c.pop_group_to_source(); c.paint_with_alpha(1 - out); c.restore()
        # matita
        px, py = CC[0] + RR*math.cos(an), CC[1] + RR*math.sin(an)
        c.save(); c.translate(px, py); c.rotate(math.radians(28) + 0.05*math.sin(t*16)*(0 < k < 1)); c.push_group()
        c.move_to(0, 0); c.line_to(-22, -58); c.line_to(22, -58); c.close_path(); fillstroke(c, '#f5d6a8', 6)
        c.move_to(0, 0); c.line_to(-8, -21); c.line_to(8, -21); c.close_path(); c.set_source_rgba(*hexc('#27324a')); c.fill()
        c.rectangle(-22, -250, 44, 192); fillstroke(c, RED, 6); c.rectangle(-6, -247, 12, 186); c.set_source_rgba(1, 1, 1, 0.35); c.fill()
        c.rectangle(-22, -276, 44, 28); fillstroke(c, STEEL, 6); rrect(c, -22, -312, 44, 38, 12); fillstroke(c, '#ff9db0', 6)
        c.pop_group_to_source(); c.paint_with_alpha(1 - out); c.restore()
    nail(c, *CC, 0.62)

# ---------- UI
WORDS = json.load(open('words.json')); CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 3.5 < t < 6.98: return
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
def xmark(c, x, y, a, s=1.0):
    c.set_source_rgba(*hexc(RED, a)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - 40*s, y - 36*s); c.line_to(x + 40*s, y + 36*s); c.move_to(x + 40*s, y - 36*s); c.line_to(x - 40*s, y + 36*s); c.stroke()
def label(c, t, s, t0, t1, col, fg=INK, size=56):
    a = seg(t, t0, t0 + 0.2)*(1 - seg(t, t1 - 0.25, t1))
    pill(c, s, 540, 345, size, col, fg=fg, alpha=a, scale=eback(seg(t, t0, t0 + 0.3)))
def ui(c, t):
    pill(c, "PERCHÉ FUNZIONA?", 470, 190, 50, ORANGE, scale=eback(seg(t, 0, 0.35)))
    pill(c, "#08", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 3.5, 5.75, 0.2)
    if a > 0:
        s = eback(seg(t, 3.5, 3.8)); c.save(); c.translate(540, 335); c.scale(s, s); text(c, "PERCHÉ BALLA?", 0, 0, 84, fill=YELLOW, sw=20, alpha=a); c.restore()
    a = 1 - seg(t, 6.75, 7.0)
    if t > 3.6 and a > 0:
        for (s_, y, t0, good) in (("SI È ALLENTATO", 1420, 3.62, 0), ("LO FANNO APPOSTA", 1565, 4.68, 1)):
            if t < t0: continue
            rv = seg(t, 6.0, 6.2)
            pill(c, s_, 540, y if t < 6 else y + (0 if good else 0), 50, BLUE if not good else GREEN, fg=WHITE if not good else INK, alpha=a*(1 - (0.0 if good else 0.5)*rv), scale=eback(seg(t, t0, t0 + 0.3))*(1 + 0.1*math.sin(math.pi*seg(t, 6.0, 6.4))*good), pad=34)
            if rv > 0 and not good: xmark(c, 540, y, a*rv, 1.05)
    label(c, t, "GUARDA IL GANCIO…", 0.1, 3.45, WHITE)
    label(c, t, "NON È UN DIFETTO!", 6.0, 7.05, GREEN)
    label(c, t, "DI QUANTO SI MUOVE?", 7.2, 9.1, YELLOW)
    label(c, t, "ESATTAMENTE IL SUO SPESSORE", 9.14, 12.4, ORANGE, size=46)
    label(c, t, "1 · AGGANCI E TIRI", 13.0, 15.3, ORANGE)
    label(c, t, "IL GANCIO ESCE", 15.35, 17.85, GREEN)
    label(c, t, "2 · APPOGGI E SPINGI", 18.0, 20.0, BLUE, WHITE)
    label(c, t, "IL GANCIO RIENTRA", 20.05, 22.5, GREEN)
    label(c, t, "SEMPRE GIUSTA!", 23.95, 24.8, GREEN)
    label(c, t, "E QUESTA FESSURA?", 24.95, 26.55, YELLOW)
    label(c, t, "È PER UN CHIODO!", 26.6, 27.75, WHITE)
    label(c, t, "DIVENTA UN COMPASSO!", 27.9, 30.5, GREEN, size=52)
    if t > 30.6:
        pill(c, "IO LO SAPEVO", 300, 335, 46, BLUE, scale=eback(seg(t, 30.62, 30.92)))
        pill(c, "NON LO SAPEVO", 790, 335, 46, ORANGE, scale=eback(seg(t, 30.8, 31.1)))
def scene(c, fn, t, a, zoom):
    if a <= 0: return
    c.save(); c.translate(540, 880); c.scale(zoom, zoom); c.translate(-540, -880)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); bg_dust(c, t)
    T = [(hook, -1, 7.0), (play, 7.0, 12.42), (outside, 12.42, 17.86), (inside, 17.86, 22.5), (recap, 22.5, 24.82), (slot, 24.82, 27.45), (circle, 27.45, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.22))*(1 - seg(t, b_, b_ + 0.22))
        z = 0.82 + 0.18*eback(seg(t, 0, 0.5)) if a < 0 else 1.0
        scene(c, fn, t, al, z)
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
