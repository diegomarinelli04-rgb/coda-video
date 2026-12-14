from helpers import *
from outro import draw_outro

DUR = 44.4
OUTRO = 41.15
WATER = '#3fb4ff'

def kv(t, keys, ease=eio):
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return lerp(v0, v1, ease(seg(t, t0, t1)))
    return keys[-1][1]

# ---- geometry
TX0, TX1, TY0, TY1 = 250, 830, 470, 940        # tank outer
IX0, IX1, IY0, IY1 = 272, 808, 492, 918        # tank inner (floor at IY1)
HOLE_X = 430
OVF_X0, OVF_X1, OVF_TOP = 345, 375, 585
VALVE = (725, 560)                              # fill valve pivot
RISER_X0, RISER_X1 = 712, 738
ARM_L = 210
FULL, EMPTY, BROKEN_TOP = 625, 906, OVF_TOP + 6

LEVEL = [(0.0, 800), (0.4, 800), (2.7, FULL), (19.6, FULL), (21.0, EMPTY), (22.9, EMPTY), (29.95, FULL), (32.2, FULL), (34.3, BROKEN_TOP)]

def vis(t, appear, intro=True):
    a_intro = 1 - seg(t, 9.5, 10.1) if intro else 0
    return max(a_intro, seg(t, appear, appear + 0.35))

def level(t): return kv(t, LEVEL, ease=lambda x: x)

def inlet_on(t):
    return (0.3 < t < 2.75) or (22.95 < t < 29.95) or (32.0 < t < 37.7)

def drain_on(t): return 19.0 < t < 21.2
def spill_on(t): return 34.25 < t < 37.7

def float_center(t):
    lv = level(t)
    # ball center sits on the water surface, constrained by the arm
    dy = max(-ARM_L*0.95, min(ARM_L*0.95, lv - VALVE[1]))
    ang = math.asin(dy/ARM_L)
    return (VALVE[0] - ARM_L*math.cos(ang), VALVE[1] + ARM_L*math.sin(ang)), ang

def draw_bowl(c, a):
    if a <= 0: return
    c.save()
    # pipe from tank to bowl
    c.rectangle(HOLE_X - 22, TY1, 44, 1085 - TY1); c.set_source_rgba(0.85, 0.88, 0.95, a); c.fill_preserve()
    c.set_source_rgba(*hexc(INK, a)); c.set_line_width(5); c.stroke()
    # bowl (side profile)
    c.new_path(); c.move_to(230, 1080); c.line_to(860, 1080)
    c.curve_to(860, 1230, 720, 1300, 560, 1300); c.line_to(520, 1300)
    c.curve_to(330, 1300, 230, 1230, 230, 1080); c.close_path()
    g = cairo.LinearGradient(0, 1080, 0, 1300); g.add_color_stop_rgba(0, 0.97, 0.98, 1, a); g.add_color_stop_rgba(1, 0.78, 0.82, 0.9, a)
    c.set_source(g); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(6); c.stroke()
    # water in bowl
    c.new_path(); c.move_to(300, 1185); c.curve_to(420, 1178, 660, 1192, 790, 1185)
    c.curve_to(760, 1260, 660, 1282, 545, 1282); c.curve_to(420, 1282, 320, 1255, 300, 1185); c.close_path()
    c.set_source_rgba(*hexc(WATER, 0.75*a)); c.fill()
    # rim
    rrect(c, 215, 1066, 660, 26, 13); c.set_source_rgba(1, 1, 1, a); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.stroke()
    c.restore()

def stream(c, x, y0, y1, w, t, a):
    if a <= 0: return
    c.save()
    c.rectangle(x - w/2, y0, w, y1 - y0); c.set_source_rgba(*hexc(WATER, 0.85*a)); c.fill()
    c.set_source_rgba(1, 1, 1, 0.5*a); c.set_line_width(3)
    for k in range(4):
        yy = y0 + ((t*900 + k*(y1 - y0)/4) % (y1 - y0 + 1))
        c.move_to(x - w*0.2, yy); c.line_to(x - w*0.2, min(y1, yy + 30)); c.stroke()
    c.restore()

