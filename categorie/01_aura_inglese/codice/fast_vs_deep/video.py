import math, random, sys, subprocess
import cairocffi as cairo
import numpy as np

W, H, FPS, DUR = 1080, 1920, 30, 20.0
GROUND = 1300
RED = (0.88, 0.16, 0.16)
random.seed(7)

def ease_out(x): x = max(0, min(1, x)); return 1 - (1 - x) ** 3
def ease_in(x): x = max(0, min(1, x)); return x * x
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def fade(t, a, b, d=0.25):  # alpha visible between a and b
    return clamp((t - a) / d) * clamp((b - t) / d)

# ---------- static background: construction site at night ----------
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
c = cairo.Context(bg)
sky = cairo.LinearGradient(0, 0, 0, GROUND)
sky.add_color_stop_rgb(0, 0.03, 0.04, 0.10); sky.add_color_stop_rgb(0.7, 0.09, 0.08, 0.20); sky.add_color_stop_rgb(1, 0.22, 0.12, 0.20)
c.set_source(sky); c.paint()
for _ in range(140):  # stars
    c.set_source_rgba(1, 1, 1, random.random() * 0.6)
    c.arc(random.random() * W, random.random() * 700, random.random() * 2 + 0.5, 0, 6.3); c.fill()
mg = cairo.RadialGradient(860, 520, 10, 860, 520, 260)  # moon + glow
mg.add_color_stop_rgba(0, 1, 0.95, 0.85, 0.35); mg.add_color_stop_rgba(1, 1, 0.95, 0.85, 0)
c.set_source(mg); c.paint()
c.set_source_rgb(0.95, 0.93, 0.86); c.arc(860, 520, 55, 0, 6.3); c.fill()
x = -20  # city skyline
while x < W:
    bw2, bh2 = random.uniform(60, 140), random.uniform(180, 520)
    c.set_source_rgb(0.05, 0.05, 0.09); c.rectangle(x, GROUND - bh2, bw2, bh2); c.fill()
    for wy in range(int(GROUND - bh2 + 20), GROUND - 20, 34):
        for wx in range(int(x + 10), int(x + bw2 - 14), 24):
            if random.random() < 0.18:
                c.set_source_rgba(1, 0.8, 0.45, random.uniform(0.3, 0.8)); c.rectangle(wx, wy, 9, 14); c.fill()
    x += bw2 + random.uniform(4, 20)
c.set_source_rgba(0.03, 0.03, 0.06, 1); c.set_line_width(10)  # crane
c.move_to(1000, GROUND); c.line_to(1000, 380); c.stroke()
c.set_line_width(7); c.move_to(560, 400); c.line_to(1080, 400); c.stroke()
c.set_line_width(2); c.move_to(700, 400); c.line_to(700, 560); c.stroke()
c.set_source_rgb(0.9, 0.15, 0.15); c.arc(1000, 372, 7, 0, 6.3); c.fill()
c.set_source_rgb(0.10, 0.075, 0.06); c.rectangle(0, GROUND, W, H - GROUND); c.fill()
for _ in range(900):
    c.set_source_rgba(0.25, 0.19, 0.14, random.random() * 0.5)
    c.arc(random.random() * W, GROUND + random.random() * (H - GROUND), random.random() * 3 + 1, 0, 6.3); c.fill()
c.set_source_rgb(0.22, 0.19, 0.18); c.rectangle(0, GROUND - 6, W, 22); c.fill()
c.set_source_rgba(1, 0.85, 0.6, 0.25); c.rectangle(0, GROUND - 6, W, 3); c.fill()
for sx in (60, 1020):  # two site floodlights aimed at the buildings
    fl = cairo.RadialGradient(sx, GROUND - 40, 10, sx, GROUND - 40, 700)
    fl.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.30); fl.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
    c.set_source(fl); c.paint()
v = cairo.RadialGradient(540, 900, 500, 540, 900, 1400)
v.add_color_stop_rgba(0, 0, 0, 0, 0); v.add_color_stop_rgba(1, 0, 0, 0, 0.7)
c.set_source(v); c.paint()

