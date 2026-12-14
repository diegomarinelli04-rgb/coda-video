import cairocffi as cairo, math, json, random, sys, subprocess
from collections import namedtuple
Ext = namedtuple('Ext','x_bearing y_bearing width height x_advance y_advance')

W, H, FPS = 1080, 1920, 30
DUR = 33.2
FONT = "Poppins"

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def seg(t, a, b): return clamp((t - a) / (b - a))
def eio(x): return 4*x*x*x if x < .5 else 1 - (-2*x + 2)**3 / 2
def eout(x): return 1 - (1 - x)**3
def eback(x):
    c1 = 1.70158; c3 = c1 + 1
    return 1 + c3*(x-1)**3 + c1*(x-1)**2
def lerp(a, b, x): return a + (b - a) * x

def hexc(h, a=1.0):
    h = h.lstrip('#'); return (int(h[0:2],16)/255, int(h[2:4],16)/255, int(h[4:6],16)/255, a)

ORANGE = '#ff8a1f'; YELLOW = '#ffd23f'; GREEN = '#2ee59d'; RED = '#ff4d5e'; BLUE = '#4da3ff'
WHITE = '#ffffff'; INK = '#0b1026'

def rrect(c, x, y, w, h, r):
    r = min(r, h/2, w/2)
    c.new_sub_path()
    c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2)
    c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi)
    c.close_path()

def text_ext(c, s, size):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    return Ext(*c.text_extents(s))

def text(c, s, x, y, size, fill=WHITE, stroke=INK, sw=0, alpha=1.0, anchor='c'):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)
    e = Ext(*c.text_extents(s))
    if anchor == 'c': tx = x - e.width/2 - e.x_bearing
    elif anchor == 'l': tx = x - e.x_bearing
    else: tx = x - e.width - e.x_bearing
    ty = y - e.height/2 - e.y_bearing
    c.new_path(); c.move_to(tx, ty); c.text_path(s)
    if sw:
        c.set_source_rgba(*hexc(stroke, alpha)); c.set_line_width(sw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*hexc(fill, alpha)); c.fill(); c.new_path()
    return e

def arrow(c, x1, y1, x2, y2, col, w=16, alpha=1.0, head=34):
    ang = math.atan2(y2-y1, x2-x1)
    bx, by = x2 - head*0.8*math.cos(ang), y2 - head*0.8*math.sin(ang)
    for col_, lw in ((INK, w+10), (col, w)):
        c.set_source_rgba(*hexc(col_, alpha)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x1, y1); c.line_to(bx, by); c.stroke()
    for col_, grow in ((INK, 7), (col, 0)):
        h = head + grow
        c.set_source_rgba(*hexc(col_, alpha))
        c.move_to(x2 + grow*math.cos(ang), y2 + grow*math.sin(ang))
        c.line_to(x2 - h*math.cos(ang) + h*0.6*math.cos(ang+math.pi/2), y2 - h*math.sin(ang) + h*0.6*math.sin(ang+math.pi/2))
        c.line_to(x2 - h*math.cos(ang) - h*0.6*math.cos(ang+math.pi/2), y2 - h*math.sin(ang) - h*0.6*math.sin(ang+math.pi/2))
        c.close_path(); c.fill()

def pill(c, s, x, y, size, bg, fg=WHITE, alpha=1.0, scale=1.0, pad=30, rot=0.0, icon=None):
    if alpha <= 0.01 or scale <= 0.01: return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(scale, scale)
    e = text_ext(c, s, size)
    w, h = e.width + pad*2 + (size*0.9 if icon else 0), size*1.45
    rrect(c, -w/2+6, -h/2+8, w, h, h/2); c.set_source_rgba(0,0,0,0.35*alpha); c.fill()
    rrect(c, -w/2, -h/2, w, h, h/2); c.set_source_rgba(*hexc(bg, alpha)); c.fill_preserve()
    c.set_source_rgba(*hexc(INK, alpha)); c.set_line_width(6); c.stroke()
    if icon:
        tx = -size*0.45
        text(c, s, tx, 0, size, fill=fg, alpha=alpha)
        ix = tx + e.width/2 + size*0.55; k = size*0.32
        c.set_source_rgba(*hexc(fg, alpha))
        if icon == 'up': c.move_to(ix, -k); c.line_to(ix + k, k*0.7); c.line_to(ix - k, k*0.7)
        else: c.move_to(ix, k); c.line_to(ix + k, -k*0.7); c.line_to(ix - k, -k*0.7)
        c.close_path(); c.fill()
    else:
        text(c, s, 0, 0, size, fill=fg, alpha=alpha)
    c.restore()

