# The cute set. Ground animals: (x, y) is between the feet. Fliers: (x, y) is the middle.
# P: ph 0-1 through the loop, k 0-1 through the animation, act, mood, sq height against normal, tip where a reach ends
from draw import *


def swing(P, n=1, o=0): return sin(tau * (P.ph * n + o))


def legs(c, x, y, span, up, w, col, P, foot=None, lift=1.0):
    for near in (0, 1):
        for i, s in enumerate((-1, 1)):
            q = swing(P, 1, .5 * (near ^ i)) * lift if P.moves else 0
            fx, fy = x + s * span + near * w * .5 - w * .25 + q * up * .4, y - max(0, sin(tau * (P.ph + .5 * (near ^ i)) + pi / 2)) * up * .3 * lift * P.moves
            leg = line([(x + s * span * .9, y - up), (fx, fy - w * .4)], w)
            c.part(col if near else dark(col, .2), leg)
            if foot: c.paint(foot if near else dark(foot, .2), ell(fx, fy, w * .75, w * .55), leg)


# A side view on four legs.
def quad(c, x, y, S, P, s):
    S2 = S * min(1.1, max(.85, P.sq)); bob = abs(swing(P)) * S * .04 * P.moves
    bx, by = x - S * .08, y - S2 * .42 - bob; hx, hy = x + S * s.get('hx', .3) + P.lunge * S * .12, y - S2 * s.get('hy', .66) - bob * .5 - P.rear * S * .16
    col, r = s['col'], S * s.get('r', .27); bl, bh = S * s.get('bl', .36), S * s.get('bh', .21)
    t = s.get('tail'); tx, ty, w = bx - bl * .9, by - bh * .2, swing(P, 1)
    if t == 'fluffy':
        q = curve((tx, ty), (tx - S * .3, ty + S * .02), (tx - S * .32, ty - S * (.32 + .06 * w)), 8)
        T = c.part(col, line(q, S * .1, S * .1), *[ell(a, b, S * (.06 + .1 * sin(pi * (i + 1) / 10))) for i, (a, b) in enumerate(q)]); c.paint(s['tip'], ell(q[-1][0], q[-1][1] - S * .03, S * .15, S * .12), T)
    elif t == 'curl': c.part(col, line(curve((tx, ty), (tx - S * .28, ty), (tx - S * .2, ty - S * (.25 + .05 * w))), S * .08, S * .06))
    elif t == 'puff': c.part(s.get('tip', col), ell(tx - S * .02, ty - S * .05, S * .09))
    elif t == 'flow':
        for i, q in enumerate(s['hair']): c.part(q, line(curve((tx, ty), (tx - S * .28, ty - S * .1 + i * 2), (tx - S * (.22 + .05 * w), ty + S * (.1 + i * .07))), S * .08, S * .04), rim=i == 0)
    if t == 'spikes' and 'back' not in s: s = dict(s, back=s['spikes'])
    legs(c, bx, y, bl * .72, S2 * .3 + bob, S * s.get('lw', .12), s.get('leg', col), P, s.get('foot'))
    B = c.part(col, ell(bx, by, bl, bh), ell(bx + bl * .7, by - bh * .3, bh * .9))
    if 'belly' in s: c.paint(s['belly'], ell(bx + bl * .1, by + bh * .75, bl * .8, bh * .5), B)
    for a, b, q in s.get('spots', ()): c.paint(s['spot'], ell(bx + bl * a, by + bh * b, S * q), B)
    if s.get('back'):
        for i in range(9):
            a = pi * (1.02 + .1 * i); c.part(s['back'], poly((bx + cos(a - .2) * bl * .8, by + sin(a - .2) * bh * .8), (bx + cos(a) * bl * 1.3, by + sin(a) * bh * 1.75), (bx + cos(a + .2) * bl * .8, by + sin(a + .2) * bh * .8)), shade=False)
        c.part(s['back'], ell(bx - bl * .1, by - bh * .25, bl * .95, bh * .95) - ell(bx + bl * .3, by + bh, bl * 1.3, bh * .8))
    s.get('mid') and s['mid'](c, bx, by, S, P)
    head(c, hx, hy, r, P, s)


