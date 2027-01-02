import sys, os
KIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
sys.path.insert(0, KIT)
from helpers import *
from outro import draw_outro
from encode import ENC
DUR, OUTRO = 42.6, 39.28
R = random.Random(19)
def rgb(h): return hexc(h)[:3]
def fade(t, a, b, d=0.3): return seg(t, a, a + d)*(1 - seg(t, b, b + d))
def mixc(h1, h2, k):
    a, b = rgb(h1), rgb(h2); return '#%02x%02x%02x' % tuple(int(255*lerp(p, q, clamp(k))) for p, q in zip(a, b))
CAR = '#e8394a'; CARD = '#b82334'; METAL = '#c3ccdb'; SKIN = '#ffcfa8'; SWEAT = '#2ec4b6'; PANTS = '#34406e'
ELEC = '#4dd2ff'

# ---------- sfondo: sera d'inverno con la neve
bg = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); b = cairo.Context(bg)
g = cairo.LinearGradient(0, 0, 0, H)
for st, col in ((0, '#060b22'), (0.55, '#0e1a44'), (1, '#1c2b5c')): g.add_color_stop_rgb(st, *rgb(col))
b.set_source(g); b.paint()
for _ in range(7):
    x, y, r = R.uniform(0, W), R.uniform(0, H), R.uniform(160, 320)
    gg = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(R.choice(('#4da3ff', '#7a5cff', '#3fd0ff')))
    gg.add_color_stop_rgba(0, *k, 0.06); gg.add_color_stop_rgba(1, *k, 0)
    b.set_source(gg); b.arc(x, y, r, 0, 2*math.pi); b.fill()
FLAKES = [(R.uniform(0, W), R.uniform(0, H), R.uniform(2, 5), R.uniform(30, 70), R.uniform(0, 6.28)) for _ in range(90)]
def backdrop(c, t):
    for x, y, r, v, ph in FLAKES:
        yy = (y + v*t) % (H + 20) - 10; xx = x + 18*math.sin(t*0.8 + ph)
        c.arc(xx, yy, r, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.22 + 0.1*math.sin(ph)); c.fill()

def glow(c, x, y, r, col, a):
    if a <= 0.01 or r <= 1: return
    g = cairo.RadialGradient(x, y, 0, x, y, r); k = rgb(col)
    g.add_color_stop_rgba(0, *k, 0.8*a); g.add_color_stop_rgba(0.3, *k, 0.3*a); g.add_color_stop_rgba(1, *k, 0)
    c.set_source(g); c.arc(x, y, r, 0, 2*math.pi); c.fill()
def fillstroke(c, col, lw=7, a=1):
    c.set_source_rgba(*hexc(col, a)); c.fill_preserve(); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(lw); c.stroke()
def check(c, x, y, a, s=1.0):
    for cc, w in ((INK, 26), (GREEN, 14)):
        c.set_source_rgba(*hexc(cc, a)); c.set_line_width(w*s); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(x - 36*s, y); c.line_to(x - 10*s, y + 28*s); c.line_to(x + 40*s, y - 30*s); c.stroke()
def xmark(c, x, y, a, s=1.0):
    for cc, w in ((INK, 26), (RED, 14)):
        c.set_source_rgba(*hexc(cc, a)); c.set_line_width(w*s); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(x - 40*s, y - 36*s); c.line_to(x + 40*s, y + 36*s); c.move_to(x + 40*s, y - 36*s); c.line_to(x - 40*s, y + 36*s); c.stroke()
def electron(c, x, y, a=1.0, r=17):
    if a <= 0.01: return
    glow(c, x, y, r*2.6, ELEC, 0.55*a)
    c.arc(x, y, r, 0, 2*math.pi); fillstroke(c, ELEC, 4, a)
    c.set_source_rgba(*hexc(INK, a)); c.set_line_width(r*0.28); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.move_to(x - r*0.45, y); c.line_to(x + r*0.45, y); c.stroke()
def bolt(c, x1, y1, x2, y2, t, a, seed=0, w=1.0):
    if a <= 0.01: return
    rr = random.Random(int(t*30)*7 + seed); n = 7
    pts = [(x1, y1)]
    for i in range(1, n):
        q = i/n; px, py = lerp(x1, x2, q), lerp(y1, y2, q)
        L = math.hypot(x2 - x1, y2 - y1); nx, ny = -(y2 - y1)/L, (x2 - x1)/L; off = rr.uniform(-1, 1)*L*0.16
        pts.append((px + nx*off, py + ny*off))
    pts.append((x2, y2))
    c.save(); c.set_operator(cairo.OPERATOR_ADD)
    glow(c, (x1 + x2)/2, (y1 + y2)/2, 190*w, '#9fe8ff', a)
    for lw, col, al in ((30*w, '#4dd2ff', 0.35), (14*w, '#bff3ff', 0.8), (6*w, '#ffffff', 1.0)):
        c.new_path(); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*hexc(col, al*a)); c.set_line_width(lw); c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.restore()
