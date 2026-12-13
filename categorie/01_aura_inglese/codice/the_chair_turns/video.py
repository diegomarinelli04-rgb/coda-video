import math, random, sys, subprocess
import cairocffi as cairo

W, H, FPS = 1080, 1920, 30
DUR = 31.0
FLOOR = 1350
RED = (0.90, 0.17, 0.17); WHITE = (1, 1, 1); GOLD = (1, 0.78, 0.35)
random.seed(4)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x):  # pop with overshoot
    x = clamp(x); c1 = 2.2; return 1 + (c1 + 1) * (x - 1) ** 3 + c1 * (x - 1) ** 2
def fade(t, a, b, d=0.25): return clamp((t - a) / d) * clamp((b - t) / d)

# ---------- text & bubbles ----------
def text(ctx, segs, cx, cy, size, font="Anton", alpha=1.0):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    ws = [ctx.text_extents(s)[4] for s, _ in segs]; x = cx - sum(ws) / 2
    for (s, col), w in zip(segs, ws):
        ctx.set_source_rgba(0, 0, 0, 0.7 * alpha); ctx.move_to(x + 4, cy + 5); ctx.show_text(s)
        ctx.set_source_rgba(*col, alpha); ctx.move_to(x, cy); ctx.show_text(s); x += w

def bubble(ctx, t, t0, t1, lines, bx, by, tx, ty, size=50, shout=False):
    if not (t0 <= t <= t1): return
    sc = back((t - t0) / 0.22) * clamp((t1 - t) / 0.15)
    if sc <= 0: return
    ctx.save(); ctx.translate(bx, by); ctx.scale(sc, sc)
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    wmax = max(ctx.text_extents(l)[4] for l in lines); lh = size * 1.2
    bw, bh = wmax + 70, lh * len(lines) + 46
    x0, y0, r = -bw / 2, -bh / 2, 34
    ctx.new_path()
    ctx.arc(x0 + r, y0 + r, r, math.pi, 1.5 * math.pi); ctx.arc(x0 + bw - r, y0 + r, r, 1.5 * math.pi, 2 * math.pi)
    ctx.arc(x0 + bw - r, y0 + bh - r, r, 0, 0.5 * math.pi); ctx.arc(x0 + r, y0 + bh - r, r, 0.5 * math.pi, math.pi)
    ctx.close_path()
    ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve(); ctx.set_source_rgb(0, 0, 0); ctx.set_line_width(7); ctx.stroke()
    # tail toward the speaker
    dx, dy = (tx - bx) / sc, (ty - by) / sc
    ctx.move_to(-28, bh / 2 - 4); ctx.line_to(dx * 0.55, dy * 0.55); ctx.line_to(28, bh / 2 - 4); ctx.close_path()
    ctx.set_source_rgb(1, 1, 1); ctx.fill_preserve(); ctx.set_source_rgb(0, 0, 0); ctx.set_line_width(7); ctx.stroke()
    ctx.set_source_rgb(1, 1, 1); ctx.rectangle(-30, bh / 2 - 12, 60, 10); ctx.fill()
    for i, l in enumerate(lines):
        ctx.set_source_rgb(*(RED if shout else (0.05, 0.05, 0.05)))
        ctx.move_to(-ctx.text_extents(l)[4] / 2, y0 + 23 + size + i * lh); ctx.show_text(l)
    ctx.restore()