def head(c, x, y, r, P, s, f=1):
    col = s.get('face', s['col'])
    s.get('behind') and s['behind'](c, x, y, r, P)
    ears(c, x - r * .1 * f, y, r, s.get('ears'), s['col'], s.get('inner', '#ff9cc4'), f, swing(P) * r * .12)
    H = c.part(col, ell(x, y, r * s.get('wide', 1.1), r))
    if 'cheeks' in s: c.paint(s['cheeks'], ell(x - r * .62, y + r * .62, r * .7, r * .5) | ell(x + r * .9, y + r * .62, r * .7, r * .5), H)
    if 'muzzle' in s: c.paint(s['muzzle'], ell(x + f * r * .16, y + r * .48, r * .48, r * .36), H)
    if 'patch' in s: c.paint(s['patch'], ell(x + f * r * .58, y + r * .05, r * .3, r * .36), H)
    s.get('skin') and s['skin'](c, x, y, r, P, H)
    face(c, x, y, r, P.mood, f, s.get('blush', '#ff8fb0'), 'open' if P.act == 'attack' else 'smile', s.get('nose', '#4a2438'), s.get('gap', .42))
    s.get('hat') and s['hat'](c, x, y, r, P)


# A front view on two legs, with a big head.
def biped(c, x, y, S, P, s):
    q = min(1.12, max(.85, P.sq)); w = swing(P); bob = abs(w) * S * .03 * P.moves; lean = P.lunge * S * .1
    r = S * s.get('r', .27); hx, hy = x + lean * 1.6 + S * .02, y - S * q * s.get('hy', .7) - bob; bx, by = x + lean * .7, y - S * q * .3 - bob; col = s['col']
    bw, bh = S * s.get('bw', .2), S * s.get('bh', .2); aw = S * s.get('aw', .1)
    s.get('back') and s['back'](c, bx, by, S, P)
    for i in (-1, 1):
        up = max(0, w * i) * S * .09 * P.moves; fx = x + i * S * .12 + w * i * S * .04 * P.moves
        c.part(s.get('leg', col), line([(bx + i * bw * .5, by + bh * .5), (fx, y - S * .05 - up)], S * s.get('lw', .12)))
        c.part(s.get('foot', col), ell(fx + S * .03, y - S * .035 - up, S * .1, S * .055))
    B = c.part(s.get('body', col), ell(bx, by, bw, bh))
    if 'belly' in s: c.paint(s['belly'], ell(bx + bw * .15, by + bh * .1, bw * .68, bh * .78), B)
    s.get('mid') and s['mid'](c, bx, by, S, P, B)
    for i in (-1, 1): # arms: hanging and swinging, or thrown up
        a = P.arms if P.arms is not None else 0; sw = w * i * .25 * P.moves
        ang = pi / 2 - i * (.75 + sw) - i * a * 1.7
        px, py = bx + i * bw * .8, by - bh * .5; h = (px + cos(ang) * S * .19, py + sin(ang) * S * .19)
        if i == 1 and P.tip: h = P.tip
        c.part(s.get('arm', col), line([(px, py), h], aw))
        c.part(s.get('hand', col), ell(*h, aw * .62))
        if i == 1: P.hand = h
    head(c, hx, hy, r, P, s)
    s.get('front') and s['front'](c, bx, by, S, P)


def sparkle(c, x, y, col='#fff3a8', big=1): c.dots(col, (x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1), *(((x - 2, y), (x + 2, y), (x, y - 2), (x, y + 2)) if big > 1 else ()))


def ladybug(c, x, y, P):
    w = P.moves * (P.i % 2); c.dots('#38203f', (x - 3 - w, y), (x + w, y), (x + 3 - w, y), (x - 4, y - 1), (x + 4, y - 1))
    B = c.part('#f2465a', ell(x, y - 4, 5, 4)); c.part('#4a2a4a', ell(x + 4, y - 4, 2.4, 2.6)); c.dots('#4a2a4a', (x - 1, y - 6), (x - 3, y - 4), (x, y - 3), (x - 1, y - 7))
    c.dots('#ffffff', (x + 5, y - 5), (x + 3, y - 5)); c.dots('#38203f', (x + 5, y - 8), (x + 6, y - 9)); c.dots('#ff9cc4', (x + 4, y - 3))


def hedgehog(c, x, y, P):
    quad(c, x - 1, y, 18, P, dict(col='#f6d2a8', back='#8a5a4a', ears='round', r=.27, hx=.36, hy=.42, bl=.42, bh=.3, lw=.13, nose='#4a2438', foot='#d99a78'))


def fox(c, x, y, P):
    quad(c, x + 1, y, 36, P, dict(col='#f58a3c', belly='#fff3e0', cheeks='#fff3e0', tail='fluffy', tip='#fff3e0', ears='point', inner='#5a2f3a', foot='#5a2f3a', r=.28, hx=.28))


def bear(c, x, y, P):
    def bow(c, x, y, r, P): c.part('#ff6fa8', poly((x - r * .9, y - r * 1.25), (x - r * .45, y - r * .95), (x - r * .9, y - r * .65)) | poly((x, y - r * 1.25), (x - r * .45, y - r * .95), (x, y - r * .65)))
    s = dict(col='#b97a4a', belly='#f0cfa0', muzzle='#f0cfa0', ears='round', inner='#f0a8b0', nose='#4a2438', hat=bow)
    if P.act == 'attack' and P.rear > .3: biped(c, x, y, 38, P, dict(s, r=.29))
    else: quad(c, x - 1, y, 34, P, dict(s, tail='puff', r=.31, hx=.28, bh=.24, lw=.16))


