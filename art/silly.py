# The silly set: home-made look-alikes. Ninja turtles, a yellow spark mouse, a grinning alien and a plumber's friends.
from draw import *
from cute import biped, quad, head, swing, flap, sparkle, ball

GREEN, SHELL = '#6fbf4a', '#8a5a30'
YELLOW = '#ffd93b'
ALIEN, RIB = '#3d4a66', '#7f93b8'


# ---- ninja turtles
def turtle_spec(mask, weapon=None):
    def skin(c, x, y, r, P, H):
        c.paint(mask, {p for p in H if y - r * .42 <= p[1] <= y + r * .3}, H)
        for s in (-1, 1): c.part('#ffffff', ell(x + r * .16 + s * r * .42, y - r * .02, r * .27, r * .24), rim=False, shade=False)
    def knot(c, x, y, r, P):
        w = swing(P) * r * .15
        c.part(mask, line([(x - r * .9, y - r * .1), (x - r * 1.6, y - r * .3 + w)], r * .3, r * .22)); c.part(mask, line([(x - r * .9, y), (x - r * 1.55, y + r * .35 + w)], r * .3, r * .2))
    def shell(c, bx, by, S, P):
        q = c.part(SHELL, ell(bx - S * .08, by - S * .02, S * .25, S * .25)); c.paint(light(SHELL, .3), ell(bx - S * .14, by - S * .08, S * .08), q)
        if weapon == 'swords':
            for s in (-1, 1): c.part('#e8eef8', line([(bx - s * S * .22, by + S * .1), (bx + s * S * .3, by - S * .42)], S * .045)); c.part('#5a3a2a', line([(bx + s * S * .24, by - S * .33), (bx + s * S * .3, by - S * .42)], S * .06))
    def belt(c, bx, by, S, P, B):
        c.paint('#e8cf7a', {p for p in B if abs(p[0] - bx - 1) < S * .13 and p[1] < by + S * .16}, B); c.paint('#c9a850', {p for p in B if abs(p[0] - bx - 1) < S * .13 and (p[0] == round(bx) + 1 or p[1] == round(by - S * .05))}, B)
        c.paint('#7a4a2a', {p for p in B if by + S * .06 <= p[1] <= by + S * .11}, B); c.paint('#ffe08a', ell(bx + 1, by + S * .085, S * .045), B)
    def armed(c, bx, by, S, P):
        if weapon == 'staff' or not hasattr(P, 'hand'): return
        h = P.hand
        if weapon == 'sai': c.part('#e8eef8', line([h, (h[0] + S * .12, h[1] - S * .2)], 1.6)); c.dots('#e8eef8', (h[0] - 1, h[1] - S * .1), (h[0] + S * .12, h[1] - S * .04))
        if weapon == 'chucks': c.part('#a8743f', line([(h[0], h[1] + 2), (h[0], h[1] - S * .14)], 2.4)); c.part('#a8743f', line([(h[0] + S * .1, h[1] - S * .2), (h[0] + S * .22, h[1] - S * .12 + swing(P) * 2)], 2.4)); c.dots('#c8c8d8', (h[0] + 2, h[1] - S * .16), (h[0] + 4, h[1] - S * .19))
    return dict(col=GREEN, belly=None, r=.27, wide=1.12, bw=.19, bh=.19, skin=skin, behind=knot, back=shell, mid=belt, front=armed, blush=None, nose=None, aw=.11, hand=light(GREEN, .12), foot=dark(GREEN, .15))


def turtle(mask, S, weapon=None):
    s = turtle_spec(mask, weapon); s.pop('belly')
    def draw(c, x, y, P):
        if weapon == 'staff':
            t = swing(P) * .1 + (P.arms or 0) * .7; h = P.tip or (x + 8, y - S * .35)
            c.part('#a8743f', line([(h[0] - cos(t) * S * .5, h[1] - sin(t) * S * .5 - 2), (h[0] + cos(t) * S * .5, h[1] + sin(t) * S * .5 - 2)], 2.4))
        biped(c, x, y, S, P, s)
    return draw


blue, red = turtle('#3f8cf0', 33, 'swords'), turtle('#ee3f46', 38, 'sai')


def shell_ball(mask):
    def draw(c, x, y, r, P):
        a = tau * P.ph; B = c.part(SHELL, ell(x, y, r)); c.paint(GREEN, B - ell(x, y, r - 1.5), B)
        for i in range(5): c.paint(light(SHELL, .3), ell(x + cos(a + i * tau / 5) * r * .55, y + sin(a + i * tau / 5) * r * .55, r * .18), B)
        c.paint(light(SHELL, .3), ell(x, y, r * .2), B)
    return draw


def purple(c, x, y, P): turtle('#a45cf0', 40, 'staff')(c, x, y + 21, P)


