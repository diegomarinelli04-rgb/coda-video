import math, sys, subprocess, random
sys.path.insert(0, "/home/claude/alzati")
import cairocffi as cairo
from video import stick, clamp, eo, back

W, H, FPS, DUR = 1080, 1920, 30, 23.0
CREAM = (0.96, 0.91, 0.83); GOLD = (1.0, 0.80, 0.42); SOFT = (0.80, 0.82, 0.95)
random.seed(5)

LINES = [  # (start, end, segments) — times from the ElevenLabs word timestamps
    (0.08, 2.2, [("Nel gruppo sei quello ", CREAM), ("forte", GOLD), (".", CREAM)]),
    (2.30, 3.6, [("Quello che ", CREAM), ("ascolta", GOLD), (".", CREAM)]),
    (3.68, 5.0, [("Quello che ", CREAM), ("risolve", GOLD), (".", CREAM)]),
    (5.04, 7.8, [("Quello che dice:", CREAM)], ),
    (7.92, 10.6, [("Rispondi a tutti,", CREAM)]),
    (10.77, 12.75, [("Ma quando sei tu", CREAM)]),
    (12.8, 14.7, [("il telefono resta ", CREAM), ("muto", GOLD), (".", CREAM)]),
    (15.81, 17.45, [("Se sei tu quello forte…", CREAM)]),
]
SUB = {3: [("«tranquillo, ci sono io»", GOLD)], 4: [("anche alle ", CREAM), ("2 di notte", GOLD), (".", CREAM)],
       5: [("a stare male…", CREAM)]}

def txt(ctx, segs, y, size, alpha, font="Inter"):
    ctx.select_font_face(font, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    ws = [ctx.text_extents(s)[4] for s, _ in segs]; x = W / 2 - sum(ws) / 2
    for (s, c), w in zip(segs, ws):
        ctx.set_source_rgba(0, 0, 0, 0.55 * alpha); ctx.move_to(x + 3, y + 4); ctx.show_text(s)
        ctx.set_source_rgba(*c, alpha); ctx.move_to(x, y); ctx.show_text(s); x += w

def bubble(ctx, x, y, s, label, alpha, size=40):
    s = max(s, 0.02)
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s)
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(size)
    w = ctx.text_extents(label)[4] + 56; h = size + 40
    ctx.new_path(); r = h / 2
    ctx.arc(-w / 2 + r, 0, r, math.pi / 2, 3 * math.pi / 2); ctx.arc(w / 2 - r, 0, r, -math.pi / 2, math.pi / 2); ctx.close_path()
    ctx.set_source_rgba(*CREAM, alpha); ctx.fill()
    ctx.move_to(-14, h / 2 - 2); ctx.line_to(0, h / 2 + 26); ctx.line_to(14, h / 2 - 2); ctx.close_path(); ctx.fill()
    ctx.set_source_rgba(0.12, 0.12, 0.22, alpha); ctx.move_to(-ctx.text_extents(label)[4] / 2, size * 0.36); ctx.show_text(label)
    ctx.restore()

def notif(ctx, x, y, title, body, alpha, warm=False):
    w, h = 560, 120
    ctx.save(); ctx.translate(x, y)
    ctx.new_path(); r = 28
    ctx.arc(-w / 2 + r, -h / 2 + r, r, math.pi, 1.5 * math.pi); ctx.arc(w / 2 - r, -h / 2 + r, r, 1.5 * math.pi, 2 * math.pi)
    ctx.arc(w / 2 - r, h / 2 - r, r, 0, .5 * math.pi); ctx.arc(-w / 2 + r, h / 2 - r, r, .5 * math.pi, math.pi); ctx.close_path()
    ctx.set_source_rgba(*((1, 0.93, 0.80) if warm else (0.93, 0.94, 0.98)), 0.95 * alpha); ctx.fill()
    ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_source_rgba(0.1, 0.1, 0.18, alpha); ctx.set_font_size(30); ctx.move_to(-w / 2 + 30, -12); ctx.show_text(title)
    ctx.set_source_rgba(0.25, 0.25, 0.35, alpha); ctx.set_font_size(32); ctx.move_to(-w / 2 + 30, 32); ctx.show_text(body)
    ctx.restore()

