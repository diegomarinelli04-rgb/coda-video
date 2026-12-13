import sys
exec(open("/home/claude/forte/video.py").read().split("def frame")[0])   # helpers, backgrounds, palette
DUR = 30.0
CLIMAX = 20.6

LINES2 = [
    (0.08, 2.0, [("Nel gruppo sei quello ", CREAM), ("forte", GOLD), (".", CREAM)], None),
    (2.14, 3.4, [("Quello che ", CREAM), ("ascolta", GOLD), (".", CREAM)], None),
    (3.52, 4.9, [("Quello che ", CREAM), ("risolve", GOLD), (".", CREAM)], None),
    (4.96, 7.7, [("Quello che dice:", CREAM)], [("«tranquillo, ci sono io»", GOLD)]),
    (7.82, 10.45, [("Rispondi a tutti,", CREAM)], [("anche alle ", CREAM), ("2 di notte", GOLD), (".", CREAM)]),
    (10.6, 14.05, [("Ma quando sei tu a stare male…", CREAM)], [("nessuno", GOLD), (" se ne accorge.", CREAM)]),
    (14.2, 15.3, [("Perché tu ", CREAM), ("sorridi", GOLD), (".", CREAM)], None),
    (15.36, 16.35, [("Fai una battuta.", CREAM)], None),
    (16.4, 17.95, [("Dici: ", CREAM), ("«tutto a posto»", GOLD), (".", CREAM)], None),
    (18.08, 19.6, [("E loro ci credono.", CREAM)], None),
]

def lerp(a, b, u): return tuple(x + (y - x) * u for x, y in zip(a, b))
BGN = (0.08, 0.08, 0.18)

def friends_scene(ctx, t):
    ctx.set_source_surface(BENCH); ctx.paint()
    fade = clamp((t - 19.3) / 1.0) if t > 14 else 0           # friends disappear in the silence
    laugh = 14.2 < t < 19.3
    for i, (x, h) in enumerate(((260, 5), (410, -10), (720, 8))):
        if fade >= 1: break
        bounce = abs(math.sin(t * 12 + i)) * 10 if (laugh and t > 15.4) else 0
        stick(ctx, x, 1080 - bounce, 1.15, pose_sit(head=h - (20 if bounce else 0)), col=lerp((0.62, 0.64, 0.80), BGN, fade), lw=16)
        if laugh and t > 15.5 and i == 0:
            bubble(ctx, x, 760, 1, "ahahah", clamp((t - 15.5) / 0.2) * clamp((19.2 - t) / 0.2), 32)
    p = pose_sit(head=6 if t < 14 else -6)
    stick(ctx, 565, 1080, 1.2, p, col=lerp(GOLD, BGN, clamp((t - 19.3) / 1.2)), lw=24)
    _, head = stick(ctx, 565, 1080, 1.2, p, col=CREAM, lw=16)
    if 14.3 < t < 20.0:  # the smile he wears for everyone, fading in the silence
        hx, hy = 565 + 1.2 * (head[0] - 565), 1080 + 1.2 * (head[1] - 1080)
        ctx.set_source_rgba(0.1, 0.1, 0.2, clamp((t - 14.3) / 0.3) * clamp((20.0 - t) / 0.8))
        ctx.set_line_width(5); ctx.arc(hx + 6, hy + 4, 16, 0.3, math.pi - 0.3); ctx.stroke()
    if 16.4 < t < 18.0:
        bubble(ctx, 600, 690, back((t - 16.4) / 0.2), "Tutto a posto!", clamp((18.0 - t) / 0.2), 38)
    # lights go down after the friends leave
    ctx.set_source_rgba(0, 0, 0, 0.75 * clamp((t - 19.6) / 1.2)); ctx.paint()