def octopus(c, x, y, P):
    h = 40 * min(1.1, max(.8, P.sq)); hx, hy = x + P.lunge * 6, y - h * .58; col = '#b88cf0'
    for i in range(-3, 4):
        w = swing(P, 1, i * .17) * 2; end = (x + i * 6 + w, y - 1 - abs(w) * .6 * P.moves)
        if P.tip and i in (2, 3): end = (P.tip[0] - (3 - i) * 5, P.tip[1] + (3 - i) * 3)
        elif P.arms and abs(i) == 3: end = (x + i * 5, y - h * (.5 + .55 * P.arms))
        c.part(dark(col, .1) if i % 2 else col, line(curve((hx + i * 3, hy + 7), (x + i * 6.5, (hy + y) / 2 + 2), end, 9), 5.5, 3)); c.dots('#ffd6f0', (end[0] - 1, end[1]))
    H = c.part(col, ell(hx, hy, 14, 13), ell(hx, hy + 5, 11, 8)); c.paint(light(col, .35), ell(hx - 7, hy - 7, 2.5, 2), H); c.paint('#9a6ad8', ell(hx + 6, hy - 9, 1.8) | ell(hx + 1, hy - 11, 1.4), H)
    face(c, hx, hy + 1, 13, P.mood, mouth='open' if P.act == 'attack' else 'smile')


def elephant(c, x, y, P):
    # looks to the left, like the original
    col = '#8fb4e8'; S = 82; sw = swing(P); x += 4
    for i, a in enumerate((-22, 14, -10, 26)):
        q = swing(P, 1, .5 * (i % 2)) * 4 * P.moves; L = c.part(col if i > 1 else dark(col, .2), line([(x + a, y - 24), (x + a + q, y - 6)], 15), ell(x + a + q, y - 5, 8.5, 5)); c.paint('#fff0f5', {p for p in L if p[1] > y - 3 and (p[0] - round(x + a + q)) % 5 < 3}, L)
    c.part(col, line(curve((x + 34, y - 45), (x + 47, y - 40 + sw * 3), (x + 43, y - 24)), 4, 3)); c.part('#5f7fc0', ell(x + 43, y - 23, 3.5, 4))
    B = c.part(col, ell(x + 4, y - 38, 34, 26))
    K = ell(x + 8, y - 50, 27, 16) & B; c.part('#ff8fc0', K, rim=False); c.paint('#ffe08a', {(u, v + 1) for u, v in K} - K | {(u, v + 2) for u, v in K} - K, B)
    for a in range(-2, 3): c.part('#ffffff', heart(x + 8 + a * 10, y - 52 + abs(a) * 2, 3.2), rim=False, shade=False)
    hx, hy, r = x - 24, y - 55 - abs(sw) * 1.5 * P.moves, 23
    c.part(dark(col, .08), ell(hx + 25, hy - 2 + sw, 15, 19)); c.part('#ffc2dc', ell(hx + 25, hy + sw, 9, 13), rim=False)
    # the trunk: hanging, or up and over to the tip
    t = P.tip
    if t and t[0] > hx - 34: t, P.apex = (hx - 34, min(t[1], hy + 6)), (hx - 26, min(P.apex[1], hy - 44))
    pts = curve((hx - 14, hy + 6), (hx - 26, hy + 26), (hx - 25 + sw * 3, hy + 34), 14) if not t else curve((hx - 10, hy + 2), P.apex, t, 26)
    H = c.part(col, ell(hx, hy, r * 1.02, r * .95))
    T = c.part(col, line(pts, 13, 7.5))
    for i in range(3, len(pts) - 1, 3): c.paint(dark(col, .16), ell(pts[i][0], pts[i][1], 1.2, 4.6, math.atan2(pts[i + 1][1] - pts[i - 1][1], pts[i + 1][0] - pts[i - 1][0])), T)
    c.paint(col, ell(hx - 6, hy + 2, 8, 6), T | H); c.part('#ffc2dc', ell(pts[-1][0], pts[-1][1], 2.6), rim=False)
    eye(c, hx - 9, hy - 5, 14, P.mood); eye(c, hx + 6, hy - 5, 14, P.mood); c.paint('#ff9cc4', ell(hx + 11, hy + 4, 3.5, 2.2) | ell(hx - 17, hy + 2, 2.5, 2), H)
    c.part('#ffe45c', poly((hx - 8, hy - 19), (hx - 9, hy - 30), (hx - 3, hy - 25), (hx + 1, hy - 32), (hx + 5, hy - 25), (hx + 11, hy - 30), (hx + 10, hy - 19)))