# ---------- stickman ----------
def stickman(ctx, x, y, s=1.0, pose="rest", ph=0.0, face=1, tie=None, headdown=0.0, rim=(1, 0.75, 0.45), alpha=1):
    ctx.save(); ctx.translate(x, y); ctx.scale(s * face, s)
    ctx.set_source_rgba(0.02, 0.02, 0.03, alpha); ctx.set_line_width(13)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    sh = (6 * headdown, -150 + 6 * headdown); head = (14 * headdown, -185 + 20 * headdown)
    if pose == "walk":
        a = math.sin(ph * 9) * 26
        legs = [((0, -75), (a * 0.4, -35), (a, 0)), ((0, -75), (-a * 0.4, -35), (-a, 0))]
    else:
        legs = [((0, -75), (-10, -35), (-22, 0)), ((0, -75), (10, -35), (22, 0))]
    if pose == "point":
        arms = [(sh, (45, -150), (100, -155)), (sh, (-20, -110), (-26, -75))]
    elif pose == "slam":
        u = clamp(ph)
        hy = -230 + 150 * u
        arms = [(sh, (40, -170 + 40 * u), (70, hy)), (sh, (-20, -110), (-26, -75))]
    elif pose == "folded":
        arms = [(sh, (-35, -115), (0, -105)), (sh, (35, -115), (0, -105))]
    elif pose == "write":
        w = math.sin(ph * 14) * 8
        arms = [(sh, (35, -120), (60 + w, -100)), (sh, (-30, -115), (-40, -100))]
    elif pose == "walk":
        a = math.sin(ph * 9) * 22
        arms = [(sh, (a * 0.5, -110), (a, -78)), (sh, (-a * 0.5, -110), (-a, -78))]
    elif pose == "shock":
        arms = [(sh, (40, -175), (50, -215)), (sh, (-40, -175), (-50, -215))]
    else:
        arms = [(sh, (-22, -110), (-28, -75)), (sh, (22, -110), (28, -75))]
    for a1, b1, c1 in legs + arms:
        ctx.move_to(*a1); ctx.line_to(*b1); ctx.line_to(*c1); ctx.stroke()
    ctx.move_to(0, -75); ctx.line_to(*sh); ctx.stroke()
    ctx.arc(head[0], head[1], 30, 0, 6.3); ctx.fill()
    if tie:
        ctx.set_source_rgba(*tie, alpha); ctx.move_to(sh[0] - 9, sh[1] + 6); ctx.line_to(sh[0] + 9, sh[1] + 6)
        ctx.line_to(sh[0] + 5, sh[1] + 55); ctx.line_to(sh[0], sh[1] + 64); ctx.line_to(sh[0] - 5, sh[1] + 55); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(*rim, 0.45 * alpha); ctx.set_line_width(4)
    ctx.arc(head[0], head[1], 31, 3.5, 5.9); ctx.stroke()
    ctx.restore()

# ---------- scenes ----------
def skyline(ctx, x0, y0, x1, y1, seed, lit=0.18, far=False):
    r = random.Random(seed); x = x0
    while x < x1:
        bw, bh = r.uniform(40, 110), r.uniform(0.25, 0.9) * (y1 - y0)
        ctx.set_source_rgb(*( (0.07, 0.06, 0.13) if far else (0.04, 0.04, 0.08)))
        ctx.rectangle(x, y1 - bh, bw, bh); ctx.fill()
        for wy in range(int(y1 - bh + 12), int(y1 - 8), 22):
            for wx in range(int(x + 6), int(x + bw - 8), 15):
                if r.random() < lit:
                    ctx.set_source_rgba(1, 0.8, 0.45, r.uniform(0.3, 0.9)); ctx.rectangle(wx, wy, 6, 9); ctx.fill()
        x += bw + r.uniform(2, 10)

def office_bg(night=False):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, FLOOR)
    g.add_color_stop_rgb(0, 0.13, 0.15, 0.20); g.add_color_stop_rgb(1, 0.20, 0.21, 0.26)
    c.set_source(g); c.paint()
    # window
    c.set_source_rgb(0.05, 0.05, 0.07); c.rectangle(600, 300, 430, 600); c.fill()
    sky = cairo.LinearGradient(0, 315, 0, 885)
    if night: sky.add_color_stop_rgb(0, 0.02, 0.03, 0.08); sky.add_color_stop_rgb(1, 0.08, 0.06, 0.16)
    else: sky.add_color_stop_rgb(0, 0.30, 0.18, 0.40); sky.add_color_stop_rgb(1, 0.95, 0.55, 0.35)
    c.set_source(sky); c.rectangle(615, 315, 400, 570); c.fill()
    c.save(); c.rectangle(615, 315, 400, 570); c.clip(); skyline(c, 610, 315, 1020, 885, 1, 0.3 if night else 0.08); c.restore()
    c.set_source_rgb(0.05, 0.05, 0.07); c.rectangle(810, 300, 12, 600); c.rectangle(600, 590, 430, 12); c.fill()
    # floor
    c.set_source_rgb(0.10, 0.10, 0.13); c.rectangle(0, FLOOR, W, H - FLOOR); c.fill()
    c.set_source_rgba(1, 1, 1, 0.08); c.rectangle(0, FLOOR, W, 4); c.fill()
    v = cairo.RadialGradient(540, 900, 450, 540, 900, 1350)
    v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.7); c.set_source(v); c.paint()
    return s