def draw_tank(c, t):
    a_tank = vis(t, 13.8)
    if a_tank <= 0: return
    lv = level(t)
    # tank body back
    rrect(c, TX0, TY0, TX1 - TX0, TY1 - TY0, 26); c.set_source_rgba(0.93, 0.95, 1, a_tank); c.fill()
    rrect(c, IX0, IY0, IX1 - IX0, IY1 - IY0, 14); c.set_source_rgba(0.16, 0.2, 0.36, a_tank); c.fill()
    # water
    c.save(); rrect(c, IX0, IY0, IX1 - IX0, IY1 - IY0, 14); c.clip()
    c.move_to(IX0, lv)
    for i in range(0, IX1 - IX0 + 1, 20):
        c.line_to(IX0 + i, lv + 4*math.sin(i*0.04 + t*5))
    c.line_to(IX1, IY1); c.line_to(IX0, IY1); c.close_path()
    g = cairo.LinearGradient(0, lv, 0, IY1); g.add_color_stop_rgba(0, *hexc('#5cc6ff', a_tank)[:3], 0.95*a_tank); g.add_color_stop_rgba(1, *hexc('#1b6fd1', a_tank)[:3], 0.95*a_tank)
    c.set_source(g); c.fill()
    # drain swirl bubbles
    if drain_on(t):
        for k in range(10):
            ph = (t*1.7 + k*0.1) % 1.0
            bx = HOLE_X + 70*math.cos(k + t*6)*(1 - ph); by = IY1 - 20 - (1 - ph)*(IY1 - lv - 20)*0.6
            c.arc(bx, by, 6, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.5*a_tank); c.fill()
    c.restore()
    # tank outline
    rrect(c, TX0, TY0, TX1 - TX0, TY1 - TY0, 26); c.set_source_rgba(*hexc(INK, a_tank)); c.set_line_width(7); c.stroke()
    # lid
    rrect(c, TX0 - 20, TY0 - 26, TX1 - TX0 + 40, 34, 14); c.set_source_rgba(0.98, 0.98, 1, a_tank); c.fill_preserve()
    c.set_source_rgba(*hexc(INK, a_tank)); c.set_line_width(6); c.stroke()

