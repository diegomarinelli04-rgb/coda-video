from helpers import *

DUR = 38.0

def kv(t, keys, ease=eio):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            x = ease(seg(t, t0, t1))
            if isinstance(v0, tuple): return tuple(lerp(a, b, x) for a, b in zip(v0, v1))
            return lerp(v0, v1, x)
    return keys[-1][1]

random.seed(11)
# bubbles in normalized panettone coords: u in [-1,1] (width), v in [0,1] (0 base, 1 top of dome)
BUB = []
while len(BUB) < 46:
    u, v = random.uniform(-0.9, 0.9), random.uniform(0.06, 0.95)
    if v > 0.55:  # dome part: inside ellipse
        if (u/1.0)**2 + ((v-0.55)/0.42)**2 > 0.82: continue
    BUB.append((u, v, random.uniform(9, 24), random.uniform(0, 6.28)))
FRUIT = [(random.uniform(-0.85, 0.85), random.uniform(0.08, 0.8), random.choice(['#3b1a0e', '#e8792b', '#7a2e12'])) for _ in range(16)]
STEAM = [(random.uniform(-0.6, 0.6), random.uniform(0, 1), random.uniform(0.6, 1.2)) for _ in range(9)]

PW, PH, DH = 200.0, 230.0, 190.0   # half width, paper height, dome height

