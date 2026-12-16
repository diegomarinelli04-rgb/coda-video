from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 40.95, 37.7
COLS = ['#ff4d5e', '#ffd23f', '#2ee59d', '#4da3ff', '#ff7ad1']
COPPER, COAT = '#e08a4a', '#8d6bff'
R = random.Random(4)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))

# ---------- background
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.RadialGradient(540, 820, 80, 540, 900, 1250)
g.add_color_stop_rgb(0, *rgb('#2a2463')); g.add_color_stop_rgb(1, *rgb('#0a0822')); b.set_source(g); b.paint()
SNOW = [(R.uniform(0, W), R.uniform(0, H), R.uniform(2.5, 6), R.uniform(35, 85), R.uniform(0, 6)) for _ in range(70)]
def snow(c, t):
    for x, y, r, v, p in SNOW:
        c.arc(x + 18*math.sin(t*0.8 + p), (y + v*t) % (H + 20) - 10, r, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.22); c.fill()
def glow(c, x, y, r, col, a):
    if a <= 0.01: return
    g = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(col)
    g.add_color_stop_rgba(0, *k, 0.75*a); g.add_color_stop_rgba(0.35, *k, 0.28*a); g.add_color_stop_rgba(1, *k, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2*math.pi); c.fill()
def stroke(c, pts, col, w, a=1, ink=8):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    for k, lw in ((INK, w + ink), (col, w)):
        if lw == w + ink and not ink: continue
        c.new_path(); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*hexc(k, a)); c.set_line_width(lw); c.stroke()

# ---------- tree (intro / finale)
TIERS = [(455, 720, 190), (600, 950, 290), (790, 1210, 385)]
GARL = [((425, 690), (650, 660), 70, 3), ((330, 900), (745, 850), 95, 5), ((225, 1150), (850, 1085), 110, 6)]
def q(p0, p1, sag, u):
    mx, my = (p0[0]+p1[0])/2, (p0[1]+p1[1])/2 + sag*1.4
    return ((1-u)**2*p0[0] + 2*u*(1-u)*mx + u*u*p1[0], (1-u)**2*p0[1] + 2*u*(1-u)*my + u*u*p1[1])
BULBS = [q(p0, p1, s, (i + 0.5)/n) for p0, p1, s, n in GARL for i in range(n)]
DEAD = 5
def tree(c, t):
    rrect(c, 495, 1190, 90, 120, 14); c.set_source_rgb(*rgb('#7a4a2b')); c.fill_preserve(); c.set_source_rgb(*rgb(INK)); c.set_line_width(7); c.stroke()
    for (y0, y1, hw), col in reversed(list(zip(TIERS, ('#2fae6b', '#259a5d', '#1c8650')))):
        c.new_path(); c.move_to(540, y0); c.curve_to(540 + hw*0.35, y0 + (y1-y0)*0.55, 540 + hw*0.7, y1 - 50, 540 + hw, y1)
        c.curve_to(540 + hw*0.5, y1 + 45, 540 - hw*0.5, y1 + 45, 540 - hw, y1); c.curve_to(540 - hw*0.7, y1 - 50, 540 - hw*0.35, y0 + (y1-y0)*0.55, 540, y0); c.close_path()
        c.set_source_rgb(*rgb(col)); c.fill_preserve(); c.set_source_rgb(*rgb(INK)); c.set_line_width(7); c.stroke()
    glow(c, 540, 450, 130, YELLOW, 0.7)
    c.new_path()
    for i in range(10):
        r = 52 if i % 2 == 0 else 23; an = -math.pi/2 + i*math.pi/5; c.line_to(540 + r*math.cos(an), 450 + r*math.sin(an))
    c.close_path(); c.set_source_rgb(*rgb(YELLOW)); c.fill_preserve(); c.set_source_rgb(*rgb(INK)); c.set_line_width(6); c.stroke()
    for p0, p1, s, n in GARL: stroke(c, [q(p0, p1, s, u/24) for u in range(25)], '#0e3d28', 7, ink=0)
    for i, (x, y) in enumerate(BULBS):
        on = 0.88 + 0.12*math.sin(t*4 + i*1.7); col = COLS[i % 5]
        if i == DEAD:
            col = COLS[1]
            fl = 1 if t < 0.35 else (0.0 if t > 0.75 else (1.0 if int(t*24) % 2 else 0.1))
            on = fl if t < 10 else 0
        s = 1.55 if i == DEAD else 1.0
        y += 24*s
        glow(c, x, y, 105*s, col, on)
        c.save(); c.translate(x, y); c.scale(s, s)
        rrect(c, -10, -32, 20, 18, 5); c.set_source_rgb(*rgb('#12351f')); c.fill_preserve(); c.set_source_rgb(*rgb(INK)); c.set_line_width(4); c.stroke()
        c.new_path(); c.move_to(-14, -16); c.curve_to(-28, 10, -12, 32, 0, 40); c.curve_to(12, 32, 28, 10, 14, -16); c.close_path()
        k = rgb(col); d = 0.25 + 0.75*on
        c.set_source_rgb(*(v*d + 0.1*(1-on) for v in k)); c.fill_preserve(); c.set_source_rgb(*rgb(INK)); c.set_line_width(4.5); c.stroke()
        c.arc(-7, -2, 4.5, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.3 + 0.5*on); c.fill()
        c.restore()
    x, y = BULBS[DEAD]; y += 40
    for k in range(5):
        u = seg(t, 0.65 + k*0.16, 1.7 + k*0.16)
        if 0 < u < 1: c.arc(x + 16*math.sin(u*7 + k), y - 40 - 130*u, 8 + 18*u, 0, 2*math.pi); c.set_source_rgba(0.85, 0.85, 0.9, 0.45*(1-u)); c.fill()
    a = fade(t, 0.75, 3.5)
    if a > 0: c.arc(x, y, 84 + 5*math.sin(t*10), 0, 2*math.pi); c.set_source_rgba(1, 1, 1, a); c.set_line_width(8); c.stroke()

