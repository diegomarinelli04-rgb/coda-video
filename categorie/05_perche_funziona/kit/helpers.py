import cairocffi as cairo, math, json, random, sys, subprocess
from collections import namedtuple
Ext = namedtuple('Ext','x_bearing y_bearing width height x_advance y_advance')

W, H, FPS = 1080, 1920, 30
DUR = 30.4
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

