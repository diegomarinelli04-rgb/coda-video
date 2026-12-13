import math, sys, subprocess, random
import cairocffi as cairo
W, H, FPS, DUR = 1080, 1920, 30, 21.0
GY = 1080            # ground line
random.seed(3)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(x): x = clamp(x); return 1 - (1 - x) ** 3
def back(x): x = clamp(x); c = 2.4; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def hexc(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))

# ---- voice timing (from ElevenLabs word timestamps) ----
WORDS = [(0.206, "CHE"), (0.32, "CAZZO"), (0.72, "CI FAI"), (1.12, "SEDUTO"), (1.52, "SU QUELLA"), (1.88, "SEDIA?!"),
         (2.64, "ALZATI!"), (3.6, "ALZATI,"), (4.13, "HO DETTO!"), (5.02, "METTI GIÙ"), (5.52, "QUEL"), (5.68, "TELEFONO."),
         (6.53, "METTITI"), (6.92, "LE SCARPE."), (7.84, "ESCI."), (8.6, "CAMMINA!"), (9.28, "DIECIMILA"), (10.0, "PASSI."),
         (10.6, "NON"), (10.76, "MILLE."), (11.32, "DIECIMILA!"), (12.52, "CORRI!"), (13.04, "SUDA!"), (13.88, "ALLENATI!"),
         (14.56, "MUOVITI!")]
HOT = {"CAZZO", "SEDIA?!", "ALZATI,", "TELEFONO.", "ESCI.", "DIECIMILA!", "CORRI!", "SUDA!", "MUOVITI!"}
SHAKE = [0.32, 3.6, 5.68, 7.84, 11.32, 12.52, 14.56]
# ---- colour per beat: bold flat poster colours ----
BEATS = [(0, "#FF6B1A"), (2.6, "#2546F0"), (5.0, "#FF2E88"), (6.5, "#16C784"), (8.4, "#FFC81E"), (12.3, "#F03C2E"), (15.35, "#0B0B12")]
def bgcol(t):
    c = BEATS[0][1]
    for t0, h in BEATS:
        if t >= t0: c = h
    return hexc(c)

# ---- stick figure from joint angles (0 = straight down, + = forward) ----
def stick(ctx, x, y, s, P, col=(0.05, 0.05, 0.07), lw=20, prop=None):
    T, TH, SH, UA, FA, HR = 82, 48, 48, 42, 40, 30
    r = math.radians
    hip = (x, y - P.get("hip_h", TH + SH))
    sh = (hip[0] + math.sin(r(P.get("lean", 0))) * T, hip[1] - math.cos(r(P.get("lean", 0))) * T)
    hd = P.get("head", 0)
    head = (sh[0] + math.sin(r(P.get("lean", 0) + hd)) * (HR + 10), sh[1] - math.cos(r(P.get("lean", 0) + hd)) * (HR + 10))
    def limb(o, a1, a2, l1, l2):
        k = (o[0] + math.sin(r(a1)) * l1, o[1] + math.cos(r(a1)) * l1)
        e = (k[0] + math.sin(r(a2)) * l2, k[1] + math.cos(r(a2)) * l2)
        return k, e
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.translate(-x, -y)
    ctx.set_source_rgb(*col); ctx.set_line_width(lw); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ends = {}
    for name, (a1, a2) in (("l1", P["l1"]), ("l2", P["l2"])):
        k, e = limb(hip, a1, a2, TH, SH); ctx.move_to(*hip); ctx.line_to(*k); ctx.line_to(*e); ctx.stroke(); ends[name] = e
    for name, (a1, a2) in (("a1", P["a1"]), ("a2", P["a2"])):
        k, e = limb(sh, a1, a2, UA, FA); ctx.move_to(*sh); ctx.line_to(*k); ctx.line_to(*e); ctx.stroke(); ends[name] = e
    ctx.move_to(*hip); ctx.line_to(*sh); ctx.stroke()
    ctx.arc(*head, HR, 0, 6.3); ctx.fill()
    if P.get("shoes"):
        ctx.set_source_rgb(1, 0.15, 0.2)
        for k in ("l1", "l2"): ctx.rectangle(ends[k][0] - 10, ends[k][1] - 10, 34, 16); ctx.fill()
    ctx.restore()
    return ends, head