RAIN = ['#ff6b8a', '#ffb347', '#ffe45c', '#7be07b', '#6cc8ff', '#b88cf0']


def unicorn(c, x, y, P):
    def horn(c, x, y, r, P):
        for i, q in enumerate(RAIN[:1] + RAIN[4:] + RAIN[2:3]): c.part(q, ell(x - r * (.35 + .28 * i), y - r * (.85 - .3 * i), r * .34), shade=False)
        H = c.part('#ffd84f', poly((x + r * .05, y - r * .85), (x + r * .42, y - r * 1.95), (x + r * .55, y - r * .75))); c.paint('#fff3b0', {p for p in H if (p[1] * 2 + p[0]) % 7 < 2}, H)
    s = dict(col='#fff4fb', ears='point', muzzle='#ffd3e6', nose=None, hat=horn, hair=[RAIN[0], RAIN[2], RAIN[4], RAIN[5]], foot='#ffc93c', blush='#ff8fc0')
    if P.act in ('stand', 'beam'):
        P.arms = .35 if P.act == 'beam' else P.arms
        biped(c, x, y, 58, P, dict(s, r=.24, hy=.72, back=lambda c, bx, by, S, P: [c.part(q, line(curve((bx - 6, by + 4), (bx - 22, by - 2 + i * 2), (bx - 20 + swing(P) * 2, by + 10 + i * 4)), 5, 3), rim=i == 0) for i, q in enumerate(s['hair'])]))
    else: quad(c, x - 1, y, 44, P, dict(s, tail='flow', r=.27, hx=.36, hy=.7, bl=.4))


def deer(c, x, y, P):
    def antlers(c, x, y, r, P):
        for s in (-1, 1):
            a = [(x + s * r * .45, y - r * .8), (x + s * r * .9, y - r * 1.7), (x + s * r * .75, y - r * 2.7)]
            c.part('#a8743f', line(a, 3.4, 2.4), line([a[1], (x + s * r * 1.55, y - r * 2.15)], 2.6, 2), line([(x + s * r * .85, y - r * 2.1), (x + s * r * .3, y - r * 2.4)], 2.4, 2))
            for i, (p, q) in enumerate((a[2], (x + s * r * 1.55, y - r * 2.2), (x + s * r * .3, y - r * 2.45), a[1])):
                k = ['#ff7ab8', '#ffffff', '#ffd84f', '#8fd0ff'][(i + (s > 0)) % 4]; c.part(k, *[ell(p + cos(t * tau / 5 + .3) * 2.1, q + sin(t * tau / 5 + .3) * 2.1, 1.5) for t in range(5)], shade=False); c.dots('#ffb030' if k != '#ffd84f' else '#e8703c', (p, q))
    x += 3; q = min(1.05, max(.8, P.sq))
    P.sq = q; s = dict(col='#c98a52', belly='#fff0d8', muzzle='#fff0d8', ears='round', inner='#ffc2cf', nose='#4a2438', foot='#6b4030', spot='#ffe9c4', spots=[(-.5, -.45, .035), (-.1, -.6, .035), (.3, -.35, .035), (-.25, -.05, .03), (.05, -.15, .03)], tail='puff', tip='#fff0d8', r=.25, hx=.24, hy=.86, bl=.36, bh=.21, lw=.11, hat=antlers,
        mid=lambda c, bx, by, S, P: c.part('#c98a52', line([(bx + S * .22, by - S * .05), (bx + S * .3, by - S * .32)], S * .2), rim=False))
    quad(c, x, y, 52, P, s)