def orange(c, x, y, P): # on a flying skateboard
    dive = P.act == 'dive'; y0 = y + 15
    c.part('#ff5a8a', line([(x - 17, y0 - 2 - 4 * dive), (x - 12, y0), (x + 12, y0 + 4 * dive), (x + 17, y0 - 2 + 6 * dive)], 3)); w = P.i % 2
    for s in (-9, 9): c.part('#fff0a8', ell(x + s, y0 + 4, 2.6), shade=False); c.dots('#ffb347', (x + s - 4 - w * 2, y0 + 5), (x + s - 6 - w * 2, y0 + 4))
    P.arms = .7 if P.arms is None else P.arms; turtle('#ff9a2e', 33, 'chucks')(c, x, y0 - 1, P)


# ---- the yellow mouse
def bolt_tail(c, x, y, S, P, f=-1):
    w = swing(P) * S * .03; q = [(x, y), (x + f * S * .16, y - S * .04), (x + f * S * .13, y - S * .16), (x + f * S * .3, y - S * .18 + w), (x + f * S * .27, y - S * .38 + w), (x + f * S * .42, y - S * .42 + w)]
    T = c.part(YELLOW, line(q, S * .05, S * .13)); c.paint('#a0642e', ell(x, y, S * .09), T)


MOUSE = dict(col=YELLOW, ears='mouse', blush=None, nose='#4a2438', r=.27, bw=.2, bh=.2, skin=lambda c, x, y, r, P, H: c.paint('#f0443c', ell(x - r * .62, y + r * .45, r * .25) | ell(x + r * .88, y + r * .45, r * .25), H), back=lambda c, bx, by, S, P: bolt_tail(c, bx - S * .14, by + S * .06, S, P))


def zaps(c, x, y, r, P):
    for i in range(4):
        a = i * tau / 4 + P.i * 1.3; p = [(x + cos(a) * r, y + sin(a) * r), (x + cos(a + .15) * r * 1.2, y + sin(a + .15) * r * 1.2), (x + cos(a - .05) * r * 1.35, y + sin(a - .05) * r * 1.35), (x + cos(a + .1) * r * 1.6, y + sin(a + .1) * r * 1.6)]
        c.part('#fff6a0', line(p, 1.2), edge='#f0a020', shade=False)


def mouse(c, x, y, P):
    if P.act in ('stand', 'beam'):
        if P.act == 'beam': P.arms = .35; zaps(c, x, y - 30, 26, P)
        biped(c, x, y, 52, P, dict(MOUSE, hy=.66, r=.26)); return
    quad(c, x + 2, y, 42, P, dict(MOUSE, back=None, r=.3, hx=.26, hy=.52, bl=.34, bh=.23, mid=lambda c, bx, by, S, P: c.paint('#a0642e', ell(bx - S * .16, by - S * .2, S * .04, S * .08) | ell(bx, by - S * .22, S * .04, S * .08), None)))
    t = Pic(c.w, c.h); bolt_tail(t, x - 16, y - 20, 42, P); c.under(t)


def mouse_cloud(c, x, y, P):
    q = flap(P) * 1.2
    for i in range(3):
        a = x - 14 + i * 15; d = (P.i * 3 + i * 5) % 9
        c.part('#fff6a0', line([(a + 3, y + 25), (a - 1, y + 30 + d / 2), (a + 3, y + 31 + d / 2), (a - 1, y + 37 + d)], 1.8), edge='#f0a020', shade=False)
    P.moves = 0; P.arms = 1 if P.act == 'attack' else .25; biped(c, x + 3, y + 15 + q, 46, P, dict(MOUSE, hy=.66))
    if P.act == 'attack': zaps(c, x + 4, y - 14, 17, P)
    B = c.part('#8d93b8', ell(x - 22, y + 15, 12, 9), ell(x + 23, y + 15, 12, 9), ell(x, y + 17, 26, 9), ell(x - 8, y + 11, 11, 8), ell(x + 12, y + 12, 10, 7)); c.paint('#c3c8e0', ell(x - 24, y + 11, 6, 3) | ell(x + 14, y + 8, 6, 2.5), B)
    eye(c, x - 4, y + 16, 9, P.mood); eye(c, x + 8, y + 16, 9, P.mood); c.dots('#4a4a70', (x - 6, y + 12), (x - 5, y + 13), (x - 4, y + 13), (x + 10, y + 12), (x + 9, y + 13), (x + 8, y + 13))


def mouse_mini(c, x, y, P):
    w = P.i % 2; c.dots(YELLOW, *[(x + a, y + b) for a in range(-2, 3) for b in (-1, 0, 1, 2)]); c.dots('#3a2a33', (x - 2, y - 4), (x + 2, y - 4), (x - 1, y), (x + 1, y)); c.dots(YELLOW, (x - 2, y - 3), (x + 2, y - 3), (x - 2, y - 2), (x + 2, y - 2)); c.dots('#f0443c', (x - 2, y + 1), (x + 2, y + 1)); c.dots('#fff6a0', (x - 4, y + w), (x + 4, y + 1 - w))