def pose(kind, ph=0.0):
    if kind == "sit":
        return dict(hip_h=62, lean=-18, head=22, l1=(88, 5), l2=(82, 0), a1=(35, 150), a2=(10, 60))
    if kind == "stand":
        return dict(lean=0, l1=(6, 0), l2=(-6, 0), a1=(12, 6), a2=(-12, -6))
    if kind == "shout":  # just jumped up, arms wide
        return dict(lean=-5, l1=(12, 0), l2=(-12, 0), a1=(60, 120), a2=(-60, -120))
    if kind == "walk":
        a = 26 * math.sin(ph)
        return dict(lean=4, l1=(a, a - 12 * max(0, -math.sin(ph))), l2=(-a, -a - 12 * max(0, math.sin(ph))), a1=(-a, -a + 15), a2=(a, a + 15))
    if kind == "run":
        a = 48 * math.sin(ph)
        return dict(hip_h=90, lean=16, l1=(a, a - 55 * max(0, -math.sin(ph))), l2=(-a, -a - 55 * max(0, math.sin(ph))),
                    a1=(-a * 1.1, -a + 90), a2=(a * 1.1, a + 90))
    if kind == "lift":
        u = 0.5 + 0.5 * math.sin(ph)
        return dict(lean=0, l1=(14, 0), l2=(-14, 0), a1=(150 + 25 * u, 180), a2=(-150 - 25 * u, -180))
    if kind == "tall":
        return dict(lean=0, l1=(8, 0), l2=(-8, 0), a1=(25, 12), a2=(-25, -12))

def word_at(t):
    cur = None
    for i, (t0, w) in enumerate(WORDS):
        if t >= t0: cur = (i, t0, w)
    return cur

def big_word(ctx, w, t0, t, col_fill, col_stroke):
    sc = max(0.02, back((t - t0) / 0.14))
    ctx.save(); ctx.translate(W / 2, 1360); ctx.scale(sc, sc)
    ctx.select_font_face("Anton"); size = 190 if len(w) <= 9 else 150
    ctx.set_font_size(size); e = ctx.text_extents(w)
    if e[4] > 920: size *= 920 / e[4]; ctx.set_font_size(size); e = ctx.text_extents(w)
    ctx.move_to(-e[4] / 2 - e[0], size * 0.36); ctx.text_path(w)
    ctx.set_source_rgb(*col_stroke); ctx.set_line_width(22); ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.stroke_preserve()
    ctx.set_source_rgb(*col_fill); ctx.fill()
    ctx.restore()