# ---------------- timeline ----------------
def keyval(t, keys, ease=eio):
    # keys: list of (time, value); piecewise eased between consecutive keys
    if t <= keys[0][0]: return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            x = ease(seg(t, t0, t1))
            if isinstance(v0, tuple): return tuple(lerp(a, b, x) for a, b in zip(v0, v1))
            return lerp(v0, v1, x)
    return keys[-1][1]

THETA = [(0.3,0),(1.5,8),(9.5,8),(10.8,12),(10.9,12),(12.3,13.5),(17.0,13.5),(17.35,16),(20.0,16),(22.2,60),(29.0,60)]
CAM = [(0.0,(540,930,1.0)),(6.9,(540,930,1.0)),(7.5,(620,890,1.38)),(9.2,(620,890,1.38)),(9.8,(600,860,1.08)),
       (12.8,(600,860,1.08)),(13.3,(560,900,1.3)),(16.6,(560,900,1.3)),(17.0,(560,880,1.4)),(19.8,(560,880,1.4)),
       (20.5,(470,950,1.0)),(25.4,(470,950,1.0)),(26.2,(540,900,0.92)),(31.0,(540,900,0.92))]

LID = 880.0; LTH = 22.0
P = (620.0, 865.0)          # pivot (rivet)
HINGE = (300.0, LID)        # flap hinge
FLAP_END = 545.0
NOSE_DX, RING_DX = -100.0, 240.0
GAP = 100*math.sin(math.radians(8))

def theta(t): return math.radians(keyval(t, THETA))
def phi(t):
    th = theta(t)
    drop = max(0.0, 100*math.sin(th) - GAP)
    pf = math.asin(clamp(drop/225.0, 0, 1))
    if t < 17.0: pf = min(pf, math.radians(2.0))
    extra = math.radians(keyval(t, [(21.6,0),(23.7,80)]))
    return max(pf, extra)

def rot_tab(dx, dy, th):
    return (P[0] + dx*math.cos(th) + dy*math.sin(th), P[1] - dx*math.sin(th) + dy*math.cos(th))
def rot_flap(dx, dy, ph):
    return (HINGE[0] + dx*math.cos(ph) - dy*math.sin(ph), HINGE[1] + dx*math.sin(ph) + dy*math.cos(ph))

random.seed(7)
BUBBLES = [(random.uniform(185, 895), random.uniform(0, 1), random.uniform(5, 13), random.uniform(0.25, 0.6)) for _ in range(46)]
GASP = [(random.uniform(-125, -55), random.uniform(260, 620), random.uniform(0, 0.9), random.uniform(9, 22)) for _ in range(70)]