# ---- the alien: a long shiny head, no eyes, and a very big grin
def grin(c, x, y, r, P, f=1):
    o = r * (.42 if P.act == 'attack' else .24); m = ell(x + f * r * .5, y + r * .42, r * .62, o + 1)
    c.part('#241a33', m, rim=False, shade=False)
    for t in range(-2, 3):
        c.dots('#ffffff', *[(x + f * r * .5 + t * max(2, round(r * .22)) + a, y + r * .42 - o + b) for a in ((0, 1) if r > 9 else (0,)) for b in range(max(1, round(o * .7)))]); c.dots('#dfe6f5', *[(x + f * r * .5 + t * max(2, round(r * .22)) + 1 + a, y + r * .42 + o - b) for a in ((0,) if r > 9 else ()) for b in range(max(1, round(o * .5)))])
    if P.act == 'attack' and r > 8: c.part('#c9a0b8', line([(x + f * r * .5, y + r * .45), (x + f * r * 1.15, y + r * .5)], r * .22)); c.dots('#ffffff', (x + f * r * 1.2, y + r * .4), (x + f * r * 1.2, y + r * .6))


def alien_head(c, x, y, r, P, f=1, long=2.0):
    H = c.part(ALIEN, line(curve((x + f * r * .35, y + r * .1), (x - f * r * .7, y - r * .9), (x - f * r * long, y - r * .55), 12), r * 1.7, r * .8), ell(x + f * r * .35, y + r * .25, r * .85, r * .72), edge='#1c1a2e')
    c.paint('#8ea6d8', line(curve((x + f * r * .5, y - r * .5), (x - f * r * .5, y - r * 1.15), (x - f * r * long * .85, y - r * .75), 10), r * .22), H)
    c.paint('#ff9cc4', ell(x + f * r * .1, y + r * .4, r * .16, r * .1), H); grin(c, x, y, r, P, f)
    if P.mood in ('happy', 'hurt'): eye(c, x + f * r * .3, y - r * .2, r, P.mood, '#dfe6f5'); eye(c, x + f * r * .85, y - r * .2, r, P.mood, '#dfe6f5', side=-1)


def alien_tail(c, a, b, d, w=4):
    q = curve(a, b, d, 14); T = c.part(ALIEN, line(q, w, w * .5), edge='#1c1a2e')
    for i in range(1, len(q), 2): c.paint(RIB, ell(q[i][0], q[i][1], 1, w * .3), T)
    v = math.atan2(d[1] - b[1], d[0] - b[0]); c.part('#c3cfe8', poly((d[0] + cos(v + 1.6) * w * .7, d[1] + sin(v + 1.6) * w * .7), (d[0] + cos(v) * w * 2.2, d[1] + sin(v) * w * 2.2), (d[0] + cos(v - 1.6) * w * .7, d[1] + sin(v - 1.6) * w * .7)))


def ribs(c, bx, by, bl, bh, B):
    for i in range(-2, 3): c.paint(RIB, ell(bx + i * bl * .32, by + bh * .15, max(.8, bl * .06), bh * .6), B)


def alien_run(c, x, y, P):
    S = 36; w = swing(P); bob = abs(w) * 1.5 * P.moves; bx, by = x - 3, y - 14 - bob; col = ALIEN
    alien_tail(c, (bx - 9, by - 2), (bx - 20, by + 2), (bx - 19, by - 17 + w * 3), 4)
    for near in (0, 1):
        for i, s in enumerate((-1, 1)):
            q = swing(P, 1, .5 * (near ^ i)) * 5 * P.moves; k = (bx + s * 8 + s * 4 + q * .5, y - 8)
            c.part(col if near else dark(col, .3), line([(bx + s * 8, by + 2), k, (bx + s * 9 + q, y - 1)], 4, 3), edge='#1c1a2e'); c.dots('#c3cfe8', (bx + s * 9 + q + 2, y), (bx + s * 9 + q + 3, y))
    for i in (-1, 0, 1): c.part(RIB, line([(bx + i * 6, by - 5), (bx + i * 6 - 4, by - 11)], 2.4), edge='#1c1a2e')
    B = c.part(col, ell(bx, by, 13, 7), edge='#1c1a2e'); ribs(c, bx, by, 13, 7, B)
    alien_head(c, x + 9 + P.lunge * 4, by - 9 - P.rear * 6, 9, P)


