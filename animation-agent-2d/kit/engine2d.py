#!/usr/bin/env python3
"""engine2d: flat 2D cartoon renderer (Pillow + numpy).
Every frame is a pure function of the frame number: story.frame(f) -> dict.
World units: 1080 wide at zoom 1. Characters stand on GROUND_Y (~1300)."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 30
SS = 2                      # supersampling (1 = fast preview)
INK = (58, 28, 66)          # plum outline
INK_PX = 5
GROUND_Y = 1300
REF_Y = 1000                # default camera height; far layers keep their screen height around it

# ------------------------------------------------------------------ math
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def lerp(a, b, t): return a + (b - a) * t
def smoother(t): t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10)
def ease_out(t): t = clamp(t); return 1 - (1 - t) ** 3
def back(t, s=1.70158): t = clamp(t) - 1; return t * t * ((s + 1) * t + s) + 1
def spring(sec, k=9.0, d=5.0): sec = max(sec, 0); return 1 - math.exp(-d * sec) * math.cos(k * sec)
def span(f, a, b): return clamp((f - a) / max(1, b - a))   # 0..1 progress between frames a and b

def cam_from_keys(keys, f, creep=True):
    """keys: [(frame, x, y, zoom, roll?)]. Smootherstep glide between keys, plus a tiny drift
    so a hold is never perfectly static."""
    def k5(k): return (k[1], k[2], k[3], k[4] if len(k) > 4 else 0)
    if f <= keys[0][0]: x, y, z, r = k5(keys[0])
    elif f >= keys[-1][0]: x, y, z, r = k5(keys[-1])
    else:
        for a, b in zip(keys, keys[1:]):
            if a[0] <= f <= b[0]:
                t = smoother((f - a[0]) / max(1, b[0] - a[0]))
                x, y, z, r = [lerp(p, q, t) for p, q in zip(k5(a), k5(b))]
                break
    if creep:
        x += 5 * math.sin(f * 0.031); y += 4 * math.sin(f * 0.023); z *= 1 + 0.004 * math.sin(f * 0.019)
    return dict(x=x, y=y, zoom=z, roll=r)

def kick(f, f0, amp=14.0, dur=7):
    """Impact shake: returns a decaying alternating offset. Add to cam x/y (roll: amp*0.1)."""
    if not (f0 <= f < f0 + dur): return 0.0
    return amp * (1 - (f - f0) / dur) * (-1 if (f - f0) % 2 else 1)

def load_phrases(path="work/phrases.json"):
    with open(path) as fh: return json.load(fh)

# ------------------------------------------------------------------ pen
_FONTS = {}
def font(size):
    size = max(8, int(size))
    if size not in _FONTS:
        for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/Library/Fonts/Arial Bold.ttf",
                  "C:/Windows/Fonts/arialbd.ttf"):
            try: _FONTS[size] = ImageFont.truetype(p, size); break
            except OSError: pass
        else: _FONTS[size] = ImageFont.load_default(size=size)
    return _FONTS[size]

class Pen:
    """Draws in local coordinates (origin ox,oy; scale sc; mirror fl; vertical squash sq) through the camera."""
    def __init__(self, img, cam, par=1.0, ss=SS):
        self.d = ImageDraw.Draw(img); self.cam = cam; self.par = par; self.ss = ss
        self.ox = self.oy = 0.0; self.sc = 1.0; self.fl = 1; self.sq = 1.0
    def local(self, ox, oy, sc=1.0, fl=1, sq=1.0, par=None):
        q = Pen.__new__(Pen); q.__dict__.update(self.__dict__)
        q.ox, q.oy, q.sc, q.fl, q.sq = ox, oy, sc, fl, sq
        if par is not None: q.par = par
        return q
    def p(self, x, y):
        wx = self.ox + x * self.sc * self.fl; wy = self.oy + y * self.sc * self.sq
        c = self.cam; z = self._z()
        sx = (wx - c['x'] * self.par) * z + W / 2; sy = (wy - (REF_Y + (c['y'] - REF_Y) * self.par)) * z + H / 2
        r = c.get('roll', 0)
        if r:
            dx, dy = sx - W / 2, sy - H / 2; co, si = math.cos(math.radians(r)), math.sin(math.radians(r))
            sx, sy = W / 2 + dx * co - dy * si, H / 2 + dx * si + dy * co
        return sx * self.ss, sy * self.ss
    def _z(self):
        z = self.cam['zoom']; return z if self.par == 1 else 1 + (z - 1) * self.par   # far layers zoom less
    def k(self): return self._z() * self.ss * self.sc
    def ink(self): return max(2, int(INK_PX * self.ss * clamp(self.cam['zoom'] ** .5, .7, 1.6)))
    def ell(self, x, y, rx, ry, fill=None, ink=True):
        cx, cy = self.p(x, y); k = self.k()
        self.d.ellipse([cx - rx * k, cy - ry * k * self.sq, cx + rx * k, cy + ry * k * self.sq], fill=fill,
                       outline=INK if ink else None, width=self.ink() if ink else 0)
    def rrect(self, x, y, w, h, r=8, fill=None, ink=True):
        (x0, y0), (x1, y1) = self.p(x - w / 2, y - h / 2), self.p(x + w / 2, y + h / 2)
        self.d.rounded_rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], radius=r * self.k(), fill=fill,
                                 outline=INK if ink else None, width=self.ink() if ink else 0)
    def poly(self, pts, fill=None, ink=True):
        self.d.polygon([self.p(*q) for q in pts], fill=fill, outline=INK if ink else None,
                       width=self.ink() if ink else 1)
    def line(self, pts, w=6, col=INK):
        P = [self.p(*q) for q in pts]; wk = max(2, int(w * self.k()))
        self.d.line(P, fill=col, width=wk, joint='curve')
        for q in (P[0], P[-1]): self.d.ellipse([q[0] - wk / 2, q[1] - wk / 2, q[0] + wk / 2, q[1] + wk / 2], fill=col)
    def tube(self, pts, w, fill):
        """Thick limb: ink outline first, colour on top."""
        self.line(pts, w + 2 * INK_PX / max(self.sc, .01) * .5, INK); self.line(pts, w, fill)
    def _ang(self, a0, a1):
        if self.fl == -1: a0, a1 = 180 - a1, 180 - a0
        return a0 % 360, a1 % 360
    def arc(self, x, y, rx, ry, a0, a1, w=6, col=INK):
        cx, cy = self.p(x, y); k = self.k(); a0, a1 = self._ang(a0, a1)
        self.d.arc([cx - rx * k, cy - ry * k, cx + rx * k, cy + ry * k], a0, a1, fill=col, width=max(2, int(w * k)))
    def chord(self, x, y, rx, ry, a0, a1, fill, ink=True):
        cx, cy = self.p(x, y); k = self.k(); a0, a1 = self._ang(a0, a1)
        self.d.chord([cx - rx * k, cy - ry * k, cx + rx * k, cy + ry * k], a0, a1, fill=fill,
                     outline=INK if ink else None, width=self.ink() if ink else 0)
    def text(self, x, y, s, size=60, fill=(255, 255, 255), stroke=True):
        cx, cy = self.p(x, y)
        self.d.text((cx, cy), s, font=font(size * self.k()), fill=fill, anchor='mm',
                    stroke_width=self.ink() if stroke else 0, stroke_fill=INK)

# ------------------------------------------------------------------ characters
OUTFITS = {
    'peasant':  dict(body=(190, 140, 90), pants=(110, 80, 60), skin=(255, 213, 170), hair=(110, 70, 40)),
    'soldier':  dict(body=(180, 60, 60), pants=(120, 40, 50), skin=(240, 196, 150), hat='helmet', hatc=(200, 200, 215)),
    'king':     dict(body=(130, 60, 160), pants=(80, 40, 110), skin=(255, 213, 170), hair=(230, 230, 230),
                     hat='crown', hatc=(250, 205, 60), beard=(235, 235, 235)),
    'merchant': dict(body=(60, 140, 110), pants=(70, 70, 100), skin=(225, 170, 125), hair=(60, 40, 30),
                     hat='cap', hatc=(190, 90, 60), beard=(60, 40, 30)),
    'kid':      dict(body=(250, 200, 70), pants=(70, 110, 190), skin=(255, 213, 170), hair=(70, 40, 30)),
    'scientist': dict(body=(245, 245, 250), pants=(70, 80, 110), skin=(200, 150, 110), hair=(240, 240, 240), glasses=True),
    'sailor':   dict(body=(240, 240, 245), pants=(40, 60, 120), skin=(230, 180, 135), hat='cap', hatc=(40, 60, 120),
                     beard=(110, 80, 60)),
    'granny':   dict(body=(230, 130, 160), pants=(130, 70, 100), skin=(255, 213, 170), hair=(225, 225, 230), glasses=True),
}
POSES = {  # (upper, lower) angles per arm; 0 = hanging, 90 = out sideways, 180 = straight up; lower is absolute
    'hang': ((10, 5), (10, 5)), 'wave': ((150, 165), (10, 5)), 'point': ((95, 95), (10, 5)),
    'up': ((170, 175), (170, 175)), 'hip': ((45, -40), (45, -40)), 'cheek': ((60, -150), (10, 5)),
    'cross': ((30, -80), (30, -80)), 'shrug': ((50, 80), (50, 80)), 'thumb': ((70, 150), (10, 5)),
}

def draw_actor(pen, a, f):
    o = OUTFITS[a.get('outfit', 'peasant')]
    seed = a.get('seed', 0); walk = a.get('walk')
    bob = 3 * math.sin(f * 0.12 + seed) + a.get('bob', 0)
    if walk is not None: bob = -abs(math.sin(walk)) * 9
    y = a['y'] - a.get('lift', 0)
    legs = pen.local(a['x'], y, a.get('s', 1.0), a.get('flip', 1), a.get('squash', 1.0))
    u = pen.local(a['x'], y + bob, a.get('s', 1.0), a.get('flip', 1), a.get('squash', 1.0))
    sw = math.sin(walk) * 36 if walk is not None else 0
    for sgn in (-1, 1):
        off = sgn * sw; lift = max(0, math.cos(walk) * sgn) * 14 if walk is not None else 0
        legs.rrect(sgn * 30 + off, -58 - lift, 42, 116, 16, o['pants'])
        legs.ell(sgn * 30 + off + 7, -8 - lift, 32, 15, (72, 50, 82))
    if o.get('hair'): u.ell(0, -352, 102, 104, o['hair'])
    if o.get('beard'): u.ell(0, -272, 84, 72, o['beard'])
    u.ell(0, -190, 80, 95 * (1 + .012 * math.sin(f * .1 + seed)), o['body'])
    u.ell(0, -332, 96, 100, o['skin'])
    draw_face(u, a, f, o)
    draw_hat(u, o)
    pose = a.get('pose', 'hang'); R, L = POSES[pose]
    if a.get('armR'): R = a['armR']
    if a.get('armL'): L = a['armL']
    wig = 14 * math.sin(f * .55 + seed) if pose == 'wave' else 0
    arm_sw = math.sin(walk) * 20 if (walk is not None and pose == 'hang') else 0
    for sgn, (ua, la) in ((1, R), (-1, L)):
        if sgn == 1 and pose == 'wave': la += wig
        if pose == 'hang': ua += -sgn * arm_sw
        d = lambda ang: (sgn * math.sin(math.radians(ang)), math.cos(math.radians(ang)))
        S = (sgn * 70, -240); E = (S[0] + 72 * d(ua)[0], S[1] + 72 * d(ua)[1]); Hd = (E[0] + 66 * d(la)[0], E[1] + 66 * d(la)[1])
        u.tube([S, E, Hd], 34, o['body']); u.ell(Hd[0], Hd[1], 21, 21, o['skin'])

def draw_face(p, a, f, o):
    face = a.get('face', 'neutral'); lx, ly = a.get('look', (0, 0)); ey = -332
    blink = ((f + int(a.get('seed', 0)) * 17) % 100) < 4
    for sgn in (-1, 1):
        ex = sgn * 38
        if face in ('happy', 'laugh'): p.arc(ex, ey + 8, 18, 16, 200, 340, 6)
        elif face == 'sleep' or blink: p.line([(ex - 16, ey), (ex + 16, ey)], 6) if blink and face != 'sleep' else p.arc(ex, ey - 6, 18, 14, 20, 160, 6)
        elif face == 'squint':
            p.ell(ex, ey + 4, 19, 10, (255, 255, 255)); p.ell(ex + lx * 5, ey + 4, 7, 7, INK)
            p.line([(ex - 21, ey - 6), (ex + 21, ey - 6)], 6)
        else:
            big = face == 'shock'
            p.ell(ex, ey, 24 if big else 19, 30 if big else 24, (255, 255, 255))
            pr = 5 if big else 9
            p.ell(ex + lx * 6, ey + ly * 6, pr, pr * 1.2, INK)
            if not big: p.ell(ex + lx * 6 + 3, ey + ly * 6 - 4, 3, 3, (255, 255, 255), ink=False)
        yo = {'sad': (-26, -40), 'angry': (-40, -22), 'shock': (-54, -54), 'smirk': (-38, -38)}.get(face)
        if yo: p.line([(ex + sgn * 22, ey + yo[0]), (ex - sgn * 18, ey + yo[1])], 7)
        if face in ('happy', 'laugh'): p.ell(sgn * 66, ey + 36, 15, 9, (255, 150, 150), ink=False)
    if face == 'neutral': p.arc(0, -296, 22, 14, 20, 160, 6)
    elif face == 'happy': p.arc(0, -300, 34, 26, 15, 165, 7)
    elif face == 'laugh': p.chord(0, -300, 40, 36, 0, 180, (150, 40, 60))
    elif face == 'sad': p.arc(0, -272, 26, 18, 200, 340, 6)
    elif face == 'shock': p.ell(0, -284, 14, 20, (150, 40, 60))
    elif face == 'angry': p.line([(-24, -284), (24, -284)], 8)
    elif face == 'smirk': p.line([(-20, -284), (4, -282), (28, -296)], 6)
    elif face == 'sleep': p.ell(0, -284, 10, 8, (150, 40, 60))
    elif face == 'squint': p.arc(0, -290, 18, 10, 20, 160, 6)
    if o.get('glasses'):
        for sgn in (-1, 1): p.ell(sgn * 38, ey, 29, 29, None)
        p.line([(-9, ey), (9, ey)], 5)

def draw_hat(p, o):
    h = o.get('hat'); c = o.get('hatc', (200, 60, 60))
    if h == 'helmet': p.chord(0, -385, 104, 70, 180, 360, c); p.rrect(0, -383, 218, 20, 10, c)
    elif h == 'cap': p.chord(0, -392, 96, 60, 180, 360, c); p.rrect(44, -388, 112, 16, 8, c)
    elif h == 'crown':
        p.poly([(-60, -420), (-60, -478), (-30, -446), (0, -488), (30, -446), (60, -478), (60, -420)], c)
        p.rrect(0, -418, 122, 30, 8, c); p.ell(0, -418, 8, 8, (220, 60, 80))
    elif h == 'tophat': p.rrect(0, -468, 110, 92, 6, c); p.rrect(0, -420, 176, 18, 8, c)

# ------------------------------------------------------------------ props
def _house(p, it):
    p.rrect(0, -130, 300, 260, 8, it.get('wall', (235, 205, 160)))
    p.poly([(-190, -255), (190, -255), (0, -400)], it.get('roof', (190, 80, 70)))
    p.rrect(0, -70, 70, 140, 10, (120, 80, 50)); p.ell(18, -66, 5, 5, (250, 205, 60))
    for sx in (-90, 90): p.rrect(sx, -160, 60, 60, 6, (170, 220, 250)); p.line([(sx, -190), (sx, -130)], 4)
def _tree(p, it):
    p.rrect(0, -110, 44, 220, 8, (120, 85, 55))
    for x, y, rx, ry in ((0, -290, 120, 110), (-75, -235, 80, 70), (75, -235, 80, 70)): p.ell(x, y, rx, ry, it.get('leaf', (80, 170, 90)))
def _pine(p, it):
    p.rrect(0, -40, 36, 80, 6, (110, 80, 55))
    for i, (b, t, w) in enumerate(((-60, -220, 110), (-150, -310, 90), (-240, -400, 70))):
        p.poly([(-w, b), (w, b), (0, t)], (50 + i * 12, 130 + i * 10, 90 + i * 5))
def _bush(p, it):
    for x, y, r in ((-50, -45, 50), (0, -62, 58), (52, -42, 48)): p.ell(x, y, r, r * .85, it.get('leaf', (90, 175, 95)))
def _rock(p, it): p.poly([(-90, 0), (-70, -70), (-20, -100), (40, -90), (90, -30), (100, 0)], (150, 150, 165))
def _crate(p, it):
    p.rrect(0, -45, 90, 90, 6, (190, 140, 80)); p.line([(-38, -38), (38, -8)], 4); p.line([(-38, -8), (38, -38)], 4)
def _sign(p, it):
    p.rrect(0, -100, 16, 200, 4, (120, 85, 55)); p.rrect(0, -190, 270, 90, 10, (235, 205, 145))
    p.text(0, -190, it.get('text', 'HELLO'), 44, INK, stroke=False)
def _cloud(p, it):
    for x, y, rx, ry in ((-70, 0, 70, 45), (0, -25, 85, 60), (75, 0, 70, 45), (0, 12, 120, 40)): p.ell(x, y, rx, ry, (255, 255, 255), ink=False)
def _tower(p, it):
    p.rrect(0, -250, 150, 500, 6, (170, 170, 185))
    for x in (-60, -20, 20, 60): p.rrect(x, -515, 28, 36, 3, (170, 170, 185))
    p.chord(0, -60, 36, 60, 180, 360, (80, 60, 70)); p.rrect(0, -30, 72, 60, 0, (80, 60, 70)); p.rrect(0, -330, 26, 54, 12, (60, 50, 80))
def _flag(p, it):
    f = it.get('f', 0); p.rrect(0, -150, 10, 300, 3, (210, 210, 220))
    w = [(10, -300), (150, -300 + 8 * math.sin(f * .2)), (150, -230 + 8 * math.sin(f * .2 + 1)), (10, -230)]
    p.poly(w, it.get('color', (210, 60, 70)))
def _chest(p, it):
    p.rrect(0, -35, 130, 70, 10, (150, 90, 50)); p.chord(0, -70, 65, 40, 180, 360, (170, 105, 58))
    p.rrect(0, -58, 24, 28, 5, (250, 205, 60))
def _fence(p, it):
    n = it.get('n', 6)
    for i in range(n): p.rrect(i * 50, -45, 26, 90, 4, (225, 200, 160))
    for y in (-70, -30): p.rrect((n - 1) * 25, y, n * 50, 12, 4, (200, 170, 125))
def _bridge(p, it):
    w = it.get('w', 600); p.rrect(0, -14, w, 28, 4, (150, 105, 60))
    for x in range(int(-w / 2) + 40, int(w / 2), 80): p.line([(x, -26), (x, -2)], 3)
    for x in (-w / 2, w / 2): p.rrect(x, -60, 20, 90, 4, (120, 85, 55))
    p.line([(-w / 2, -92), (w / 2, -92)], 8, (120, 85, 55))
PROPS = dict(house=_house, tree=_tree, pine=_pine, bush=_bush, rock=_rock, crate=_crate, sign=_sign, cloud=_cloud,
             tower=_tower, flag=_flag, chest=_chest, fence=_fence, bridge=_bridge)   # add your own: PROPS['name'] = fn(p, item)

# ------------------------------------------------------------------ fx
def draw_fx(pen, it, f):
    n = it['name']; t = it.get('t', 0.0); x = it.get('x', 0); y = it.get('y', 0); p = pen.local(x, y, it.get('s', 1.0))
    if n == 'dust':
        for i in range(6):
            a = math.radians(200 + i * 28); r = (30 + 90 * ease_out(t)) * (1 + .1 * i % 3)
            p.ell(math.cos(a) * r, math.sin(a) * r * .5 - 10, 26 * (1 - t * .7), 22 * (1 - t * .7), (238, 228, 208), ink=False)
    elif n == 'zzz':
        for i in range(3):
            tt = (t + i / 3) % 1; p.text(i * 18 + 30 * tt, -tt * 110, 'Z', 38 + i * 14 + 10 * tt, (255, 255, 255))
    elif n == 'sparkle':
        r = 46 * math.sin(math.pi * clamp(t))
        p.poly([(0, -r), (r * .25, -r * .25), (r, 0), (r * .25, r * .25), (0, r), (-r * .25, r * .25), (-r, 0), (-r * .25, -r * .25)], (255, 240, 130))
    elif n == 'pop':
        sc = back(span(t, 0, .25)); p.local(x, y, it.get('s', 1.0) * sc).text(0, 0, it.get('text', 'BOOM!'), 90, (255, 230, 90))
    elif n == 'rain':
        c = pen.cam
        for i in range(70):
            rx = ((i * 97) % 110) / 110 * W * 1.4 - W * .7; ry = ((i * 53 + f * 45) % 160) / 160 * H * 1.4 - H * .7
            pen.line([(c['x'] + rx, c['y'] + ry), (c['x'] + rx - 12, c['y'] + ry + 55)], 4, (170, 200, 240))

# ------------------------------------------------------------------ backgrounds
SCENES = {
    'day': dict(sky=((110, 190, 255), (232, 246, 255)), orb=(800, 380, 90, (255, 238, 150)),
                layers=[('mts', .12, 1000, 260, (150, 172, 214), 1), ('hills', .3, 1090, 90, (125, 192, 135), 2), ('hills', .55, 1190, 60, (98, 172, 108), 3)],
                ground=(90, 162, 82), ground2=(76, 142, 70)),
    'golden': dict(sky=((250, 150, 90), (255, 228, 175)), orb=(540, 700, 150, (255, 196, 90)),
                   layers=[('mts', .12, 1000, 240, (200, 120, 130), 4), ('hills', .3, 1090, 90, (190, 140, 90), 5), ('hills', .55, 1190, 60, (150, 120, 70), 6)],
                   ground=(158, 132, 70), ground2=(135, 110, 60)),
    'night': dict(sky=((12, 18, 56), (52, 62, 122)), orb=(220, 330, 70, (240, 240, 210)), stars=True,
                  layers=[('mts', .12, 1000, 260, (40, 50, 100), 7), ('hills', .3, 1090, 90, (34, 60, 90), 8), ('hills', .55, 1190, 60, (28, 52, 76), 9)],
                  ground=(30, 56, 72), ground2=(24, 46, 62)),
    'desert': dict(sky=((255, 196, 120), (255, 236, 196)), orb=(760, 420, 100, (255, 245, 190)),
                   layers=[('hills', .15, 1040, 120, (235, 190, 120), 10), ('hills', .4, 1150, 80, (225, 175, 105), 11)],
                   ground=(236, 196, 128), ground2=(222, 180, 112)),
    'indoor': dict(sky=((214, 170, 120), (226, 186, 138)), layers=[], ground=(140, 92, 60), ground2=(120, 78, 50), wall=True),
}

def sky_image(sc, ss):
    t, b = np.array(sc['sky'][0], np.float32), np.array(sc['sky'][1], np.float32)
    h = H * ss; g = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    row = (t * (1 - g) + b * g).astype(np.uint8)
    return Image.fromarray(np.repeat(row[:, None, :], W * ss, axis=1), 'RGB')

def _ridge(kind, x, base, amp, seed):
    if kind == 'mts': return base - amp * (1 - abs(math.sin(x * .0042 + seed))) ** 1.2 - 40 * math.sin(x * .013 + seed)
    return base + amp * (.55 * math.sin(x * .004 + seed) + .3 * math.sin(x * .011 + seed * 2) + .15 * math.sin(x * .023 + seed * 3))

def draw_background(pen, sc, f):
    cam = pen.cam; half = W / (2 * cam['zoom']) * 1.5 + 200
    ss = pen.ss; d = pen.d
    if sc.get('stars'):      # sky objects live in screen space with a whisper of parallax
        for i in range(90):
            sx = (i * 379) % W - cam['x'] * .02; sy = (i * 211) % 900; r = 3 + (i % 3) + (1 if (f // 8 + i) % 5 == 0 else 0)
            d.ellipse([(sx - r) * ss, (sy - r) * ss, (sx + r) * ss, (sy + r) * ss], fill=(255, 255, 235))
    if sc.get('orb'):
        x, y, r, c = sc['orb']; x -= cam['x'] * .02
        d.ellipse([(x - r) * ss, (y - r) * ss, (x + r) * ss, (y + r) * ss], fill=c)
    for kind, par, base, amp, col, seed in sc['layers']:
        q = pen.local(0, 0, 1, 1, 1, par=par); cx = cam['x'] * par
        pts = [(x, _ridge(kind, x, base, amp, seed)) for x in range(int(cx - half), int(cx + half), 30)]
        q.poly(pts + [(pts[-1][0], base + 3000), (pts[0][0], base + 3000)], col, ink=False)
        q.line(pts, 4, tuple(int(c * .72) for c in col))
    gy = GROUND_Y - 20; x0, x1 = cam['x'] - half, cam['x'] + half
    if sc.get('wall'):
        pen.poly([(x0, -2000), (x1, -2000), (x1, gy), (x0, gy)], sc['sky'][0], ink=False)
        for x in range(int(x0 // 220 * 220), int(x1), 220): pen.rrect(x, gy - 420, 190, 700, 6, tuple(c - 14 for c in sc['sky'][0]), ink=False)
        pen.rrect((x0 + x1) / 2, gy - 6, x1 - x0, 24, 0, (110, 70, 45))
    pen.poly([(x0, gy), (x1, gy), (x1, gy + 3000), (x0, gy + 3000)], sc['ground'])
    pen.poly([(x0, gy + 230), (x1, gy + 230), (x1, gy + 3000), (x0, gy + 3000)], sc['ground2'], ink=False)

# ------------------------------------------------------------------ frame
_VIG = {}
def render_frame(story, f, ss=SS):
    fr = story.frame(f); cam = fr['cam']; sc = SCENES[fr.get('scene', 'day')]
    img = sky_image(sc, ss); pen = Pen(img, cam, 1.0, ss); draw_background(pen, sc, f)
    items = sorted(fr.get('items', []), key=lambda i: (i.get('par', 1.0) > 1.0, i.get('y', 0)))
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); sp = Pen(sh, cam, 1.0, ss)
    for it in items:
        rx = it.get('shadow', 80 * it.get('s', 1.0) if it['kind'] == 'actor' else 0)
        if rx: sp.local(it['x'], it['y'], 1, 1, 1, par=it.get('par', 1.0)).ell(0, 0, rx, rx * .2, (0, 0, 0, 70), ink=False)
    img = Image.alpha_composite(img.convert('RGBA'), sh).convert('RGB'); pen = Pen(img, cam, 1.0, ss)
    for it in items:
        q = pen.local(0, 0, 1, 1, 1, par=it.get('par', 1.0))
        if it['kind'] == 'actor': draw_actor(q, it, f)
        elif it['kind'] == 'prop': PROPS[it['name']](q.local(it['x'], it['y'], it.get('s', 1.0), it.get('flip', 1)), dict(it, f=f))
        elif it['kind'] == 'fx': draw_fx(q, it, f)
    out = img.resize((W, H), Image.LANCZOS) if ss != 1 else img
    a = np.asarray(out, np.float32)
    tint = fr.get('tint')
    if tint: c = np.array(tint[:3], np.float32) / 255; al = tint[3]; a = a * (1 - al) + a * c * al
    v = fr.get('vignette', .22)
    if v:
        if 'v' not in _VIG:
            yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); d = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
            _VIG['v'] = np.clip(d - .55, 0, 1)[:, :, None] ** 1.5
        a = a * (1 - v * _VIG['v'])
    fl = fr.get('flash', 0)
    if fl: a = a * (1 - fl) + 255 * fl
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