def hen(c, x, y, P):
    # sits on a nest; in armour it hides in its feathers
    N = c.part('#c99a5a', ell(x, y - 4, 25, 5.5)); c.paint('#a87840', {p for p in N if (p[0] * 3 + p[1] * 5) % 7 < 2}, N); c.paint('#e8c888', {p for p in N if (p[0] * 2 - p[1] * 3) % 11 == 0}, N)
    if P.act == 'hide': B = c.part('#fff6ea', ell(x, y - 13, 15, 11)); c.part('#f0dcc8', ell(x - 7, y - 12, 7, 6)); c.part('#f0dcc8', ell(x + 8, y - 12, 7, 6)); c.part('#ff5a6e', ell(x, y - 24, 2.4), ell(x - 3, y - 23, 2)); eye(c, x - 3, y - 17, 8, 'sleepy'); eye(c, x + 4, y - 17, 8, 'sleepy'); c.dots('#ffb030', (x, y - 15), (x + 1, y - 15)); return
    w = P.arms or 0; bob = swing(P) * .7
    c.part('#f0dcc8', poly((x - 12, y - 12), (x - 24, y - 24 + bob), (x - 22, y - 17), (x - 25, y - 13), (x - 14, y - 6)))
    c.part('#fff6ea', ell(x - 1, y - 11, 15, 9)); c.part('#fff6ea', ell(x + 8, y - 20 + bob, 8, 9)); c.part('#fff6ea', ell(x + 5, y - 12, 9, 8), rim=False)
    c.part('#f0dcc8', ell(x - 4, y - 12 - w * 5, 8, 5, .3 + w * .8))
    hx, hy = x + 9, y - 22 + bob
    c.part('#ff5a6e', ell(hx - 3, hy - 9, 2.4), ell(hx, hy - 10, 2.6), ell(hx + 3, hy - 9, 2.2)); c.part('#ffb030', poly((hx + 6, hy - 1), (hx + 13, hy + 2), (hx + 6, hy + 4))); c.part('#ff5a6e', ell(hx + 7, hy + 6, 1.8, 2.5))
    eye(c, hx + 3, hy - 1, 8, P.mood); c.paint('#ff9cc4', ell(hx, hy + 4, 2, 1.3))


def ball(c, x, y, r, P, col, tuft=None):
    a = tau * P.ph; B = c.part(col, ell(x, y, r)); c.paint(light(col, .5), ell(x + cos(a) * r * .5, y + sin(a) * r * .5, r * .22), B); face(c, x, y, r, 'happy' if P.mood == 'open' else P.mood)
    if tuft: c.part(tuft, ell(x - 2, y - r - 1, 1.6), ell(x + 1, y - r - 2, 1.8))


def caterpillar(c, x, y, P):
    cols = ['#8fdc6a', '#b8ec7a']; h = 40 * min(1.1, P.sq); hd = P.eye or (x + 24, y - 34)
    pts = curve((x - 12, y - 3), (x - 20, y - h * 1.45), (hd[0] - 4, hd[1] + 2), 9)
    for i, (a, b) in enumerate(pts): B = c.part(cols[i % 2], ell(a, b, 9 - i * .15)); c.paint('#ffe45c' if i % 2 else '#ff9cc4', ell(a - 4, b - 4, 1.6), B)
    r = 12; hx, hy = hd
    for s in (-1, 1): e = (hx + s * 7, hy - 19 + swing(P, 1, s * .1)); c.part('#5a8a3c', line([(hx + s * 4, hy - 9), e], 1.4), rim=False); c.part('#ff7ab8', ell(*e, 2.4))
    H = c.part(cols[1], ell(hx, hy, r * 1.08, r)); face(c, hx, hy, r, P.mood, mouth='open' if P.act == 'attack' else 'smile')
    c.part('#ff7ab8', *[ell(hx - 8 + cos(t * tau / 5) * 3, hy - 8 + sin(t * tau / 5) * 3, 2) for t in range(5)], shade=False); c.dots('#ffe45c', (hx - 8, hy - 8), (hx - 7, hy - 8))


def bunny(c, x, y, P):
    s = dict(col='#fff2f6', ears='long', r=.3, hx=.24, hy=.5, bl=.32, bh=.24, tail='puff', tip='#ffd0e2', nose='#ff6f9c', lw=.14, muzzle='#ffffff'); quad(c, x, y, 21, P, s)


# ---- fliers
def flap(P, n=1): return sin(tau * P.ph * n)


def chick(c, x, y, P):
    col = '#ffd84f'
    if P.act == 'ball': ball(c, x, y, 10, P, col, col); return
    w = flap(P); r = 14
    for s in (-1, 1): c.part('#ffb830', poly((x + s * 9, y - 5), (x + s * 26, y - 9 - w * 9), (x + s * 23, y - 1 - w * 6), (x + s * 19, y + 4 - w * 2), (x + s * 9, y + 6)))
    for s in (-1, 1): c.part('#ff8a3c', line([(x + s * 4, y + 11), (x + s * 5, y + 16)], 2), line([(x + s * 5 - 2, y + 17), (x + s * 5 + 2, y + 17)], 1))
    B = c.part(col, ell(x, y, r, r * .95)); c.paint('#fff3b8', ell(x + 1, y + 7, 8, 6), B); c.part(col, ell(x - 2, y - 14, 2), ell(x + 1, y - 16, 2.2), ell(x + 4, y - 14, 1.6))
    face(c, x, y - 2, 13, P.mood, mouth='smile', gap=.5); c.part('#ff8a3c', poly((x - 1, y + 1), (x + 6, y + 1), (x + 3, y + (7 if P.act == 'attack' else 4))), shade=False)


