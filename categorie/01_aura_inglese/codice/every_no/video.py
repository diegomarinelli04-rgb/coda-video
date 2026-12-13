import math, random, sys, subprocess
sys.path.insert(0, "/home/claude/chair")
import cairocffi as cairo
from video import text, bubble, stickman, clamp, eo, back, fade, skyline, RED, WHITE, GOLD

W, H, FPS, DUR = 1080, 1920, 30, 30.0
G = 1060                      # ground line: action stays in the upper-middle
random.seed(21)

# ---------- backgrounds ----------
def street(sky_top, sky_bot, lit):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, G); g.add_color_stop_rgb(0, *sky_top); g.add_color_stop_rgb(1, *sky_bot)
    c.set_source(g); c.paint()
    for _ in range(100):
        c.set_source_rgba(1, 1, 1, random.random() * 0.5); c.arc(random.random() * W, random.random() * 450, random.random() * 2 + .5, 0, 6.3); c.fill()
    skyline(c, -10, 380, W + 10, G, 33, lit, far=True)
    c.set_source_rgb(0.07, 0.07, 0.09); c.rectangle(0, G, W, H - G); c.fill()          # street
    c.set_source_rgb(0.16, 0.15, 0.17); c.rectangle(0, G, W, 26); c.fill()              # sidewalk
    c.set_source_rgba(1, 1, 1, 0.07); c.rectangle(0, G, W, 3); c.fill()
    for x in (150, 930):                                                                 # street lamps
        c.set_source_rgb(0.04, 0.04, 0.05); c.rectangle(x - 5, G - 430, 10, 430); c.fill()
        lg = cairo.RadialGradient(x, G - 430, 5, x, G - 300, 420)
        lg.add_color_stop_rgba(0, 1, 0.85, 0.55, 0.45); lg.add_color_stop_rgba(1, 1, 0.85, 0.55, 0)
        c.set_source(lg); c.paint()
        c.set_source_rgb(1, 0.9, 0.7); c.arc(x, G - 432, 12, 0, 6.3); c.fill()
    v = cairo.RadialGradient(540, 800, 450, 540, 800, 1300); v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.75)
    c.set_source(v); c.paint()
    return s
BG_NIGHT = street((0.02, 0.03, 0.08), (0.10, 0.07, 0.18), 0.12)
BG_DUSK = street((0.10, 0.06, 0.20), (0.85, 0.42, 0.30), 0.25)

# ---------- pieces ----------
def no_brick(ctx, x, y, ang=0.0, alpha=1.0, w=116, h=66, glow=0.0):
    ctx.save(); ctx.translate(x, y); ctx.rotate(ang)
    ctx.set_source_rgba(0.62 + glow * 0.3, 0.13 + glow * 0.5, 0.12 + glow * 0.2, alpha); ctx.rectangle(-w / 2, -h / 2, w, h); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.35 * alpha); ctx.rectangle(-w / 2, h / 2 - 7, w, 7); ctx.fill()
    ctx.select_font_face("Anton"); ctx.set_font_size(44)
    ctx.set_source_rgba(1, 1, 1, 0.9 * alpha); ctx.move_to(-ctx.text_extents("NO")[4] / 2, 16); ctx.show_text("NO")
    ctx.restore()

def door(ctx, x, color, open_, inside_light=1.0):
    dw, dh = 190, 310; top = G - dh
    ctx.set_source_rgb(0.05, 0.05, 0.06); ctx.rectangle(x - dw / 2 - 18, top - 18, dw + 36, dh + 18); ctx.fill()
    if open_ > 0:
        lg = cairo.LinearGradient(0, top, 0, G); lg.add_color_stop_rgba(0, 1, 0.85, 0.55, inside_light); lg.add_color_stop_rgba(1, 1, 0.7, 0.4, inside_light)
        ctx.set_source(lg); ctx.rectangle(x - dw / 2, top, dw, dh); ctx.fill()
        ctx.set_source_rgb(0.03, 0.03, 0.03)                              # someone inside
        ctx.arc(x + 25, top + 95, 30, 0, 6.3); ctx.fill(); ctx.rectangle(x + 5, top + 125, 42, 190); ctx.fill()
    pw = dw * (1 - 0.8 * open_)
    ctx.set_source_rgb(*color); ctx.rectangle(x - dw / 2, top, pw, dh); ctx.fill()
    ctx.set_source_rgba(0, 0, 0, 0.25); ctx.rectangle(x - dw / 2 + 18, top + 25, pw - 36, 110); ctx.rectangle(x - dw / 2 + 18, top + 160, pw - 36, 120); ctx.fill()
    ctx.set_source_rgb(0.9, 0.75, 0.4); ctx.arc(x - dw / 2 + pw - 22, top + 170, 8, 0, 6.3); ctx.fill()