def zac(c, x, y, t, t0, a=1.0, size=150, rot=-0.1):
    za = a*fade(t, t0, t0 + 1.0, 0.08)
    if za <= 0.01: return
    s = eback(seg(t, t0, t0 + 0.25)); sh = 8*math.sin(t*70)*(1 - seg(t, t0, t0 + 0.5))
    c.save(); c.translate(x + sh, y); c.rotate(rot); c.scale(s, s)
    # stella di fumetto
    c.new_path()
    for i in range(24):
        an = i/24*2*math.pi; rr = (230 if i % 2 == 0 else 150)*size/150
        (c.move_to if i == 0 else c.line_to)(rr*math.cos(an)*1.25, rr*math.sin(an)*0.8)
    c.close_path(); fillstroke(c, YELLOW, 8, za)
    text(c, "ZAC!", 0, 4, size, fill=RED, sw=22, alpha=za)
    c.restore()

# ---------- la mano che indica (punta del dito in (x, y), verso sinistra)
def hand(c, x, y, a=1.0, s=1.0, charged=0.0, t=0.0):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, 250, -95, 700, 200, 40); fillstroke(c, SWEAT, 8, a)                      # manica
    for k in range(5):
        c.move_to(280 + k*18, -95); c.line_to(280 + k*18, 105); c.set_source_rgba(*hexc(INK, 0.25*a)); c.set_line_width(5); c.stroke()
    rrect(c, 95, -80, 190, 170, 60); fillstroke(c, SKIN, 7, a)                          # palmo
    rrect(c, 0, -26, 170, 52, 26); fillstroke(c, SKIN, 7, a)                            # indice
    for yy in (30, 62):                                                                  # altre dita piegate
        rrect(c, 70, yy - 18, 110, 40, 20); fillstroke(c, SKIN, 6, a)
    rrect(c, 120, -104, 130, 44, 22); fillstroke(c, SKIN, 6, a)                          # pollice
    c.arc(22, -4, 9, 0, 2*math.pi); c.set_source_rgba(1, 0.92, 0.88, a); c.fill()        # unghia
    c.restore()
    if charged > 0.01:
        for i in range(6):
            an = i/6*2*math.pi + t*3; d = 30*s
            electron(c, x + 40*s + d*math.cos(an), y + d*math.sin(an)*0.8, a*charged, 13*s)

# ---------- la portiera vista da vicino (scena 1)
def door_close(c, t, a):
    c.save()
    rrect(c, -60, 520, 760, 880, 60); fillstroke(c, CAR, 10, a)
    rrect(c, -20, 560, 680, 330, 40); fillstroke(c, '#1c2f57', 8, a)                    # finestrino
    c.move_to(80, 600); c.line_to(200, 600); c.line_to(60, 860); c.line_to(-20, 860); c.close_path(); c.set_source_rgba(1, 1, 1, 0.13*a); c.fill()
    c.move_to(260, 600); c.line_to(300, 600); c.line_to(160, 860); c.line_to(120, 860); c.close_path(); c.set_source_rgba(1, 1, 1, 0.09*a); c.fill()
    c.move_to(-60, 1120); c.line_to(700, 1120); c.set_source_rgba(*hexc(CARD, a)); c.set_line_width(14); c.stroke()
    rrect(c, 380, 960, 250, 70, 35); fillstroke(c, METAL, 7, a)                           # maniglia
    rrect(c, 400, 972, 210, 18, 9); c.set_source_rgba(1, 1, 1, 0.55*a); c.fill()
    c.restore()

def s_hook(c, t):
    door_close(c, t, 1.0)
    # mano che arriva alla maniglia
    k = eout(seg(t, 0.25, 2.35)); rec = eout(seg(t, 2.45, 2.9))
    fx = lerp(1060, 640, k) + 170*rec; fy = 995 + 60*rec - 20*math.sin(math.pi*seg(t, 2.45, 2.9))
    hand(c, fx, fy, 1.0, 1.0)
    if 2.39 <= t < 2.75:
        bolt(c, fx - 2, fy, 630, 995, t, 1 - seg(t, 2.6, 2.75), 1)
    if 2.39 <= t < 2.6: c.set_source_rgba(1, 1, 1, 0.55*(1 - seg(t, 2.39, 2.6))); c.paint()
    # linee di "scossa" intorno alla mano
    sa = fade(t, 2.45, 3.6, 0.1)
    if sa > 0:
        for i in range(5):
            an = -0.9 + i*0.45; r0, r1 = 120, 175
            c.move_to(fx + 120 + r0*math.cos(an), fy + r0*math.sin(an)); c.line_to(fx + 120 + r1*math.cos(an), fy + r1*math.sin(an))
            c.set_source_rgba(*hexc(YELLOW, sa)); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    zac(c, 700, 720, t, 2.39)