def line_text(ctx, s, y, size, fill, alpha):
    ctx.select_font_face("Anton"); ctx.set_font_size(size); e = ctx.text_extents(s)
    ctx.move_to(W / 2 - e[4] / 2 - e[0], y); ctx.text_path(s)
    ctx.set_source_rgba(0, 0, 0, alpha); ctx.set_line_width(16); ctx.stroke_preserve()
    ctx.set_source_rgba(*fill, alpha); ctx.fill()

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    sk = 0
    for t0 in SHAKE: sk += 22 * math.exp(-((t - t0) / 0.09) ** 2) if t >= t0 else 0
    dx, dy = sk * math.sin(t * 90), sk * math.cos(t * 70)
    ctx.translate(dx, dy)
    bg = bgcol(t)
    if t < 16.0:
        ctx.set_source_rgb(*bg); ctx.paint()
        # halftone rays for punch
        ctx.save(); ctx.translate(W / 2, 760)
        for k in range(18):
            ctx.rotate(math.pi / 9 + t * 0.05)
            ctx.move_to(0, 0); ctx.line_to(1800, -160); ctx.line_to(1800, 160); ctx.close_path()
            ctx.set_source_rgba(1, 1, 1, 0.06 if k % 2 else 0.0); ctx.fill()
        ctx.restore()
        dark = tuple(c * 0.55 for c in bg)
        walking = t >= 8.4
        scroll = (t - 8.4) * (380 if t < 12.3 else 900) if walking else 0
        if walking:  # flat city scrolling behind
            for i in range(14):
                bx = ((i * 190 - scroll * 0.4) % 2660) - 300
                h = 220 + (i * 97) % 330
                ctx.set_source_rgb(*tuple(c * 0.75 for c in bg)); ctx.rectangle(bx, GY - h, 150, h); ctx.fill()
        ctx.set_source_rgb(*dark); ctx.rectangle(-50, GY, W + 100, H - GY + 50); ctx.fill()
        if walking:
            for i in range(8):
                x = ((i * 220 - scroll) % 1760) - 200
                ctx.set_source_rgba(1, 1, 1, 0.5); ctx.rectangle(x, GY + 60, 110, 14); ctx.fill()
        # ---- the guy ----
        if t < 2.6:
            ctx.set_source_rgb(0.1, 0.06, 0.04)  # armchair
            ctx.rectangle(300, GY - 112, 330, 112); ctx.fill(); ctx.rectangle(250, GY - 330, 80, 330); ctx.fill()
            ends, head = stick(ctx, 400, GY, 1.8, pose("sit"))
            g = cairo.RadialGradient(ends["a1"][0], ends["a1"][1], 5, ends["a1"][0], ends["a1"][1], 120)
            g.add_color_stop_rgba(0, 0.6, 0.85, 1, 0.8); g.add_color_stop_rgba(1, 0.6, 0.85, 1, 0); ctx.set_source(g); ctx.paint()
            ctx.set_source_rgb(0.1, 0.1, 0.12); ctx.rectangle(ends["a1"][0] - 14, ends["a1"][1] - 30, 28, 46); ctx.fill()
        elif t < 8.4:
            k = "shout" if t < 5.0 else "stand"
            shoes = t > 6.9
            stick(ctx, 540, GY, 1.6, dict(pose(k), shoes=shoes))
            if 5.0 <= t < 7.0:  # phone falls and cracks
                u = clamp((t - 5.6) / 0.35)
                px, py = 610, 840 + (GY - 30 - 840) * u * u
                ctx.set_source_rgb(0.1, 0.1, 0.12); ctx.save(); ctx.translate(px, py); ctx.rotate(u * 2.5)
                ctx.rectangle(-16, -26, 32, 52); ctx.fill()
                if u >= 1:
                    ctx.set_source_rgb(1, 1, 1); ctx.set_line_width(3)
                    ctx.move_to(-10, -20); ctx.line_to(4, 0); ctx.line_to(-6, 18); ctx.move_to(4, 0); ctx.line_to(12, -8); ctx.stroke()
                ctx.restore()
            if t >= 7.6:  # door
                ctx.set_source_rgb(0.08, 0.06, 0.05); ctx.rectangle(800, GY - 380, 200, 380); ctx.fill()
                ctx.set_source_rgb(1, 0.95, 0.75); ctx.rectangle(820, GY - 360, 160 * clamp((t - 7.8) / 0.2), 360); ctx.fill()
        else:
            if t < 12.3: k, sp = "walk", 9
            elif 13.85 <= t < 14.5: k, sp = "lift", 10
            else: k, sp = "run", 16
            ends, head = stick(ctx, 520, GY, 1.6, dict(pose(k, t * sp), shoes=True))
            if k == "lift":
                ctx.set_source_rgb(0.05, 0.05, 0.07); ctx.set_line_width(12)
                bx0, by0 = ends["a2"]; bx1, by1 = ends["a1"]
                ctx.move_to(bx0 - 80, (by0 + by1) / 2); ctx.line_to(bx1 + 80, (by0 + by1) / 2); ctx.stroke()
                for xx in (bx0 - 80, bx1 + 80): ctx.rectangle(xx - 14, (by0 + by1) / 2 - 45, 28, 90); ctx.fill()
            if 13.0 <= t < 15.3:  # sweat
                for i in range(6):
                    u = ((t - 13.0) * 1.8 + i / 6) % 1
                    ctx.set_source_rgba(0.7, 0.9, 1, 1 - u)
                    ctx.arc(head[0] - 30 - 120 * u + i * 8, head[1] - 40 + 160 * u * u - i * 6, 9, 0, 6.3); ctx.fill()
        # step counter
        if 8.6 <= t < 15.35:
            n = int(10000 * clamp((t - 8.6) / (11.32 - 8.6)) ** 1.6)
            line_text(ctx, "PASSI", 230, 70, (1, 1, 1), 1)
            line_text(ctx, f"{n:,}".replace(",", "."), 370, 150, (1, 1, 1) if n < 10000 else (1, 0.95, 0.2), 1)
        cw = word_at(t)
        if cw and t < 15.35:
            i, t0, w = cw
            hot = w in HOT
            if bg == hexc("#FFC81E"): big_word(ctx, w, t0, t, (0.05, 0.05, 0.07) if not hot else (1, 1, 1), (0.05, 0.05, 0.07) if hot else (1, 1, 1))
            else: big_word(ctx, w, t0, t, (1, 0.93, 0.2) if hot else (1, 1, 1), (0.05, 0.05, 0.07))
    else:
        # ---- one year later: sunrise ----
        u = clamp((t - 16.0) / 1.5)
        g = cairo.LinearGradient(0, 0, 0, GY)
        g.add_color_stop_rgb(0, 0.12, 0.10, 0.35); g.add_color_stop_rgb(0.6, 0.85, 0.35, 0.45); g.add_color_stop_rgb(1, 1, 0.72, 0.35)
        ctx.set_source(g); ctx.paint()
        sy = 900 - 220 * eo(u)
        sg = cairo.RadialGradient(540, sy, 40, 540, sy, 520); sg.add_color_stop_rgba(0, 1, 0.95, 0.7, 0.9); sg.add_color_stop_rgba(1, 1, 0.8, 0.5, 0)
        ctx.set_source(sg); ctx.paint(); ctx.set_source_rgb(1, 0.97, 0.85); ctx.arc(540, sy, 150, 0, 6.3); ctx.fill()
        ctx.set_source_rgb(0.12, 0.06, 0.12)  # hill
        ctx.move_to(-50, GY + 60); ctx.curve_to(250, GY - 120, 830, GY - 120, 1130, GY + 60); ctx.line_to(1130, H); ctx.line_to(-50, H); ctx.close_path(); ctx.fill()
        stick(ctx, 540, GY - 75, 1.9, pose("tall"), col=(0.06, 0.03, 0.08))
        if t > 16.3: line_text(ctx, "TRA UN ANNO…", 1330, 110, (1, 1, 1), clamp((t - 16.3) / 0.3))
        if t > 17.4: line_text(ctx, "RINGRAZIERAI", 1470, 140, (1, 0.9, 0.3), clamp((t - 17.4) / 0.3))
        if t > 18.0: line_text(ctx, "TE STESSO.", 1620, 140, (1, 0.9, 0.3), clamp((t - 18.0) / 0.3))
        ctx.set_source_rgba(0, 0, 0, clamp(1 - (t - 15.9) / 0.4)); ctx.paint()
        if t > DUR - 0.5: ctx.set_source_rgba(0, 0, 0, clamp((t - DUR + 0.5) / 0.5)); ctx.paint()
    return s

if __name__ == "__main__":
    if sys.argv[1] == "test":
        for tt in map(float, sys.argv[2:]): frame(tt).write_to_png(f"/tmp/az_{tt}.png")
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
        for f in range(int(DUR * FPS)):
            sf = frame(f / FPS); sf.flush(); p.stdin.write(bytes(sf.get_data()))
        p.stdin.close(); sys.exit(p.wait())