def alien_stand(c, x, y, P):
    h = 42 * min(1.08, max(.85, P.sq)); w = swing(P); bx, by = x + P.lunge * 3, y - h * .38; col = ALIEN
    alien_tail(c, (bx - 5, by + 6), (bx - 22, by + 10), (bx - 20, by - 12 + w * 3), 5)
    for i in (-1, 1): q = w * i * 3 * P.moves; c.part(col, line([(bx + i * 4, by + 6), (bx + i * 7 + q + 2, by + 11), (bx + i * 6 + q, y - 2)], 5, 3.4), edge='#1c1a2e'); c.part(col, ell(bx + i * 6 + q + 2, y - 1.5, 4, 2), edge='#1c1a2e')
    for i in (-1, 0): c.part(RIB, line([(bx - 5, by - 3 + i * 6), (bx - 13, by - 8 + i * 6)], 3), edge='#1c1a2e')
    B = c.part(col, ell(bx, by, 8, 11), edge='#1c1a2e')
    for i in range(-2, 3): c.paint(RIB, ell(bx + 1, by + i * 4, 5, .8), B)
    a = P.arms or 0
    for i in (-1, 1):
        e = (bx + i * 14, by + 5 - a * 24 + w * i * 2 * P.moves)
        if P.tip: e = (P.tip[0] - (i < 0) * 6, P.tip[1] + (i < 0) * 6)
        m = (bx + i * 13, by - 4 - a * 6) if not P.tip else ((bx + e[0]) / 2, min(by, e[1]) - 8)
        c.part(col, line(curve((bx + i * 6, by - 6), m, e), 4, 3), edge='#1c1a2e'); [c.dots('#c3cfe8', (e[0] + cos(t) * 3, e[1] + sin(t) * 3)) for t in (-1.9, -1, -.2, .6)]
    alien_head(c, bx + 3, by - 17, 10, P)


def alien_queen(c, x, y, P): # looks left; its tail comes over the top and stabs
    col = ALIEN; sw = swing(P); x += 2; t = P.tip or (x + 48, y - 74 + sw * 4); ap = P.apex if P.tip else (x + 62, y - 30)
    alien_tail(c, (x + 18, y - 30), (ap[0] + 14, ap[1]) if P.tip else ap, t, 11)
    for i, a in enumerate((20, -16, 8, -26)):
        q = swing(P, 1, .5 * (i % 2)) * 5 * P.moves; c.part(col if i > 1 else dark(col, .3), line([(x + a * .7, y - 32), (x + a + 8, y - 18), (x + a + q, y - 3)], 9, 5), edge='#1c1a2e'); c.part(col if i > 1 else dark(col, .3), ell(x + a + q - 3, y - 2, 6, 3), edge='#1c1a2e')
    for i in range(4): c.part(RIB, line([(x + 2 + i * 8, y - 46), (x + 12 + i * 8, y - 62 + i * 3)], 5, 3), edge='#1c1a2e')
    B = c.part(col, ell(x + 6, y - 38, 26, 15, -.15), ell(x - 10, y - 46, 14, 14), edge='#1c1a2e')
    for i in range(-3, 4): c.paint(RIB, ell(x + 6 + i * 7, y - 37, 1.2, 9), B)
    for s, d in ((0, 0), (8, 5)): c.part(col, line([(x - 14 + s, y - 44), (x - 26 + s, y - 36 + d), (x - 30 + s, y - 46 + d + sw * 2)], 5, 3), edge='#1c1a2e')
    hx, hy = x - 24, y - 64 - abs(sw) * P.moves
    H = c.part(col, poly((hx - 6, hy - 6), (hx + 6, hy - 26), (hx + 20, hy - 34), (hx + 24, hy - 22), (hx + 38, hy - 24), (hx + 34, hy - 10), (hx + 42, hy), (hx + 26, hy + 6), (hx + 6, hy + 10)), edge='#1c1a2e')
    for a, b in ((20, -30), (35, -20), (38, -2)): c.paint('#8ea6d8', line([(hx + 4, hy - 4), (hx + a, hy + b)], 1.6), H)
    c.part('#ffd84f', poly((hx + 12, hy - 34), (hx + 11, hy - 46), (hx + 17, hy - 41), (hx + 22, hy - 48), (hx + 26, hy - 40), (hx + 32, hy - 43), (hx + 29, hy - 31)))
    c.part(col, ell(hx, hy + 2, 15, 13), ell(hx - 6, hy + 8, 13, 9), edge='#1c1a2e'); c.paint('#ff9cc4', ell(hx + 8, hy + 6, 3, 2)); grin(c, hx + 2, hy + 3, 15, P, -1)
    if P.mood in ('happy', 'hurt'): eye(c, hx - 12, hy - 1, 12, P.mood, '#dfe6f5'); eye(c, hx, hy - 1, 12, P.mood, '#dfe6f5', side=-1)