# ---------------- static background ----------------
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
b = cairo.Context(bg)
g = cairo.RadialGradient(540, 820, 80, 540, 900, 1250)
g.add_color_stop_rgb(0, *hexc('#1d2f6b')[:3]); g.add_color_stop_rgb(1, *hexc('#070b1c')[:3])
b.set_source(g); b.paint()
b.set_source_rgba(1, 1, 1, 0.05)
for yy in range(40, H, 60):
    for xx in range(30 + (yy//60 % 2)*30, W, 60):
        b.arc(xx, yy, 2.6, 0, 2*math.pi); b.fill()

def draw_world(c, t):
    th, ph = theta(t), phi(t)
    # --- can interior (liquid) ---
    c.save()
    c.rectangle(176, LID + LTH, 728, 520); c.clip()
    lg = cairo.LinearGradient(0, LID, 0, LID + 520)
    lg.add_color_stop_rgba(0, 0.06, 0.05, 0.09, 1); lg.add_color_stop_rgba(1, 0.06, 0.05, 0.09, 0)
    c.set_source(lg); c.paint()
    surf = LID + 120 + 4*math.sin(t*3.0)
    lq = cairo.LinearGradient(0, surf, 0, surf + 420)
    lq.add_color_stop_rgba(0, 0.42, 0.16, 0.06, 1); lq.add_color_stop_rgba(0.5, 0.25, 0.08, 0.03, 0.9); lq.add_color_stop_rgba(1, 0.2, 0.06, 0.02, 0)
    c.move_to(176, surf)
    for i in range(0, 729, 24):
        c.line_to(176 + i, surf + 5*math.sin(i*0.03 + t*4))
    c.line_to(904, surf + 600); c.line_to(176, surf + 600); c.close_path()
    c.set_source(lq); c.fill()
    fizz = 1.0 + 2.2*seg(t, 17.3, 18.2)
    for (bx, ph0, r, sp) in BUBBLES:
        prog = (ph0 + t*sp*fizz*0.5) % 1.0
        by = surf + 380 - prog*380
        a = 0.5*(1 - abs(prog - 0.5)*2)**0.5
        c.arc(bx + 6*math.sin(t*3 + bx), by, r*0.8, 0, 2*math.pi)
        c.set_source_rgba(1, 0.85, 0.6, a*0.55); c.set_line_width(3); c.stroke()
    c.restore()
    # --- walls (fade downward) ---
    for x0 in (150, 904):
        wg = cairo.LinearGradient(0, LID, 0, LID + 420)
        wg.add_color_stop_rgba(0, 0.93, 0.15, 0.2, 1); wg.add_color_stop_rgba(1, 0.93, 0.15, 0.2, 0)
        c.rectangle(x0, LID - 6, 26, 430); c.set_source(wg); c.fill()
    for x0 in (163, 917):
        sg = cairo.RadialGradient(x0 - 6, LID - 20, 2, x0, LID - 12, 26)
        sg.add_color_stop_rgb(0, 1, 1, 1); sg.add_color_stop_rgb(1, 0.62, 0.66, 0.74)
        c.arc(x0, LID - 12, 24, 0, 2*math.pi); c.set_source(sg); c.fill_preserve()
        c.set_source_rgba(*hexc(INK)); c.set_line_width(4); c.stroke()

    def metal(path_fn):
        path_fn()
        mg = cairo.LinearGradient(0, LID - 4, 0, LID + LTH + 4)
        mg.add_color_stop_rgb(0, 0.95, 0.96, 0.99); mg.add_color_stop_rgb(1, 0.58, 0.62, 0.7)
        c.set_source(mg); c.fill_preserve()
        c.set_source_rgba(*hexc(INK)); c.set_line_width(4); c.stroke()

    cracked = t >= 17.3
    # left fixed lid
    metal(lambda: c.rectangle(176, LID, HINGE[0] - 176, LTH))
    # right fixed lid
    rx0 = FLAP_END + (6 if cracked else 0)
    metal(lambda: c.rectangle(rx0, LID, 904 - rx0, LTH))
    # flap
    def flap_path():
        pts = [rot_flap(0, 0, ph), rot_flap(FLAP_END - HINGE[0], 0, ph), rot_flap(FLAP_END - HINGE[0], LTH, ph), rot_flap(0, LTH, ph)]
        c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
    metal(flap_path)
    # hinge joint cover
    c.arc(HINGE[0], LID + LTH/2, LTH/2 + 1, 0, 2*math.pi); c.set_source_rgb(0.8, 0.83, 0.9); c.fill()
    # score notch (before crack)
    if not cracked:
        c.move_to(FLAP_END - 9, LID - 1); c.line_to(FLAP_END + 9, LID - 1); c.line_to(FLAP_END, LID + 10); c.close_path()
        c.set_source_rgba(*hexc(INK)); c.fill()
    # crack flash
    fl = seg(t, 17.3, 17.9)
    if 0 < fl < 1:
        c.set_source_rgba(1, 0.95, 0.6, 1 - fl)
        for k in range(8):
            a = k*math.pi/4 + 0.3
            c.move_to(FLAP_END + 3 + 20*math.cos(a), LID + 4 + 20*math.sin(a))
            c.line_to(FLAP_END + 3 + (40 + 60*fl)*math.cos(a), LID + 4 + (40 + 60*fl)*math.sin(a))
        c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    # rivet
    c.rectangle(P[0] - 15, LID - 6, 30, 8); c.set_source_rgb(0.75, 0.78, 0.86); c.fill_preserve()
    c.set_source_rgba(*hexc(INK)); c.set_line_width(4); c.stroke()
    # tab (rotated bar) with ring
    c.save(); c.translate(*P); c.rotate(-th)
    tg = cairo.LinearGradient(0, -10, 0, 10)
    tg.add_color_stop_rgb(0, 0.98, 0.98, 1.0); tg.add_color_stop_rgb(1, 0.66, 0.7, 0.8)
    rrect(c, NOSE_DX, -13, RING_DX - NOSE_DX + 24, 26, 13); c.set_source(tg); c.fill_preserve()
    c.set_source_rgba(*hexc(INK)); c.set_line_width(4); c.stroke()
    # ring loop (side view)
    c.set_line_width(4)
    rrect(c, 150, -21, 124, 42, 21); c.set_source(tg); c.fill_preserve(); c.set_source_rgba(*hexc(INK)); c.stroke()
    rrect(c, 172, -8, 80, 16, 8); c.set_source_rgba(*hexc('#141c3d')); c.fill()
    c.arc(0, 0, 9, 0, 2*math.pi); c.set_source_rgba(*hexc(INK)); c.fill()
    c.restore()
    # finger lifting ring
    fa = 1.0 if t < 25.4 else 1 - seg(t, 25.4, 26.0)
    slide = (1 - eout(seg(t, 0.05, 0.55)))*420
    if fa > 0:
        tip = rot_tab(RING_DX + 10, 22, th)
        c.save(); c.translate(tip[0] + 18, tip[1] + 18); c.rotate(math.radians(-58)); c.translate(slide, 0)
        c.set_source_rgba(0, 0, 0, 0.3*fa); rrect(c, 10, -38, 340, 80, 40); c.fill()
        fg = cairo.LinearGradient(0, -40, 0, 40)
        fg.add_color_stop_rgba(0, 1, 0.83, 0.68, fa); fg.add_color_stop_rgba(1, 0.9, 0.62, 0.47, fa)
        rrect(c, 0, -40, 340, 80, 40); c.set_source(fg); c.fill_preserve()
        c.set_source_rgba(*hexc(INK, fa)); c.set_line_width(5); c.stroke()
        rrect(c, 8, -26, 60, 44, 20); c.set_source_rgba(1, 0.93, 0.88, fa); c.fill()
        c.move_to(150, -36); c.curve_to(140, -10, 140, 10, 150, 36); c.set_source_rgba(*hexc(INK, 0.35*fa)); c.set_line_width(4); c.stroke()
        c.restore()
    # gas particles
    gt = t - 17.4
    if 0 < gt < 3.6:
        for (ang, spd, delay, r) in GASP:
            lt = gt - delay
            if lt <= 0: continue
            life = lt / 1.6
            if life >= 1: continue
            a = math.radians(ang)
            d = spd*lt*(1 - 0.35*life)
            x = FLAP_END + d*math.cos(a); y = LID - 4 + d*math.sin(a)
            c.arc(x, y, r*(0.6 + life*1.4), 0, 2*math.pi)
            c.set_source_rgba(0.92, 0.96, 1.0, 0.45*(1 - life)*seg(t, 17.4, 17.6)*(1 - seg(t, 20.2, 21.0))); c.fill()

def draw_world_overlays(c, t):
    th, ph = theta(t), phi(t)
    # rivet highlight
    a = seg(t, 7.3, 7.6)*(1 - seg(t, 9.2, 9.5))
    if a > 0:
        r = 34 + 6*math.sin(t*10)
        c.arc(P[0], LID - 6, r, 0, 2*math.pi); c.set_source_rgba(*hexc(YELLOW, a)); c.set_line_width(7); c.stroke()
    # arrows: ring up / nose down
    a = seg(t, 9.55, 9.8)*(1 - seg(t, 12.6, 12.9))
    if a > 0:
        rp = rot_tab(RING_DX - 30, -20, th)
        arrow(c, rp[0], rp[1] - 20, rp[0], rp[1] - 150, GREEN, alpha=a)
    a = seg(t, 10.9, 11.15)*(1 - seg(t, 12.6, 12.9))
    if a > 0:
        npt = rot_tab(NOSE_DX + 15, -12, th)
        arrow(c, npt[0], npt[1] - 160, npt[0], npt[1] - 22, ORANGE, alpha=a)
    # score highlight
    a = seg(t, 13.4, 13.7)*(1 - seg(t, 16.7, 17.0))
    if a > 0:
        c.arc(FLAP_END, LID + 4, 26 + 4*math.sin(t*9), 0, 2*math.pi); c.set_source_rgba(*hexc(YELLOW, a)); c.set_line_width(6); c.stroke()
    # hinge pulse
    a = seg(t, 24.3, 24.6)*(1 - seg(t, 25.6, 26.0))
    if a > 0:
        c.arc(HINGE[0], LID + 8, 30 + 5*math.sin(t*10), 0, 2*math.pi); c.set_source_rgba(*hexc(GREEN, a)); c.set_line_width(7); c.stroke()

def to_screen(t, x, y):
    cx, cy, s = keyval(t, CAM); s *= 1.12
    return ((x - cx)*s + 540, (y - cy)*s + 900, s)

def draw_inset(c, t):
    a = seg(t, 13.5, 13.9)*(1 - seg(t, 16.6, 16.95))
    if a <= 0: return
    sc = eback(seg(t, 13.5, 13.95)) if t < 14 else 1.0
    cx, cy, R = 300, 520, 175
    sx, sy, _ = to_screen(t, FLAP_END, LID + 4)
    c.save()
    c.set_source_rgba(*hexc(YELLOW, a)); c.set_line_width(5); c.set_dash([14, 10])
    c.move_to(cx + R*0.7, cy + R*0.7); c.line_to(sx - 20, sy - 20); c.stroke(); c.set_dash([])
    c.translate(cx, cy); c.scale(sc, sc)
    c.arc(0, 0, R + 8, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, a)); c.fill()
    c.arc(0, 0, R, 0, 2*math.pi); c.set_source_rgba(*hexc('#24346e', a)); c.fill_preserve(); c.save(); c.clip()
    # magnified metal with V groove
    top, bot = -30, 40
    c.move_to(-R, top); c.line_to(-26, top); c.line_to(0, top + 46); c.line_to(26, top); c.line_to(R, top)
    c.line_to(R, bot); c.line_to(-R, bot); c.close_path()
    mg = cairo.LinearGradient(0, top, 0, bot); mg.add_color_stop_rgba(0, .96, .97, 1, a); mg.add_color_stop_rgba(1, .58, .62, .7, a)
    c.set_source(mg); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(5); c.stroke()
    # thickness markers
    c.set_line_width(5); c.set_source_rgba(*hexc(GREEN, a))
    c.move_to(-110, top + 4); c.line_to(-110, bot - 4); c.stroke()
    c.set_source_rgba(*hexc(RED, a)); c.move_to(0, top + 50); c.line_to(0, bot - 4); c.stroke()
    c.restore()
    c.arc(0, 0, R, 0, 2*math.pi); c.set_source_rgba(*hexc(YELLOW, a)); c.set_line_width(7); c.stroke()
    text(c, "NORMALE", -100, 95, 30, fill=GREEN, sw=8, alpha=a)
    text(c, "SOTTILE", 40, 95, 30, fill=RED, sw=8, alpha=a)
    c.restore()
    pill(c, "LINEA INCISA", cx, cy - R - 52, 44, YELLOW, fg=INK, alpha=a, scale=sc)

# ---------------- captions ----------------
WORDS = json.load(open('words.json'))
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?' or w[0].endswith('...'):
        CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)

