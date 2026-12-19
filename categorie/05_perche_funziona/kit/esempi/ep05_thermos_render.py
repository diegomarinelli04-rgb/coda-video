from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 34.4, 31.15
R = random.Random(5)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
STEEL, STEEL2, TEAL, COFFEE, ICE = '#9fb0c4', '#7d8ea4', '#22b8a6', '#7a4320', '#7fd3ff'
SILVER = '#eef4ff'

# ---------- background (drawn once)
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.RadialGradient(540, 860, 80, 540, 900, 1250)
g.add_color_stop_rgb(0, *rgb('#1d3b5c')); g.add_color_stop_rgb(1, *rgb('#07111f')); b.set_source(g); b.paint()
for _ in range(26):
    x, y, r = R.uniform(0, W), R.uniform(0, H), R.uniform(30, 90)
    gg = cairo.RadialGradient(x, y, 0, x, y, r); gg.add_color_stop_rgba(0, 1, 1, 1, 0.05); gg.add_color_stop_rgba(1, 1, 1, 1, 0)
    b.set_source(gg); b.arc(x, y, r, 0, 2*math.pi); b.fill()

def glow(c, x, y, r, col, a):
    if a <= 0.01: return
    g = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(col)
    g.add_color_stop_rgba(0, *k, 0.6*a); g.add_color_stop_rgba(0.4, *k, 0.22*a); g.add_color_stop_rgba(1, *k, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2*math.pi); c.fill()