def hugger(c, x, y, P): # with its bag of eggs
    col = '#e8c79a'; w = flap(P); s = min(1.15, max(.7, P.sq))
    c.part(col, line(curve((x - 8, y), (x - 22, y - 4), (x - 21, y + 12 + w * 3)), 4, 2))
    for i in range(4):
        for f in (-1, 1): a = x - 7 + i * 5; c.part(col if f > 0 else dark(col, .15), line([(a, y), (a + f * 5, y - 8 - w * 3 * f), (a + f * 7, y + 5 + w * 2 * f)], 2.6, 1.8))
    B = c.part(col, ell(x + 1, y, 13 * s, 10 * s)); c.paint(dark(col, .15), ell(x - 6, y - 5, 4, 1) | ell(x - 7, y - 1, 3, 1), B); face(c, x + 2, y, 10, P.mood, mouth='open' if P.act == 'attack' else 'smile')


def burster(c, x, y, P):
    col = '#f0cf9e'; w = swing(P); c.part(col, line(curve((x + 2, y - 4), (x - 8, y - 2 - w * 2), (x - 12, y - 8 + w * 2)), 6, 2.5))
    hx, hy = x + 4, y - 11 + w * P.moves; c.part(col, line([(x, y - 4), (hx - 1, hy + 2)], 9)); H = c.part(col, ell(hx - 1, hy, 8, 6.5)); c.part(col, ell(hx + 5, y - 5, 2.4, 1.6)); eye(c, hx + 1, hy - 2, 7, P.mood); eye(c, hx + 5, hy - 2, 7, P.mood)
    c.part('#7a2a44', ell(hx + 3, hy + 3, 4.5, 1.8), rim=False, shade=False); c.dots('#ffffff', (hx, hy + 2), (hx + 2, hy + 2), (hx + 4, hy + 2), (hx + 6, hy + 2)); c.paint('#ff8fb0', ell(hx - 4, hy + 2, 1.5, 1), H)


# ---- the plumber and friends
def plumber_spec(cap, r=.26):
    def hat(c, x, y, r, P):
        C = c.part(cap, ell(x - r * .05, y - r * .62, r * 1.05, r * .55)); c.part(dark(cap, .1), ell(x + r * .62, y - r * .4, r * .75, r * .2)); c.part('#ffffff', ell(x + r * .1, y - r * .78, r * .24), rim=False, shade=False); c.paint(cap, star(x + r * .1, y - r * .76, r * .2)); return C
    def skin(c, x, y, r, P, H): c.paint('#5a3324', ell(x - r * .92, y - r * .05, r * .3, r * .5), H)
    def front(c, bx, by, S, P): pass
    def overall(c, bx, by, S, P, B):
        c.paint('#3f5fd8', {p for p in B if p[1] > by - S * .02} | {p for p in B if S * .06 < abs(p[0] - bx - 1) < S * .11}, B); c.dots('#ffe45c', (bx - S * .08, by), (bx + S * .1, by), (bx - S * .08 + 1, by), (bx + S * .1 + 1, by))
    return dict(col='#ffd2ac', body=cap, arm=cap, hand='#ffffff', leg='#3f5fd8', foot='#7a4a2a', hat=hat, skin=skin, mid=overall, nose=None, blush='#ff9c8c', r=r, wide=1.05, bw=.19, bh=.2, aw=.11)


def tash(c, x, y, r):
    c.part('#5a3324', ell(x + r * .02, y + r * .42, r * .36, r * .17), ell(x + r * .55, y + r * .42, r * .36, r * .17), rim=False, shade=False); c.part('#ffb08c', ell(x + r * .32, y + r * .2, r * .27, r * .22), edge='#c9705a')


def plumber(c, x, y, P):
    q = min(1.03, max(.82, P.sq)); P.sq = q; s = plumber_spec('#f0343c'); biped(c, x, y, 66, P, s)
    r = 66 * .26; tash(c, x + P.lunge * 10 + 1, y - 66 * q * .7 - abs(swing(P)) * 2 * P.moves, r)


def flying_plumber(c, x, y, P): # the green brother with a cape
    f = P.face; w = flap(P); t = Pic(c.w, c.h)
    t.part('#ffd84f', poly((x + 2, y - 8), (x - 12, y - 10 - w * 5), (x - 34, y - 8 - w * 12), (x - 38, y + 4 - w * 6), (x - 26, y + 6 - w * 2), (x - 6, y + 10)))
    t.part('#3f5fd8', line([(x - 4, y + 4), (x - 16, y + 7), (x - 23, y + 6 + w * 2)], 7, 5.5)); t.part('#7a4a2a', ell(x - 26, y + 5 + w * 2, 3.5, 5))
    B = t.part('#3fb84a', ell(x - 2, y + 2, 11, 8)); t.paint('#3f5fd8', {p for p in B if p[0] < x - 1 or p[1] > y + 5}, B)
    P.arms = 0; t.part('#3fb84a', line([(x + 4, y + 4), (x + 21, y + 6)], 5)); t.part('#ffffff', ell(x + 24, y + 6, 3.6))
    s = plumber_spec('#3fb84a'); head(t, x + 9, y - 8, 11, P, s); tash(t, x + 9, y - 8, 11)
    if f < 0: t.mirror(x)
    c.over(t)