def desk(ctx, x, w, top=1170):
    ctx.set_source_rgb(0.30, 0.22, 0.16); ctx.rectangle(x - w / 2 - 15, top - 18, w + 30, 22); ctx.fill()
    ctx.set_source_rgb(0.22, 0.16, 0.12); ctx.rectangle(x - w / 2, top + 4, w, FLOOR - top - 4); ctx.fill()
    ctx.set_source_rgba(1, 0.85, 0.6, 0.15); ctx.rectangle(x - w / 2 - 15, top - 18, w + 30, 4); ctx.fill()

def clock(ctx, cx, cy, ang_h, ang_m):
    ctx.set_source_rgb(0.9, 0.9, 0.88); ctx.arc(cx, cy, 70, 0, 6.3); ctx.fill()
    ctx.set_source_rgb(0.05, 0.05, 0.05); ctx.set_line_width(8); ctx.arc(cx, cy, 70, 0, 6.3); ctx.stroke()
    for ang, L, lw in ((ang_h, 38, 8), (ang_m, 55, 5)):
        ctx.set_line_width(lw); ctx.move_to(cx, cy); ctx.line_to(cx + L * math.sin(ang), cy - L * math.cos(ang)); ctx.stroke()

BG_A, BG_B = office_bg(False), office_bg(True)
# corner office
BG_C = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(BG_C)
sky = cairo.LinearGradient(0, 0, 0, 1150); sky.add_color_stop_rgb(0, 0.02, 0.02, 0.07); sky.add_color_stop_rgb(1, 0.16, 0.08, 0.22)
c.set_source(sky); c.paint()
for _ in range(120):
    c.set_source_rgba(1, 1, 1, random.random() * 0.5); c.arc(random.random() * W, random.random() * 500, random.random() * 2 + .5, 0, 6.3); c.fill()
skyline(c, -10, 600, W + 10, 1150, 7, 0.10, far=True)
skyline(c, -10, 800, W + 10, 1150, 9, 0.22)
c.set_source_rgb(0.03, 0.03, 0.05)
for xx in (0, 355, 715, 1070): c.rectangle(xx - 8, 180, 16, 970); c.fill()
c.rectangle(0, 170, W, 20); c.fill(); c.rectangle(0, 1140, W, 20); c.fill()
c.set_source_rgb(0.08, 0.07, 0.09); c.rectangle(0, 1150, W, FLOOR - 1150); c.fill()
c.set_source_rgb(0.12, 0.10, 0.10); c.rectangle(0, FLOOR, W, H - FLOOR); c.fill()
v = cairo.RadialGradient(540, 950, 450, 540, 950, 1350); v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.7)
c.set_source(v); c.paint()

papers = [dict(vx=random.uniform(-420, -120), vy=random.uniform(-500, -200), r=random.uniform(-6, 6), land=FLOOR - random.uniform(0, 20)) for _ in range(7)]
def draw_papers(ctx, t, t0, x0, y0):
    for p in papers:
        u = t - t0
        if u < 0: continue
        x = x0 + p["vx"] * min(u, 1.1); y = min(p["land"], y0 + p["vy"] * u + 700 * u * u)
        ang = p["r"] * min(u, 1.1) if y < p["land"] else p["r"] * 1.1
        ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
        ctx.set_source_rgb(0.95, 0.95, 0.92); ctx.rectangle(-22, -28, 44, 56); ctx.fill()
        ctx.set_source_rgba(0, 0, 0, 0.3); ctx.set_line_width(2)
        for k in range(4): ctx.move_to(-14, -16 + k * 10); ctx.line_to(14, -16 + k * 10); ctx.stroke()
        ctx.restore()

def caption(ctx, t, a, b, segs, size=60, y=1760):
    al = fade(t, a, b)
    if al > 0: text(ctx, segs, W / 2, y, size, "Inter", al)

