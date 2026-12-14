from helpers import *

PINK = '#ff3b5c'
import os
LOGO = cairo.ImageSurface.create_from_png(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logo_dailywhy_340.png'))

def draw_outro(c, t, O):
    """Follow card shown from time O to the end."""
    if t < O: return
    a = seg(t, O, O + 0.3)
    c.set_source_rgba(0.03, 0.03, 0.08, 0.88*a); c.paint()
    # badge: Daily Why profile picture
    s = eback(seg(t, O, O + 0.35))
    c.save(); c.translate(540, 720); c.scale(s, s)
    c.arc(0, 0, 176, 0, 2*math.pi); c.set_source_rgba(0.12, 0.82, 0.98, 0.25*a); c.fill()
    c.arc(0, 0, 166, 0, 2*math.pi); c.clip()
    c.set_source_surface(LOGO, -170, -170); c.paint_with_alpha(a)
    c.restore()
    s2 = eback(seg(t, O + 0.15, O + 0.5))
    c.save(); c.translate(540, 915); c.scale(s2, s2)
    text(c, "@dailyywhyy", 0, 0, 70, fill=WHITE, sw=16, alpha=a)
    c.restore()
    text(c, "UN PERCHÉ AL GIORNO", 540, 990, 38, fill=YELLOW, sw=10, alpha=seg(t, O + 0.3, O + 0.6))
    # follow button with tap
    tap = O + 1.25
    done = t >= tap + 0.12
    s3 = eback(seg(t, O + 0.35, O + 0.7))
    press = 1 - 0.12*math.sin(math.pi*seg(t, tap - 0.05, tap + 0.2))
    pulse = 1 + (0.04*math.sin(t*9) if not done else 0)
    c.save(); c.translate(540, 1120); c.scale(s3*press*pulse, s3*press*pulse)
    w, h = 420, 110
    rrect(c, -w/2 + 6, -h/2 + 8, w, h, h/2); c.set_source_rgba(0, 0, 0, 0.35*a); c.fill()
    rrect(c, -w/2, -h/2, w, h, h/2); c.set_source_rgba(*hexc(GREEN if done else PINK, a)); c.fill_preserve()
    c.set_source_rgba(*hexc(INK, a)); c.set_line_width(7); c.stroke()
    if not done:
        c.set_source_rgba(1, 1, 1, a); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(-130, 0); c.line_to(-90, 0); c.move_to(-110, -20); c.line_to(-110, 20); c.stroke()
        text(c, "SEGUI", 30, 0, 58, fill=WHITE, alpha=a)
    else:
        c.set_source_rgba(*hexc(INK, a)); c.set_line_width(12); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.move_to(-175, 0); c.line_to(-152, 22); c.line_to(-115, -22); c.stroke()
        text(c, "SEGUITO", 45, 0, 58, fill=INK, alpha=a)
    c.restore()
    # tapping finger
    fa = seg(t, O + 0.6, O + 0.85)*(1 - seg(t, tap + 0.6, tap + 0.9))
    if fa > 0:
        dy = 60*(1 - eout(seg(t, O + 0.6, tap))) - 18*math.sin(math.pi*seg(t, tap - 0.05, tap + 0.2))
        c.save(); c.translate(640, 1150 + dy); c.rotate(math.radians(-30))
        fg = cairo.LinearGradient(-30, 0, 30, 0)
        fg.add_color_stop_rgba(0, 1, 0.83, 0.68, fa); fg.add_color_stop_rgba(1, 0.9, 0.62, 0.47, fa)
        rrect(c, -34, 0, 68, 220, 34); c.set_source(fg); c.fill_preserve()
        c.set_source_rgba(*hexc(INK, fa)); c.set_line_width(5); c.stroke()
        rrect(c, -22, 8, 44, 40, 16); c.set_source_rgba(1, 0.93, 0.88, fa); c.fill()
        c.restore()
    # tap ripple
    r = seg(t, tap, tap + 0.5)
    if 0 < r < 1:
        c.arc(640, 1150, 30 + 120*r, 0, 2*math.pi); c.set_source_rgba(1, 1, 1, 0.6*(1 - r)); c.set_line_width(6); c.stroke()