def mushroom(c, x, y, P): # tiny and grumpy
    w = P.moves * (P.i % 2); c.dots('#4a2a22', (x - 3 - w, y), (x - 2 - w, y), (x + 2 + w, y), (x + 3 + w, y)); c.part('#f5dcb0', ell(x, y - 3, 3, 2.4)); B = c.part('#a8622e', ell(x, y - 6, 5.5, 3.4)); c.dots('#ffffff', (x - 2, y - 5), (x + 2, y - 5)); c.dots('#2c1738', (x - 1, y - 5), (x + 3, y - 5), (x - 2, y - 7), (x - 1, y - 6), (x + 3, y - 6), (x + 4, y - 7))


def shroom_fly(c, x, y, P): # the bigger one, with wings
    if P.act == 'ball': B = c.part('#a8622e', ell(x, y, 10)); a = tau * P.ph; c.paint('#f5dcb0', ell(x + cos(a) * 5, y + sin(a) * 5, 3.4), B); eye(c, x - 2, y, 7); eye(c, x + 3, y, 7); return
    w = flap(P)
    for s in (-1, 1): c.part('#ffffff', ell(x + s * 17, y - 5 - w * 5, 8, 4.5, s * (-.4 - w * .5)), ell(x + s * 15, y - w * 3, 6, 3.4, s * -.2))
    for s in (-1, 1): c.part('#4a2a22', ell(x + s * 5, y + 14, 4.5, 2.8))
    c.part('#f5dcb0', ell(x, y + 7, 8, 7)); B = c.part('#a8622e', ell(x, y - 4, 15, 10)); c.paint(light('#a8622e', .25), ell(x - 6, y - 9, 4, 2), B)
    for s in (-1, 1): c.part('#ffffff', ell(x + 1 + s * 4.5, y + 1, 3, 4.2), rim=False, shade=False); c.dots('#2c1738', *[(x + 1 + s * 3.5, y + b) for b in (0, 1, 2)]) if P.mood == 'open' else eye(c, x + 1 + s * 4, y + 1, 7, P.mood, side=-s); c.part('#2c1738', line([(x + 1 + s * 2, y - 2), (x + 1 + s * 8, y - 5)], 1.8), rim=False, shade=False)
    c.part('#7a2a34', ell(x + 1, y + 8, 4, 2.4 if P.act == 'attack' else 1), rim=False, shade=False); c.dots('#ffffff', (x - 2, y + 7), (x + 4, y + 7))


def spiky(c, x, y, P):
    s = dict(col='#ffcf5a', back='#ee3f46', ears=None, r=.29, hx=.38, hy=.4, bl=.4, bh=.3, lw=.14, nose=None); quad(c, x - 1, y, 18, P, s)
    for a in (-7, -3, 1): c.dots('#ffffff', (x + a - 1, y - 12), (x + a - 1, y - 11), (x + a, y - 11))


def piranha(c, x, y, P):
    h = 44 * P.sq; hd = P.eye or (x + 18, y - 34); hx, hy = hd[0] - 2, hd[1]
    q = curve((x, y - 10), (x - 14, y - h * .95), (hx - 9, hy + 1), 12); c.part('#4fbf4a', line(q, 6)); m = q[6]
    for s in (-1, 1): c.part('#4fbf4a', ell(m[0] + s * 8, m[1] + 8, 8, 3.6, s * .5))
    H = c.part('#f0343c', ell(hx, hy, 15, 14)); o = 7 if P.act == 'attack' else 4 + swing(P) * 1.5
    for a, b in ((-8, -6), (0, -11), (-9, 4), (-3, -2), (-2, 9)): c.paint('#ffffff', ell(hx + a, hy + b, 2.4), H)
    J = poly((hx - 1, hy + 1), (hx + 20, hy - o - 3), (hx + 20, hy + o + 4)); c.paint('#5a1a2c', J, H)
    for s in (-1, 1):
        c.part('#ffffff', line([(hx - 1, hy + 1), (hx + 12, hy + 1 + s * o)], 4))
        for t in (.45, .75): c.dots('#ffffff', (hx + 13 * t + 1, hy + 1 + s * (o * t - 3)), (hx + 13 * t + 2, hy + 1 + s * (o * t - 3)))
    if P.mood != 'open': eye(c, hx - 1, hy - 7, 12, P.mood)