def jelly(c, x, y, P):
    q = flap(P); col = '#ff9cd0'
    if P.act == 'ball': ball(c, x, y, 9, P, col); return
    for i in range(-2, 3): c.part(['#ffc6e4', '#c9a6ff'][i % 2], line([(x + i * 5, y + 3), (x + i * 5 + sin(tau * P.ph + i) * 2.5, y + 9), (x + i * 5.5 - sin(tau * P.ph + i) * 2.5, y + 15 + (i % 2) * 2)], 3, 1.8))
    w = 16 + q * 1.2; B = c.part(col, ell(x, y, w, 12 - q) - {(i, j) for i in range(int(x) - 30, int(x) + 30) for j in range(round(y) + 5, round(y) + 30)}, *[ell(x + i * w * .4, y + 4, w * .23, 3) for i in range(-2, 3)])
    c.paint('#ffd6ec', ell(x - 7, y - 6, 3.5, 2.2), B); c.paint('#fff0a8', ell(x + 5, y - 8, 1.5) | ell(x, y - 9, 1), B); face(c, x, y - 1, 11, P.mood)


def cloud(c, x, y, P):
    q = flap(P) * 1.5; col = '#f4f8ff' if P.act != 'attack' else '#cfdcff'
    for i, k in enumerate(RAIN): c.part(k, line(curve((x - 16, y + 3 + i * 3), (x - 30, y - 12 + i * 3), (x - 40, y + 12 + i * 2 + q)), 3.4), rim=False, shade=False)
    for i in range(3): a = x - 10 + i * 13; d = (P.ph * 14 + i * 5) % 14; c.part('#6cc8ff', ell(a, y + 21 + d, 1.8, 2.6), rim=False)
    c.part(col, ell(x - 17, y + 6, 13, 11), ell(x + 18, y + 6, 14, 12), ell(x, y - 6, 18, 17 + q * .4), ell(x + 13, y - 3, 13), ell(x - 11, y - 2, 13), ell(x, y + 9, 24, 9))
    face(c, x + 4, y + 2, 20, P.mood, mouth='open' if P.act == 'attack' else 'smile', look=.1)


def butterfly(c, x, y, P):
    w = abs(cos(pi * P.ph * 2)) * .75 + .25; f = P.face
    for s, k in ((-1, .82), (1, 1)):
        a = '#ff8fc8' if k == 1 else '#d86ab0'; X = lambda q: x + s * q * w - f * 1
        U = c.part(a, ell(X(17), y - 11, 14 * w + 1, 13, -s * .5)); L = c.part('#8fc8ff' if k == 1 else '#6aa0e0', ell(X(13), y + 7, 9 * w + 1, 9, s * .4))
        c.paint('#ffe45c', ell(X(19), y - 13, 6 * w, 6), U); c.paint('#ffffff', ell(X(20), y - 14, 2.6 * w, 2.6), U); c.paint('#ffffff', ell(X(14), y + 8, 3 * w, 3), L)
    c.part('#7a4a8a', ell(x, y + 6, 4, 11)); hx = x + f * 2; hy = y - 8
    for s in (-1, 1): c.part('#7a4a8a', line(curve((hx + s * 2, hy - 7), (hx + s * 4, hy - 13), (hx + s * 8, hy - 14)), 1.2), rim=False); c.part('#ffe45c', ell(hx + s * 8, hy - 14, 1.6), shade=False)
    c.part('#ffe0c4', ell(hx, hy, 9, 8)); face(c, hx, hy, 9, P.mood, f, mouth='open' if P.act == 'attack' else 'smile')


def bird(c, x, y, P):
    col = '#5cb8f5'; w = flap(P)
    if P.act == 'dive': # head first, down to the right
        c.part('#3a86d0', poly((x - 14, y - 22), (x - 22, y - 14), (x - 3, y - 2))); c.part(dark(col), poly((x - 4, y - 14), (x - 18, y - 26), (x + 4, y - 6)))
        B = c.part(col, ell(x + 1, y + 1, 18, 10, .85)); c.paint('#fff4e0', ell(x - 2, y + 6, 13, 5, .85), B); c.part('#ffb030', poly((x + 8, y + 16), (x + 21, y + 22), (x + 15, y + 9))); eye(c, x + 10, y + 7, 11, P.mood); c.paint('#ff9cc4', ell(x + 4, y + 10, 2.4, 1.6), B); return
    c.part('#3a86d0', poly((x - 12, y), (x - 27, y - 5), (x - 25, y + 2), (x - 28, y + 6), (x - 12, y + 8)))
    c.part(dark(col, .2), poly((x - 5, y - 4), (x - 11, y - 8 - 17 * w), (x + 3, y - 7 - 15 * w), (x + 8, y - 3)))
    B = c.part(col, ell(x, y + 1, 16, 12)); c.paint('#fff4e0', ell(x + 3, y + 8, 12, 6), B); c.part(col, ell(x + 7, y - 13, 2), ell(x + 4, y - 14, 2.2))
    c.part('#ffb030', poly((x + 14, y - 3), (x + 23, y), (x + 14, y + 3)))
    eye(c, x + 9, y - 3, 12, P.mood); c.paint('#ff9cc4', ell(x + 5, y + 3, 2.6, 1.8), B)
    W = c.part('#3a86d0', poly((x - 8, y - 2), (x - 15, y - 3 - 20 * w), (x - 5, y - 4 - 18 * w), (x + 4, y))); c.paint('#8fd4ff', poly((x - 6, y - 2), (x - 11, y - 3 - 11 * w), (x + 1, y - 1)), W)