def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(s)
    if t < 7.75:
        ctx.set_source_surface(BENCH); ctx.paint()
        for x, h in ((260, 5), (410, -10), (720, 8)):
            stick(ctx, x, 1080, 1.15, pose_sit(head=h), col=(0.62, 0.64, 0.80), lw=16)
        p = pose_sit(head=-8 if t > 2.1 else 6, a2=(-80, -100) if 3.52 <= t < 4.9 else (-10, 20))
        stick(ctx, 565, 1080, 1.2, p, col=GOLD, lw=24); stick(ctx, 565, 1080, 1.2, p, col=CREAM, lw=16)
        if 2.14 <= t < 3.5: bubble(ctx, 410, 700, back((t - 2.14) / 0.2), "…", 1)
        if 5.85 <= t < 7.7: bubble(ctx, 600, 690, back((t - 5.85) / 0.2), "Tranquillo, ci sono io.", clamp((7.7 - t) / 0.2), 38)
    elif t < 14.15:
        ctx.set_source_surface(ROOM); ctx.paint()
        for x, ph in RAIN:
            heavy = 2 if t > 10.55 else 1
            y = 345 + ((ph + t * 1.6 * heavy) % 1) * 390
            ctx.set_source_rgba(0.7, 0.8, 1, 0.35); ctx.set_line_width(2); ctx.move_to(x, y); ctx.line_to(x - 4, y + 22); ctx.stroke()
        ctx.select_font_face("Inter", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); ctx.set_font_size(40)
        ctx.set_source_rgb(1, 0.35, 0.3); ctx.move_to(880, 980); ctx.show_text("02:00")
        if t < 10.55:
            ctx.save(); ctx.translate(460, 950); ctx.rotate(-math.pi / 2)
            ends, _ = stick(ctx, 0, 0, 1.15, dict(lean=0, l1=(4, 0), l2=(-4, 0), a1=(95, 80), a2=(85, 75)), col=CREAM, lw=16)
            ctx.restore()
            hx, hy = ends["a1"]; PX, PY = 460 + 1.15 * hy, 950 - 1.15 * hx
            g = cairo.RadialGradient(PX, PY - 30, 5, PX, PY - 30, 260); g.add_color_stop_rgba(0, 0.6, 0.8, 1, 0.5); g.add_color_stop_rgba(1, 0.6, 0.8, 1, 0)
            ctx.set_source(g); ctx.paint()
            ctx.set_source_rgb(0.08, 0.08, 0.1); ctx.rectangle(PX - 27, PY - 40, 54, 32); ctx.fill()
            for i, (tt, name, body) in enumerate(((7.9, "Marco", "ci sei? ho bisogno di parlare"), (8.6, "Giulia", "puoi chiamarmi?"), (9.3, "Ale", "sveglio? è un casino"))):
                if t > tt: notif(ctx, 540, 300 + i * 140, name, body, clamp((t - tt) / 0.2) * clamp((10.55 - t) / 0.2))
        else:
            stick(ctx, 560, 1100, 1.2, dict(hip_h=95, lean=18, head=45, l1=(80, 0), l2=(75, 5), a1=(35, 70), a2=(25, 65)), col=CREAM, lw=16)
            ctx.set_source_rgb(0.06, 0.06, 0.08); ctx.rectangle(266, 906, 68, 24); ctx.fill()
            if t > 12.6: txt(ctx, [("Nessuna notifica", (0.6, 0.62, 0.75))], 600, 44, clamp((t - 12.6) / 0.3) * clamp((14.1 - t) / 0.2))
    elif t < CLIMAX:
        friends_scene(ctx, t)
    else:
        # ---- climax: alone in the dark, one light on him ----
        u = clamp((t - CLIMAX) / 8)
        ctx.set_source_rgb(0.02, 0.02, 0.05); ctx.paint()
        ctx.save(); ctx.translate(565, 1000); ctx.scale(1 + 0.25 * u, 1 + 0.25 * u); ctx.translate(-565, -1000)
        g = cairo.RadialGradient(565, 760, 10, 565, 900, 420); g.add_color_stop_rgba(0, 1, 0.9, 0.7, 0.30); g.add_color_stop_rgba(1, 1, 0.9, 0.7, 0)
        ctx.set_source(g); ctx.paint()
        ctx.set_source_rgb(0.22, 0.15, 0.12); ctx.rectangle(400, 985, 330, 22); ctx.fill(); ctx.rectangle(400, 900, 330, 16); ctx.fill()
        stick(ctx, 565, 1080, 1.2, dict(hip_h=95, lean=14, head=40, l1=(80, 0), l2=(75, 5), a1=(35, 70), a2=(25, 65)), col=CREAM, lw=16)
        ctx.restore()
        ctx.set_source_rgba(0, 0, 0, clamp(1 - (t - CLIMAX) / 0.5)); ctx.paint()
        if t > 21.12: txt(ctx, [("Non è che non hai nessuno…", CREAM)], 1280, 64, clamp((t - 21.12) / 0.3))
        if t > 23.02: txt(ctx, [("è che hai insegnato a tutti", CREAM)], 1380, 64, clamp((t - 23.02) / 0.3))
        if t > 24.93:
            a = clamp((t - 24.93) / 0.3)
            txt(ctx, [("che tu non hai bisogno", GOLD)], 1510, 80, a)
            txt(ctx, [("di nessuno.", GOLD)], 1610, 80, a)
    if t < CLIMAX:
        for a, b, l1, l2 in LINES2:
            al = clamp((t - a) / 0.2) * clamp((b - t) / 0.2)
            if al <= 0: continue
            if l2: txt(ctx, l1, 1300, 62, al); txt(ctx, l2, 1390, 62, al)
            else: txt(ctx, l1, 1340, 62, al)
    if t > DUR - 0.8: ctx.set_source_rgba(0, 0, 0, clamp((t - DUR + 0.8) / 0.8)); ctx.paint()
    return s

if __name__ == "__main__":
    if sys.argv[1] == "test":
        for tt in map(float, sys.argv[2:]): frame(tt).write_to_png(f"/tmp/f2_{tt}.png")
    else:
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", sys.argv[2]], stdin=subprocess.PIPE)
        for f in range(int(DUR * FPS)):
            sf = frame(f / FPS); sf.flush(); p.stdin.write(bytes(sf.get_data()))
        p.stdin.close(); sys.exit(p.wait())