def pipe(c, x, y, up=1.0):
    h = round(13 * up); 
    if h < 2: return
    B = c.part('#3fb84a', {(i, j) for i in range(x - 13, x + 14) for j in range(y - h, y + 1)}); T = c.part('#3fb84a', {(i, j) for i in range(x - 16, x + 17) for j in range(y - h - 4, y - h + 3)}); c.paint('#a8f090', {p for p in B | T if p[0] in (x - 10, x - 9, x - 7)}, B | T)


def dino(c, x, y, P): # the green egg layer
    N = c.part('#c99a5a', ell(x, y - 4, 25, 5.5)); c.paint('#a87840', {p for p in N if (p[0] * 3 + p[1] * 5) % 7 < 2}, N); col = '#5cc84f'
    if P.act == 'hide': spotted_egg(c, x, y - 15, 13, P); return
    w = P.arms or 0; bob = swing(P) * .7; c.part(col, poly((x - 8, y - 12), (x - 23, y - 9 + bob), (x - 10, y - 4))); B = c.part(col, ell(x - 1, y - 11, 12, 9)); c.paint('#ffffff', ell(x + 4, y - 8, 8, 7), B); c.part('#f0343c', ell(x - 5, y - 17, 6, 4.5)); c.dots('#ffffff', (x - 7, y - 19), (x - 6, y - 19), (x - 3, y - 17))
    c.part(col, line([(x + 3, y - 15), (x + 5, y - 24 + bob)], 9)); hx, hy = x + 6, y - 25 + bob
    for i in range(3): c.part('#f0343c', ell(hx - 7 - (i == 1), hy - 3 + i * 4, 2.2))
    c.part('#ffffff', ell(hx + 1, hy + 3, 7, 5)); c.part(col, ell(hx, hy, 7, 6), ell(hx + 9, hy + 2, 8, 6.5)); c.dots('#2c6a2a', (hx + 14, hy - 1), (hx + 11, hy - 2))
    for s in (-2, 4): c.part('#ffffff', ell(hx + s, hy - 6, 3, 4.6)); eye(c, hx + s + 1, hy - 5, 5 if P.mood == 'open' else 8, P.mood)
    c.part(col, line([(x + 4, y - 13), (x + 10, y - 11 - w * 6)], 3.4))


def spotted_egg(c, x, y, r, P):
    a = tau * P.ph * (P.act == 'ball'); B = c.part('#fffdf0', ell(x, y + r * .1, r * .88, r), ell(x, y + r * .25, r * .95, r * .82))
    for i in range(4): c.paint('#4fbf4a', ell(x + cos(a + i * tau / 4 + .4) * r * .6, y + sin(a + i * tau / 4 + .4) * r * .62, r * .24), B)


def rocket(c, x, y, P): # the black rocket with a face
    d = P.act == 'dive'; t = Pic(c.w, c.h); a = .85 if d else .1 + flap(P) * .08; X = lambda u, v: (x + u * cos(a) - v * sin(a), y + u * sin(a) + v * cos(a))
    for i in range(3): t.part(['#ffe45c', '#ffb347', '#f0563c'][i], ell(*X(-21 - i * 4 - P.i % 2, (i - 1) * 2), 5 - i), rim=i == 2, shade=False)
    t.part('#dfe4f0', poly(X(-17, -11), X(-12, -11), X(-12, 11), X(-17, 11))); B = t.part('#3a3a52', ell(*X(5, 0), 12, 11, a), poly(X(-12, -11), X(5, -11), X(5, 11), X(-12, 11)), edge='#1c1a2e'); t.paint('#7f86a8', line([X(-8, -7), X(8, -8)], 2), B)
    p, q = X(7, -2), X(1, 5); t.part('#ffffff', ell(*p, 4, 5, a), rim=False, shade=False); eye(t, p[0] + 1, p[1], 7 if P.mood == 'open' else 11, P.mood); t.part('#f0343c', line([X(1, 7), X(9, 5)], 1.6), rim=False, shade=False); t.part('#ffffff', line([X(-6, 4), X(-4, 11)], 5)); t.part('#ffffff', ell(*X(-3, 12), 3.6)); c.over(t)


def squid(c, x, y, P):
    q = flap(P); col = '#f4f8ff'
    if P.act == 'ball': ball(c, x, y, 9, P, col); return
    for i in range(-2, 3): c.part(col, line([(x + i * 5, y + 4), (x + i * 5.5, y + 13 + (abs(i) % 2) * 3 - q * 2)], 4, 3.2))
    B = c.part(col, poly((x - 17, y - 1), (x, y - 19 - q), (x + 17, y - 1), (x + 11, y + 6), (x - 11, y + 6)), ell(x, y - 3, 11, 9)); M = c.part('#3a3a52', ell(x, y, 11, 4.6), rim=False, shade=False)
    for s in (-1, 1): c.part('#ffffff', ell(x + 1 + s * 5, y, 3, 3.4), rim=False, shade=False); eye(c, x + 1 + s * 5, y, 5 if P.mood == 'open' else 8, P.mood, side=-s)