# ---- static backgrounds ----
def mk_bench():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.07, 0.08, 0.20); g.add_color_stop_rgb(1, 0.16, 0.13, 0.30)
    c.set_source(g); c.paint()
    for _ in range(140):
        c.set_source_rgba(1, 1, 1, random.random() * 0.6); c.arc(random.random() * W, random.random() * 700, random.random() * 2 + .4, 0, 6.3); c.fill()
    c.set_source_rgb(0.10, 0.10, 0.22); c.rectangle(0, 1050, W, H); c.fill()
    lg = cairo.RadialGradient(100, 500, 20, 300, 900, 800); lg.add_color_stop_rgba(0, 1, 0.82, 0.5, 0.35); lg.add_color_stop_rgba(1, 1, 0.82, 0.5, 0)
    c.set_source(lg); c.paint()
    c.set_source_rgb(0.05, 0.05, 0.10); c.rectangle(72, 440, 16, 610); c.fill()
    c.set_source_rgb(1, 0.9, 0.7); c.arc(80, 440, 18, 0, 6.3); c.fill()
    c.set_source_rgb(0.30, 0.20, 0.16); c.rectangle(150, 985, 780, 22); c.fill()  # bench seat
    for x in (190, 870): c.rectangle(x, 1007, 20, 43); c.fill()
    c.rectangle(150, 900, 780, 16); c.fill()
    return s
def mk_room():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    c.set_source_rgb(0.10, 0.11, 0.24); c.paint()
    c.set_source_rgb(0.05, 0.06, 0.14); c.rectangle(620, 330, 330, 420); c.fill()     # window
    c.set_source_rgb(0.12, 0.16, 0.32); c.rectangle(635, 345, 300, 390); c.fill()
    c.set_source_rgb(0.05, 0.06, 0.14); c.rectangle(778, 330, 14, 420); c.fill()
    c.set_source_rgb(0.07, 0.07, 0.15); c.rectangle(0, 1100, W, H); c.fill()          # floor
    c.set_source_rgb(0.28, 0.22, 0.30); c.rectangle(110, 930, 720, 110); c.fill()     # bed
    c.set_source_rgb(0.20, 0.15, 0.22); c.rectangle(110, 1040, 720, 60); c.fill()
    c.set_source_rgb(0.85, 0.85, 0.92); c.rectangle(130, 895, 150, 50); c.fill()      # pillow
    c.set_source_rgb(0.18, 0.13, 0.12); c.rectangle(870, 990, 130, 110); c.fill()     # nightstand
    return s
BENCH, ROOM = mk_bench(), mk_room()
RAIN = [(random.uniform(635, 935), random.uniform(0, 1)) for _ in range(60)]