def draw_captions(c, t):
    if 1.95 < t < 6.95: return  # hook uses big question + buttons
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
            c.restore()
            return

# ---------------- UI ----------------
def draw_ui(c, t):
    # header
    pill(c, "PERCHÉ FUNZIONA?", 470, 190, 50, ORANGE, scale=eback(seg(t, 0.0, 0.35)))
    pill(c, "#01", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = seg(t, 0.3, 0.5)*(1 - seg(t, 1.75, 1.95))
    pill(c, "LATTINA VISTA IN SEZIONE", 540, 430, 46, WHITE, fg=INK, alpha=a, scale=eback(seg(t, 0.3, 0.6)))
    # hook question
    a = seg(t, 1.95, 2.15)*(1 - seg(t, 5.9, 6.1))
    if a > 0:
        s1 = eback(seg(t, 1.95, 2.25)); s2 = eback(seg(t, 2.9, 3.2))
        c.save(); c.translate(540, 400); c.scale(s1, s1); text(c, "LA LINGUETTA SPINGE", 0, 0, 66, sw=16, alpha=a); c.restore()
        c.save(); c.translate(540, 490); c.scale(s2, s2); text(c, "IL COPERCHIO...", 0, 0, 66, fill=YELLOW, sw=16, alpha=a); c.restore()
    # answer buttons (hook)
    def buttons(t, y, up_t, down_t, reveal_t, out0, out1, size=58):
        a = 1 - seg(t, out0, out1)
        if a <= 0: return
        rv = seg(t, reveal_t, reveal_t + 0.25)
        su = eback(seg(t, up_t, up_t + 0.3)); sd = eback(seg(t, down_t, down_t + 0.3))
        bump = 1 + 0.18*math.sin(math.pi*seg(t, reveal_t, reveal_t + 0.35))
        pill(c, "IN SU", 315, y, size, BLUE, alpha=a*(1 - 0.6*rv), scale=su, icon="up")
        pill(c, "IN GIÙ", 765, y, size, GREEN if rv > 0.5 else ORANGE, alpha=a, scale=sd*bump, icon="down")
        if rv > 0:
            c.save(); c.translate(315, y)
            c.set_source_rgba(*hexc(RED, a*rv)); c.set_line_width(14); c.set_line_cap(cairo.LINE_CAP_ROUND)
            c.move_to(-50, -40); c.line_to(50, 40); c.move_to(50, -40); c.line_to(-50, 40); c.stroke(); c.restore()
    if t < 7.2:
        buttons(t, 1440, 3.84, 4.64, 5.4, 6.6, 6.95)
    # leva label
    a = seg(t, 6.12, 6.3)*(1 - seg(t, 8.9, 9.2))
    pill(c, "È UNA LEVA!", 540, 430, 62, YELLOW, fg=INK, alpha=a, scale=eback(seg(t, 6.12, 6.42)), rot=-0.04)
    a = seg(t, 7.5, 7.7)*(1 - seg(t, 9.2, 9.45))
    if a > 0:
        pill(c, "RIVETTO = PERNO", 540, 1150, 54, WHITE, fg=INK, alpha=a, scale=eback(seg(t, 7.5, 7.8)))
    a = seg(t, 9.6, 9.8)*(1 - seg(t, 12.6, 12.9))
    pill(c, "TU ALZI QUI", 790, 470, 46, GREEN, fg=INK, alpha=a, scale=eback(seg(t, 9.6, 9.9)))
    a = seg(t, 11.0, 11.2)*(1 - seg(t, 12.6, 12.9))
    pill(c, "QUI SCHIACCIA", 330, 470, 46, ORANGE, fg=INK, alpha=a, scale=eback(seg(t, 11.0, 11.3)))
    # PSSST burst
    a = seg(t, 19.05, 19.2)*(1 - seg(t, 20.2, 20.5))
    if a > 0:
        s = eback(seg(t, 19.05, 19.35)) + 0.04*math.sin(t*40)
        c.save(); c.translate(560, 520); c.rotate(-0.12); c.scale(s, s)
        c.move_to(0, -150)
        for k in range(1, 25):
            ang = -math.pi/2 + k*math.pi*2/24; rr = 150 if k % 2 == 0 else 105
            c.line_to(rr*1.6*math.cos(ang), rr*math.sin(ang))
        c.close_path(); c.set_source_rgba(*hexc(YELLOW, a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(8); c.stroke()
        text(c, "PSSST!", 0, 0, 92, fill=WHITE, sw=18, alpha=a)
        c.restore()
    a = seg(t, 17.2, 17.4)*(1 - seg(t, 18.9, 19.1))
    pill(c, "CRACK!", 540, 470, 60, RED, alpha=a, scale=eback(seg(t, 17.2, 17.5)), rot=0.05)
    a = seg(t, 22.85, 23.05)*(1 - seg(t, 25.6, 25.9))
    pill(c, "SI PIEGA DENTRO", 540, 420, 58, GREEN, fg=INK, alpha=a, scale=eback(seg(t, 22.85, 23.15)))
    a = seg(t, 24.35, 24.55)*(1 - seg(t, 25.6, 25.9))
    pill(c, "NON SI STACCA", 540, 530, 50, WHITE, fg=INK, alpha=a, scale=eback(seg(t, 24.35, 24.65)))
    # ending
    if t > 26.2:
        buttons(t, 480, 26.3, 26.45, 99, 99, 100, size=52)
        a = seg(t, 28.35, 28.6)
        if a > 0:
            s = eback(seg(t, 28.35, 28.7)) * (1 + 0.05*math.sin(t*8))
            c.save(); c.translate(540, 620); c.scale(s, s)
            rrect(c, -330, -62, 660, 124, 40); c.set_source_rgba(*hexc(WHITE, a)); c.fill_preserve()
            c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
            c.move_to(-200, 60); c.line_to(-240, 112); c.line_to(-140, 60); c.close_path(); c.set_source_rgba(*hexc(WHITE, a)); c.fill()
            c.move_to(-200, 62); c.line_to(-240, 112); c.line_to(-140, 62); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
            text(c, "SCRIVILO NEI COMMENTI", 0, 0, 46, fill=INK, alpha=a)
            c.restore()
        a2 = seg(t, 28.7, 29.0)
        if a2 > 0:
            text(c, "@dailyywhyy", 540, 770, 44, fill=YELLOW, sw=12, alpha=a2)

from outro import draw_outro

def frame(t, surface):
    c = cairo.Context(surface)
    c.set_source_surface(bg); c.paint()
    cx, cy, s = keyval(t, CAM)
    s *= 1.12
    intro = eback(seg(t, 0.0, 0.5))
    s *= (0.8 + 0.2*intro)
    shake = 0
    if 17.3 < t < 17.6: shake = 9*math.sin(t*120)*(1 - seg(t, 17.3, 17.6))
    c.save(); c.translate(540 + shake, 900); c.scale(s, s); c.translate(-cx, -cy)
    draw_world(c, t); draw_world_overlays(c, t)
    c.restore()
    draw_inset(c, t)
    draw_ui(c, t)
    draw_outro(c, t, 29.9)
    draw_captions(c, t)
    surface.flush()

if __name__ == '__main__':
    mode = sys.argv[1]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if mode == 'stills':
        for tt in [float(x) for x in sys.argv[2:]]:
            frame(tt, surf); surf.write_to_png(f'still_{tt:05.2f}.png')
    else:
        out = sys.argv[2]
        n = int(DUR*FPS)
        p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(n):
            frame(i/FPS, surf)
            p.stdin.write(bytes(surf.get_data()))
        p.stdin.close(); sys.exit(p.wait())