def boo(c, x, y, P):
    q = flap(P); B = c.part('#ffffff', ell(x, y - 2, 16, 15), poly((x - 14, y + 2), (x - 23, y + 5 + q * 2), (x - 9, y + 12)), ell(x + 14, y + 3, 4.5, 3.4, -.5), ell(x + 2, y + 13, 4, 3)); a = P.act == 'attack'
    for s in (-1, 1): eye(c, x + 4 + s * 5, y - 6, 12, P.mood, side=-s); c.part('#2c1738', line([(x + 4 + s * 2, y - 10), (x + 4 + s * 7, y - 13)], 1.6), rim=False, shade=False) if P.mood == 'open' else None
    M = c.part('#8a1f3c', ell(x + 4, y + 4, 8, 6 if a else 4), rim=False, shade=False); c.part('#ff7a9c', ell(x + 5, y + 8, 4, 5), edge='#c23a60'); c.dots('#ffffff', *[(x - 2 + i * 4, y + (0 if a else 1) + j) for i in range(4) for j in (0, 1)])


def king(c, x, y, P): # the spiky turtle king in his flying bowl
    w = P.wings
    if P.act == 'hide': B = c.part('#4a9a4a', ell(x, y + 2, 19, 20)); [c.part('#fff3d0', poly((x + a - 3, y + b), (x + a, y + b - 8), (x + a + 3, y + b))) for a, b in ((0, -8), (-10, 0), (10, 0), (0, 5), (-8, 13), (8, 13))]; return
    for s in (-1, 1):
        if w > .05: h = (x + s * (14 + 24 * w), y + 4 + 14 * w + swing(P) * 2); c.part('#ffc95a', line([(x + s * 12, y + 2), (x + s * (16 + 14 * w), y - 2), h], 9, 8)); c.part('#3a3a52', line([(h[0] - 4, h[1] - 4), (h[0] + 4, h[1] - 6)], 4)); c.part('#ffc95a', ell(*h, 6)); [c.dots('#ffffff', (h[0] + a, h[1] + 7), (h[0] + a, h[1] + 6)) for a in (-4, 0, 4)]
    c.part('#4a9a4a', ell(x, y - 2, 18, 15)); [c.part('#fff3d0', poly((x + s * 15, y - 10 + b), (x + s * 24, y - 12 + b), (x + s * 16, y - 4 + b))) for s in (-1, 1) for b in (0, 8)]
    c.part('#ff7a2e', *[poly((x + a - 5, y - 24), (x + a * 1.5, y - 37), (x + a + 5, y - 24)) for a in (-6, 0, 6)]); [c.part('#fff3d0', line(curve((x + s * 11, y - 23), (x + s * 18, y - 25), (x + s * 18, y - 32)), 5, 2)) for s in (-1, 1)]
    H = c.part('#ffc95a', ell(x, y - 15, 15, 13)); c.part('#ffe6b0', ell(x, y - 8, 11, 7)); [c.dots('#a8743f', (x + s * 3, y - 11)) for s in (-1, 1)]
    for s in (-1, 1): c.part('#ffffff', ell(x + s * 6, y - 18, 3.6, 3.8), rim=False, shade=False); eye(c, x + s * 5, y - 18, 7 if P.mood == 'open' else 10, P.mood, side=-s); c.part('#ff7a2e', line([(x + s * 2, y - 21), (x + s * 10, y - 25)], 2.4), rim=False)
    c.part('#7a2a34', ell(x, y - 6, 7, 3), rim=False, shade=False); c.dots('#ffffff', (x - 5, y - 8), (x + 5, y - 8), (x - 5, y - 7), (x + 5, y - 7))
    B = c.part('#f4f8ff', {p for p in ell(x, y + 6, 23, 17) if p[1] > y + 5}); c.part('#f0343c', ell(x, y + 6, 24, 3.4)); c.paint('#ffb347', ell(x, y + 19, 9, 3), B); [eye(c, x + s * 8, y + 13, 10, 'open') for s in (-1, 1)]


def spike_ball(c, x, y, P):
    r = 13; [c.part('#dfe4f0', poly((x + cos(a - .2) * r, y + sin(a - .2) * r), (x + cos(a) * (r + 8), y + sin(a) * (r + 8)), (x + cos(a + .2) * r, y + sin(a + .2) * r))) for a in (i * tau / 8 + P.ph * .8 for i in range(8))]
    B = c.part('#3a3a52', ell(x, y, r + 1), edge='#1c1a2e'); c.paint('#7f86a8', ell(x - 5, y - 6, 3, 2), B)
    for s in (-1, 1): c.part('#ffffff', ell(x + s * 5, y - 1, 3.6, 4.4), rim=False, shade=False); eye(c, x + s * 4.5, y, 7 if P.mood == 'open' else 9, P.mood, side=-s)