# ---------- helpers ----------
def text(ctx, segs, cx, cy, size, font="Anton", alpha=1.0, shadow=True):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(size)
    widths = [ctx.text_extents(s)[4] for s, _ in segs]
    x = cx - sum(widths) / 2
    for (s, col), w in zip(segs, widths):
        if shadow:
            ctx.set_source_rgba(0, 0, 0, 0.7 * alpha); ctx.move_to(x + 4, cy + 5); ctx.show_text(s)
        ctx.set_source_rgba(*col, alpha); ctx.move_to(x, cy); ctx.show_text(s)
        x += w

def stickman(ctx, x, y, pose="stand", ph=0.0, s=1.0, alpha=1.0):
    """x,y = feet position"""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.set_source_rgba(0.02, 0.02, 0.02, alpha); ctx.set_line_width(13)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    hip, sh, head = (0, -75), (0, -150), (0, -185)
    if pose == "sit":
        hip, sh, head = (0, -30), (6, -105), (10, -140)
        legs = [((0, -30), (40, -25), (45, 0)), ((0, -30), (30, -20), (60, 0))]
        arms = [((6, -105), (-15, -65), (-5, -40)), ((6, -105), (30, -70), (40, -45))]
    elif pose == "dig":
        sw = math.sin(ph * 6)
        legs = [((0, -75), (-20, -35), (-30, 0)), ((0, -75), (22, -35), (28, 0))]
        hip, sh, head = (0, -75), (12 + 8 * sw, -145), (20 + 10 * sw, -180)
        hand = (55 + 25 * sw, -60 + 30 * sw)
        arms = [(sh, (35, -110), hand), (sh, (40, -95), hand)]
        # shovel
        ctx.move_to(hand[0] - 30, hand[1] - 40); ctx.line_to(hand[0] + 25, hand[1] + 45); ctx.stroke()
        ctx.rectangle(hand[0] + 15, hand[1] + 40, 26, 30); ctx.fill()
    elif pose == "cheer":
        b = abs(math.sin(ph * 5)) * 12
        ctx.translate(0, -b)
        legs = [((0, -75), (-15, -35), (-25, 0)), ((0, -75), (15, -35), (25, 0))]
        arms = [((0, -150), (-35, -185), (-50, -225)), ((0, -150), (35, -185), (50, -225))]
    else:
        legs = [((0, -75), (-10, -35), (-22, 0)), ((0, -75), (10, -35), (22, 0))]
        arms = [((0, -150), (-22, -110), (-28, -75)), ((0, -150), (22, -110), (28, -75))]
    for a, b2, c2 in legs + arms:
        ctx.move_to(*a); ctx.line_to(*b2); ctx.line_to(*c2); ctx.stroke()
    ctx.move_to(*hip); ctx.line_to(*sh); ctx.stroke()
    ctx.arc(head[0], head[1], 30, 0, 6.3); ctx.fill()
    # warm rim light on head
    ctx.set_source_rgba(1, 0.75, 0.45, 0.35 * alpha); ctx.set_line_width(3)
    ctx.arc(head[0], head[1], 30, 3.6, 5.6); ctx.stroke()
    ctx.restore()

def floor_block(ctx, x, y, w, h, solid, ang=0.0, alpha=1.0, crack=0.0):
    ctx.save(); ctx.translate(x + w / 2, y + h / 2); ctx.rotate(ang)
    ctx.translate(-w / 2, -h / 2)
    if solid:
        ctx.set_source_rgba(0.42, 0.40, 0.38, alpha); ctx.rectangle(0, 0, w, h); ctx.fill()
        ctx.set_source_rgba(0.30, 0.28, 0.27, alpha); ctx.rectangle(0, h - 12, w, 12); ctx.fill()
    else:
        ctx.set_source_rgba(0.62, 0.50, 0.36, alpha); ctx.rectangle(0, 0, w, h); ctx.fill()
        ctx.set_source_rgba(0.48, 0.38, 0.27, alpha); ctx.rectangle(0, h - 5, w, 5); ctx.fill()
    for i in range(3):
        wx = 22 + i * (w - 44) / 3
        ctx.set_source_rgba(1, 0.82, 0.45, 0.9 * alpha); ctx.rectangle(wx + 6, 18, (w - 44) / 3 - 12, h - 40); ctx.fill()
    if crack > 0:
        ctx.set_source_rgba(0.1, 0.07, 0.05, alpha); ctx.set_line_width(3)
        ctx.move_to(w * 0.3, 0); ctx.line_to(w * 0.38, h * 0.4 * crack); ctx.line_to(w * 0.32, h * crack); ctx.stroke()
    ctx.restore()