# ---------- il personaggio (di profilo, guarda a destra)
def lerpP(A, B, k): return {n: (lerp(A[n][0], B[n][0], k), lerp(A[n][1], B[n][1], k)) for n in A}
def limb(c, pts, w, col, a):
    for cc, lw in ((INK, w + 12), (col, w)):
        c.new_path(); c.move_to(*pts[0])
        for p in pts[1:]: c.line_to(*p)
        c.set_source_rgba(*hexc(cc, a)); c.set_line_width(lw); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
def person(c, P, a=1.0, glowk=0.0, t=0.0, smile=True, sole_col='#15182a'):
    if a <= 0.01: return
    if glowk > 0.01: glow(c, P['hip'][0], (P['hip'][1] + P['sh'][1])/2, 330, ELEC, 0.5*glowk*a)
    fx, fy = P['foot']
    limb(c, [P['hip'], P['knee'], P['foot']], 62, PANTS, a)
    # scarpa con suola di gomma
    rrect(c, fx - 40, fy - 30, 120, 50, 22); fillstroke(c, '#f4f6ff', 6, a)
    rrect(c, fx - 46, fy + 12, 132, 22, 10); fillstroke(c, sole_col, 5, a)
    limb(c, [P['hip'], P['sh']], 118, SWEAT, a)
    limb(c, [P['sh'], P['elb'], P['hand']], 40, SWEAT, a)
    c.arc(P['hand'][0], P['hand'][1], 27, 0, 2*math.pi); fillstroke(c, SKIN, 6, a)
    hx, hy = P['head']
    c.arc(hx, hy, 66, 0, 2*math.pi); fillstroke(c, SKIN, 7, a)
    c.save(); c.arc(hx, hy, 66, 0, 2*math.pi); c.clip()
    c.arc(hx - 18, hy - 40, 70, 0, 2*math.pi); c.set_source_rgba(*hexc('#3a2a20', a)); c.fill()   # capelli
    c.restore(); c.arc(hx, hy, 66, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
    # berretto invernale
    c.arc(hx - 6, hy - 30, 66, math.pi*1.05, math.pi*1.95); c.close_path(); fillstroke(c, RED, 6, a)
    c.arc(hx - 30, hy - 100, 20, 0, 2*math.pi); fillstroke(c, '#ffffff', 5, a)
    c.arc(hx + 30, hy + 2, 8, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, a)); c.fill()
    if smile:
        c.arc(hx + 30, hy + 24, 18, 0.2, 1.6); c.set_line_width(6); c.stroke()
    else:
        c.arc(hx + 30, hy + 38, 13, 0, 2*math.pi); c.set_source_rgba(*hexc(INK, a)); c.fill()