def panettone(c, t, x, y, s, rot, section, sq=0.0, st=0.0, steam=0.0, cool=0.0, alpha=1.0, skewers=0.0):
    """x,y = base center (screen). rot in degrees: 0 upright, 180 upside-down hanging from base."""
    if alpha <= 0.01: return
    c.save(); c.translate(x, y); c.rotate(math.radians(rot)); c.scale(s, s)
    dh = DH*(1 - 0.5*sq)
    bulge = 1 + 0.10*sq
    ph = PH*(1 - 0.08*sq)
    def body_path():
        c.new_path()
        c.move_to(-PW*0.94, 0); c.line_to(PW*0.94, 0)
        c.line_to(PW, -ph)
        c.line_to(PW*1.07*bulge, -ph - 6)
        c.curve_to(PW*1.07*bulge, -ph - dh*0.75, PW*0.55, -ph - dh, 0, -ph - dh)
        c.curve_to(-PW*0.55, -ph - dh, -PW*1.07*bulge, -ph - dh*0.75, -PW*1.07*bulge, -ph - 6)
        c.line_to(-PW, -ph); c.close_path()
    # crumb / crust
    if section < 1:
        # exterior: crust dome
        body_path()
        g = cairo.LinearGradient(0, -ph - dh, 0, -ph)
        g.add_color_stop_rgb(0, *hexc('#5e2a0c')[:3]); g.add_color_stop_rgb(1, *hexc('#a4561c')[:3])
        c.set_source(g); c.fill()
        # scarpatura cross (lighter cracked)
        c.set_source_rgba(*hexc('#e0a85a', 0.9)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(-PW*0.55, -ph - dh*0.55); c.line_to(PW*0.55, -ph - dh*0.55); c.stroke()
        c.move_to(0, -ph - dh*0.92); c.curve_to(10, -ph - dh*0.6, -8, -ph - dh*0.4, 0, -ph - dh*0.15); c.stroke()
    if section > 0:
        c.save()
        body_path(); c.clip()
        # wipe reveal from top
        if section < 1:
            c.rectangle(-PW*1.3, -ph - dh - 10, PW*2.6, (ph + dh + 20)*section); c.clip()
        cr = (0.97 - 0.07*cool, 0.84 - 0.06*cool, 0.46 - 0.04*cool)
        c.set_source_rgb(*cr); c.paint()
        # crust edge
        body_path(); c.set_source_rgba(*hexc('#6b3210')); c.set_line_width(26); c.stroke()
        for (u, v, r, ph0) in BUB:
            bx = u*PW*bulge
            by = -(v*(ph + dh*0.98)) if v < 0.98 else -(ph + dh)
            sx = 1 + 0.45*sq - 0.1*st; sy = 1 - 0.55*sq + 0.3*st
            c.save(); c.translate(bx, by); c.scale(sx, sy)
            c.arc(0, 0, r, 0, 2*math.pi); c.restore()
            c.set_source_rgba(0.72, 0.52, 0.2, 0.95); c.fill_preserve()
            c.set_source_rgba(0.5, 0.33, 0.1, 0.9); c.set_line_width(3); c.stroke()
        for (u, v, col) in FRUIT:
            fx = u*PW*bulge; fy = -(v*(ph + dh*0.9))
            c.save(); c.translate(fx, fy); c.scale(1 + 0.3*sq, 1 - 0.3*sq)
            rrect(c, -9, -7, 18, 14, 5); c.restore(); c.set_source_rgba(*hexc(col)); c.fill()
        c.restore()
    body_path(); c.set_source_rgba(*hexc(INK)); c.set_line_width(6); c.stroke()
    # paper wrapper (pirottino) drawn over lower part
    c.new_path(); c.move_to(-PW*0.94, 0); c.line_to(PW*0.94, 0); c.line_to(PW, -ph)
    for i in range(16, -1, -1):
        xx = -PW + i*(2*PW/16); c.line_to(xx, -ph + (6 if i % 2 else -4))
    c.close_path()
    if section >= 1:
        c.set_source_rgba(0, 0, 0, 0)  # cut: paper is just edges
        c.new_path()
        for sx_ in (-1, 1):
            c.move_to(sx_*PW*0.94, 0); c.line_to(sx_*PW, -ph); c.line_to(sx_*(PW - 16), -ph); c.line_to(sx_*(PW*0.94 - 16), 0); c.close_path()
        c.set_source_rgba(*hexc('#d4973f')); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.set_line_width(4); c.stroke()
        c.rectangle(-PW*0.94, -12, PW*1.88, 12); c.set_source_rgba(*hexc('#d4973f')); c.fill()
    else:
        pg = cairo.LinearGradient(-PW, 0, PW, 0)
        pg.add_color_stop_rgb(0, *hexc('#b9772f')[:3]); pg.add_color_stop_rgb(0.5, *hexc('#e2a650')[:3]); pg.add_color_stop_rgb(1, *hexc('#b9772f')[:3])
        c.set_source(pg); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.set_line_width(5); c.stroke()
        c.set_source_rgba(0.45, 0.25, 0.05, 0.35); c.set_line_width(3)
        for i in range(1, 16):
            xx = -PW*0.94 + i*(PW*1.88/16); c.move_to(xx, -4); c.line_to(xx*1.06, -ph + 6); c.stroke()
    # skewers through base
    if skewers > 0:
        L = 330*skewers
        for yy in (-34,):
            c.set_source_rgba(*hexc(INK)); c.set_line_width(14); c.move_to(-L, yy); c.line_to(L, yy); c.stroke()
            c.set_source_rgb(0.82, 0.85, 0.9); c.set_line_width(8); c.move_to(-L, yy); c.line_to(L, yy); c.stroke()
    c.restore()
    # steam (screen-space upward, from top/cut surface)
    if steam > 0:
        if rot < 90: top = (x, y - (PH + DH)*s)
        else: top = (x, y + 40*s)
        for (u, ph0, sp) in STEAM:
            prog = (ph0 + t*0.35*sp) % 1.0
            sx0 = top[0] + u*PW*s*0.9
            yy = top[1] - 20 - prog*260*s
            a = steam*0.5*math.sin(math.pi*prog)
            c.move_to(sx0, yy + 60)
            c.curve_to(sx0 + 30*math.sin(t*2 + u*5), yy + 30, sx0 - 30*math.sin(t*2 + u*5), yy, sx0 + 10*math.sin(t*3), yy - 40)
            c.set_source_rgba(1, 1, 1, a); c.set_line_width(10*s + 4); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()

def rack(c, x, y, s, a):
    if a <= 0: return
    for sx_ in (-1, 1):
        px = x + sx_*330*s
        c.set_source_rgba(*hexc('#2a3260', a)); rrect(c, px - 14*s, y - 70*s, 28*s, 520*s, 10*s); c.fill()
        c.set_source_rgba(*hexc(INK, a)); c.set_line_width(4); rrect(c, px - 14*s, y - 70*s, 28*s, 520*s, 10*s); c.stroke()

def thermo(c, x, y, level, a):
    if a <= 0: return
    col = (lerp(1, 0.3, 1 - level), lerp(0.3, 0.65, 1 - level), lerp(0.3, 1, 1 - level), a)
    rrect(c, x - 26, y - 240, 52, 250, 26); c.set_source_rgba(1, 1, 1, a); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(6); c.stroke()
    c.arc(x, y + 30, 46, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, a); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.stroke()
    c.arc(x, y + 30, 34, 0, 2*math.pi); c.set_source_rgba(*col); c.fill()
    h = 30 + 190*level
    rrect(c, x - 13, y + 10 - h, 26, h, 13); c.set_source_rgba(*col); c.fill()

# --------- timeline ----------
M_KEYS = [(0.0, (540, 1080, 1.2, 0.0)), (2.0, (540, 1080, 1.2, 0.0)), (3.2, (540, 660, 1.2, 180.0)), (8.9, (540, 660, 1.2, 180.0)),
          (9.6, (540, 1080, 1.2, 0.0)), (19.9, (540, 1080, 1.2, 0.0)), (20.6, (290, 1030, 0.7, 0.0))]
N_KEYS = [(20.0, (790, 760, 0.7, 180.0)), (25.2, (790, 760, 0.7, 180.0)), (26.0, (520, 660, 1.1, 180.0)), (29.2, (520, 660, 1.1, 180.0)),
          (30.0, (540, 1080, 1.0, 0.0))]

def draw_scene(c, t):
    # ---- M (main, first panettone)
    mx, my, ms, mr = kv(t, M_KEYS)
    intro = eback(seg(t, 0.0, 0.5)); ms *= (0.7 + 0.3*intro)
    m_alpha = 1 - seg(t, 25.2, 25.8)
    m_sec = seg(t, 9.6, 10.3)
    m_sq = 0.5*eio(seg(t, 16.5, 18.1)) + 0.5*eio(seg(t, 18.6, 19.7))
    m_skew = eout(seg(t, 1.6, 2.0))*(1 - seg(t, 8.9, 9.2))
    m_steam = (1 - seg(t, 2.0, 2.6)) + seg(t, 9.8, 10.4)*(1 - seg(t, 16.0, 17.0))
    rack(c, mx, my, ms, seg(t, 2.4, 3.0)*(1 - seg(t, 8.85, 9.1)))
    if m_alpha > 0:
        c.push_group(); panettone(c, t, mx, my, ms, mr, m_sec, sq=m_sq, steam=m_steam, skewers=m_skew); c.pop_group_to_source(); c.paint_with_alpha(m_alpha)
    # ---- N (upside-down hanging, then final)
    if t >= 19.95:
        nx, ny, ns, nr = kv(t, N_KEYS)
        na = seg(t, 19.95, 20.5)
        nst = eio(seg(t, 22.2, 24.0))
        cool = seg(t, 25.6, 28.8)
        nsteam = (1 - cool)*0.9*(1 - seg(t, 29.2, 29.5))
        nsec = 1 - seg(t, 29.9, 30.5)
        rack(c, nx, ny, ns, na*(1 - seg(t, 29.1, 29.5)))
        c.push_group(); panettone(c, t, nx, ny, ns, nr, nsec, st=nst, steam=nsteam, cool=cool, skewers=1 - seg(t, 29.1, 29.4)); c.pop_group_to_source(); c.paint_with_alpha(na)
        # pull arrows under hanging panettone
        a = seg(t, 21.7, 22.0)*(1 - seg(t, 24.9, 25.2))
        if a > 0:
            for dx in (-60, 60):
                arrow(c, nx + dx, ny + 430*ns + 10, nx + dx, ny + 430*ns + 120, GREEN, w=12, alpha=a, head=28)
        thermo(c, 990, 980, 1 - cool, seg(t, 25.6, 26.0)*(1 - seg(t, 29.0, 29.3)))
    # weight arrows pressing on upright M
    a = seg(t, 16.3, 16.6)*(1 - seg(t, 19.6, 19.9))
    if a > 0:
        topy = 1080 - (PH + DH*(1 - 0.5*m_sq))*1.2
        for dx in (-110, 0, 110):
            arrow(c, 540 + dx, topy - 170, 540 + dx, topy - 30, RED, w=14, alpha=a, head=32)
    # sparkles final
    a = seg(t, 30.1, 30.3)*(1 - seg(t, 31.6, 32.0))
    if a > 0:
        for k, (sx_, sy_) in enumerate([(330, 700), (760, 650), (300, 900), (800, 880), (540, 600)]):
            ph_ = (t*3 + k*0.7) % 1.0; r = 14 + 22*math.sin(math.pi*ph_)
            c.save(); c.translate(sx_, sy_); c.rotate(t*2 + k)
            c.move_to(0, -r); c.line_to(r*0.25, -r*0.25); c.line_to(r, 0); c.line_to(r*0.25, r*0.25); c.line_to(0, r); c.line_to(-r*0.25, r*0.25); c.line_to(-r, 0); c.line_to(-r*0.25, -r*0.25); c.close_path()
            c.set_source_rgba(*hexc(YELLOW, a)); c.fill(); c.restore()

bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
b = cairo.Context(bg)
g = cairo.RadialGradient(540, 820, 80, 540, 900, 1250)
g.add_color_stop_rgb(0, *hexc('#3a1f5c')[:3]); g.add_color_stop_rgb(1, *hexc('#0d0a1f')[:3])
b.set_source(g); b.paint()
b.set_source_rgba(1, 1, 1, 0.05)
for yy in range(40, H, 60):
    for xx in range(30 + (yy//60 % 2)*30, W, 60):
        b.arc(xx, yy, 2.6, 0, 2*math.pi); b.fill()

WORDS = json.load(open('words.json'))
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?' or w[0].endswith('...'):
        CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)

def draw_captions(c, t):
    if 3.6 < t < 9.35: return
    for i, ch in enumerate(CHUNKS):
        st = ch[0][1]; en = CHUNKS[i+1][0][1] if i + 1 < len(CHUNKS) else ch[-1][2] + 0.8
        en = min(en, ch[-1][2] + 0.6)
        if st - 0.05 <= t < en:
            words = [w[0].upper() for w in ch]
            size = 82
            while True:
                total = sum(text_ext(c, s, size).x_advance for s in words) + 22*(len(words) - 1)
                if total < 960 or size < 50: break
                size -= 4
            pop = eback(seg(t, st - 0.05, st + 0.12))
            c.save(); c.translate(540, 1440); c.scale(0.85 + 0.15*pop, 0.85 + 0.15*pop)
            x = -total/2
            for (w, ws, we), s in zip(ch, words):
                adv = text_ext(c, s, size).x_advance
                active = ws - 0.02 <= t < (we + 0.12)
                text(c, s, x, 0, size, fill=YELLOW if active else WHITE, sw=16, anchor='l')
                x += adv + 22
            c.restore(); return

def buttons(c, t, y, t1, t2, rev, out0, out1, size=52):
    a = 1 - seg(t, out0, out1)
    if a <= 0: return
    rv = seg(t, rev, rev + 0.25)
    s1 = eback(seg(t, t1, t1 + 0.3)); s2 = eback(seg(t, t2, t2 + 0.3))
    bump = 1 + 0.18*math.sin(math.pi*seg(t, rev, rev + 0.35))
    pill(c, "RAFFREDDA PRIMA", 300, y, size, BLUE, alpha=a*(1 - 0.6*rv), scale=s1)
    pill(c, "NON CROLLA", 790, y, size, GREEN if rv > 0.5 else ORANGE, alpha=a, scale=s2*bump)
    if rv > 0:
        c.save(); c.translate(300, y)
        c.set_source_rgba(*hexc(RED, a*rv)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(-50, -40); c.line_to(50, 40); c.move_to(50, -40); c.line_to(-50, 40); c.stroke(); c.restore()

def xmark(c, x, y, a, col=RED):
    c.set_source_rgba(*hexc(col, a)); c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - 40, y - 40); c.line_to(x + 40, y + 40); c.move_to(x + 40, y - 40); c.line_to(x - 40, y + 40); c.stroke()

def check(c, x, y, a):
    c.set_source_rgba(*hexc(GREEN, a)); c.set_line_width(18); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(x - 45, y); c.line_to(x - 12, y + 34); c.line_to(x + 50, y - 36); c.stroke()

def draw_ui(c, t):
    pill(c, "PERCHÉ FUNZIONA?", 470, 190, 50, ORANGE, scale=eback(seg(t, 0.0, 0.35)))
    pill(c, "#02", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = seg(t, 3.6, 3.8)*(1 - seg(t, 8.5, 8.8))
    if a > 0:
        s1 = eback(seg(t, 3.6, 3.9))
        c.save(); c.translate(540, 340); c.scale(s1, s1); text(c, "PERCHÉ A TESTA IN GIÙ?", 0, 0, 64, fill=YELLOW, sw=16, alpha=a); c.restore()
    if t < 9.5:
        buttons(c, t, 1440, 4.4, 6.04, 7.85, 9.0, 9.35)
    pill(c, "VAPORE", 540, 430, 54, WHITE, fg=INK, alpha=seg(t, 11.85, 12.05)*(1 - seg(t, 14.5, 14.8)), scale=eback(seg(t, 11.85, 12.15)))
    pill(c, "IMPASTO MORBIDO", 540, 1250, 50, YELLOW, fg=INK, alpha=seg(t, 13.5, 13.7)*(1 - seg(t, 14.6, 14.9)), scale=eback(seg(t, 13.5, 13.8)))
    pill(c, "PESO", 540, 430, 58, RED, alpha=seg(t, 16.35, 16.55)*(1 - seg(t, 19.6, 19.9)), scale=eback(seg(t, 16.35, 16.65)))
    pill(c, "SI AFFLOSCIA", 540, 1250, 56, RED, alpha=seg(t, 18.9, 19.1)*(1 - seg(t, 19.7, 19.95)), scale=eback(seg(t, 18.9, 19.2)))
    a = seg(t, 20.4, 20.7)*(1 - seg(t, 25.1, 25.5))
    pill(c, "DRITTO", 290, 1250, 44, WHITE, fg=INK, alpha=a, scale=eback(seg(t, 20.4, 20.7)))
    pill(c, "A TESTA IN GIÙ", 790, 1250, 44, WHITE, fg=INK, alpha=a, scale=eback(seg(t, 20.5, 20.8)))
    xmark(c, 290, 560, seg(t, 20.6, 20.9)*(1 - seg(t, 25.1, 25.5)))
    pill(c, "TIRA", 960, 1180, 44, GREEN, fg=INK, alpha=seg(t, 21.8, 22.0)*(1 - seg(t, 24.9, 25.2)), scale=eback(seg(t, 21.8, 22.1)))
    a = seg(t, 24.4, 24.6)*(1 - seg(t, 25.1, 25.4))
    pill(c, "BOLLE APERTE", 790, 560, 44, GREEN, fg=INK, alpha=a, scale=eback(seg(t, 24.4, 24.7)))
    pill(c, "SI FISSA", 540, 1250, 56, BLUE, alpha=seg(t, 28.45, 28.65)*(1 - seg(t, 29.2, 29.45)), scale=eback(seg(t, 28.45, 28.75)))
    pill(c, "ALTO E SOFFICE", 540, 1250, 56, GREEN, fg=INK, alpha=seg(t, 30.15, 30.35)*(1 - seg(t, 31.4, 31.7)), scale=eback(seg(t, 30.15, 30.45)))
    if t > 32.0:
        a = seg(t, 32.1, 32.3)
        pill(c, "IO LO SAPEVO", 300, 330, 46, BLUE, alpha=a, scale=eback(seg(t, 32.1, 32.4)))
        pill(c, "NON LO SAPEVO", 790, 330, 46, ORANGE, alpha=a, scale=eback(seg(t, 32.25, 32.55)))
        a = seg(t, 33.15, 33.4)
        if a > 0:
            s = eback(seg(t, 33.15, 33.5))*(1 + 0.05*math.sin(t*8))
            c.save(); c.translate(540, 470); c.scale(s, s)
            rrect(c, -330, -62, 660, 124, 40); c.set_source_rgba(*hexc(WHITE, a)); c.fill_preserve()
            c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
            text(c, "SCRIVILO NEI COMMENTI", 0, 0, 46, fill=INK, alpha=a)
            c.restore()
        text(c, "@dailyywhyy", 540, 1250, 48, fill=YELLOW, sw=12, alpha=seg(t, 33.5, 33.8))

from outro import draw_outro

def frame(t, surface):
    c = cairo.Context(surface)
    c.set_source_surface(bg); c.paint()
    draw_scene(c, t)
    draw_ui(c, t)
    draw_outro(c, t, 34.7)
    draw_captions(c, t)
    surface.flush()

if __name__ == '__main__':
    mode = sys.argv[1]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if mode == 'stills':
        for tt in [float(x) for x in sys.argv[2:]]:
            frame(tt, surf); surf.write_to_png(f'still_{tt:05.2f}.png')
    else:
        out = sys.argv[2]; n = int(DUR*FPS)
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(n):
            frame(i/FPS, surf); p.stdin.write(bytes(surf.get_data()))
        p.stdin.close(); sys.exit(p.wait())