def bumble(c, x, y, P):
    w = abs(flap(P, 2)); dive = P.act == 'dive'
    for s, k in ((-4, '#cfe8ff'), (2, '#ecf8ff')): c.part(k, ell(x + s - (6 if dive else 0), y - 13 - w * 2, 5 + w * 2, 9, -.4 - .5 * (1 - w) + (-.6 if dive else 0)))
    if P.tip: c.part('#5a3a4a', line([(x + 2, y + 6), P.tip], 4, 1))
    else: c.part('#5a3a4a', poly((x - 14, y - 2), (x - 22, y + 2), (x - 13, y + 5)))
    B = c.part('#ffd23f', ell(x, y, 16, 12, .5 if dive else .12))
    for a in (-9, -1): c.paint('#5a3a4a', {p for p in B if a <= p[0] - x - (p[1] - y) * .15 < a + 4}, B)
    c.part('#5a3a4a', line([(x + 8, y - 10), (x + 11, y - 16)], 1.2), rim=False); c.part('#5a3a4a', ell(x + 12, y - 17, 1.5), rim=False)
    eye(c, x + 9, y - 2, 11, P.mood); c.paint('#ff8fb0', ell(x + 6, y + 4, 2.4, 1.6), B); c.dots('#5a2a40', (x + 12, y + 3), (x + 13, y + 4), (x + 14, y + 3))


def ghost(c, x, y, P):
    w = P.ph * tau; col = '#f2ecff'
    c.part(col, ell(x + 9, y + 2, 3.5, 2.5)); c.part(col, ell(x - 13, y + 3, 3.5, 2.5))
    c.part(col, ell(x - 1, y - 6, 13, 14), poly((x - 14, y - 6), (x + 12, y - 6), (x + 12, y + 14), (x - 14, y + 14)), *[ell(x - 10 + i * 9, y + 14 + sin(w + i) * 1.2, 4.5, 6) for i in range(3)])
    c.part('#ff6fa8', poly((x - 13, y - 22), (x - 6, y - 18), (x - 13, y - 13)) | poly((x + 1, y - 22), (x - 6, y - 18), (x + 1, y - 13))); c.part('#ffd0e4', ell(x - 6, y - 18, 2), shade=False)
    face(c, x, y - 6, 12, P.mood, mouth='open' if P.act == 'attack' else 'smile')


def cat(c, x, y, P):
    col = '#a86be0'; w = swing(P)
    T = c.part(col, line(curve((x - 8, y + 12), (x - 24, y + 16), (x - 20, y - 6 + w * 3)), 6, 5)); c.paint('#ff8fd0', {p for p in T if (p[1] + 100) % 7 < 3}, T)
    B = c.part(col, ell(x - 2, y + 9, 11, 9)); c.paint('#ff8fd0', {p for p in B if (p[0] + 100) % 7 < 3}, B)
    for a in (-7, 3): c.part(col, ell(x + a, y + 17, 3.5, 3))
    if P.arms is not None:
        h = P.tip or (x + 16, y - 6 - P.arms * 16); L = c.part(col, line(curve((x + 5, y + 6), (x + 14, y + 8), h), 6.5)); c.part('#ffe6f6', ell(h[0], h[1], 4.6)); c.dots('#ff6fa8', (h[0], h[1] + 1), (h[0] - 2, h[1] - 1), (h[0], h[1] - 2), (h[0] + 2, h[1] - 1))
    def stripes(c, x, y, r, P, H): c.paint('#ff8fd0', ell(x, y - r * .8, 1.6, 5) | ell(x - 5, y - r * .8, 1.2, 3.5) | ell(x + 5, y - r * .8, 1.2, 3.5) | ell(x - r, y + 1, 3.5, 1.2) | ell(x + r, y + 1, 3.5, 1.2), H)
    head(c, x + 1, y - 8, 14, P, dict(col=col, ears='point', skin=stripes, nose='#ffc6e4')); c.part('#ffffff', ell(x + 3, y - 2, 7, 3) - ell(x + 3, y - 4, 8, 3), rim=False, shade=False)