def body_pts(P, n=18, seed=5):
    """punti sul corpo (busto e gambe) che seguono la posa"""
    rr = random.Random(seed); out = []
    segs = [(P['hip'], P['sh'], 38), (P['hip'], P['knee'], 18), (P['knee'], P['foot'], 14)]
    for i in range(n):
        A, B, spread = segs[0] if i % 3 != 2 else segs[1 + (i//3) % 2]
        q = rr.uniform(0.12, 0.88); px, py = lerp(A[0], B[0], q), lerp(A[1], B[1], q)
        L = math.hypot(B[0] - A[0], B[1] - A[1]) or 1; nx, ny = -(B[1] - A[1])/L, (B[0] - A[0])/L
        o = rr.uniform(-1, 1)*spread
        out.append((px + nx*o, py + ny*o, rr.uniform(0, 6.28)))
    return out
def volt_meter(c, x, y, v, a, s=1.0, col=YELLOW):
    if a <= 0.01: return
    c.save(); c.translate(x, y); c.scale(s, s)
    rrect(c, -200, -70, 400, 140, 36); fillstroke(c, '#0d1430', 7, a)
    c.move_to(-160, -38); c.line_to(-186, 6); c.line_to(-168, 6); c.line_to(-180, 42); c.line_to(-140, -8); c.line_to(-158, -8); c.line_to(-146, -38); c.close_path()
    c.set_source_rgba(*hexc(col, a)); c.fill()
    s_ = f"{int(round(v/100.0))*100:,}".replace(',', '.') + " V"
    text(c, s_, 30, 2, 64, fill=col, alpha=a)
    c.restore()

# ---------- scena 2: si scivola sul sedile (10.77 - 17.75)
SIT = dict(head=(330, 700), sh=(320, 800), hip=(330, 1040), knee=(520, 1045), foot=(545, 1255), elb=(385, 930), hand=(490, 975))
SIT2 = dict(head=(520, 690), sh=(505, 792), hip=(520, 1040), knee=(705, 1060), foot=(735, 1262), elb=(570, 925), hand=(670, 975))
def seat(c, a, x0=150):
    # schienale
    c.save(); c.translate(x0 + 60, 1085); c.rotate(-0.16)
    rrect(c, -60, -360, 110, 380, 46); fillstroke(c, '#3b4a7a', 8, a)
    rrect(c, -34, -330, 18, 320, 9); c.set_source_rgba(1, 1, 1, 0.08*a); c.fill()
    c.restore()
    rrect(c, x0, 1070, 520, 96, 44); fillstroke(c, '#3b4a7a', 8, a)
    c.set_dash([16, 12]); rrect(c, x0 + 16, 1086, 488, 64, 32); c.set_source_rgba(1, 1, 1, 0.22*a); c.set_line_width(4); c.stroke(); c.set_dash([])
    rrect(c, x0 + 60, 1166, 60, 140, 14); fillstroke(c, '#22283f', 6, a)
    rrect(c, x0 + 400, 1166, 60, 140, 14); fillstroke(c, '#22283f', 6, a)
    c.move_to(0, 1330); c.line_to(W, 1330); c.set_source_rgba(1, 1, 1, 0.12*a); c.set_line_width(6); c.stroke()
ETRANS = [(12.3 + i*0.16, i) for i in range(16)]
def s_seat(c, t):
    a = seg(t, 10.77, 11.05)
    if a < 0.01: return
    seat(c, a)
    k = eio(seg(t, 11.0, 13.4))
    P = lerpP(SIT, SIT2, k)
    # sfregamento: scintille gialle sotto il sedere
    if 11.0 < t < 13.5:
        rr = random.Random(int(t*20))
        for i in range(5):
            x = P['hip'][0] + rr.uniform(-90, 70); y = 1068 + rr.uniform(-6, 6)
            c.move_to(x, y); c.line_to(x + rr.uniform(-30, 30), y - rr.uniform(20, 50))
            c.set_source_rgba(*hexc(YELLOW, 0.8*a)); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        for j in range(3):
            xx = P['hip'][0] - 140 - j*38 + 10*math.sin(t*20 + j)
            c.move_to(xx, 1035 - j*25); c.line_to(xx - 60, 1035 - j*25); c.set_source_rgba(1, 1, 1, 0.45*a); c.set_line_width(7); c.stroke()
    glowk = fade(t, 14.8, 17.6, 0.4)
    person(c, P, a, glowk, t)
    # elettroni che passano dal sedile al corpo
    pts = body_pts(P, 16)
    nin = 0
    for t0, i in ETRANS:
        q = seg(t, t0, t0 + 0.45)
        if q <= 0: continue
        sx, sy = P['hip'][0] - 160 + i*22, 1105
        tx, ty, ph = pts[i]
        if q < 1:
            x = lerp(sx, tx, eio(q)); y = lerp(sy, ty, eio(q)) - 90*math.sin(math.pi*q)
            electron(c, x, y, a)
        else:
            nin += 1
            j = 5*(1 + glowk)
            electron(c, tx + j*math.sin(t*9 + ph), ty + j*math.cos(t*8 + ph), a)
    # cartellini
    pa = fade(t, 11.7, 13.35, 0.2)
    if pa > 0:
        pill(c, "VESTITI", 830, 880, 44, SWEAT, fg=INK, alpha=pa, scale=eback(seg(t, 11.7, 12.0)))
        arrow(c, 760, 920, P['hip'][0] + 60, 980, SWEAT, w=10, alpha=pa, head=26)
        pill(c, "SEDILE", 830, 1240, 44, '#8ea2ff', fg=INK, alpha=pa*seg(t, 12.6, 12.8), scale=eback(seg(t, 12.6, 12.9)))
    ea = fade(t, 13.9, 15.0, 0.2)
    if ea > 0:
        pill(c, "ELETTRONI", 830, 700, 44, ELEC, fg=INK, alpha=ea, scale=eback(seg(t, 13.9, 14.2)))
    va = fade(t, 16.15, 17.6, 0.25)
    if va > 0:
        v = 10000*eout(seg(t, 16.2, 17.2))
        volt_meter(c, 760, 560, v, va, eback(seg(t, 16.15, 16.45)))

# ---------- scena 3: isolato da terra, aria secca (17.75 - 23.55)
STAND = dict(head=(540, 610), sh=(540, 712), hip=(540, 1000), knee=(548, 1140), foot=(548, 1288), elb=(585, 860), hand=(598, 985))
DROPS = [(R.uniform(80, 1000), R.uniform(460, 1300), R.uniform(0, 6.28)) for _ in range(26)]
def s_ground(c, t):
    a = seg(t, 17.75, 18.05)
    if a < 0.01: return
    # goccioline d'acqua nell'aria che spariscono (aria secca)
    dk = seg(t, 19.9, 21.2)
    for i, (x, y, ph) in enumerate(DROPS):
        da = a*(1 - seg(dk, i/40, i/40 + 0.35))*0.75
        if da <= 0.01: continue
        yy = y + 14*math.sin(t*1.5 + ph); s = 1 - 0.5*seg(dk, i/40, i/40 + 0.35)
        c.save(); c.translate(x, yy); c.scale(s, s)
        c.move_to(0, -22); c.curve_to(10, -8, 16, 2, 16, 10); c.arc(0, 10, 16, 0, math.pi); c.curve_to(-16, 2, -10, -8, 0, -22); c.close_path()
        c.set_source_rgba(0.55, 0.8, 1, da); c.fill(); c.restore()
    # terreno
    c.rectangle(0, 1322, W, 80); c.set_source_rgba(1, 1, 1, 0.1*a); c.fill()
    c.move_to(0, 1322); c.line_to(W, 1322); c.set_source_rgba(1, 1, 1, 0.35*a); c.set_line_width(6); c.stroke()
    soleflash = fade(t, 18.25, 19.75, 0.15)
    person(c, STAND, a, 0.6, t, smile=t < 21.6, sole_col=mixc('#15182a', '#ff8a1f', 0.6*soleflash))
    # elettroni intrappolati nel corpo
    pts = body_pts(STAND, 16)
    agit = 1 + 2.5*fade(t, 21.6, 99, 0.4)
    for i, (x, y, ph) in enumerate(pts):
        # alcuni provano a scendere verso terra e rimbalzano sulla suola
        dn = 0
        if i % 4 == 0:
            q = seg(t, 18.3 + (i//4)*0.22, 19.5 + (i//4)*0.22)
            dn = (1248 - y)*math.sin(math.pi*q)
        j = 6*agit
        electron(c, x + j*math.sin(t*(7 + agit*3) + ph) + (STAND['foot'][0] - x)*(dn/max(1, 1248 - y)), y + dn + j*math.cos(t*(6 + agit*3) + ph), a, 15)
    if soleflash > 0:
        for k in range(3):
            xmark(c, 470 + k*80, 1370, soleflash*seg(t, 18.5 + k*0.2, 18.7 + k*0.2), 0.45)
        pill(c, "GOMMA", 830, 1240, 46, '#22283f', fg=WHITE, alpha=soleflash, scale=eback(seg(t, 18.25, 18.55)))
        arrow(c, 760, 1265, 640, 1300, WHITE, w=10, alpha=soleflash, head=26)
    # igrometro: umidità che scende
    ha = fade(t, 19.85, 23.3, 0.25)
    if ha > 0:
        lv = lerp(0.8, 0.18, eio(seg(t, 20.0, 21.2)))
        c.save(); c.translate(870, 700); s = eback(seg(t, 19.85, 20.15)); c.scale(s, s)
        rrect(c, -110, -200, 220, 360, 40); fillstroke(c, '#0d1430', 7, ha)
        c.move_to(0, -170); c.curve_to(22, -140, 40, -118, 40, -96); c.arc(0, -96, 40, 0, math.pi); c.curve_to(-40, -118, -22, -140, 0, -170); c.close_path()
        fillstroke(c, ELEC, 5, ha)
        rrect(c, -60, -30, 120, 160, 20); c.set_source_rgba(1, 1, 1, 0.12*ha); c.fill()
        rrect(c, -60, 130 - 160*lv, 120, 160*lv, 20); c.set_source_rgba(*hexc(mixc(ELEC, ORANGE, seg(t, 20.4, 21.2)), ha)); c.fill()
        rrect(c, -60, -30, 120, 160, 20); c.set_source_rgba(*hexc(INK, ha)); c.set_line_width(6); c.stroke()
        c.restore()
        text(c, "UMIDITÀ", 870, 915, 40, fill=WHITE, sw=10, alpha=ha)

# ---------- scena 4: il dito si avvicina al metallo (23.55 - 29.05)
def s_spark(c, t):
    a = seg(t, 23.55, 23.85)
    if a < 0.01: return
    # bordo di metallo della portiera
    rrect(c, -80, 480, 420, 900, 40); fillstroke(c, CAR, 10, a)
    rrect(c, 250, 480, 110, 900, 30); fillstroke(c, METAL, 8, a)
    lg = cairo.LinearGradient(250, 0, 360, 0); lg.add_color_stop_rgba(0, 1, 1, 1, 0); lg.add_color_stop_rgba(0.5, 1, 1, 1, 0.45*a); lg.add_color_stop_rgba(1, 1, 1, 1, 0)
    rrect(c, 262, 500, 86, 860, 28); c.set_source(lg); c.fill()
    pill(c, "METALLO", 200, 600, 46, METAL, fg=INK, alpha=a*fade(t, 24.9, 27.1, 0.2), scale=eback(seg(t, 24.9, 25.2)))
    k = eio(seg(t, 23.7, 25.6)); rec = eout(seg(t, 25.75, 26.3))
    fx = lerp(980, 400, k) + 190*rec; fy = 930 + 40*rec
    ch = seg(t, 24.0, 25.2)*(1 - seg(t, 25.645, 25.8))
    hand(c, fx, fy, a, 1.0, ch, t)
    if 25.645 <= t < 26.3:
        bolt(c, fx + 4, fy, 358, fy - 8, t, a*(1 - seg(t, 26.05, 26.3)), 3, 1.2)
        for i in range(6):
            q = seg(t, 25.645 + i*0.02, 25.9 + i*0.02)
            if 0 < q < 1: electron(c, lerp(fx + 30, 330, q), fy + 30*math.sin(i*1.3) * (1 - q), a*(1 - q), 13)
    if 25.645 <= t < 25.85: c.set_source_rgba(1, 1, 1, 0.5*(1 - seg(t, 25.645, 25.85))); c.paint()
    zac(c, 720, 700, t, 25.645, a, 140, 0.08)
    # fastidiosa ma innocua
    for (s_, col, fg, t0, y) in (("FASTIDIOSA", ORANGE, WHITE, 27.25, 1150), ("INNOCUA", GREEN, INK, 28.1, 1275)):
        pa = a*seg(t, t0, t0 + 0.2)
        if pa > 0:
            pill(c, s_, 700, y, 54, col, fg=fg, alpha=pa, scale=eback(seg(t, t0, t0 + 0.3)), pad=40)
    if t > 28.15: check(c, 925, 1275, a*seg(t, 28.15, 28.35), 0.75)

# ---------- scena 5: il trucco (29.05 - fine)
OUT1 = dict(head=(585, 700), sh=(572, 800), hip=(560, 1040), knee=(700, 1055), foot=(720, 1285), elb=(500, 880), hand=(438, 905))
OUT2 = dict(head=(660, 612), sh=(650, 714), hip=(652, 1000), knee=(664, 1140), foot=(668, 1288), elb=(545, 800), hand=(438, 860))
def car_side(c, a):
    # fiancata con il montante di metallo della portiera aperta
    rrect(c, -120, 560, 520, 760, 60); fillstroke(c, CAR, 10, a)
    rrect(c, -80, 600, 380, 260, 40); fillstroke(c, '#1c2f57', 8, a)
    c.move_to(0, 630); c.line_to(90, 630); c.line_to(-20, 840); c.line_to(-80, 840); c.close_path(); c.set_source_rgba(1, 1, 1, 0.12*a); c.fill()
    rrect(c, 390, 560, 80, 760, 30); fillstroke(c, METAL, 8, a)
    lg = cairo.LinearGradient(390, 0, 470, 0); lg.add_color_stop_rgba(0, 1, 1, 1, 0); lg.add_color_stop_rgba(0.5, 1, 1, 1, 0.45*a); lg.add_color_stop_rgba(1, 1, 1, 1, 0)
    rrect(c, 398, 580, 64, 720, 26); c.set_source(lg); c.fill()
    c.arc(150, 1320, 120, math.pi, 2*math.pi); fillstroke(c, '#15182a', 8, a)
    c.arc(150, 1320, 55, math.pi, 2*math.pi); fillstroke(c, '#8a93a8', 6, a)
    # sedile che spunta dall'abitacolo
    rrect(c, 300, 1060, 300, 80, 34); fillstroke(c, '#3b4a7a', 7, a)
    c.rectangle(0, 1322, W, 80); c.set_source_rgba(1, 1, 1, 0.1*a); c.fill()
    c.move_to(0, 1322); c.line_to(W, 1322); c.set_source_rgba(1, 1, 1, 0.35*a); c.set_line_width(6); c.stroke()
FLOW = [(31.35 + i*0.22, i) for i in range(16)]
def s_trick(c, t):
    a = seg(t, 29.05, 29.35)
    if a < 0.01: return
    car_side(c, a)
    k = eio(seg(t, 30.2, 32.6))
    P = lerpP(OUT1, OUT2, k)
    hx, hy = P['hand']
    # contatto mano-metallo: anello verde
    ca = seg(t, 30.9, 31.3)
    if ca > 0:
        c.arc(hx - 10, hy, 46 + 6*math.sin(t*6), 0, 2*math.pi); c.set_source_rgba(*hexc(GREEN, 0.9*ca*a)); c.set_line_width(8); c.stroke()
    done = seg(t, 35.0, 35.4)
    person(c, P, a, fade(t, 29.0, 34.6, 0.6)*0.6, t)
    pts = body_pts(P, 16)
    for t0, i in FLOW:
        q = seg(t, t0, t0 + 0.9)
        x0, y0, ph = pts[i]
        if q <= 0:
            electron(c, x0 + 5*math.sin(t*8 + ph), y0 + 5*math.cos(t*7 + ph), a, 15)
        elif q < 1:
            # lungo il braccio: corpo -> spalla -> gomito -> mano -> metallo
            path = [(x0, y0), P['sh'], P['elb'], P['hand'], (428, P['hand'][1] + 60), (428, 1250)]
            L = [math.hypot(path[j + 1][0] - path[j][0], path[j + 1][1] - path[j][1]) for j in range(len(path) - 1)]
            d = eio(q)*sum(L); j = 0
            while j < len(L) - 1 and d > L[j]: d -= L[j]; j += 1
            u = clamp(d/max(1, L[j])); x = lerp(path[j][0], path[j + 1][0], u); y = lerp(path[j][1], path[j + 1][1], u)
            electron(c, x, y, a*(1 - seg(q, 0.85, 1)), 13)
    # cartellini
    va = fade(t, 32.95, 99, 0.25)
    if va > 0:
        v = 10000*(1 - eio(seg(t, 33.1, 35.0)))
        volt_meter(c, 290, 488, v, va, eback(seg(t, 32.95, 33.25)), GREEN if v < 50 else YELLOW)
    if done > 0:
        s = eback(seg(t, 35.0, 35.3))
        check(c, 540, 488, done*a, 0.8*s)
        rr = random.Random(7)
        for i in range(10):
            q = seg(t, 35.05 + i*0.05, 36.2 + i*0.05)
            if 0 < q < 1:
                an = rr.uniform(0, 6.28); d = 120 + 280*eout(q)
                x, y = 660 + d*math.cos(an), 800 + d*math.sin(an)*0.8
                c.save(); c.translate(x, y); c.rotate(q*3); s2 = 16*(1 - q)
                c.move_to(0, -s2*2); c.line_to(s2*0.5, -s2*0.5); c.line_to(s2*2, 0); c.line_to(s2*0.5, s2*0.5); c.line_to(0, s2*2); c.line_to(-s2*0.5, s2*0.5); c.line_to(-s2*2, 0); c.line_to(-s2*0.5, -s2*0.5); c.close_path()
                c.set_source_rgba(*hexc(YELLOW, a*(1 - q))); c.fill(); c.restore()

# ---------- UI
WORDS = [w for w in json.load(open('words.json')) if not (w[0].startswith('[') or w[0].endswith(']'))]
CHUNKS, cur = [], []
for w in WORDS:
    cur.append(w)
    if len(cur) >= 3 or w[0][-1] in '.,:!?…': CHUNKS.append(cur); cur = []
if cur: CHUNKS.append(cur)
def captions(c, t):
    if 5.3 < t < 10.8: return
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
def label(c, t, s, t0, t1, col, fg=INK, size=56):
    a = seg(t, t0, t0 + 0.2)*(1 - seg(t, t1 - 0.25, t1))
    pill(c, s, 540, 345, size, col, fg=fg, alpha=a, scale=eback(seg(t, t0, t0 + 0.3)))
def ui(c, t):
    pill(c, "PERCHÉ FUNZIONA?", 470, 190, 50, ORANGE, scale=eback(seg(t, 0, 0.35)))
    pill(c, "#19", 835, 190, 44, WHITE, fg=INK, scale=eback(seg(t, 0.15, 0.5)))
    a = fade(t, 4.04, 7.1, 0.2)
    if a > 0:
        s = eback(seg(t, 4.04, 4.34)); c.save(); c.translate(540, 340); c.scale(s, s); text(c, "DI CHI È LA COLPA?", 0, 0, 78, fill=YELLOW, sw=18, alpha=a); c.restore()
    a = 1 - seg(t, 10.55, 10.8)
    if t > 5.35 and a > 0:
        rv = seg(t, 9.87, 10.07)
        for (s_, y, t0, right) in (("DELLA MACCHINA", 1420, 5.35, False), ("TUA", 1565, 6.43, True)):
            if t < t0: continue
            vote = (0.07*math.sin(t*9)*fade(t, 7.2, 8.9, 0.15)) if not right else 0
            col = BLUE if rv < 0.5 else (GREEN if right else '#5a6275')
            pill(c, s_, 540, y, 56, col, fg=WHITE if (rv < 0.5 or not right) else INK, alpha=a,
                 scale=eback(seg(t, t0, t0 + 0.3))*(1 + vote + (0.12*math.sin(math.pi*seg(t, 10.1, 10.5)) if right else 0)), pad=40)
            if rv > 0: (check if right else xmark)(c, 900 if right else 960, y, a*rv, 0.7)
    label(c, t, "LA SCOSSA DALLA PORTIERA", 0.1, 4.0, WHITE, size=50)
    label(c, t, "QUASI TUTTI DICONO…", 7.2, 8.9, WHITE, size=52)
    label(c, t, "E INVECE…", 8.92, 9.85, WHITE, size=56)
    label(c, t, "SEI TU!", 9.87, 10.8, GREEN, size=62)
    label(c, t, "MENTRE SCENDI…", 10.82, 11.7, WHITE, size=56)
    label(c, t, "SFREGHI SUL SEDILE", 11.72, 13.5, YELLOW, size=54)
    label(c, t, "SI SCAMBIANO ELETTRONI", 13.52, 14.78, ELEC, size=50)
    label(c, t, "IL TUO CORPO SI CARICA", 14.8, 16.15, ELEC, size=50)
    label(c, t, "MIGLIAIA DI VOLT!", 16.18, 17.76, YELLOW, size=56)
    label(c, t, "LE SUOLE TI ISOLANO", 17.79, 19.8, WHITE, size=54)
    label(c, t, "D'INVERNO L'ARIA È SECCA", 19.83, 21.62, ORANGE, fg=WHITE, size=48)
    label(c, t, "LA CARICA RESTA SU DI TE", 21.65, 23.55, RED, fg=WHITE, size=48)
    label(c, t, "IL DITO SI AVVICINA…", 23.58, 25.6, WHITE, size=54)
    label(c, t, "SCINTILLA!", 25.63, 27.2, YELLOW, size=62)
    label(c, t, "POCHISSIMA ENERGIA", 27.23, 29.05, GREEN, size=54)
    label(c, t, "IL TRUCCO", 29.08, 30.8, YELLOW, size=62)
    label(c, t, "TIENI LA MANO SUL METALLO", 30.82, 32.92, GREEN, size=46)
    label(c, t, "LA CARICA SCORRE VIA PIANO", 32.95, 35.0, ELEC, size=46)
    label(c, t, "NIENTE SCOSSA!", 35.03, 36.75, GREEN, size=60)
    if t > 36.75:
        pill(c, "SÌ, LO SAPEVO", 290, 345, 44, BLUE, scale=eback(seg(t, 36.77, 37.07)))
        pill(c, "NO, NON LO SAPEVO", 780, 345, 44, ORANGE, scale=eback(seg(t, 36.95, 37.25)))
def scene(c, fn, t, a, zoom, cx=540, cy=900):
    if a <= 0: return
    c.save(); c.translate(cx, cy); c.scale(zoom, zoom); c.translate(-cx, -cy)
    c.push_group(); fn(c, t); c.pop_group_to_source(); c.paint_with_alpha(a); c.restore()
def frame(t, sf):
    c = cairo.Context(sf); c.set_source_surface(bg); c.paint(); backdrop(c, t)
    T = [(s_hook, -1, 10.77), (s_seat, 10.77, 17.75), (s_ground, 17.75, 23.55), (s_spark, 23.55, 29.05), (s_trick, 29.05, 99)]
    for fn, a, b_ in T:
        al = (1 if a < 0 else seg(t, a, a + 0.25))*(1 - seg(t, b_, b_ + 0.25))
        if al <= 0: continue
        if fn is s_hook:
            dim = 1 - 0.35*fade(t, 4.0, 99, 0.4)
            scene(c, fn, t, al*dim, 0.94 + 0.06*eback(seg(t, 0, 0.5)) + 0.04*seg(t, 0.5, 10.77), 540, 900)
        else: scene(c, fn, t, al, 1.0 + 0.03*seg(t, a, b_ if b_ < 90 else OUTRO))
    ui(c, t); draw_outro(c, t, OUTRO); captions(c, t); sf.flush()
if __name__ == '__main__':
    sf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    if sys.argv[1] == 'stills':
        for tt in map(float, sys.argv[2:]): frame(tt, sf); sf.write_to_png(f'still_{tt:05.2f}.png')
    else:
        i0, i1 = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, int(DUR*FPS))
        p = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgra','-s',f'{W}x{H}','-r',str(FPS),'-i','-',*ENC,sys.argv[2]], stdin=subprocess.PIPE)
        for i in range(i0, i1): frame(i/FPS, sf); p.stdin.write(bytes(sf.get_data()))
        p.stdin.close(); sys.exit(p.wait())