def center_cap(ctx, t, a, b, segs, size=64, y=1330):
    al = fade(t, a, b)
    if al <= 0: return
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    w = sum(ctx.text_extents(s)[4] for s, _ in segs)
    ctx.set_source_rgba(0, 0, 0, 0.45 * al); ctx.rectangle(W / 2 - w / 2 - 40, y - size - 18, w + 80, size + 50); ctx.fill()
    text(ctx, segs, W / 2, y, size, "Inter", al)

# ---------- scene 1: the doors ----------
REJ = [1.0, 2.7, 4.2, 5.4, 6.4, 7.2, 7.85, 8.4, 8.85, 9.25, 9.6, 9.9, 10.2, 10.5]
LINES = [["NO."], ["Not interested."], ["You're not ready."], ["NO."], ["Who even", "are you?"], ["Never."], ["NO."]] + [["NO."]] * 7
DOORNUM = [1, 2, 3, 7, 12, 19, 28, 39, 51, 63, 74, 85, 94, 100]
COLORS = [(0.35, 0.12, 0.10), (0.12, 0.22, 0.30), (0.20, 0.25, 0.15), (0.30, 0.22, 0.10), (0.25, 0.10, 0.25)]
PILE = []
for i in range(len(REJ)):  # little pyramid on the left
    row = 0; n = i
    while n >= 5 - row: n -= 5 - row; row += 1
    PILE.append((90 + row * 58 + n * 118, G - 33 - row * 66))