def owl(c, x, y, P):
    col = '#a884e0'; wings = P.wings; q = swing(P) * 2
    if P.act == 'hide': # wrapped in its wings
        c.part(col, ell(x, y + 2, 19, 20)); c.part(dark(col, .12), ell(x - 10, y + 6, 12, 17, .2)); c.part(dark(col, .12), ell(x + 10, y + 6, 12, 17, -.2)); eye(c, x - 6, y - 9, 13, 'sleepy'); eye(c, x + 6, y - 9, 13, 'sleepy'); return
    if wings > .05:
        for s in (-1, 1):
            for i in range(4): a = 1.05 - i * .32 - q * .02; L = (42 - i * 3) * wings; c.part(dark(col, .06 + .07 * i), ell(x + s * (12 + cos(a - .35) * L * .5), y + 2 + sin(a - .35) * L * .5 - q, L * .55, 6, s * (a - .35)))
            c.part(col, ell(x + s * 16, y + 1, 11 * wings, 8, s * .3))
    for s in (-1, 1): c.part('#ffb030', ell(x + s * 6, y + 21, 3.5, 2.5))
    B = c.part(col, ell(x, y + 5, 17, 16)); c.paint('#ffe9f6', ell(x, y + 10, 11, 11), B); c.paint('#d8b0f0', {p for p in ell(x, y + 11, 9, 9) if (p[0] - round(x) + (p[1] // 3 % 2) * 3) % 6 < 2 and p[1] % 3 == 0}, B)
    for s in (-1, 1): c.part(col, poly((x + s * 5, y - 20), (x + s * 15, y - 31), (x + s * 17, y - 14)))
    H = c.part(col, ell(x, y - 11, 18, 14))
    for s in (-1, 1): c.part('#fff6ff', ell(x + s * 7, y - 11, 7.5), edge=dark(col, .2)); eye(c, x + s * 6, y - 11, 15, P.mood, side=-s)
    c.part('#ffb030', poly((x - 3, y - 8), (x + 3, y - 8), (x, y - 2))); c.paint('#ff9cc4', ell(x - 12, y - 3, 3, 1.8) | ell(x + 12, y - 3, 3, 1.8), H)
    star_ = c.part('#ffe45c', star(x, y - 27, 7)); c.dots('#ffffff', (x - 1, y - 29))


def owlet(c, x, y, P):
    col = '#c9a6f5'; w = flap(P, 2)
    for s in (-1, 1): c.part(dark(col, .15), ell(x + s * 17, y - 1 - w * 3, 10, 6, s * (.2 - w * .4)))
    B = c.part(col, ell(x, y, 15, 14)); c.paint('#ffe9f6', ell(x, y + 7, 9, 7), B)
    for s in (-1, 1): c.part(col, poly((x + s * 5, y - 11), (x + s * 13, y - 19), (x + s * 14, y - 7))); c.part('#fff6ff', ell(x + s * 5.5, y - 3, 5.5), edge=dark(col, .2)); eye(c, x + s * 5, y - 3, 9, P.mood, side=-s)
    c.part('#ffb030', poly((x - 2, y), (x + 2, y), (x, y + 4)))


def puffer(c, x, y, P):
    col = '#ffc86a'; r = 13 * min(1.15, max(.7, P.sq)); w = flap(P)
    c.part('#ff9a5a', poly((x - r, y), (x - r - 9, y - 7 - w * 2), (x - r - 6, y), (x - r - 9, y + 7 + w * 2)))
    for i in range(12): a = i * tau / 12 + .2; c.part('#ff9a5a', poly((x + cos(a - .16) * r, y + sin(a - .16) * r), (x + cos(a) * (r + 5), y + sin(a) * (r + 5)), (x + cos(a + .16) * r, y + sin(a + .16) * r)), shade=False)
    B = c.part(col, ell(x, y, r * 1.05, r)); c.paint('#fff4d8', ell(x + 1, y + r * .65, r * .8, r * .5), B); face(c, x, y - 1, max(9, r), P.mood); c.part('#ff9a5a', ell(x - r * .85, y + 5, 4, 2.4, w * .5))


def bee(c, x, y, P):
    w = P.i % 2; c.dots('#e4f4ff', (x - 1, y - 3 - w), (x, y - 3 - w), (x + 1, y - 3 + w), (x, y - 4)); c.dots('#ffd23f', *[(x + a, y + b) for a in range(-2, 3) for b in (-1, 0, 1)]); c.dots('#5a3a4a', (x - 1, y - 1), (x - 1, y), (x - 1, y + 1), (x + 2, y - 1), (x - 3, y)); c.dots('#ff8fb0', (x + 2, y + 1))
