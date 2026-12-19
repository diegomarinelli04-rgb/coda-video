from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 41.6, 38.35
R = random.Random(6)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
WATER, GLY, SNOW, PURPLE = '#5fb4ff', '#b18cff', '#f4fbff', '#8a5cff'

# ---------- background (drawn once): notte d'inverno
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.RadialGradient(540, 820, 80, 540, 900, 1300)
g.add_color_stop_rgb(0, *rgb('#283a73')); g.add_color_stop_rgb(1, *rgb('#080c20')); b.set_source(g); b.paint()
for _ in range(24):
    x, y, r = R.uniform(0, W), R.uniform(0, H), R.uniform(30, 90)
    gg = cairo.RadialGradient(x, y, 0, x, y, r); gg.add_color_stop_rgba(0, 1, 1, 1, 0.05); gg.add_color_stop_rgba(1, 1, 1, 1, 0)
    b.set_source(gg); b.arc(x, y, r, 0, 2*math.pi); b.fill()
BGSNOW = [(R.uniform(0, W), R.uniform(0, H), R.uniform(2.5, 6), R.uniform(25, 60), R.uniform(0, 6)) for _ in range(55)]
def bg_snow(c, t):
    for x, y, r, v, p in BGSNOW:
        yy = (y + v*t) % (H + 20) - 10; xx = x + 14*math.sin(t*0.8 + p)
        c.arc(xx, yy, r, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.22); c.fill()

def glow(c, x, y, r, col, a):
    if a <= 0.01: return
    g = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(col)
    g.add_color_stop_rgba(0, *k, 0.6*a); g.add_color_stop_rgba(0.4, *k, 0.22*a); g.add_color_stop_rgba(1, *k, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2*math.pi); c.fill()