# ---------- scene 2: the building made of NOs ----------
COLS, ROWS = 5, 8
BX0 = 540 - COLS * 118 / 2 + 59
WALL = [(BX0 + c * 118 + (59 if r % 2 else 0) * 0, G - 33 - r * 66) for r in range(ROWS) for c in range(COLS) if not (r < 4 and c == 2)]
B0, B1 = 12.0, 18.0

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    if t < 11.2:
        k = max([i for i, r in enumerate(REJ) if r <= t], default=-1)
        punch = 1 + sum(0.025 * math.exp(-((t - r - 0.45) / 0.08) ** 2) for r in REJ)
        ctx.translate(W / 2, 800); ctx.scale(punch, punch); ctx.translate(-W / 2, -800)
        ctx.set_source_surface(BG_NIGHT); ctx.paint()
        gap = (REJ[k + 1] - REJ[k]) if 0 <= k < len(REJ) - 1 else 1.2
        dt = t - REJ[k] if k >= 0 else 9
        op = clamp(dt / 0.12) * clamp((gap * 0.55 - dt) / 0.08) if k >= 0 else 0
        door(ctx, 800, COLORS[max(k, 0) % len(COLORS)], op)
        for i in range(k + 1):  # NO bricks fall onto the pile
            u = clamp((t - REJ[i] - 0.35) / 0.4)
            if u <= 0: continue
            sx, sy = 760, 520; ex, ey = PILE[i]
            no_brick(ctx, sx + (ex - sx) * u, sy + (ey - sy) * u * u, ang=(1 - u) * 0.8)
        stickman(ctx, 560, G, 1.0, "rest", headdown=0.5 * clamp(dt / 0.3) if k >= 0 else 0)
        if k >= 0 and dt < gap * 0.6:
            bubble(ctx, t, REJ[k] + 0.05, REJ[k] + gap * 0.6, LINES[k], 800, 560, 820, 760, 54 if len(LINES[k]) == 1 else 46, shout=(LINES[k] == ["NO."]))
        n = DOORNUM[k] if k >= 0 else 0
        text(ctx, [("DOOR ", WHITE), (f"{max(n, 1)}", RED), ("/100", WHITE)], W / 2, 250, 110)
        center_cap(ctx, t, 0.2, 3.9, [("He knocked on ", WHITE), ("100", RED), (" doors.", WHITE)])
        center_cap(ctx, t, 6.3, 10.8, [("Every single one said ", WHITE), ("NO", RED), (".", WHITE)], 58)
    elif t < 19.0:
        ctx.set_source_surface(BG_NIGHT); ctx.paint()
        ctx.set_source_rgba(1, 0.75, 0.45, 0.10 * (0.5 + 0.5 * math.sin(t * 8)) * clamp((t - B0) / 0.5)); ctx.paint()  # days flying
        nb = len(WALL); built = int(nb * clamp((t - B0) / (B1 - B0)))
        for i, (x, y) in enumerate(WALL):
            if i < built:
                no_brick(ctx, x, y)
            elif i == built and t < B1:
                u = ((t - B0) / (B1 - B0) * nb) % 1
                px, py = PILE[i % len(PILE)]
                no_brick(ctx, px + (x - px) * eo(u), py + (y - py) * eo(u) - 120 * math.sin(math.pi * u))
        # the leftover pile shrinks
        left = max(0, len(PILE) - built)
        for i in range(min(left, len(PILE))): no_brick(ctx, *PILE[i], alpha=0.9)
        if t > B1 - 0.4:  # roof
            a = clamp((t - B1 + 0.4) / 0.4)
            ctx.set_source_rgba(0.18, 0.08, 0.07, a); ctx.move_to(BX0 - 90, G - 33 - ROWS * 66 + 30); ctx.line_to(540, G - 33 - ROWS * 66 - 150)
            ctx.line_to(BX0 + 4 * 118 + 90, G - 33 - ROWS * 66 + 30); ctx.close_path(); ctx.fill()
        stickman(ctx, 960, G, 1.0, "write", t)
        center_cap(ctx, t, 11.4, 15.0, [("He kept every ", WHITE), ("NO", RED), (".", WHITE)])
        center_cap(ctx, t, 15.0, 18.9, [("And built something with them.", WHITE)], 58)
        ctx.set_source_rgba(0, 0, 0, clamp((t - 18.6) / 0.4)); ctx.paint()
    else:
        ctx.set_source_surface(BG_DUSK); ctx.paint()
        ctx.set_source_rgba(0, 0, 0, clamp(1 - (t - 19.0) / 0.5)); ctx.paint()
        # the NO building, now lit
        for i, (x, y) in enumerate(WALL): no_brick(ctx, x, y, glow=0.15 if i % 3 else 0.35)
        ctx.set_source_rgb(0.18, 0.08, 0.07); ctx.move_to(BX0 - 90, G - 33 - ROWS * 66 + 30); ctx.line_to(540, G - 33 - ROWS * 66 - 150)
        ctx.line_to(BX0 + 4 * 118 + 90, G - 33 - ROWS * 66 + 30); ctx.close_path(); ctx.fill()
        sign_a = 0.6 + 0.4 * math.sin(t * 6)
        ctx.select_font_face("Anton"); ctx.set_font_size(54)
        ctx.set_source_rgba(1, 0.85, 0.4, sign_a); ctx.move_to(540 - ctx.text_extents("NOW HIRING")[4] / 2, G - 33 - ROWS * 66 - 40); ctx.show_text("NOW HIRING")
        opened = clamp((t - 22.9) / 0.4)
        dx0, dw, dh = 540 - 59, 118, 4 * 66
        if opened > 0:
            ag = cairo.RadialGradient(540, G - 130, 10, 540, G - 130, 380)
            ag.add_color_stop_rgba(0, *GOLD, 0.55 * opened); ag.add_color_stop_rgba(1, *GOLD, 0)
            ctx.set_source(ag); ctx.paint()
            ctx.set_source_rgba(1, 0.85, 0.5, opened); ctx.rectangle(dx0, G - dh, dw, dh); ctx.fill()
            stickman(ctx, 540, G, 1.05, "folded", rim=GOLD, alpha=opened)
        ctx.set_source_rgb(0.10, 0.06, 0.05); ctx.rectangle(dx0, G - dh, dw * (1 - opened), dh); ctx.fill()
        # the people who said no, now waiting in line
        for j in range(3):
            tx = 880 + j * 90; sx = 1250 + j * 140
            x = sx + (tx - sx) * eo((t - 19.3 - j * 0.35) / 2.2)
            walking = t < 19.3 + j * 0.35 + 2.2
            pose = "walk" if walking else ("shock" if 25.7 < t < 27 and j == 0 else "rest")
            stickman(ctx, x, G, 0.95, pose, t + j, face=-1, tie=RED if j % 2 == 0 else (0.2, 0.3, 0.6))
        center_cap(ctx, t, 19.4, 22.8, [("Years later…", WHITE)])
        bubble(ctx, t, 23.4, 25.3, ["Are you…", "hiring?"], 830, 600, 880, 800, 50)
        bubble(ctx, t, 25.6, 27.3, ["NO."], 470, 640, 540, 800, 80, shout=True)
        if t > 27.0:
            center_cap(ctx, t, 27.0, 31, [("Every NO was a brick.", WHITE)], 70, 1310)
        if t > 28.0:
            text(ctx, [("Build with them.", RED)], W / 2, 1440, 84, alpha=clamp((t - 28.0) / 0.3))
        if t > DUR - 0.5:
            ctx.set_source_rgba(0, 0, 0, clamp((t - DUR + 0.5) / 0.5)); ctx.paint()
    return s

if __name__ == "__main__":
    if sys.argv[1] == "test":
        for tt in map(float, sys.argv[2:]): frame(tt).write_to_png(f"/tmp/nb_{tt}.png")
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
        for f in range(int(DUR * FPS)):
            sf = frame(f / FPS); sf.flush(); p.stdin.write(bytes(sf.get_data()))
        p.stdin.close(); sys.exit(p.wait())