def pose_sit(head=10, a1=(20, 30), a2=(-10, 20)):
    return dict(hip_h=95, lean=-4, head=head, l1=(80, 0), l2=(75, 5), a1=a1, a2=a2)

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    if t < 7.85:
        ctx.set_source_surface(BENCH); ctx.paint()
        # friends on the bench; protagonist in the middle with a warm outline
        for x, h in ((260, 5), (410, -10), (720, 8)):
            stick(ctx, x, 1080, 1.15, pose_sit(head=h), col=(0.62, 0.64, 0.80), lw=16)
        arm = (40, 100) if 3.68 <= t < 5.0 else (20, 30)
        stick(ctx, 565, 1080, 1.2, pose_sit(head=-8 if t > 2.3 else 6, a2=(-80, -100) if 3.68 <= t < 5.0 else (-10, 20)),
              col=GOLD, lw=24)
        stick(ctx, 565, 1080, 1.2, pose_sit(head=-8 if t > 2.3 else 6, a2=(-80, -100) if 3.68 <= t < 5.0 else (-10, 20)),
              col=CREAM, lw=16)
        if 2.3 <= t < 3.7:
            bubble(ctx, 410, 700, back((t - 2.3) / 0.2), "…", 1)
        if 5.0 <= t < 7.8:
            bubble(ctx, 600, 690, back((t - 5.9) / 0.2) if t > 5.9 else 0.01, "Tranquillo, ci sono io.", clamp((7.8 - t) / 0.2), 38)
    else:
        ctx.set_source_surface(ROOM); ctx.paint()
        for x, ph in RAIN:  # rain on the window, heavier when he's alone
            heavy = 2 if t > 10.7 else 1
            y = 345 + ((ph + t * 1.6 * heavy) % 1) * 390
            ctx.set_source_rgba(0.7, 0.8, 1, 0.35); ctx.set_line_width(2); ctx.move_to(x, y); ctx.line_to(x - 4, y + 22); ctx.stroke()
        # clock on the nightstand
        ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(40)
        ctx.set_source_rgb(1, 0.35, 0.3); ctx.move_to(880, 980); ctx.show_text("02:00")
        warm = clamp((t - 15.0) / 1.2)
        if t < 10.7:  # lying on the bed, phone above his face
            ctx.save(); ctx.translate(460, 950); ctx.rotate(-math.pi / 2)
            ends, _ = stick(ctx, 0, 0, 1.15, dict(lean=0, l1=(4, 0), l2=(-4, 0), a1=(95, 80), a2=(85, 75)), col=CREAM, lw=16)
            ctx.restore()
            hx, hy = ends["a1"]; PX, PY = 460 + 1.15 * hy, 950 - 1.15 * hx
            g = cairo.RadialGradient(PX, PY - 30, 5, PX, PY - 30, 260); g.add_color_stop_rgba(0, 0.6, 0.8, 1, 0.5); g.add_color_stop_rgba(1, 0.6, 0.8, 1, 0)
            ctx.set_source(g); ctx.paint()
            ctx.set_source_rgb(0.08, 0.08, 0.1); ctx.rectangle(PX - 27, PY - 40, 54, 32); ctx.fill()
            for i, (tt, name, body) in enumerate(((8.0, "Marco", "ci sei? ho bisogno di parlare"), (8.7, "Giulia", "puoi chiamarmi?"), (9.4, "Ale", "sveglio? è un casino"))):
                if t > tt: notif(ctx, 540, 300 + i * 140, name, body, clamp((t - tt) / 0.2) * clamp((10.7 - t) / 0.2))
        else:  # sitting alone on the edge of the bed
            lift = clamp((t - 15.6) / 0.8)
            p = dict(hip_h=95, lean=18 - 18 * lift, head=45 - 50 * lift, l1=(80, 0), l2=(75, 5), a1=(35, 70), a2=(25, 65))
            stick(ctx, 560, 1100, 1.2, p, col=CREAM, lw=16)
            # phone on the bed
            px, py = 300, 918
            if t > 15.0:
                buzz = math.sin(t * 60) * 4 * clamp(1 - (t - 15.0) / 0.8)
                g = cairo.RadialGradient(px, py, 5, px, py, 420); g.add_color_stop_rgba(0, *GOLD, 0.55 * warm); g.add_color_stop_rgba(1, *GOLD, 0)
                ctx.set_source(g); ctx.paint()
                px += buzz
            ctx.set_source_rgb(0.06, 0.06, 0.08); ctx.rectangle(px - 34, py - 12, 68, 24); ctx.fill()
            if t > 15.0:
                ctx.set_source_rgba(*GOLD, warm); ctx.rectangle(px - 30, py - 9, 60, 18); ctx.fill()
                notif(ctx, 540, 520, "Marco", "Ehi… e tu come stai? ❤", clamp((t - 15.2) / 0.3), warm=True)
            elif t > 12.8:
                txt(ctx, [("Nessuna notifica", (0.6, 0.62, 0.75))], 600, 44, clamp((t - 12.9) / 0.3) * clamp((14.9 - t) / 0.2))
    # ---- spoken lines, centred ----
    for i, (a, b, segs) in enumerate(LINES):
        al = clamp((t - a) / 0.2) * clamp((b - t) / 0.2)
        if al <= 0: continue
        if i in SUB:
            txt(ctx, segs, 1300, 62, al); txt(ctx, SUB[i], 1390, 62, al)
        else:
            txt(ctx, segs, 1340, 62, al)
    if t > 17.5:
        al = clamp((t - 17.5) / 0.4)
        txt(ctx, [("Anche tu meriti", CREAM)], 1300, 72, al)
        txt(ctx, [("qualcuno che ci sia.", GOLD)], 1400, 72, al)
    if t > DUR - 0.6: ctx.set_source_rgba(0, 0, 0, clamp((t - DUR + 0.6) / 0.6)); ctx.paint()
    return s

if __name__ == "__main__":
    if sys.argv[1] == "test":
        for tt in map(float, sys.argv[2:]): frame(tt).write_to_png(f"/tmp/fo_{tt}.png")
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
        for f in range(int(DUR * FPS)):
            sf = frame(f / FPS); sf.flush(); p.stdin.write(bytes(sf.get_data()))
        p.stdin.close(); sys.exit(p.wait())