INTERN_X, BOSS_TIE = 400, RED

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    if t < 9.0:  # ---- scene A: the humiliation ----
        punch = 1 + 0.03 * math.exp(-((t - 3.3) / 0.12) ** 2) + 0.03 * math.exp(-((t - 5.1) / 0.12) ** 2)
        ctx.translate(W / 2, H / 2); ctx.scale(punch, punch); ctx.translate(-W / 2, -H / 2)
        ctx.set_source_surface(BG_A); ctx.paint()
        clock(ctx, 210, 520, 1.2, 4.0)
        stickman(ctx, INTERN_X, FLOOR - 120, 1.0, "rest", headdown=clamp((t - 3.3) / 0.4))
        desk(ctx, INTERN_X, 420)
        ctx.set_source_rgb(0.08, 0.08, 0.1); ctx.rectangle(INTERN_X - 200, 1105, 120, 48); ctx.fill()  # laptop back
        bx = 1180 - 520 * eo((t - 0.6) / 2.0)
        if t < 2.6: stickman(ctx, bx, FLOOR, 1.12, "walk", t, face=-1, tie=BOSS_TIE)
        elif t < 3.3: stickman(ctx, bx, FLOOR, 1.12, "slam", (t - 2.6) / 0.7, face=-1, tie=BOSS_TIE)
        elif t < 6.4: stickman(ctx, bx, FLOOR, 1.12, "rest", face=-1, tie=BOSS_TIE)
        else: stickman(ctx, bx, FLOOR, 1.12, "point", face=-1, tie=BOSS_TIE)
        draw_papers(ctx, t, 3.3, INTERN_X + 120, 1120)
        bubble(ctx, t, 3.3, 5.0, ["YOU'RE USELESS."], 640, 860, 660, 1120, 62, shout=True)
        bubble(ctx, t, 5.0, 6.6, ["You'll never be", "anything."], 640, 860, 660, 1120, 54)
        bubble(ctx, t, 6.6, 8.4, ["Coffee. NOW."], 660, 880, 660, 1120, 62)
        caption(ctx, t, 0.3, 3.1, [("Every office has a boss like this.", WHITE)], 54)
        caption(ctx, t, 7.6, 9.0, [("He didn't answer.", WHITE)])
    elif t < 16.4:  # ---- scene B: the silent work ----
        u = (t - 9.0) / 7.4
        ctx.set_source_surface(BG_B); ctx.paint()
        flick = 0.5 + 0.5 * math.sin(t * 9)  # days flying past the window
        ctx.set_source_rgba(1, 0.75, 0.45, 0.25 * flick * clamp(u * 3)); ctx.rectangle(615, 315, 400, 570); ctx.fill()
        spin = (t - 9) ** 2 * 3
        clock(ctx, 210, 520, spin / 12, spin)
        ctx.set_source_rgba(0, 0, 0, 0.55); ctx.paint()
        lg = cairo.RadialGradient(INTERN_X, 1080, 20, INTERN_X, 1080, 520)
        lg.add_color_stop_rgba(0, 1, 0.82, 0.5, 0.55); lg.add_color_stop_rgba(1, 1, 0.82, 0.5, 0)
        ctx.set_source(lg); ctx.paint()
        stickman(ctx, INTERN_X, FLOOR - 120, 1.0, "write", t, headdown=0.6)
        desk(ctx, INTERN_X, 420)
        nb = int(1 + 9 * eo(u))
        for k in range(nb):  # books pile up
            ctx.set_source_rgb(*[(0.6, 0.15, 0.15), (0.15, 0.3, 0.5), (0.2, 0.45, 0.3), (0.55, 0.45, 0.2)][k % 4])
            ctx.rectangle(INTERN_X + 120 + (k % 2) * 6, 1150 - (k + 1) * 26, 120, 22); ctx.fill()
        # desk lamp
        ctx.set_source_rgb(0.05, 0.05, 0.05); ctx.set_line_width(8); ctx.move_to(INTERN_X - 170, 1150); ctx.line_to(INTERN_X - 150, 1010); ctx.line_to(INTERN_X - 90, 980); ctx.stroke()
        ctx.set_source_rgb(1, 0.85, 0.55); ctx.arc(INTERN_X - 85, 990, 18, 0, 6.3); ctx.fill()
        day = int(1 + 1459 * clamp(u / 0.92) ** 2)
        text(ctx, [("DAY ", WHITE), (f"{day:,}", RED)], W / 2, 260, 120)
        caption(ctx, t, 9.2, 12.6, [("Every night. While they slept.", WHITE)])
        caption(ctx, t, 12.6, 16.2, [("No excuses. No days off.", WHITE)])
    elif t < 18.0:  # ---- title card ----
        ctx.set_source_rgb(0, 0, 0); ctx.paint()
        text(ctx, [("4 YEARS ", WHITE), ("LATER", RED)], W / 2, 1000, 130, alpha=fade(t, 16.5, 17.9))
    else:  # ---- scene C: the chair turns ----
        zoom = 1 + 0.06 * eo((t - 18) / 12) + 0.05 * math.exp(-((t - 24.4) / 0.15) ** 2)
        ctx.translate(W / 2, 1100); ctx.scale(zoom, zoom); ctx.translate(-W / 2, -1100)
        ctx.set_source_surface(BG_C); ctx.paint()
        ctx.set_source_rgba(0, 0, 0, clamp(1 - (t - 18) / 0.6)); ctx.paint()
        turn = eo((t - 23.2) / 1.2)            # 0 = back to us, 1 = facing us
        if turn > 0.5:  # golden aura behind the new boss
            ag = cairo.RadialGradient(540, 960, 30, 540, 960, 520)
            ag.add_color_stop_rgba(0, *GOLD, 0.45 * clamp((turn - 0.5) * 2)); ag.add_color_stop_rgba(1, *GOLD, 0)
            ctx.set_source(ag); ctx.paint()
        sx = abs(math.cos(turn * math.pi))
        ctx.save(); ctx.translate(540, 0); ctx.scale(max(sx, 0.04), 1); ctx.translate(-540, 0)
        if turn > 0.5:
            stickman(ctx, 540, 1290, 1.3, "folded", rim=GOLD, tie=(0.08, 0.08, 0.1))
        ctx.set_source_rgb(0.24, 0.15, 0.11)
        if turn <= 0.5:  # high leather chair back
            ctx.new_path(); r = 60
            ctx.arc(420 + r, 720 + r, r, math.pi, 1.5 * math.pi); ctx.arc(660 - r, 720 + r, r, 1.5 * math.pi, 2 * math.pi)
            ctx.line_to(660, 1180); ctx.line_to(420, 1180); ctx.close_path(); ctx.fill()
            ctx.set_source_rgba(1, 0.8, 0.5, 0.45); ctx.set_line_width(5); ctx.arc(540, 790, 115, 3.5, 5.9); ctx.stroke()
        ctx.restore()
        desk(ctx, 540, 640, 1180)
        # the old boss walks in, stands in front of the desk
        bx = 1200 - 360 * eo((t - 18.4) / 2.2)
        pose = "walk" if t < 20.6 else ("shock" if 24.5 < t < 26.0 else "rest")
        stickman(ctx, bx, FLOOR + 120, 1.12, pose, t, face=-1, tie=BOSS_TIE, headdown=0.3 if 21 < t < 24.4 else 0)
        if t > 24.6:  # he drops his folder
            u = clamp((t - 24.6) / 0.5)
            ctx.save(); ctx.translate(bx - 60, FLOOR + 10 + 100 * u * u); ctx.rotate(1.2 * u)
            ctx.set_source_rgb(0.85, 0.8, 0.65); ctx.rectangle(-35, -25, 70, 50); ctx.fill(); ctx.restore()
        caption(ctx, t, 18.4, 20.9, [("His dream job interview.", WHITE)])
        bubble(ctx, t, 21.0, 23.0, ["Good morning, sir.", "I really need this job."], 720, 1020, 830, 1270, 44)
        bubble(ctx, t, 24.9, 26.1, ["…YOU?"], 820, 1030, 840, 1270, 70, shout=True)
        bubble(ctx, t, 26.1, 28.4, ["Coffee. Now."], 470, 720, 540, 960, 62)
        if t > 28.3:
            text(ctx, [("Remember who you yell at.", WHITE)], W / 2, 1700, 82, alpha=clamp((t - 28.3) / 0.3))
        if t > 29.3:
            text(ctx, [("They might be hiring next.", RED)], W / 2, 1820, 82, alpha=clamp((t - 29.3) / 0.3))
        if t > DUR - 0.5:
            ctx.identity_matrix(); ctx.set_source_rgba(0, 0, 0, clamp((t - DUR + 0.5) / 0.5)); ctx.paint()
    return s

if __name__ == "__main__":
    if sys.argv[1] == "test":
        for tt in map(float, sys.argv[2:]): frame(tt).write_to_png(f"/tmp/ch_{tt}.png")
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
        for f in range(int(DUR * FPS)):
            sf = frame(f / FPS); sf.flush(); p.stdin.write(bytes(sf.get_data()))
        p.stdin.close(); sys.exit(p.wait())