# ---------- timeline ----------
FH, FW = 80, 250
LX, RX = 150, 620               # building left x
NL, NR = 9, 4
left_t = [1.5 + i * 0.62 for i in range(NL)]     # pop-in times
right_t = [5.2 + i * 0.75 for i in range(NR)]
DIG0, DIG1, DEPTH = 1.5, 5.0, 330
QUAKE, COLLAPSE = 11.0, 11.7
lj = [random.uniform(-14, 14) for _ in range(NL)]
rubble = []
for i in range(NL):
    rubble.append(dict(x=LX + random.uniform(-120, 160), ang=random.uniform(-0.9, 0.9),
                       delay=random.uniform(0, 0.5) + (NL - i) * 0.03,
                       rest=GROUND - 75 - random.uniform(0, 50) - (i % 3) * 25))
dust = [(random.uniform(LX - 120, LX + 400), random.uniform(0.3, 1.2), random.uniform(20, 70)) for _ in range(40)]

def shake(t):
    if QUAKE <= t <= 14.2:
        a = 14 * math.sin(math.pi * clamp((t - QUAKE) / 3.2))
        return a * math.sin(t * 61), a * 0.6 * math.cos(t * 47)
    return 0, 0

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(s)
    dx, dy = shake(t)
    ctx.translate(dx, dy)
    ctx.set_source_surface(bg, -dx, -dy); ctx.paint()

    # --- right foundation (cross-section) ---
    d = DEPTH * ease_out((t - DIG0) / (DIG1 - DIG0))
    if d > 2:
        ctx.set_source_rgb(0.05, 0.04, 0.035); ctx.rectangle(RX - 20, GROUND + 16, FW + 40, d); ctx.fill()
        glow = 0.0
        if t > QUAKE: glow = 0.5 + 0.5 * math.sin(t * 9) if t < 14.2 else 0.45
        for k in range(4):
            px = RX + 10 + k * (FW - 40) / 3
            ctx.set_source_rgb(0.45 + glow * 0.4, 0.42 + glow * 0.3, 0.38 + glow * 0.1)
            ctx.rectangle(px, GROUND + 16, 22, d); ctx.fill()
        ctx.rectangle(RX - 20, GROUND + 16 + d - 26, FW + 40, 26); ctx.fill()
        if t > QUAKE and glow > 0:
            gg = cairo.RadialGradient(RX + FW / 2, GROUND + 180, 20, RX + FW / 2, GROUND + 180, 320)
            gg.add_color_stop_rgba(0, 1, 0.8, 0.4, 0.35 * glow); gg.add_color_stop_rgba(1, 1, 0.8, 0.4, 0)
            ctx.set_source(gg); ctx.paint()

    # --- right building (sways a little in the quake) ---
    ctx.save()
    if QUAKE < t < 14.2:
        ctx.translate(RX + FW / 2, GROUND); ctx.rotate(0.012 * math.sin(t * 20)); ctx.translate(-RX - FW / 2, -GROUND)
    for i, t0 in enumerate(right_t):
        p = ease_out((t - t0) / 0.35)
        if p <= 0: continue
        y = GROUND - 6 - (i + 1) * FH
        ctx.save(); ctx.translate(RX + FW / 2, y + FH); ctx.scale(1, p); ctx.translate(-RX - FW / 2, -y - FH)
        floor_block(ctx, RX, y, FW, FH, True); ctx.restore()
    ctx.restore()

    # --- left building ---
    if t < COLLAPSE:
        for i, t0 in enumerate(left_t):
            p = ease_out((t - t0) / 0.18)
            if p <= 0: continue
            y = GROUND - 6 - (i + 1) * FH
            wob = 0
            if t > QUAKE: wob = math.sin(t * 30 + i) * 6 * (i + 1) / NL * clamp((t - QUAKE) / 0.5)
            ctx.save(); ctx.translate(LX + FW / 2, y + FH); ctx.scale(1, p); ctx.translate(-LX - FW / 2, -y - FH)
            floor_block(ctx, LX + lj[i] + wob, y, FW, FH, False, crack=clamp((t - QUAKE) / 0.6))
            ctx.restore()
    else:
        for i, r in enumerate(rubble):
            y0 = GROUND - 6 - (i + 1) * FH
            u = (t - COLLAPSE - r["delay"]) / 0.9
            k = ease_in(u)
            x = LX + lj[i] + (r["x"] - LX - lj[i]) * clamp(u)
            y = y0 + (r["rest"] - y0) * k
            floor_block(ctx, x, y, FW * 0.85, FH, False, ang=r["ang"] * clamp(u), crack=1)
        # dust
        for (dxp, dl, rad) in dust:
            u = (t - COLLAPSE - 0.6) / 2.5
            if 0 < u < 1:
                ctx.set_source_rgba(0.55, 0.47, 0.38, 0.45 * (1 - u))
                ctx.arc(dxp, GROUND - 40 - u * 140 * dl, rad * (0.5 + u), 0, 6.3); ctx.fill()

    # --- stickmen ---
    rx_man = RX + FW + 75
    if t < DIG1:
        stickman(ctx, rx_man, GROUND - 6, "dig", t)
    elif t < 15:
        stickman(ctx, rx_man, GROUND - 6, "stand")
    roof_r = GROUND - 6 - NR * FH
    if t >= 15:
        stickman(ctx, RX + FW / 2, roof_r, "stand", s=0.9)
    lx_man = LX + FW + 70
    top_l = GROUND - 6 - NL * FH
    if t < left_t[-1] + 0.4:
        stickman(ctx, lx_man, GROUND - 6, "stand")
    elif t < COLLAPSE:
        stickman(ctx, LX + FW / 2 + lj[-1], top_l, "cheer" if t < QUAKE else "stand", t, s=0.9)
    elif t < COLLAPSE + 1.0:
        u = (t - COLLAPSE) / 1.0
        stickman(ctx, LX + FW / 2 + 40 * u, top_l + (GROUND - 60 - top_l) * ease_in(u), "stand", s=0.9)
    else:
        stickman(ctx, LX + FW / 2 + 40, GROUND - 60, "sit", s=0.9)

    ctx.translate(-dx, -dy)
    # --- titles ---
    a = clamp((t - 0.2) / 0.4)
    text(ctx, [("FAST", RED)], LX + FW / 2, 300, 150, alpha=a)
    text(ctx, [("DEEP", (1, 1, 1))], RX + FW / 2, 300, 150, alpha=a)
    # --- captions ---
    W1 = (1, 1, 1)
    caps = [
        (0.3, 4.6, [("Why is he digging a ", W1), ("hole", RED), ("?", W1)]),
        (4.6, 7.6, [("The other one built ", W1), ("FAST", RED), (".", W1)]),
        (7.6, 10.8, [("Everyone laughed at the slow one.", W1)]),
        (10.8, 14.2, [("Then the earthquake came.", W1)]),
    ]
    for a0, a1, segs in caps:
        al = fade(t, a0, a1)
        if al > 0: text(ctx, segs, W / 2, 1790, 64 if len("".join(s for s, _ in segs)) > 22 else 78, "Inter", al)
    if t > 14.4:
        text(ctx, [("Speed impresses.", W1)], W / 2, 1720, 96, alpha=clamp((t - 14.4) / 0.3))
    if t > 15.8:
        text(ctx, [("Foundations ", RED), ("survive.", RED)], W / 2, 1840, 96, alpha=clamp((t - 15.8) / 0.3))
    # final fade
    if t > DUR - 0.5:
        ctx.set_source_rgba(0, 0, 0, clamp((t - (DUR - 0.5)) / 0.5)); ctx.paint()
    return s

if __name__ == "__main__":
    if sys.argv[1] == "test":
        for tt in map(float, sys.argv[2:]):
            frame(tt).write_to_png(f"/tmp/fd_{tt}.png")
    else:
        out = sys.argv[2]
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
                              "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast",
                              "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
        for f in range(int(DUR * FPS)):
            s = frame(f / FPS); s.flush()
            p.stdin.write(bytes(s.get_data()))
        p.stdin.close(); sys.exit(p.wait())