def draw_parts(c, t):
    lv = level(t)
    # overflow tube
    a = vis(t, 33.25)
    if a > 0:
        c.rectangle(OVF_X0, OVF_TOP, OVF_X1 - OVF_X0, IY1 - OVF_TOP); c.set_source_rgba(0.9, 0.92, 0.97, a); c.fill_preserve()
        c.set_source_rgba(*hexc(INK, a)); c.set_line_width(5); c.stroke()
        c.rectangle(OVF_X0 + 6, OVF_TOP, OVF_X1 - OVF_X0 - 12, IY1 - OVF_TOP); c.set_source_rgba(0.16, 0.2, 0.36, a); c.fill()
        if spill_on(t):
            sa = seg(t, 34.25, 34.5)*(1 - seg(t, 37.4, 37.7))
            stream(c, (OVF_X0 + OVF_X1)/2, OVF_TOP, IY1, 12, t, sa)
            c.arc((OVF_X0 + OVF_X1)/2, OVF_TOP - 2, 16, math.pi, 2*math.pi); c.set_source_rgba(*hexc(WATER, sa)); c.fill()
    # plug + rod + button
    a_plug = vis(t, 16.4)
    lift = 42*eout(seg(t, 18.3, 18.8))*(1 - eio(seg(t, 21.0, 21.35)))
    if t < 9.6: lift = 0
    if a_plug > 0:
        rrect(c, HOLE_X - 40, IY1 - 26 - lift, 80, 30, 10); c.set_source_rgba(*hexc('#ff6b6b', a_plug)); c.fill_preserve()
        c.set_source_rgba(*hexc(INK, a_plug)); c.set_line_width(5); c.stroke()
    a_btn = vis(t, 17.2)
    press = 12*math.sin(math.pi*seg(t, 17.6, 18.5))
    if a_btn > 0:
        c.set_source_rgba(0.75, 0.78, 0.86, a_btn); c.set_line_width(7)
        c.move_to(HOLE_X, TY0 - 10 + press); c.line_to(HOLE_X, IY1 - 26 - lift); c.stroke()
        rrect(c, HOLE_X - 48, TY0 - 56 + press, 96, 34, 12); c.set_source_rgba(*hexc('#ffd23f', a_btn)); c.fill_preserve()
        c.set_source_rgba(*hexc(INK, a_btn)); c.set_line_width(5); c.stroke()
    # drain stream to bowl
    if drain_on(t) and t > 9.6:
        da = seg(t, 19.0, 19.25)*(1 - seg(t, 21.0, 21.2))
        stream(c, HOLE_X, IY1, 1180, 30, t, da)
    # inlet pipe + valve
    a_in = vis(t, 22.9)
    if a_in > 0:
        c.set_source_rgba(0.8, 0.83, 0.9, a_in)
        c.rectangle(RISER_X0, VALVE[1] + 20, RISER_X1 - RISER_X0, IY1 - VALVE[1] - 20 + 120); c.fill_preserve()
        c.set_source_rgba(*hexc(INK, a_in)); c.set_line_width(5); c.stroke()
        c.rectangle(RISER_X0, IY1 + 92, 230, 28); c.set_source_rgba(0.8, 0.83, 0.9, a_in); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a_in)); c.stroke()
        rrect(c, VALVE[0] - 38, VALVE[1] - 26, 76, 52, 12)
        broken = 31.6 < t < 37.8
        c.set_source_rgba(*hexc(RED if broken else '#9aa3b8', a_in)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a_in)); c.stroke()
        if inlet_on(t) and (t < 9.5 or t > 22.9):
            ia = 1 if t < 9.5 else seg(t, 22.95, 23.2)*(1 - seg(t, 29.8, 29.95)) if t < 31 else seg(t, 32.0, 32.2)*(1 - seg(t, 37.5, 37.7))
            stream(c, VALVE[0] + 30, VALVE[1] + 26, lv, 14, t, ia*a_in)
    # float + arm
    a_fl = vis(t, 24.8)
    if a_fl > 0:
        (fx, fy), ang = float_center(t)
        if 31.6 < t < 37.8: (fx, fy) = (fx, fy)  # stays up; valve broken anyway
        c.set_source_rgba(*hexc(INK, a_fl)); c.set_line_width(12); c.move_to(*VALVE); c.line_to(fx, fy); c.stroke()
        c.set_source_rgba(0.85, 0.87, 0.93, a_fl); c.set_line_width(6); c.move_to(*VALVE); c.line_to(fx, fy); c.stroke()
        g = cairo.RadialGradient(fx - 14, fy - 14, 4, fx, fy, 44)
        g.add_color_stop_rgba(0, 1, 0.95, 0.7, a_fl); g.add_color_stop_rgba(1, 1, 0.6, 0.1, a_fl)
        c.arc(fx, fy, 40, 0, 2*math.pi); c.set_source(g); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a_fl)); c.set_line_width(5); c.stroke()
        c.arc(VALVE[0], VALVE[1], 9, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, a_fl)); c.fill()

def ring(c, x, y, r, t, t0, t1, col=YELLOW):
    a = seg(t, t0, t0 + 0.25)*(1 - seg(t, t1 - 0.25, t1))
    if a <= 0: return
    c.arc(x, y, r + 5*math.sin(t*10), 0, 2*math.pi); c.set_source_rgba(*hexc(col, a)); c.set_line_width(7); c.stroke()

bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
b = cairo.Context(bg)
g = cairo.RadialGradient(540, 820, 80, 540, 900, 1250)
g.add_color_stop_rgb(0, *hexc('#123b5c')[:3]); g.add_color_stop_rgb(1, *hexc('#061220')[:3])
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
    if 4.2 < t < 9.4: return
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

