# Draws the cute and the silly monsters over the game's own frames, so they stand, jump and aim where those do.
# usage: monsters.py FOLDER [cute|silly] [names...]
# FOLDER holds the originals as exported from the game (not part of this repository):
#   info.json (frame counts and sizes) and one NAME.pkl for each monster, egg.png, beam.png, beam_end.png (per frame: d dark body, b bright effects, e glowing eyes).
import json, os, pickle, random, sys
from multiprocessing import Pool
from draw import *
import cute, silly
from pnglib import read

HERE = os.path.dirname(os.path.abspath(__file__))
TO = os.path.join(HERE, '../mods-unpacked/Dakine135-CuteTest/monsters')
FX = {'cute': ['#ff8fc8', '#ffe45c', '#8fd8ff', '#ffffff', '#b8f090'], 'silly': ['#ffd93b', '#ff7a2e', '#ffffff', '#f0343c', '#6fd84a']}


class Pose:
    def __init__(s, **k):
        s.ph = s.k = s.i = 0; s.moves = 0; s.mood = 'open'; s.act = ''; s.sq = 1.0; s.arms = None; s.tip = None; s.apex = None; s.eye = None; s.lunge = 0; s.rear = 0; s.wings = 1.0; s.face = 1; s.rise = 1.0; s.fade = 0.0; s.show = True; s.size = 1.0
        s.__dict__.update(k)


def box(p):
    xs, ys = sorted(q[0] for q in p), sorted(q[1] for q in p); n = len(p); a = int(n * .02); b = n - 1 - a
    return xs[a], ys[a], xs[b], ys[b], sum(xs) / n, sum(ys) / n


def bump(k, a, b): return max(0.0, sin(pi * (k - a) / (b - a))) if a <= k <= b else 0.0
def ramp(k, a, b): return min(1.0, max(0.0, (k - a) / (b - a)))


# ---- how each monster moves: gets the pose, animation, frame, box, eyes; returns where to draw
def ground(feet, high):
    def pose(P, a, i, n, b, e, f):
        P.sq = (b[3] - b[1]) / high; P.moves = 1 if a in ('walk', 'run', 'move') else 0
        return (b[0] + b[2]) / 2, min(feet, b[3])
    return pose


def p_tick(P, a, i, n, b, e, f): x, y = ground(19, 7)(P, a, i, n, b, e, f); return x, b[3] + 1
def p_big(P, a, i, n, b, e, f):
    x, y = ground(17, 12)(P, a, i, n, b, e, f)
    if a == 'jump': y = b[3]
    if a in ('burrow', 'emerge'): P.rise = min(1, (17 - b[1]) / 11)
    return 25, y
def p_beast(P, a, i, n, b, e, f):
    P.moves = a in ('run', 'walk'); P.rear = {'attack': .8, 'hit_attack': .8, 'die_attack': .8}.get(a, bump(P.k, .1, .9) if a == 'threaten' else 0); P.act = 'attack' if a in ('attack', 'threaten') else ''; P.lunge = bump((i % 5) / 5, .2, 1) if a == 'attack' else 0
    P.sq = 1; return (b[0] + b[2]) / 2 - 1, b[3]
def p_rock(P, a, i, n, b, e, f):
    x, y = ground(42, 25)(P, a, i, n, b, e, f); P.sq = 1
    if a == 'attack': P.rear = bump(P.k, .3, .95); P.act = 'attack' if .3 < P.k < .95 else ''; P.arms = P.rear; P.lunge = bump(P.k, .6, 1)
    return 41, y
def p_muck(P, a, i, n, b, e, f):
    P.moves = a == 'walk'; P.arms = {'start_attack': ramp(P.k, .2, 1), 'attack': 1, 'hit': 1, 'die': 1}.get(a); P.act = 'attack' if a == 'attack' else ''
    if a == 'attack' and b[2] > 62: P.tip = (b[2] - 2, sorted(q[1] for q in f['d'] if q[0] > b[2] - 6)[0] + 6); P.lunge = 1
    return 40, 49