# ---------- detailed bulb, local coords: leads end at (+-70, 440)
FIL = [(-70, -120)] + [(-70 + 140*u/40, -120 - 70*math.sin(math.pi*u/40) + 13*math.sin(u*1.57)) for u in range(1, 40)] + [(70, -120)]
SHY = 75
SH = [(-70, SHY)] + [(-70 + 140*u/20, SHY + 16*math.sin(math.pi*u/20)) for u in range(1, 20)] + [(70, SHY)]
def bulb(c, t, x, y, s, col, on=1.0, broken=0.0, coat=1.0, burn=0.0, shunt=0.0, ink=8, hl=0.0):
    """on: filament light; broken: 0..1 gap; coat: insulation left; shunt: current in the shunt"""
    glow(c, x, y - 110*s, 520*s, col, on*0.9)
    c.save(); c.translate(x, y); c.scale(s, s)
    def capsule():
        c.new_path(); c.move_to(-165, 235); c.line_to(-185, -150); c.curve_to(-185, -320, -90, -400, 0, -400); c.curve_to(90, -400, 185, -320, 185, -150); c.line_to(165, 235); c.close_path()
    capsule(); k = rgb(col)
    c.set_source_rgba(k[0], k[1], k[2], 0.13 + 0.22*on); c.fill()
    for sx in (-1, 1): stroke(c, [(70*sx, 440), (70*sx, -120)], '#cfd6e6', 14, ink=ink)
    # shunt with insulating coat wrapped on the posts
    if shunt > 0: glow(c, 0, SHY + 8, 190, YELLOW, shunt*0.5)
    stroke(c, SH, COPPER, 13, ink=ink)
    for sx in (-1, 1):
        for dy in (-14, 0, 14): stroke(c, [(70*sx - 15, SHY + dy + 4), (70*sx + 15, SHY + dy - 4)], COPPER, 9, ink=3)
    if coat > 0.01:
        stroke(c, SH, COAT, 25, a=coat, ink=ink)
        for sx in (-1, 1): stroke(c, [(70*sx, SHY - 22), (70*sx, SHY + 22)], COAT, 32, a=coat, ink=ink)
    if burn > 0:
        for k2 in range(16):
            u = (t*2.2 + k2*0.137) % 1; an = k2*2.4
            c.arc(-80 + 160*((k2*0.37) % 1) + 34*u*math.cos(an), SHY - 95*u, 10*(1-u) + 2, 0, 2*math.pi); c.set_source_rgba(*hexc(ORANGE if k2 % 2 else YELLOW, burn*(1-u))); c.fill()
        glow(c, 0, SHY, 210, ORANGE, burn)
    # filament
    n = len(FIL); cut = int(6*broken)
    fc = '#fff3c4' if on > 0.3 else '#6d6f86'
    if on > 0.05: glow(c, 0, -165, 230, '#fff0b0', on)
    if broken <= 0: stroke(c, FIL, fc, 10, ink=ink*0.6)
    else:
        stroke(c, [(px, py + 10*broken*(i/n)) for i, (px, py) in enumerate(FIL[:n//2 - cut])], fc, 10, ink=ink*0.6)
        stroke(c, [(px, py + 10*broken*(1 - i/n)) for i, (px, py) in enumerate(FIL[n//2 + cut:])], fc, 10, ink=ink*0.6)
    # glass
    capsule(); c.set_source_rgba(1, 1, 1, 0.85); c.set_line_width(max(9, ink)); c.stroke()
    c.set_source_rgba(1, 1, 1, 0.42); c.set_line_width(15); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(-138, -60); c.line_to(-140, -160); c.curve_to(-136, -260, -105, -305, -70, -330); c.stroke()
    # base
    rrect(c, -180, 225, 360, 150, 30); c.set_source_rgb(*rgb('#1d7a4a')); c.fill_preserve(); c.set_source_rgb(*rgb(INK)); c.set_line_width(max(9, ink)); c.stroke()
    for yy in (262, 300, 338): c.rectangle(-150, yy - 5, 300, 9); c.set_source_rgba(0, 0, 0, 0.22); c.fill()
    c.restore()
def along(pts, spacing, off):
    out = []; d = off % spacing; acc = 0
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1-x0, y1-y0)
        while L > 0 and d <= acc + L:
            u = (d - acc)/L; out.append((x0 + (x1-x0)*u, y0 + (y1-y0)*u)); d += spacing
        acc += L
    return out
def dots(c, pts, spacing, off, r, a):
    if a <= 0.01: return
    for x, y in along(pts, spacing, off):
        c.arc(x, y, r*1.9, 0, 2*math.pi); c.set_source_rgba(1, 0.82, 0.2, 0.3*a); c.fill()
        c.arc(x, y, r, 0, 2*math.pi); c.set_source_rgba(1, 0.95, 0.55, a); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(r*0.35); c.stroke()

# ---------- series circuit
S = 0.40; BX = [180, 360, 540, 720, 900]; BY = 740; WY = BY + 440*S; LOWY = 1170
def X(x): pass
def circuit(c, t):
    ph2 = t > 25
    brk = 14.75
    if not ph2: on = 1 - seg(t, brk, brk + 0.1); broken = seg(t, brk, brk + 0.2); sh = 0
    else:
        on = (seg(t, 29.4, 29.55))*(1 - seg(t, 33.82, 33.9)); broken = 1; sh = on
    lift = 0 if t < 33.7 else 190*eout(seg(t, 33.75, 34.3))
    wig = 7*math.sin(t*38)*fade(t, 32.85, 33.6, 0.1)
    d = 70*S; wire = '#1d8a55'
    gp = 34*seg(t, 33.8, 34.1)
    segs = [[(BX[i] + d + (gp if i == 2 else 0), WY), (BX[i+1] - d - (gp if i == 1 else 0), WY)] for i in range(4)]
    segs += [[(BX[4] + d, WY), (1010, WY), (1010, LOWY), (70, LOWY), (70, WY), (BX[0] - d, WY)]]
    for sg in segs: stroke(c, sg, wire, 14)
    # full current path
    path = [(70, LOWY), (70, WY)]
    for i, bx in enumerate(BX):
        src = SH if (i == 2 and ph2) else FIL
        path += [(bx - d, WY)] + [(bx + p[0]*S, BY + p[1]*S) for p in src] + [(bx + d, WY)]
    path += [(1010, WY), (1010, LOWY), (70, LOWY)]
    for i, bx in enumerate(BX):
        mid = i == 2
        bulb(c, t, bx + (wig if mid else 0), BY - (lift if mid else 0), S, COLS[i], on=(0 if (mid and ph2) else on), broken=broken if mid else 0,
             coat=0 if (mid and ph2) else 1, shunt=sh if mid else 0, ink=14)
    dots(c, path, 66, t*300, 8, on)
    # plug
    rrect(c, 440, LOWY - 62, 200, 124, 34); c.set_source_rgb(*rgb('#f4f6ff')); c.fill_preserve(); c.set_source_rgb(*rgb(INK)); c.set_line_width(8); c.stroke()
    for x in (505, 540, 575): c.arc(x, LOWY, 11, 0, 2*math.pi); c.set_source_rgb(*rgb(INK)); c.fill()
    # gap markers
    for t0, t1, yy in ((15.0, 17.7, BY - 75), (34.0, 35.0, WY)):
        a = fade(t, t0, t1, 0.15)
        if a > 0:
            k = 30*eback(seg(t, t0, t0 + 0.25))
            for col, lw in ((INK, 24), (RED, 14)):
                c.set_source_rgba(*hexc(col, a)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.move_to(540 - k, yy - k); c.line_to(540 + k, yy + k); c.move_to(540 + k, yy - k); c.line_to(540 - k, yy + k); c.stroke()

# ---------- close-up
CX, CY, CS = 540, 835, 0.93
def closeup(c, t):
    brk = 25.6
    br = seg(t, brk, brk + 0.2); on = 1 - seg(t, brk, brk + 0.08)
    coat = 1 - seg(t, 26.95, 27.55); burn = fade(t, 26.4, 27.5, 0.25); sh = seg(t, 27.75, 27.95)
    ly = CY + 440*CS
    for sx in (-1, 1): stroke(c, [(CX + sx*70*CS, ly), (CX + sx*600, ly)], '#1d8a55', 24)
    bulb(c, t, CX, CY, CS, COLS[1], on=on, broken=br, coat=coat, burn=burn, shunt=sh)
    f = lambda pts: [(CX + p[0]*CS, CY + p[1]*CS) for p in pts]
    L, Rr = [(-60, ly), (CX - 70*CS, ly)], [(CX + 70*CS, ly), (1140, ly)]
    if t < brk + 0.1: dots(c, L + f(FIL) + Rr, 78, t*330, 13, on)
    else: dots(c, L + f(SH) + Rr, 78, t*330, 13, sh)
    u = seg(t, brk, brk + 0.45)
    if 0 < u < 1:
        for k in range(12):
            an = k*math.pi/6; r0, r1 = 25 + 80*u, 45 + 130*u
            c.move_to(CX + r0*math.cos(an), CY - 180*CS + r0*math.sin(an)); c.line_to(CX + r1*math.cos(an), CY - 180*CS + r1*math.sin(an))
            c.set_source_rgba(*hexc(YELLOW, 1 - u)); c.set_line_width(9); c.stroke()
    a = fade(t, 19.3, 21.9, 0.2)
    if a > 0:
        arrow(c, 915 + 14*math.sin(t*8), CY + 78*CS, 675 + 14*math.sin(t*8), CY + 78*CS, YELLOW, w=20, alpha=a, head=46)
    a = fade(t, 23.7, 24.9, 0.2)
    if a > 0:
        for k in range(3):
            u = (t*0.7 + k/3) % 1
            text(c, "Z", 660 + 130*u + 14*math.sin(u*9), CY + 60 - 200*u, 50 + 34*u, fill=WHITE, sw=12, alpha=a*math.sin(math.pi*u))

# ---------- UI
WORDS = json.load(open('words.json')); CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 3.6 < t < 9.68: return
    for i, ch in enumerate(CHUNKS):
        st = ch[0][1]; en = min(CHUNKS[i+1][0][1] if i + 1 < len(CHUNKS) else 99, ch[-1][2] + 0.6)
        if st - 0.05 <= t < en - (0.05 if i + 1 < len(CHUNKS) else 0):
            ws = [w[0].upper() for w in ch]; size = 82
            while True:
                tot = sum(text_ext(c, s, size).x_advance for s in ws) + 22*(len(ws) - 1)
                if tot < 960 or size < 50: break
                size -= 4
            pop = eback(seg(t, st - 0.05, st + 0.12))
            c.save(); c.translate(540, 1440); c.scale(0.85 + 0.15*pop, 0.85 + 0.15*pop); x = -tot/2
            base = text_ext(c, "H", size).height/2
            for (w, a, e), s in zip(ch, ws):
                act = a - 0.02 <= t < e + 0.12
                ex = text_ext(c, s, size)
                # shared baseline so accents and commas do not shift the words
                text(c, s, x, base + ex.y_bearing + ex.height/2, size, fill=YELLOW if act else WHITE, sw=16, anchor='l'); x += ex.x_advance + 22
            c.restore(); return
def label(c, t, s, t0, t1, col, fg=INK):
    a = seg(t, t0, t0 + 0.2)*(1 - seg(t, t1 - 0.25, t1))
    pill(c, s, 540, 345, 56, col, fg=fg, alpha=a, scale=eback(seg(t, t0, t0 + 0.3)))
def ui(c, t):
    pill(c, "PERCHÉ FUNZIONA?", 470, 190, 50, ORANGE, scale=eback(seg(t, 0, 0.35)))
    pill(c, "#04", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 3.65, 9.3, 0.2)
    if a > 0:
        s = eback(seg(t, 3.65, 3.95)); c.save(); c.translate(540, 330); c.scale(s, s); text(c, "COME FANNO?", 0, 0, 80, fill=YELLOW, sw=18, alpha=a); c.restore()
    a = 1 - seg(t, 9.35, 9.65); rev = 8.5
    if t > 4.7 and a > 0:
        rv = seg(t, rev, rev + 0.25)
        pill(c, "UN FILO A TESTA", 292, 1440, 44, BLUE, alpha=a*(1 - 0.6*rv), scale=eback(seg(t, 5.3, 5.6)), pad=26)
        pill(c, "TRUCCO DENTRO", 795, 1440, 44, GREEN if rv > 0.5 else ORANGE, fg=INK if rv > 0.5 else WHITE, alpha=a, scale=eback(seg(t, 6.9, 7.2))*(1 + 0.15*math.sin(math.pi*seg(t, rev, rev + 0.35))), pad=26)
        if rv > 0:
            c.set_source_rgba(*hexc(RED, a*rv)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(242, 1400); c.line_to(342, 1480); c.move_to(342, 1400); c.line_to(242, 1480); c.stroke()
    label(c, t, "UNA SI BRUCIA!", 0.7, 2.35, RED, WHITE)
    label(c, t, "LUCINE CLASSICHE", 9.85, 12.0, WHITE)
    label(c, t, "TUTTE IN FILA", 12.3, 14.6, BLUE, WHITE)
    label(c, t, "INTERROTTA", 15.1, 16.55, ORANGE)
    label(c, t, "TUTTO SPENTO!", 16.6, 17.85, RED, WHITE)
    label(c, t, "FILINO DI RISERVA", 19.4, 21.0, YELLOW)
    label(c, t, "ISOLANTE", 21.05, 22.3, COAT, WHITE)
    label(c, t, "DORME", 23.7, 25.1, WHITE)
    label(c, t, "CRAC!", 25.6, 26.4, RED, WHITE)
    label(c, t, "L'ISOLANTE BRUCIA", 26.45, 27.7, ORANGE)
    label(c, t, "PASSA DI LÌ!", 27.8, 29.25, GREEN)
    label(c, t, "RIACCESE!", 29.5, 31.6, GREEN)
    label(c, t, "SE LA SFILI...", 32.0, 33.7, WHITE)
    label(c, t, "BUIO TOTALE!", 33.9, 35.15, RED, WHITE)
    if t > 35.3:
        pill(c, "IO LO SAPEVO", 300, 335, 46, BLUE, scale=eback(seg(t, 35.3, 35.6)))
        pill(c, "NON LO SAPEVO", 790, 335, 46, ORANGE, scale=eback(seg(t, 35.45, 35.75)))
def scene(c, fn, t, a, zoom):
    if a <= 0: return
    c.save(); c.translate(540, 830); c.scale(zoom, zoom); c.translate(-540, -830)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); snow(c, t)
    T = [(tree, -1, 9.65), (circuit, 9.65, 17.85), (closeup, 17.85, 29.1), (circuit, 29.1, 35.1), (tree, 35.1, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.25))*(1 - seg(t, b_, b_ + 0.25))
        z = 0.82 + 0.18*eback(seg(t, 0, 0.5)) if a < 0 else 0.88 + 0.12*eout(seg(t, a, a + 0.45))
        if a < 0: z *= 1 + 0.12*eio(seg(t, 8.9, 9.8))
        if b_ == 17.85: z *= 1 + 0.5*eio(seg(t, 17.6, 18.1))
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