def fillstroke(c, col, lw=7, a=1):
    c.set_source_rgba(*hexc(col, a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(lw); c.stroke()
def flake(c, x, y, r, a=1.0, spin=0.0):
    """fiocco piatto che si gira: ellisse schiacciata secondo spin"""
    sy = 0.35 + 0.65*abs(math.cos(spin))
    c.save(); c.translate(x, y); c.scale(1, sy)
    c.arc(0, 0, r + 2.2, 0, 2*math.pi); c.set_source_rgba(*hexc('#1c2a55', 0.55*a)); c.fill()
    c.arc(0, 0, r, 0, 2*math.pi); c.set_source_rgba(*hexc(SNOW, a)); c.fill()
    c.restore()

# ---------- la palla di vetro con la neve
GR = 300
GFLAKES = []
for i in range(72):
    gx = R.uniform(-0.72, 0.72)*GR; gy = 0.6*GR - R.uniform(0, 14)
    r = R.uniform(0.15, 0.78)*GR; th = R.uniform(0, 2*math.pi); w = R.uniform(4.5, 7.5)*R.choice((1, 1, -1))
    GFLAKES.append((gx, gy, r, th, w, R.uniform(6, 10.5), R.uniform(0, 6), R.uniform(17, 34)))
def ground_y(x): return 0.6*GR - 18*math.cos(x/GR*1.6)
def tree(c, x, y, s):
    c.rectangle(x - 12*s, y - 10*s, 24*s, 30*s); fillstroke(c, '#7a4a22', 5)
    for k, (w, h, yy) in enumerate(((95, 80, -20), (75, 70, -75), (52, 60, -125))):
        c.move_to(x - w*s, y + yy*s); c.line_to(x + w*s, y + yy*s); c.line_to(x, y + (yy - h)*s); c.close_path()
        fillstroke(c, '#1fae6a', 5)
    c.save(); c.translate(x, y - 192*s); c.rotate(0.2)
    for k in range(5):
        an = -math.pi/2 + k*2*math.pi/5; an2 = an + math.pi/5
        c.line_to(22*s*math.cos(an), 22*s*math.sin(an)); c.line_to(9*s*math.cos(an2), 9*s*math.sin(an2))
    c.close_path(); fillstroke(c, YELLOW, 4); c.restore()
def house(c, x, y, s):
    c.rectangle(x - 55*s, y - 70*s, 110*s, 75*s); fillstroke(c, '#e0475b', 5)
    c.move_to(x - 72*s, y - 66*s); c.line_to(x + 72*s, y - 66*s); c.line_to(x, y - 130*s); c.close_path(); fillstroke(c, SNOW, 5)
    rrect(c, x - 15*s, y - 38*s, 30*s, 43*s, 6); fillstroke(c, '#5a2a18', 4)
    c.rectangle(x + 22*s, y - 58*s, 22*s, 20*s); c.set_source_rgb(*rgb(YELLOW)); c.fill()
def flake_pos(f, t, ts):
    gx, gy, r, th, w, sz, p, v = f
    if t < ts: return gx, ground_y(gx) - sz*0.5, 0
    d = t - ts; te = 1.1
    sw_a = th + w*min(d, te)
    sx, sy = r*math.cos(sw_a)*0.9, r*math.sin(sw_a)*0.85 - 30
    if d < te:
        k = eout(min(1, d/0.45))
        return lerp(gx, sx, k), lerp(ground_y(gx) - sz*0.5, sy, k), d*6 + p
    dd = d - te
    x = sx + 22*math.sin(1.4*dd + p) - 22*math.sin(p)
    y = sy + v*dd
    yl = ground_y(x) - sz*0.5
    if y >= yl: return x, yl, 0
    return x, y, 1.4*dd + p
def globe(c, t, ts, cx=540, cy=800, hl=0.0):
    d = t - ts; shk = (1 - seg(d, 0, 1.1)) if d >= 0 else 0
    ox = 38*math.sin(2*math.pi*4.5*d)*shk if d >= 0 else 0
    rot = 0.07*math.sin(2*math.pi*4.5*d + 0.6)*shk if d >= 0 else 0
    c.save(); c.translate(cx + ox, cy); c.rotate(rot)
    glow(c, 0, 0, GR*1.5, '#7fd3ff', 0.35)
    # liquido
    c.save(); c.arc(0, 0, GR, 0, 2*math.pi); c.clip()
    g = cairo.RadialGradient(-80, -90, 20, 0, 0, GR)
    g.add_color_stop_rgba(0, *rgb('#cfeeff'), 0.55); g.add_color_stop_rgba(1, *rgb('#3f86d8'), 0.55)
    c.set_source(g); c.paint()
    # neve a terra + scena
    c.new_path(); c.move_to(-GR, GR)
    for j in range(41): x = -GR + 2*GR*j/40; c.line_to(x, ground_y(x) + 8)
    c.line_to(GR, GR); c.close_path(); fillstroke(c, SNOW, 6)
    tree(c, -95, ground_y(-95) + 8, 0.95); house(c, 120, ground_y(120) + 6, 0.85)
    for f in GFLAKES:
        x, y, sp = flake_pos(f, t, ts); flake(c, x, y, f[5], 0.97, sp)
    if hl > 0.01:
        c.arc(0, 0, GR - 18, 0, 2*math.pi); c.set_source_rgba(*hexc(YELLOW, hl*(0.55 + 0.45*math.sin(t*10)))); c.set_line_width(16); c.stroke()
    c.restore()
    # vetro
    c.arc(0, 0, GR, 0, 2*math.pi); c.set_source_rgba(*hexc(INK)); c.set_line_width(14); c.stroke()
    c.arc(0, 0, GR - 5, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.75); c.set_line_width(5); c.stroke()
    c.new_path(); c.arc(0, 0, GR - 40, math.radians(200), math.radians(250)); c.set_source_rgba(1, 1, 1, 0.55); c.set_line_width(22); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.new_path(); c.arc(0, 0, GR - 40, math.radians(262), math.radians(270)); c.stroke()
    # base
    y0 = 0.82*GR; y1 = GR + 115
    c.move_to(-205, y0); c.line_to(205, y0); c.line_to(255, y1); c.line_to(-255, y1); c.close_path(); fillstroke(c, '#c2283f', 9)
    c.rectangle(-232, y0 + 50, 464, 26); c.set_source_rgb(*rgb(YELLOW)); c.fill()
    rrect(c, -275, y1 - 8, 550, 34, 14); fillstroke(c, '#8e1a2c', 8)
    c.restore()

# ---------- le due provette
TX = (320, 760); TTOP, TBOT = 590, 1290; FTOP, FBOT = 690, 1262
FL = FBOT - FTOP; VW = FL/0.95
def gly(t): return seg(t, 11.7, 12.6)
def liquid_col(t, side):
    if side == 0: return rgb(WATER)
    k = gly(t); a, bb = rgb(WATER), rgb(GLY)
    return tuple(a[i]*(1 - k) + bb[i]*k for i in range(3))
def tube(c, t, i, cx):
    lev = 650 - (22*gly(t) if i == 1 else 0)
    rrect(c, cx - 112, TTOP, 224, TBOT - TTOP, 46); c.set_source_rgba(1, 1, 1, 0.06); c.fill()
    c.save(); rrect(c, cx - 112, TTOP, 224, TBOT - TTOP, 46); c.clip()
    col = liquid_col(t, i) if i == 1 else rgb(WATER)
    g = cairo.LinearGradient(0, lev, 0, TBOT); g.add_color_stop_rgba(0, *col, 0.5); g.add_color_stop_rgba(1, *col, 0.8)
    c.new_path(); c.move_to(cx - 112, lev)
    for j in range(23): c.line_to(cx - 112 + 224*j/22, lev + 5*math.sin(j*0.7 + t*(3 if i == 0 else 1.2)))
    c.line_to(cx + 112, TBOT); c.line_to(cx - 112, TBOT); c.close_path(); c.set_source(g); c.fill()
    if i == 1 and gly(t) > 0:  # liquido denso: strisce lente
        k = gly(t)
        for j in range(6):
            yy = lev + 60 + ((j*110 + t*14) % 600)
            c.new_path()
            for q in range(25): c.line_to(cx - 100 + 200*q/24, yy + 10*math.sin(q*0.5 + t*0.8 + j))
            c.set_source_rgba(1, 1, 1, 0.16*k); c.set_line_width(7); c.stroke()
    c.restore()
    rrect(c, cx - 112, TTOP, 224, TBOT - TTOP, 46); c.set_source_rgba(*hexc(INK)); c.set_line_width(14); c.stroke()
    rrect(c, cx - 112, TTOP, 224, TBOT - TTOP, 46); c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(5); c.stroke()
    c.rectangle(cx - 80, TTOP + 30, 18, TBOT - TTOP - 90); c.set_source_rgba(1, 1, 1, 0.22); c.fill()
def drag(c, x, y, a):
    if a <= 0.01: return
    for dx in (-34, 34):
        arrow(c, x + dx, y + 95, x + dx, y + 30, RED, w=10, alpha=a, head=26)
def tflake(c, x, y, a, sp, r=28):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.rotate(0.3*math.sin(sp)); c.scale(1, 0.3 + 0.7*abs(math.cos(sp))); hexflake(c, r, a, 5, 3.5); c.restore()
def tube_labels(c, t, t0):
    pill(c, "SOLO ACQUA", TX[0], 500, 38, BLUE, scale=eback(seg(t, t0 + 0.1, t0 + 0.4)), pad=24)
    if t0 < 11 and t < 11.3: pill(c, "ACQUA", TX[1], 500, 38, BLUE, scale=eback(seg(t, t0 + 0.2, t0 + 0.5))*(1 - seg(t, 11.15, 11.3)), pad=24)
    elif t0 > 11 or t > 12.75:
        s = eback(seg(t, 12.75, 13.05)) if t0 < 11 else eback(seg(t, t0 + 0.2, t0 + 0.5))
        pill(c, "ACQUA + GLICERINA", TX[1], 500, 34, PURPLE, scale=s, pad=22)
def tubes(c, t):
    for i, cx in enumerate(TX): tube(c, t, i, cx)
    tube_labels(c, t, 9.95)
    # fiocchi che cadono in loop
    tg = 12.2
    for i, cx in enumerate(TX):
        for k in range(2):
            if i == 0 or t < tg: P = VW*(t - 9.95)
            else: P = VW*(tg - 9.95) + VW/3*(t - tg)
            u = ((P + k*FL/2) % FL)/FL
            y = FTOP + u*FL; a = min(1, u/0.08, (1 - u)/0.06)
            x = cx + (8 if i == 0 else 28)*math.sin(u*(4 if i == 0 else 9) + k*2)
            tflake(c, x, y, a, u*(5 if i == 0 else 14) + k)
            if i == 1: drag(c, x, y, a*fade(t, 16.4, 18.6, 0.25)*(0.75 + 0.25*math.sin(t*12)))
    # bottiglia di glicerina che versa
    ba = fade(t, 11.3, 12.75, 0.3)
    if ba > 0.01:
        c.save(); c.translate(930, 470); c.rotate(lerp(-0.4, -2.0, eio(seg(t, 11.3, 11.7)))); c.scale(0.95, 0.95)
        c.push_group()
        rrect(c, -55, -110, 110, 170, 22); fillstroke(c, '#e9e4ff', 7)
        rrect(c, -22, -150, 44, 46, 10); fillstroke(c, '#c7bdf5', 6)
        rrect(c, -48, -60, 96, 60, 10); fillstroke(c, PURPLE, 5)
        c.move_to(0, -48); c.curve_to(14, -30, 16, -22, 0, -12); c.curve_to(-16, -22, -14, -30, 0, -48); c.set_source_rgb(1, 1, 1); c.fill()
        c.pop_group_to_source(); c.paint_with_alpha(ba); c.restore()
        sa = fade(t, 11.62, 12.45, 0.12)
        if sa > 0.01:
            c.new_path(); c.move_to(800, 530)
            for q in range(18):
                v = q/17; c.line_to(lerp(800, 772, v) + 4*math.sin(v*9 + t*16), lerp(530, 640, v))
            c.set_source_rgba(*hexc('#efe6ff', 0.85*sa)); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
def race(c, t):
    for i, cx in enumerate(TX): tube(c, t, i, cx)
    tube_labels(c, t, 99)
    t0 = 24.4
    for i, cx in enumerate(TX):
        v = VW if i == 0 else VW/3
        d = max(0, t - t0); y = min(FBOT, FTOP + v*d)
        x = cx + (0 if i == 0 else 26*math.sin(d*3.2))
        tflake(c, x, y, 1, d*(5 if i == 0 else 4.5), 19)
        if i == 1 and y < FBOT: drag(c, x, y, seg(t, t0, t0 + 0.3)*(0.75 + 0.25*math.sin(t*12)))
        arr = t0 + FL/v
        if t > arr:
            pill(c, "1×" if i == 0 else "3×", cx, 1350, 46, WHITE if i == 0 else ORANGE, fg=INK, scale=eback(seg(t, arr, arr + 0.3)), pad=30)
    # traguardo
    for i, cx in enumerate(TX):
        for q in range(8):
            c.rectangle(cx - 100 + q*25, FBOT + 14, 12, 8); c.set_source_rgba(1, 1, 1, 0.7); c.fill()

# ---------- primo piano del fiocco
CP = (540, 860); CR = 390
STREAM = [(R.uniform(-CR, CR), R.uniform(0, 1), R.uniform(30, 80)) for _ in range(26)]
def hexflake(c, r, a=1.0, lw1=8, lw2=7):
    c.new_path()
    for k in range(6):
        an = k*math.pi/3; c.line_to(r*math.cos(an), r*math.sin(an))
    c.close_path(); c.set_source_rgba(*hexc(SNOW, a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(lw1); c.stroke()
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(6):
        an = k*math.pi/3
        c.move_to(0, 0); c.line_to(0.72*r*math.cos(an), 0.72*r*math.sin(an))
        for s in (0.35, 0.55):
            px, py = s*r*math.cos(an), s*r*math.sin(an)
            for dd in (-1, 1):
                c.move_to(px, py); c.line_to(px + 0.16*r*math.cos(an + dd*0.9), py + 0.16*r*math.sin(an + dd*0.9))
    c.set_source_rgba(*hexc('#8fc7ff', a)); c.set_line_width(lw2); c.stroke()
def fpos(t):
    t1 = 21.15
    if t < t1: return 0, -20, 0.0, abs(math.cos(2.4*(t - 19.0)))
    d = t - t1
    return 175*math.sin(2.1*d), -20 + 22*math.sin(4.2*d), -0.42*math.cos(2.1*d), 0.42
def closeup(c, t):
    cx, cy = CP
    c.save(); c.translate(cx, cy)
    glow(c, 0, 0, CR*1.35, '#9f7bff', 0.35)
    c.save(); c.arc(0, 0, CR, 0, 2*math.pi); c.clip()
    g = cairo.RadialGradient(-90, -100, 30, 0, 0, CR); g.add_color_stop_rgba(0, *rgb('#c9b7ff'), 0.6); g.add_color_stop_rgba(1, *rgb('#4a63c9'), 0.6)
    c.set_source(g); c.paint()
    # il liquido "scorre" verso l'alto: il fiocco sta scendendo
    for x, p, L in STREAM:
        y = CR - ((p*2*CR + t*150) % (2*CR))
        c.move_to(x, y); c.line_to(x, y - L); c.set_source_rgba(1, 1, 1, 0.28); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    fx, fy, rot, sy = fpos(t)
    if t > 21.15:  # scia a zig-zag
        for q in range(1, 22):
            tt = t - q*0.07
            if tt < 21.15: break
            px, py, _, _ = fpos(tt); py -= 150*q*0.07
            c.arc(px, py, 7, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.5*(1 - q/22)); c.fill()
    c.save(); c.translate(fx, fy); c.rotate(rot); c.scale(1, max(0.06, sy)); hexflake(c, 150); c.restore()
    if t < 21.15 and sy < 0.35:  # di taglio: sottilissimo
        a = 1 - sy/0.35
        for dd in (-1, 1): arrow(c, 0, fy + dd*95, 0, fy + dd*22, YELLOW, w=9, alpha=a, head=22)
    da = fade(t, 22.6, 23.9, 0.2)
    if da > 0.01:
        for dx in (-90, 0, 90):
            arrow(c, fx + dx, fy + 185, fx + dx, fy + 95, RED, w=12, alpha=da*(0.75 + 0.25*math.sin(t*12)), head=30)
    c.restore()
    c.arc(0, 0, CR, 0, 2*math.pi); c.set_source_rgba(*hexc(INK)); c.set_line_width(16); c.stroke()
    c.arc(0, 0, CR - 6, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.8); c.set_line_width(6); c.stroke()
    c.new_path(); c.arc(0, 0, CR - 45, math.radians(205), math.radians(245)); c.set_source_rgba(1, 1, 1, 0.45); c.set_line_width(20); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()

# ---------- finale: palla + lampada (l'invenzione)
def lamp(c, t, a):
    if a <= 0.01: return
    gx, gy = 540, 800
    c.save()
    c.move_to(150, 800); c.line_to(gx - 40, gy - GR + 20); c.line_to(gx + 40, gy - GR + 20); c.line_to(985, 800)
    c.line_to(gx + 40, gy + GR - 20); c.line_to(gx - 40, gy + GR - 20); c.close_path()
    c.set_source_rgba(*hexc(YELLOW, 0.3*a)); c.fill()
    c.restore()
    glow(c, 985, 800, 150, YELLOW, a*(0.85 + 0.15*math.sin(t*8)))
    c.arc(985, 800, 26, 0, 2*math.pi); c.set_source_rgba(1, 1, 0.9, a); c.fill()
    glow(c, 120, 800, 170, YELLOW, a)
    c.save(); c.translate(120, 800)
    c.arc(0, 0, 50, 0, 2*math.pi); fillstroke(c, '#fff4b0', 7, a)
    rrect(c, -60, 40, 34, 44, 8); fillstroke(c, '#9fb0c4', 6, a)
    c.restore()
def final(c, t):
    lamp(c, t, fade(t, 32.0, 35.05, 0.3))
    globe(c, t, 28.0)

def hook(c, t):
    globe(c, t, 0.05, hl=fade(t, 8.3, 9.7, 0.2))

# ---------- UI
WORDS = json.load(open('words.json')); CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 3.85 < t < 9.95: return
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
    pill(c, "#06", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 3.9, 9.7, 0.2)
    if a > 0:
        s = eback(seg(t, 3.9, 4.2)); c.save(); c.translate(540, 330); c.scale(s, s); text(c, "PERCHÉ COSÌ LENTA?", 0, 0, 72, fill=YELLOW, sw=18, alpha=a); c.restore()
    a = 1 - seg(t, 9.7, 9.95); rev = 8.08
    if t > 4.9 and a > 0:
        rv = seg(t, rev, rev + 0.25)
        pill(c, "FIOCCHI LEGGERI", 280, 1460, 40, BLUE, alpha=a*(1 - 0.6*rv), scale=eback(seg(t, 4.96, 5.26)), pad=24)
        if rv > 0:
            c.set_source_rgba(*hexc(RED, a*rv)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(230, 1420); c.line_to(330, 1500); c.move_to(330, 1420); c.line_to(230, 1500); c.stroke()
        if t > 6.75:
            k = 1 + 0.08*math.sin(math.pi*seg(t, 8.3, 8.7))
            pill(c, "LIQUIDO SPECIALE", 800, 1460, 40, GREEN, fg=INK, alpha=a, scale=eback(seg(t, 6.8, 7.1))*k, pad=24)
    label(c, t, "AGITI...", 0.1, 1.95, WHITE)
    label(c, t, "NEVE LENTISSIMA", 2.0, 3.85, BLUE, WHITE)
    label(c, t, "NON SOLO ACQUA", 10.0, 11.45, WHITE)
    label(c, t, "GLICERINA!", 11.48, 12.55, YELLOW)
    label(c, t, "PIÙ VISCOSA", 12.6, 15.3, PURPLE, WHITE)
    label(c, t, "COME UNO SCIROPPO", 15.33, 16.28, ORANGE)
    label(c, t, "IL FIOCCO FA FATICA", 16.32, 18.88, RED, WHITE)
    label(c, t, "PIATTI E SOTTILI", 19.04, 21.15, WHITE)
    label(c, t, "COME UNA FOGLIA", 21.18, 22.52, GREEN)
    label(c, t, "FRENANO DI PIÙ", 22.56, 24.05, RED, WHITE)
    label(c, t, "RISULTATO?", 24.08, 26.2, WHITE)
    label(c, t, "3 VOLTE PIÙ PIANO!", 26.24, 27.95, GREEN)
    label(c, t, "LA PRIMA?", 28.0, 29.5, WHITE)
    label(c, t, "NATA PER SBAGLIO", 29.52, 30.98, YELLOW)
    label(c, t, "OLTRE 100 ANNI FA", 31.0, 31.95, WHITE)
    label(c, t, "PER LE SALE OPERATORIE", 32.0, 35.0, YELLOW, size=50)
    if t > 35.7:
        pill(c, "IO LO SAPEVO", 300, 335, 46, BLUE, scale=eback(seg(t, 35.7, 36.0)))
        pill(c, "NON LO SAPEVO", 790, 335, 46, ORANGE, scale=eback(seg(t, 35.85, 36.15)))
def scene(c, fn, t, a, zoom):
    if a <= 0: return
    c.save(); c.translate(540, 880); c.scale(zoom, zoom); c.translate(-540, -880)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); bg_snow(c, t)
    T = [(hook, -1, 9.95), (tubes, 9.95, 18.9), (closeup, 18.9, 24.05), (race, 24.05, 27.95), (final, 27.95, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.25))*(1 - seg(t, b_, b_ + 0.25))
        z = 0.82 + 0.18*eback(seg(t, 0, 0.5)) if a < 0 else 0.88 + 0.12*eout(seg(t, a, a + 0.45))
        if a < 0: z *= (1 - 0.1*eio(seg(t, 3.8, 4.25))) * (1 + 0.3*eio(seg(t, 9.4, 10.1)))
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