def p_drill(P, a, i, n, b, e, f):
    P.moves = a == 'walk'; d = f['d']
    if a in ('attack', 'attack_in', 'attack_prepare', 'idle', 'die_attack') and d:
        x0 = b[0]; t = [q[1] for q in d if q[0] <= x0 + 5]; y0 = sum(t) / len(t); top = min(q[1] for q in d if q[0] < 105)
        P.tip = (x0 + 4, y0); P.apex = ((x0 + 76) / 2 + 4, 2 * (top + 6) - (y0 + 52) / 2); P.act = 'attack' if a in ('attack', 'attack_in') else ''
    return 86, 104 if a in ('walk', 'die_walk') else 107
def p_torm(P, a, i, n, b, e, f):
    P.moves = a == 'walk'; P.act = {'beam': 'beam', 'beam_hit': 'beam', 'die_beam': 'beam', 'die_upright': 'stand', 'wall': 'stand', 'transform_to_wall': 'stand'}.get(a, '')
    if a in ('wall', 'die_upright'): P.arms = .8
    if a == 'transform_to_wall': P.arms = P.k * .8; return 47 - 4 * P.k, 65
    if a == 'transform_to_beam':
        if P.k > .5: P.act = 'beam' if P.k > .85 else 'stand'; P.arms = ramp(P.k, .5, .8)
        return 62 - 20 * ramp(P.k, .3, .6), 65
    return (42, 65) if P.act else (62, 66)
def p_stag(P, a, i, n, b, e, f):
    P.moves = a == 'walk'; P.act = 'attack' if a in ('shoot', 'ground') and .3 < P.k < .9 else ''; P.sq = (99 - (e[1] if e else 60)) / 38; P.arms = bump(P.k, .1, .8) if a in ('shoot', 'ground') else None; return 42, 99
def p_breed(P, a, i, n, b, e, f):
    P.rise = {'appear': ramp(P.k, .3, 1)}.get(a, 1); P.arms = bump(P.k, .1, .9) if a == 'birth' else 0
    if a == 'armor' or (a == 'armor_down' and i < 2) or (a == 'armor_up' and i > 1): P.act = 'hide'
    if a == 'falling': P.act = 'ball'; return 31, 18
    if a == 'birth': P.mood = 'happy'
    return 31, 32
def p_launch(P, a, i, n, b, e, f): P.act = 'ball'; return 33, 18
def p_worm(P, a, i, n, b, e, f):
    h = 73 - b[1]; P.rise = 0 if a == 'appear' else ramp(h, 9, 38); P.act = 'attack' if a == 'shoot' and .55 < P.k < .85 else ''; P.sq = min(1, max(.75, h / 40))
    if a in ('burrow', 'die') and P.k > .85: P.rise = 0
    d = 0 if P.rise >= 1 else 40 * (1 - P.rise)
    P.eye = (b[2] - 10, (e[1] + 4 if e and P.rise >= 1 else 46 if a != 'shoot' else b[1] + 14)) if P.rise >= 1 else (64, 45)
    P.mood = 'hurt' if a == 'die' else P.mood
    return 41, 71
def p_burr(P, a, i, n, b, e, f):
    P.moves = a == 'move'; P.rise = min(1, (b[2] - b[0] + 2) / 19) if a == 'burrow' else 1
    if a == 'pupate': P.act = 'egg'; P.rise = ramp(i, -2, 4)
    if a == 'explode': P.show = False
    return (b[0] + b[2]) / 2 + 1, b[3] + 1


def air(x=None, y=None):
    def pose(P, a, i, n, b, e, f): return x if x else (b[0] + b[2]) / 2, y if y else (b[1] + b[3]) / 2
    return pose
def p_fly(P, a, i, n, b, e, f):
    P.act = 'ball' if a == 'fly' or (a == 'grow' and i < 4) or (a == 'shrink' and i > 0) else 'attack' if a == 'shoot' and i in (3, 4, 5, 6) else ''; return (b[0] + b[2]) / 2 + 1, (b[1] + b[3]) / 2
def p_ray(P, a, i, n, b, e, f): P.act = 'ball' if (a == 'grow' and i in (1, 2)) or (a == 'shrink' and i > 1) else 'attack' if a[:5] == 'shoot' and 0 < i < 4 else ''; return 21, (32 if a[:5] in ('idle', 'shoot', 'hit', 'die') or a == 'fly' else (b[1] + b[3]) / 2)
def p_horn(P, a, i, n, b, e, f):
    P.act = 'dive' if a[:6] == 'change' and (a != 'change_position_start' or i > 1) and (a != 'change_position_end' or i < 3) else ''
    if a[:5] == 'sting':
        q = [z for z in f['d'] if z[1] > b[5] + 9]
        if q:
            t = max(q, key=lambda z: z[1] * 2 + z[0])
            if t[1] > b[5] + 16: P.tip = t; P.act = 'dive'
    return (b[0] + b[2]) / 2 if a[:5] != 'sting' else 30, min(27, (b[1] + b[3]) / 2)