def fillstroke(c, col, lw=7, a=1):
    c.set_source_rgba(*hexc(col, a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(lw); c.stroke()
def steam(c, t, x, y, a, n=3, spread=60):
    if a <= 0.01: return
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(n):
        u = (t*0.55 + k/n) % 1; xs = x + (k - (n-1)/2)*spread
        c.new_path()
        for j in range(16):
            v = j/15; yy = y - 40 - 170*v - 60*u
            c.line_to(xs + 16*math.sin(v*6 + t*3 + k), yy)
        c.set_source_rgba(1, 1, 1, 0.55*a*math.sin(math.pi*u)); c.set_line_width(13); c.stroke()
def flake(c, x, y, r, a):
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    for k in range(3):
        an = k*math.pi/3
        c.move_to(x - r*math.cos(an), y - r*math.sin(an)); c.line_to(x + r*math.cos(an), y + r*math.sin(an))
    c.set_source_rgba(*hexc('#dff4ff', a)); c.set_line_width(5); c.stroke()

# ---------- the thermos (intro / finale)
FLAKES = [(R.uniform(250, 830), R.uniform(380, 1320), R.uniform(10, 18), R.uniform(0, 6)) for _ in range(18)]
def bottle(c, t):
    hot = fade(t, 0.2, 1.85, 0.25) + (fade(t, 28.3, 99) if t > 28 else 0)
    cold = fade(t, 1.95, 3.2, 0.25) + (fade(t, 28.3, 99) if t > 28 else 0)
    glow(c, 540, 860, 520, ORANGE, hot*0.9 if t < 28 else 0.35*hot)
    glow(c, 540, 860, 520, BLUE, cold*0.9 if t < 28 else 0.0)
    x0, x1, y0, y1 = 390, 690, 560, 1290
    bob = 10*math.sin(t*2.2)
    c.save(); c.translate(0, bob)
    # body
    rrect(c, x0, y0, x1 - x0, y1 - y0, 70); fillstroke(c, TEAL, 9)
    c.save(); rrect(c, x0, y0, x1 - x0, y1 - y0, 70); c.clip()
    c.rectangle(x0, 1010, x1 - x0, 90); c.set_source_rgb(*rgb(WHITE)); c.fill()
    c.rectangle(x0 + 38, y0 + 40, 34, y1 - y0 - 80); c.set_source_rgba(1, 1, 1, 0.25); c.fill()
    c.restore()
    rrect(c, x0, y0, x1 - x0, y1 - y0, 70); c.set_source_rgb(*rgb(INK)); c.set_line_width(9); c.stroke()
    text(c, "WHY", 540, 1056, 50, fill=TEAL, sw=0)
    # shoulder + cup-cap
    rrect(c, 430, 500, 220, 80, 22); fillstroke(c, STEEL2, 8)
    rrect(c, 410, 380, 260, 140, 34); fillstroke(c, '#1b8e80', 9)
    c.rectangle(410, 430, 260, 14); c.set_source_rgba(0, 0, 0, 0.18); c.fill()
    c.restore()
    steam(c, t, 540, 380 + bob, hot)
    if cold > 0.01:
        for x, y, r, p in FLAKES:
            flake(c, x + 10*math.sin(t*1.3 + p), y + bob, r*(0.85 + 0.15*math.sin(t*3 + p)), cold*0.9)

# ---------- cross-section, local coords around (cx, cy)
AIR = []
for i in range(46):
    side = i % 3
    if side == 0: x, y = R.uniform(-212, -174), R.uniform(-360, 380)
    elif side == 1: x, y = R.uniform(174, 212), R.uniform(-360, 380)
    else: x, y = R.uniform(-200, 200), R.uniform(356, 392)
    AIR.append((x, y, R.uniform(0, 6), R.uniform(11.6, 12.9)))
HEAT = [(R.uniform(-260, 260), R.uniform(-220, 300), R.uniform(150, 230), R.uniform(0, 1)) for _ in range(9)]
def tri(x): x = x % 2; return x if x < 1 else 2 - x
def wave(c, pts, col, a, w=9):
    if len(pts) < 2 or a <= 0.01: return
    for k, lw in ((INK, w + 7), (col, w)):
        c.new_path(); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*hexc(k, a)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
def ray(c, y, sgn, head, L, D, reflect, a, x0=0):
    """wave packet moving along x from x0, mirrored at distance D if reflect"""
    pts = []
    for j in range(40):
        s = head - L*j/39
        if s < 0: break
        if reflect and s > D: xx, yy = D - (s - D), y + 0.35*(s - D)
        else: xx, yy = s, y
        pts.append((sgn*(x0 + xx), yy + 13*math.sin(s*0.09)))
    wave(c, pts, RED, a)
def xsec(c, t, cx, cy, s, mode='main'):
    c.save(); c.translate(cx, cy); c.scale(s, s)
    air = 1.0 if mode != 'main' else 1 - seg(t, 11.6, 13.0)
    if mode != 'main': air = 0
    mirror = 1.0 if mode != 'main' else seg(t, 20.0, 20.45)
    walls_hl = fade(t, 10.64, 11.4, 0.15) if mode == 'main' else 0
    gap_hl = fade(t, 9.84, 10.6, 0.15) if mode == 'main' else 0
    cold = mode == 'cold'
    # outer wall
    rrect(c, -240, -385, 480, 805, 60); fillstroke(c, STEEL, 8)
    # gap (air -> vacuum)
    rrect(c, -216, -385, 432, 781, 46)
    vac = rgb('#04070f'); airc = rgb('#3a6690')
    c.set_source_rgb(*(vac[i]*(1 - air) + airc[i]*air for i in range(3))); c.fill()
    for x, y, p, tr in AIR:
        if mode != 'main': break
        u = seg(t, tr - 0.35, tr + 0.25)
        if u >= 1: continue
        xx = x + 6*math.sin(t*9 + p) ; yy = y + 6*math.cos(t*8 + p*2)
        xx = lerp(xx, 0, eio(u)); yy = lerp(yy, 470, eio(u))
        c.arc(xx, yy, 9, 0, 2*math.pi); c.set_source_rgba(*hexc('#bfe6ff', 0.9*(1 - u))); c.fill()
    # inner wall
    rrect(c, -170, -385, 340, 735, 38); fillstroke(c, STEEL, 7)
    # contents
    rrect(c, -150, -385, 300, 715, 26); c.set_source_rgb(*rgb('#16233a')); c.fill()
    c.save(); rrect(c, -150, -385, 300, 715, 26); c.clip()
    lev = -250 + 8*math.sin(t*2)
    c.new_path(); c.move_to(-150, lev)
    for j in range(31): c.line_to(-150 + 10*j, lev + 7*math.sin(j*0.6 + t*3))
    c.line_to(150, 340); c.line_to(-150, 340); c.close_path()
    if cold:
        g = cairo.LinearGradient(0, lev, 0, 340); g.add_color_stop_rgb(0, *rgb('#bfe9ff')); g.add_color_stop_rgb(1, *rgb('#4aa8e8')); c.set_source(g); c.fill()
        for k, (ix, iy) in enumerate(((-70, lev + 50), (50, lev + 70), (-10, lev + 150))):
            c.save(); c.translate(ix, iy + 6*math.sin(t*2 + k)); c.rotate(0.3*k - 0.2)
            rrect(c, -36, -36, 72, 72, 14); fillstroke(c, '#eaf8ff', 6); c.restore()
    else:
        g = cairo.LinearGradient(0, lev, 0, 340); g.add_color_stop_rgb(0, *rgb('#b8692e')); g.add_color_stop_rgb(1, *rgb('#5a2e14')); c.set_source(g); c.fill()
    c.restore()
    # mirror coat on the two faces of the gap
    if mirror > 0.01:
        for rect, rr in (((-216, -385, 432, 781), 46), ((-170, -385, 340, 735), 38)):
            rrect(c, *rect, rr); c.set_source_rgba(*hexc(SILVER, mirror)); c.set_line_width(9); c.stroke()
        if mode == 'main':
            u = seg(t, 20.05, 20.95)
            if 0 < u < 1:
                yy = lerp(-420, 460, u)
                c.save(); rrect(c, -240, -385, 480, 805, 60); c.clip()
                g = cairo.LinearGradient(0, yy - 90, 0, yy + 90)
                g.add_color_stop_rgba(0, 1, 1, 1, 0); g.add_color_stop_rgba(0.5, 1, 1, 1, 0.85); g.add_color_stop_rgba(1, 1, 1, 1, 0)
                c.set_source(g); c.rectangle(-260, yy - 90, 520, 180); c.fill(); c.restore()
    if walls_hl > 0:
        for rect, rr in (((-240, -385, 480, 805), 60), ((-170, -385, 340, 735), 38)):
            rrect(c, *rect, rr); c.set_source_rgba(*hexc(YELLOW, walls_hl)); c.set_line_width(14); c.stroke()
    if gap_hl > 0:
        for sx in (-1, 1):
            rrect(c, sx*193 - 26, -370, 52, 750, 26); c.set_source_rgba(*hexc(YELLOW, gap_hl*(0.6 + 0.4*math.sin(t*14)))); c.set_line_width(10); c.stroke()
    # rim + stopper
    for x in (-240, 150): rrect(c, x, -405, 90, 34, 12); fillstroke(c, STEEL2, 6)
    rrect(c, -160, -480, 320, 105, 24); fillstroke(c, '#33415a', 7)
    rrect(c, -110, -505, 220, 40, 14); fillstroke(c, '#4a5a76', 6)
    # heat
    if mode in ('main', 'hot'):
        a = 1.0 if mode == 'hot' else fade(t, 13.4, 22.5, 0.3)
        for i, (x, y, sp, ph) in enumerate(HEAT):
            if a <= 0.01: break
            xx = -128 + 256*tri((t*sp/256) + ph + i*0.37)
            glow(c, xx, y, 46, ORANGE, a); c.arc(xx, y, 15, 0, 2*math.pi); fillstroke(c, YELLOW, 5, a)
            hit = 1 - min(1, abs(abs(xx) - 128)/12)
            if hit > 0: c.arc(math.copysign(140, xx), y, 26*hit, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.7*hit*a); c.set_line_width(5); c.stroke()
    if cold:
        for i, (x, y, sp, ph) in enumerate(HEAT[:6]):
            sg = 1 if i % 2 else -1
            xx = sg*(255 + 120*tri(t*sp/120 + ph))
            yy = -200 + 95*i
            glow(c, xx, yy, 46, ORANGE, 1); c.arc(xx, yy, 15, 0, 2*math.pi); fillstroke(c, YELLOW, 5)
    # rays
    if mode == 'main':
        a = fade(t, 16.95, 18.9, 0.2)
        if a > 0:
            for k, y in enumerate((-120, 60, 240)):
                for sg in (-1, 1):
                    head = ((t - 16.95)*520 + k*140) % 620
                    ray(c, y + (25 if sg > 0 else 0), sg, head, 190, 999, False, a, x0=60)
        a = fade(t, 20.55, 22.5, 0.2)
        if a > 0:
            for k, y in enumerate((-150, 30, 210)):
                for sg in (-1, 1):
                    head = ((t - 20.55)*480 + k*160) % 520
                    ray(c, y + (25 if sg > 0 else 0), sg, head, 190, 152, True, a, x0=60)
                    if 140 < head < 175: c.arc(sg*212, y + (25 if sg > 0 else 0), 30, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.8*a); c.set_line_width(6); c.stroke()
    c.restore()
def xsec_main(c, t): xsec(c, t, 540, 890, 1.0)
def split(c, t):
    xsec(c, t, 280, 850, 0.66, 'hot'); xsec(c, t, 800, 850, 0.66, 'cold')
    pill(c, "IL CALDO RESTA DENTRO", 280, 1205, 36, ORANGE, scale=eback(seg(t, 23.0, 23.3)), pad=22)
    pill(c, "IL CALDO RESTA FUORI", 800, 1205, 36, BLUE, fg=WHITE, scale=eback(seg(t, 24.5, 24.8)), pad=22)

# ---------- UI
WORDS = json.load(open('words.json')); CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 3.25 < t < 8.75: return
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
def label(c, t, s, t0, t1, col, fg=INK):
    a = seg(t, t0, t0 + 0.2)*(1 - seg(t, t1 - 0.25, t1))
    pill(c, s, 540, 345, 56, col, fg=fg, alpha=a, scale=eback(seg(t, t0, t0 + 0.3)))
def ui(c, t):
    pill(c, "PERCHÉ FUNZIONA?", 470, 190, 50, ORANGE, scale=eback(seg(t, 0, 0.35)))
    pill(c, "#05", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 3.3, 8.45, 0.2)
    if a > 0:
        s = eback(seg(t, 3.3, 3.6)); c.save(); c.translate(540, 330); c.scale(s, s); text(c, "COME FA A SAPERLO?", 0, 0, 72, fill=YELLOW, sw=18, alpha=a); c.restore()
    a = 1 - seg(t, 8.5, 8.8); rev = 6.72
    if t > 5.3 and a > 0:
        rv = seg(t, rev, rev + 0.25)
        pill(c, "HA UN SENSORE", 290, 1460, 44, BLUE, alpha=a*(1 - 0.6*rv), scale=eback(seg(t, 5.4, 5.7)), pad=26)
        if rv > 0:
            c.set_source_rgba(*hexc(RED, a*rv)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(240, 1420); c.line_to(340, 1500); c.move_to(340, 1420); c.line_to(240, 1500); c.stroke()
        if t > 7.25:
            pill(c, "NON SA NIENTE!", 790, 1460, 44, GREEN, fg=INK, alpha=a, scale=eback(seg(t, 7.28, 7.58)), pad=26)
    label(c, t, "CAFFÈ CALDO", 0.25, 1.9, ORANGE)
    label(c, t, "TÈ FREDDO", 1.95, 3.22, BLUE, WHITE)
    label(c, t, "IL TRUCCO...", 8.8, 9.82, WHITE)
    label(c, t, "IL VUOTO", 9.84, 10.62, YELLOW)
    label(c, t, "DUE PARETI", 10.64, 11.48, WHITE)
    label(c, t, "NIENTE ARIA!", 11.5, 13.5, GREEN)
    label(c, t, "IL CALORE NON PASSA", 13.56, 16.93, ORANGE)
    label(c, t, "RAGGI INVISIBILI", 16.96, 18.86, RED, WHITE)
    label(c, t, "E PER QUELLI?", 18.88, 19.97, WHITE)
    label(c, t, "PARETI A SPECCHIO", 20.0, 22.62, SILVER)
    label(c, t, "NON SCALDA...", 23.6, 24.52, ORANGE)
    label(c, t, "...NON RAFFREDDA", 24.54, 25.5, BLUE, WHITE)
    label(c, t, "BLOCCA IL CALORE!", 25.52, 28.25, GREEN)
    if t > 28.6:
        pill(c, "IO LO SAPEVO", 300, 335, 46, BLUE, scale=eback(seg(t, 28.6, 28.9)))
        pill(c, "NON LO SAPEVO", 790, 335, 46, ORANGE, scale=eback(seg(t, 28.75, 29.05)))
def scene(c, fn, t, a, zoom):
    if a <= 0: return
    c.save(); c.translate(540, 880); c.scale(zoom, zoom); c.translate(-540, -880)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint()
    T = [(bottle, -1, 8.75), (xsec_main, 8.75, 22.62), (split, 22.62, 28.25), (bottle, 28.25, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.25))*(1 - seg(t, b_, b_ + 0.25))
        z = 0.82 + 0.18*eback(seg(t, 0, 0.5)) if a < 0 else 0.88 + 0.12*eout(seg(t, a, a + 0.45))
        if a < 0: z *= (1 - 0.12*eio(seg(t, 3.25, 3.7))) * (1 + 0.35*eio(seg(t, 8.2, 8.95)))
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