def buttons(c, t, y, t1, t2, rev, out0, out1, l1, l2, size=56):
    a = 1 - seg(t, out0, out1)
    if a <= 0: return
    rv = seg(t, rev, rev + 0.25)
    s1 = eback(seg(t, t1, t1 + 0.3)); s2 = eback(seg(t, t2, t2 + 0.3))
    bump = 1 + 0.18*math.sin(math.pi*seg(t, rev, rev + 0.35))
    pill(c, l1, 300, y, size, BLUE, alpha=a*(1 - 0.6*rv), scale=s1)
    pill(c, l2, 790, y, size, GREEN if rv > 0.5 else ORANGE, alpha=a, scale=s2*bump)
    if rv > 0:
        c.save(); c.translate(300, y)
        c.set_source_rgba(*hexc(RED, a*rv)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(-50, -40); c.line_to(50, 40); c.move_to(50, -40); c.line_to(-50, 40); c.stroke(); c.restore()

def label(c, t, s, t0, t1, col, fg=INK, y=360):
    a = seg(t, t0, t0 + 0.2)*(1 - seg(t, t1 - 0.25, t1))
    pill(c, s, 540, y, 56, col, fg=fg, alpha=a, scale=eback(seg(t, t0, t0 + 0.3)))

def draw_ui(c, t):
    pill(c, "PERCHÉ FUNZIONA?", 470, 190, 50, ORANGE, scale=eback(seg(t, 0.0, 0.35)))
    pill(c, "#03", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = seg(t, 4.2, 4.4)*(1 - seg(t, 9.0, 9.3))
    if a > 0:
        s1 = eback(seg(t, 4.2, 4.5))
        c.save(); c.translate(540, 340); c.scale(s1, s1); text(c, "COME FA A SAPERLO?", 0, 0, 66, fill=YELLOW, sw=16, alpha=a); c.restore()
    if t < 9.6:
        buttons(c, t, 1440, 5.6, 7.2, 8.3, 9.1, 9.45, "SENSORE", "PALLINA")
    label(c, t, "DA ZERO!", 9.55, 11.1, WHITE)
    label(c, t, "CASSETTA", 13.8, 15.45, BLUE, fg=WHITE)
    label(c, t, "TAPPO", 16.4, 17.15, RED, fg=WHITE)
    label(c, t, "TASTO", 17.2, 18.9, YELLOW)
    label(c, t, "GIÙ DI COLPO!", 20.0, 21.2, BLUE, fg=WHITE)
    label(c, t, "TUBO", 22.95, 24.7, WHITE)
    label(c, t, "GALLEGGIA", 25.6, 29.0, ORANGE)
    label(c, t, "CHIUDE!", 29.95, 31.25, GREEN)
    label(c, t, "ROTTO!", 31.6, 33.2, RED, fg=WHITE)
    label(c, t, "TROPPO PIENO", 33.3, 35.9, YELLOW)
    label(c, t, "NEL WATER", 35.95, 37.7, GREEN)
    ring(c, HOLE_X, IY1 - 12, 60, t, 16.4, 17.15)
    ring(c, HOLE_X, TY0 - 40, 64, t, 17.2, 18.4)
    ring(c, VALVE[0], VALVE[1], 56, t, 23.0, 24.4)
    if t > 24.6:
        (fx, fy), _ = float_center(t); ring(c, fx, fy, 62, t, 24.8, 26.4)
    ring(c, VALVE[0], VALVE[1], 56, t, 29.9, 31.1, GREEN)
    ring(c, (OVF_X0 + OVF_X1)/2, OVF_TOP, 46, t, 33.3, 35.0)
    # floor puddle crossed
    a = seg(t, 36.6, 36.8)*(1 - seg(t, 37.6, 37.9))
    if a > 0:
        c.save(); c.translate(930, 1300); c.scale(1, 0.35); c.arc(0, 0, 90, 0, 2*math.pi); c.restore()
        c.set_source_rgba(*hexc(WATER, 0.7*a)); c.fill()
        c.set_source_rgba(*hexc(RED, a)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(880, 1250); c.line_to(980, 1350); c.move_to(980, 1250); c.line_to(880, 1350); c.stroke()
    if t > 38.4:
        a = seg(t, 38.6, 38.8)
        pill(c, "IO LO SAPEVO", 300, 330, 46, BLUE, alpha=a, scale=eback(seg(t, 38.6, 38.9)))
        pill(c, "NON LO SAPEVO", 790, 330, 46, ORANGE, alpha=a, scale=eback(seg(t, 38.75, 39.05)))

def frame(t, surface):
    c = cairo.Context(surface)
    c.set_source_surface(bg); c.paint()
    intro = eback(seg(t, 0.0, 0.5))
    c.save(); c.translate(540, 900); c.scale(0.8 + 0.2*intro, 0.8 + 0.2*intro); c.translate(-540, -900)
    draw_bowl(c, vis(t, 11.2))
    draw_tank(c, t)
    draw_parts(c, t)
    c.restore()
    draw_ui(c, t)
    draw_outro(c, t, OUTRO)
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