def p_dive(P, a, i, n, b, e, f): P.act = 'dive' if a == 'dive' or (a == 'dive_in' and i == 0) or f.get('dive') else ''; return (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
def p_bfly(P, a, i, n, b, e, f): P.face = -1 if a == 'turn' and i > 5 else 1; P.act = 'attack' if a == 'shoot' and (4 <= i < 7 or 18 <= i < 21 or 25 <= i < 28) else ''; return 36 + (24 * P.k if a == 'turn' else 0), 29
def p_bolt(P, a, i, n, b, e, f): P.act = 'attack' if a == 'shoot2' and 3 < i < 13 else ''; return 49, 50
def p_phase(P, a, i, n, b, e, f):
    P.arms = {'attack_windup': P.k, 'attack': 1 if i == 0 else .4, 'hit': .8, 'die': .8, 'attack_disappear': .2}.get(a)
    if a == 'attack' and i in (1, 2): P.tip = (78, 50)
    P.act = 'attack' if a in ('attack', 'attack_windup') else ''
    P.fade = {'appear': .8 * (1 - P.k), 'disappear': .2 + .7 * P.k, 'attack_disappear': ramp(P.k, .6, 1)}.get(a, 0)
    if a[:6] == 'attack' and a != 'attack_windup': return 60, 46
    return 40 - (4 * P.k if a == 'attack_windup' else 0), 46 - (8 * P.k if a == 'attack_windup' else 0)
def p_shift(P, a, i, n, b, e, f): P.act = 'attack' if a == 'shoot' and 14 <= i < 34 else ''; P.fade = {'teleport_end': 1 - ramp(P.k, 0, .4), 'teleport_start': ramp(P.k, .75, 1.05)}.get(a, 0) * .85; return 35, 26
def p_scar(P, a, i, n, b, e, f):
    P.wings = {'quickshot': 0, 'armoff': 0, 'die': 0, 'protected': 0, 'shrink': 1 - ramp(P.k, .2, .8), 'grow': ramp(P.k, .3, .9)}.get(a, 1)
    if a == 'protected' or (a == 'shrink' and P.k > .85) or (a == 'grow' and P.k < .15): P.act = 'hide'
    return 75, 69 + (sin(tau * P.ph) * 1.5 if a == 'idle' else 0)
def p_arm(P, a, i, n, b, e, f): P.fade = 1 - ramp(P.k, .1, .7) if a == 'grow' else 0; return 45, 40
def p_bloat(P, a, i, n, b, e, f): P.sq = {'bloat': 1 + P.k * .15, 'shrivel': 1 - P.k * .5}.get(a, 1 + sin(tau * P.ph) * .04); P.fade = P.k * .8 if a == 'shrivel' else 0; return (118, 84) if a == 'die' else (24, 21)
def p_bee(P, a, i, n, b, e, f): return 6, 4


def egg_ball(draw, ground_egg):
    def go(c, x, y, P):
        if P.act == 'ball': ground_egg(c, x, y, P)
        else: draw(c, x, y, P)
    return go
def easter(c, x, y, P, r=9):
    a = tau * P.ph; B = c.part('#ffd0e6', ell(x, y, r * .95, r)); c.paint('#fff6a8', {p for p in B if (p[1] - round(y) + round(sin(a + p[0] * .8))) % 7 in (0, 1)}, B); c.paint('#8fd8ff', {p for p in B if (p[1] - round(y)) % 7 == 4 and p[0] % 2}, B); face(c, x, y, r, 'happy' if P.mood == 'open' else P.mood)
def nest_egg(draw, r=7):
    def go(c, x, y, P):
        if P.act == 'egg': easter(c, x, y - r, P, r) if draw is not silly.burster else silly.spotted_egg(c, x, y - r, r, P)
        else: draw(c, x, y, P)
    return go
def mound(c, x, y, P):
    g = P.size; c.part('#8a5a3c', ell(x, y, 25 * g, 1 + 3.5 * g)); c.part('#6fcf5a', ell(x, y - 1.5, 24 * g, 3.4 * g), rim=False)
    for i, a in enumerate((-19, -11, 13, 20)): a *= g; c.part(['#ff8fc8', '#ffe45c'][i % 2], ell(x + a, y - 4 - i % 2, 1.8), shade=False); c.dots('#ffffff', (x + a, y - 4 - i % 2))
def piped(c, x, y, P): silly.pipe(c, x, y + 2, P.size)


# name: pose, cute, silly, room around the original cell, extra: ground line for rising out of the earth
M = {
    'Walker': (ground(38, 23), None, silly.blue, 8),
    'Tick': (p_tick, cute.ladybug, silly.mushroom, 6), 'Bigticker': (p_big, cute.hedgehog, silly.spiky, 6),
    'Beast': (p_beast, cute.fox, silly.alien_run, 10), 'Rockman': (p_rock, cute.bear, silly.red, 10), 'Mucker': (p_muck, cute.octopus, silly.alien_stand, 10),
    'Driller': (p_drill, cute.elephant, silly.alien_queen, 14), 'Tormentor': (p_torm, cute.unicorn, silly.mouse, 12), 'Stag': (p_stag, cute.deer, silly.plumber, 10),
    'Breeder': (p_breed, egg_ball(cute.hen, easter), egg_ball(silly.dino, lambda c, x, y, P: silly.spotted_egg(c, x, y, 9, P)), 12), 'BreederLaunch': (p_launch, easter, lambda c, x, y, P: silly.spotted_egg(c, x, y, 9, P), 6),
    'Worm': (p_worm, cute.caterpillar, silly.piranha, 12), 'Burrower': (p_burr, nest_egg(cute.bunny), nest_egg(silly.burster), 8),
    'Flyer': (p_fly, cute.chick, silly.shroom_fly, 10), 'Stingray': (p_ray, cute.jelly, silly.squid, 10), 'Hornet': (p_horn, cute.bumble, silly.orange, 12), 'Diver': (p_dive, cute.bird, silly.rocket, 10), 'Diver:DeathFly': (p_dive, cute.bird, silly.rocket, 10), 'Diver:DeathDive': (p_dive, cute.bird, silly.rocket, 10),
    'Butterfly': (p_bfly, cute.butterfly, silly.flying_plumber, 10), 'Bolter': (p_bolt, cute.cloud, silly.mouse_cloud, 14), 'Phaser': (p_phase, cute.cat, silly.purple, 12), 'Shifter': (p_shift, cute.ghost, silly.boo, 8),
    'Scarab': (p_scar, cute.owl, silly.king, 8), 'ScarabArm': (p_arm, cute.owlet, silly.spike_ball, 8), 'Bloater': (p_bloat, cute.puffer, silly.hugger, 8), 'Bee': (p_bee, cute.bee, silly.mouse_mini, 4),
}
BASE = {'Worm': (39, 69, mound, piped, 71, 58), 'Breeder': (0, 0, None, None, 33, 33), 'Bigticker': (0, 0, None, None, 17, 17), 'Burrower': (0, 0, None, None, 74, 74)}


def noise(x, y): return ((x // 2 * 73856093) ^ (y // 2 * 19349663)) % 997 / 997


# Bits that fly off, in many colours
def confetti(c, px, st, seed=0):
    for x, y in px: c.p[x, y] = rgb(FX[st][(x // 2 * 7 + y // 2 * 13 + seed) % 5])


def token(c, x, y, r, j, st):
    if st == 'cute': c.part(['#ff6fa8', '#ffb0d0', '#ff8fc8'][j % 3], heart(x, y, r), shade=False) if j % 3 < 2 else c.part('#ffe45c', star(x, y, r), shade=False)
    elif j % 2: c.part('#ffd23f', ell(x, y, r * .75, r), edge='#b8741e', shade=False); c.dots('#fff6b0', (x, y - 1), (x, y), (x, y + 1))
    else: c.part('#ffe45c', star(x, y, r), shade=False)


def make(name, st, a, i, n, frames, first):
    pose, *pair, pad = M[name]; draw = pair[st == 'silly']; f = frames[i]; w, h = 0, 0
    c = Pic(1, 1); d, b, e = f['d'], f['b'], f['e']; die = a[:3] == 'die' or 'Death' in name or a == 'explode'
    P = Pose(ph=i / n, k=i / max(1, n - 1), i=i); f = dict(f, dive='DeathDive' in name)
    slow = name == 'Worm' and a == 'die'
    if die and not slow:
        g = first; m = g['d'] + g['b']; bx = box(m); wait = 9 if (name, a) == ('Tick', 'explode') else 0
        x, y = pose(P, a, 0, n, bx, box(g['e']) if g['e'] else None, g)
        if name == 'Driller' and a == 'die_attack': P.act = ''
        k = i / n if not wait else max(0, (i - wait) / 5); P.mood = 'happy'; P.sq = 1; P.moves = 0; r = max(7, min(40, (bx[2] - bx[0] + bx[3] - bx[1]) / 4))
        if k < .5 and P.show:
            draw(c, x, y - (k * 6), P)
            if wait and i < wait: c.p = {q: mix(z, '#ffffff', .55 * (i % 2)) for q, z in c.p.items()}
            c.p = {q: z for q, z in c.p.items() if noise(*q) >= k * 2.1}
        px = d + b
        if len(px) < 700 and i >= wait and i > 0: confetti(c, px if len(px) < 260 else [q for q in px if noise(*q) < .35], st, i // 3)
        cy = y - r * .8 if name in GROUNDED else y
        if i >= wait and r > 5 and k < 1:
            m = 5 if r < 9 else 8
            for j in range(m):
                t = j * tau / m + .4; R = r * (.95 + .7 * k ** .6); s = max(1.6, min(4.6, r * .22)) * (1 - k * .75)
                if s > 1.2: token(c, x + cos(t) * R, cy + sin(t) * R - k * 5, s, j, st)
        c.outline() if k < .3 else None
        return c
    big = d if len(d) > .3 * len(b) or not (a[:3] == 'hit' or 'hit' in a) else b
    if len(big) < 4: big = d + b
    if len(big) < 4: return c
    flash = big is b
    if 'hit' in a: P.mood = 'hurt'
    x, y = pose(P, a, i, n, box(big), box(e) if e else None, dict(f, d=big)); z = BASE.get(name)
    if P.rise > .03: draw(c, round(x), round(y + (1 - P.rise) * ((40 if name == 'Worm' else 28 if name == 'Breeder' else 14))), P)
    if P.fade > 0: c.p = {q: v for q, v in c.p.items() if noise(*q) >= P.fade}
    if z:
        edge = z[4 if st == 'cute' else 5]; c.cut(lambda u, v: v <= edge or P.rise >= 1 and name != 'Worm'); c.outline()
        if z[3 if st == 'silly' else 2]:
            t = Pic(1, 1); P.size = P.k if a == 'appear' else ramp(1 - P.k, 0, .1) if a in ('burrow', 'die') else 1
            if P.size > .02: (z[2] if st == 'cute' else z[3])(t, z[0], z[1], P); t.outline(); c.over(t)
    else: c.outline()
    if P.fade > 0:
        for j in range(3): q = (x - 12 + (i * 7 + j * 11) % 25, y - 14 + (i * 5 + j * 9) % 27); cute.sparkle(c, *map(round, q), FX[st][j], 2)
    if flash: c.p = {q: mix(v, '#ffffff', .62) for q, v in c.p.items()}
    elif b and name != 'Bloater': effect(c, name, a, i, b, st)
    if name == 'Scarab' and len(e) > 60: # the shield
        for q in e: c.p[q] = rgb(['#8fe0ff', '#ffffff', '#ffb0e0'][(q[0] + q[1] + i * 3) // 9 % 3])
    if name == 'Tormentor' and a in ('wall', 'transform_to_wall'): wall(c, d, st)
    return c


GROUNDED = {'Walker', 'Tick', 'Bigticker', 'Beast', 'Rockman', 'Mucker', 'Driller', 'Tormentor', 'Stag', 'Breeder', 'Worm', 'Burrower'}


# Charging shots, sparks and splashes keep their original shape and get new colours.
def effect(c, name, a, i, b, st):
    s = set(b)
    if name in ('Shifter', 'Tormentor') or name == 'Scarab' and len(s) < 60:
        if len(s) > 30:
            bx = box(b); r = (bx[2] - bx[0]) / 2; R = cute.RAIN if st == 'cute' else ['#ff7a2e', '#ffb02e', '#ffd93b', '#fff08a', '#fffbd8']
            if st == 'silly': R = R[::-1]
            for x, y in s: c.p[x, y] = rgb(R[min(len(R) - 1, int(math.hypot(x - bx[4], y - bx[5]) / (r + 1) * len(R)))])
            c.part('#ffffff', ell(bx[4] - r * .3, bx[5] - r * .35, r * .22), rim=False, shade=False); return
    for x, y in s: c.p[x, y] = rgb(FX[st][(x // 3 + y // 3 + i) % 5] if name != 'Bolter' else '#fff6a0')


def wall(c, d, st):
    for x, y in d:
        if x >= 80: c.p[x, y] = rgb(cute.RAIN[min(5, (x - 80) // 4)] if st == 'cute' else ('#7a2f1c' if y % 8 == 0 or (x + (y // 8 % 2) * 6) % 12 == 0 else '#e08a4a' if y % 8 == 1 else '#c8602e'))
        elif x > 58: c.p.setdefault((x, y), rgb(cute.RAIN[(y // 5) % 6] if st == 'cute' else '#ffe45c'))
    if st == 'cute' and any(q[0] > 95 for q in d): [c.part('#ffffff', ell(92 + j * 5 - 4, 66 - j % 2 * 3, 6, 4), rim=False) for j in range(4)]


# ---- shots
SHOT = {'FlyerProjectile': ('egg', 'fire'), 'ButterflyProjectile': ('flower', 'shell'), 'ShifterProjectile': ('gum', 'spark'), 'ScarabProjectile': ('star', 'fire'), 'StagAirProjectile': ('petal', 'fire'), 'StagGroundProjectile': ('rainbow', 'shellrun'), 'Rock': ('cupcake', 'bomb'), 'Bolter:Bolt': ('bolt', 'bolt')}


def shot(name, st, a, i, n, f):
    c = Pic(1, 1); px = f['b'] + f['d']; kind = SHOT[name][st == 'silly']
    if not px: return c
    s = set(px)
    if kind == 'bolt': c.p = {q: rgb('#ffffff' if all((q[0] + u, q[1] + v) in s for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1))) else '#ffd93b') for q in s}; [c.p.setdefault(q, rgb('#ff9ad0' if st == 'cute' else '#f08a20')) for q in grow(s) - s]; return c
    if a in ('hit', 'destroyed'):
        confetti(c, px, st, i // 2); return c
    b = box(px); hx, hy = max(px, key=lambda q: sum((q[0] + u, q[1] + v) in s for u in range(-3, 4) for v in range(-3, 4))) if name in ('FlyerProjectile', 'ButterflyProjectile') else (b[4], b[5]); t = i * .35
    if name in ('FlyerProjectile', 'ButterflyProjectile'):
        for x, y in px: c.p[x, y] = rgb(FX[st][(x // 2 + y // 2 + i // 2) % 5])
    if kind == 'egg': B = c.part('#fff6ea', ell(hx, hy, 4, 4.8, t)); c.paint('#ff8fc8', ell(hx + 1, hy - 1, 1), B); c.paint('#8fd8ff', ell(hx - 1, hy + 2, 1), B)
    elif kind in ('flower', 'petal'):
        r = 3 if kind == 'flower' else 2; c.part('#ff8fc8', *[ell(hx + cos(t + j * tau / 5) * r, hy + sin(t + j * tau / 5) * r, r * .72) for j in range(5)], shade=False); c.part('#ffe45c', ell(hx, hy, r * .5), rim=False)
    elif kind == 'gum': r = (b[2] - b[0]) / 2; B = c.part('#ff9cd8', ell(b[4], b[5], r)); c.paint('#ffffff', ell(b[4] - r * .4, b[5] - r * .45, r * .25), B); face(c, b[4], b[5] + 1, r, 'happy')
    elif kind == 'spark': r = (b[2] - b[0]) / 2; c.part('#ffd93b', star(b[4], b[5], r * 1.5, t, 8, .7)); c.part('#fff8c8', ell(b[4], b[5], r * .65), rim=False)
    elif kind == 'star': c.part('#ffe45c', star(30, 25, 6, t))
    elif kind == 'fire':
        r = 4.4 if name != 'StagAirProjectile' else 2.8
        for j, k in enumerate(('#f0461e', '#ff9a2e', '#fff08a')): c.part(k, star(hx, hy, r * 1.35, t, 9, .72) if j == 0 else ell(hx, hy, r * (1 - j * .3)), rim=False, shade=False)
    elif kind == 'shell': B = c.part('#f0343c', ell(hx, hy, 5, 4.4)); c.paint('#ffffff', {q for q in B if q[1] >= hy + 2}, B); c.paint('#ff9a8a', ell(hx + sin(t) * 2, hy - 1, 1.2), B)
    elif kind == 'rainbow':
        for x, y in px: c.p[x, y] = rgb(cute.RAIN[min(5, max(0, int((y - 16) * 6 / 10)))])
        if a == 'flying': c.part('#ffffff', ell(b[2] - 5, b[5], 6, 5), ell(b[2] - 9, b[5] + 2, 5, 3.5)); eye(c, b[2] - 6, b[5], 7); eye(c, b[2] - 2, b[5], 7)
    elif kind == 'shellrun':
        for x, y in px: c.p[x, y] = rgb(['#fff08a', '#ff9a2e', '#f0461e'][(x // 3 + i) % 3])
        if a == 'flying': B = c.part('#f0343c', ell(b[2] - 6, b[5] - 2, 9, 7.5)); c.paint('#ffffff', {q for q in B if q[1] > b[5] + 2}, B); c.paint('#ff9a8a', ell(b[2] - 6 + sin(t) * 5, b[5] - 4, 2), B)
    elif kind == 'cupcake': x, y = 15.5, 15; c.part('#c8854a', poly((x - 5, y + 1), (x + 5, y + 1), (x + 3.5, y + 8), (x - 3.5, y + 8))); c.part('#ff9cd0', ell(x, y - 1, 7.5, 4), ell(x, y - 4, 5, 3.5)); c.part('#f0343c', ell(x, y - 8, 2)); c.dots('#ffffff', (x - 4, y - 1), (x + 3, y - 2), (x, y - 4)); c.dots('#8fd8ff', (x - 1, y), (x + 5, y))
    elif kind == 'bomb': x, y = 15.5, 16; c.part('#c8a878', line([(x + 3, y - 6), (x + 6, y - 10)], 2)); c.part(['#ffe45c', '#ff7a2e'][i % 2], star(x + 7, y - 11, 3.4, t), shade=False); B = c.part('#3a3a52', ell(x, y, 7.5)); c.paint('#7f86a8', ell(x - 3, y - 3, 1.6), B); eye(c, x + 1, y, 6); [c.dots('#ffffff', (x + u, y + v)) for u in (0, 4) for v in (-1, 0, 1)]
    if a != 'hit': c.outline()
    return c


def pack_puppy():
    _, _, g = read(HERE + '/puppy.png'); rows = {'walk': 8, 'attack': 14, 'hit': 2, 'die': 9}
    return {a: [{(x, y): g(i * 76 + x, j * 40 + y)[:3] for x in range(76) for y in range(40) if g(i * 76 + x, j * 40 + y)[3]} for i in range(n)] for j, (a, n) in enumerate(rows.items())}


# Eggs and the beam: whole pictures with the original's outlines
def extras(st, src):
    def save(name, w, h, p): write(os.path.join(TO, f'{st}_{name}.png'), w, h, lambda i, j: (*rgb(p[i, j]), 255) if (i, j) in p else (0, 0, 0, 0))
    w, h, g = read(src + '/egg.png'); c = Pic(w, h); P = Pose()
    for i in range(19):
        t = Pic(1, 1); r = max(1.5, (sum(1 for x in range(32) for y in range(32) if g(i * 32 + x, y)[3]) / pi) ** .5 - .7); x = i * 32 + 15.5
        if st == 'silly': silly.spotted_egg(t, x, 15.5, r, P)
        else: B = t.part(['#ffb3d9', '#b3e0ff', '#fff0a0'][i % 3 * 0], ell(x, 15.5, r)); t.paint('#ffffff', ell(x - r * .4, 15.5 - r * .4, r * .22), B); t.paint('#ffe1f0', ell(x, 15.5 + r * .45, r * .6, r * .3), B)
        t.outline(); c.p.update({q: v for q, v in t.p.items() if i * 32 <= q[0] < i * 32 + 32})
    save('egg', w, h, c.p)
    for name in ('beam', 'beam_end'):
        w, h, g = read(f'{src}/{name}.png'); p = {}
        for x in range(w):
            for y in range(h):
                if g(x, y)[3]:
                    d = y % 28 - 13; k = abs(d + .5)
                    p[x, y] = cute.RAIN[min(5, max(0, (d + 6) // 2))] if st == 'cute' else '#ffffff' if k < 2 else '#fff08a' if k < 4 else '#ffc22e'
        save(name, w, h, p)


def build(job):
    name, st, src = job
    if name == 'extras': extras(st, src); return
    D = pickle.load(open(f"{src}/{name.replace(':', '_')}.pkl", 'rb')); info = json.load(open(src + '/info.json')); node = None
    for k, v in info.items():
        for q in v['nodes']:
            if 'anims' in q and k.split('/')[1] + ('' if q['name'] == 'Sprite2D' else ':' + q['name'].split('/')[-1]) == name: node, scene = q, k
    pad = M[name][-1] if name in M else 6; cw, ch = (v + 2 * pad for v in D['cell']); rows, out, seen, pos = [], {}, {}, {}
    puppy = pack_puppy() if (name, st) == ('Walker', 'cute') else None
    for a, frames in D['anims'].items():
        n = len(frames); lst = []
        for i in range(n):
            w, h = map(int, node['sizes'][a][i]); w, h = (w or D['cell'][0]) + 2 * pad, (h or D['cell'][1]) + 2 * pad
            if puppy: c = Pic(1, 1); c.p = puppy[a][i]
            else: c = shot(name, st, a, i, n, frames[i]) if name in SHOT else make(name, st, a, i, n, frames, frames[0])
            px = {(x + pad, y + pad): v for (x, y), v in c.p.items() if 0 <= x + pad < w and 0 <= y + pad < h}
            key = hash((w, h, tuple(sorted(px.items()))))
            if key not in seen: seen[key] = len(rows); rows.append((w, h, px))
            lst.append(seen[key])
        out[a] = lst
    # pack only what is drawn; the table says where each piece goes in its frame
    parts = []
    for w, h, px in rows:
        if px: x0, y0, x1, y1 = max(0, min(q[0] for q in px) - 1), max(0, min(q[1] for q in px) - 1), min(w, max(q[0] for q in px) + 2), min(h, max(q[1] for q in px) + 2) # one empty pixel around it for the game's white outline
        else: x0 = y0 = 0; x1 = y1 = 1
        parts.append([w, h, x0, y0, x1 - x0, y1 - y0])
    W = max(512, max(p[4] for p in parts) + 2); x = y = rh = 0; sheet = {}
    for j in sorted(range(len(parts)), key=lambda j: -parts[j][5]):
        p = parts[j]
        if x + p[4] + 1 > W: x, y, rh = 0, y + rh, 0
        for (u, v), col in rows[j][2].items(): sheet[x + u - p[2], y + v - p[3]] = col
        p += [x, y]; x += p[4] + 1; rh = max(rh, p[5] + 1)
    os.makedirs(TO, exist_ok=True); file = f"{st}_{name.replace(':', '_').lower()}.png"
    write(os.path.join(TO, file), W, y + rh, lambda i, j: (*sheet[i, j], 255) if (i, j) in sheet else (0, 0, 0, 0))
    return st, name, dict(scene=scene, node=node['name'], file=file, parts=parts, anims=out)


if __name__ == '__main__':
    src = sys.argv[1]; args = sys.argv[2:]; sets = [a for a in args if a in ('cute', 'silly')] or ['cute', 'silly']; names = [a for a in args if a not in ('cute', 'silly')] or list(M) + list(SHOT) + ['extras']
    jobs = [(n, s, src) for s in sets for n in names]
    path = os.path.join(TO, 'table.json'); os.makedirs(TO, exist_ok=True); table = json.load(open(path)) if os.path.exists(path) else {'cute': {}, 'silly': {}}
    with Pool(min(12, max(2, (os.cpu_count() or 4) // 2))) as pool:
        for done in pool.imap_unordered(build, jobs):
            if done: table[done[0]][done[1]] = done[2]
    json.dump(table, open(path, 'w'), separators=(',', ':'))
