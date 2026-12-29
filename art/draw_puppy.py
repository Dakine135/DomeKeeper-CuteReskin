"""Draws the puppy that replaces the walker enemy. No libraries needed.
Rows: walk 8, attack 14, hit 2, die 9 frames of 76x40, the same counts and size as the walker."""
import math, struct, sys, zlib

W, H = 76, 40
C = dict(o=(92, 48, 74), f=(246, 202, 140), s=(222, 166, 104), b=(255, 243, 222), e=(168, 100, 62), n=(58, 32, 48),
         w=(255, 255, 255), t=(255, 116, 150), c=(255, 84, 156), g=(255, 220, 90), k=(255, 168, 176), h=(255, 92, 140))


class Frame:
    def __init__(self): self.p = {}
    def dot(self, x, y, c, a=255):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < W and 0 <= y < H: self.p[x, y] = C[c] + (a,)
    def oval(self, cx, cy, rx, ry, c):
        for y in range(int(cy - ry) - 1, int(cy + ry) + 2):
            for x in range(int(cx - rx) - 1, int(cx + rx) + 2):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1: self.dot(x, y, c)
    def rect(self, x, y, w, h, c):
        for j in range(h):
            for i in range(w): self.dot(x + i, y + j, c)
    def outline(self):
        for x, y in list(self.p):
            for d in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                q = x + d[0], y + d[1]
                if q not in self.p and 0 <= q[0] < W and 0 <= q[1] < H: self.p[q] = C['o'] + (255,)
    def heart(self, x, y, c='h'):
        for j, r in enumerate((".#.#.", "#####", "#####", ".###.", "..#..")):
            for i, v in enumerate(r):
                if v == '#': self.dot(x + i, y + j, c)
        self.dot(x + 1, y + 1, 'w')


def puppy(legs=(0, 0, 0, 0), lift=(0, 0, 0, 0), bob=0, dx=0, lean=0, tail=0, ear=0, eye='open', tongue=False, sit=0, head=0):
    f = Frame(); x = 33 + dx; y = 26 + bob; floor = 38
    def leg(i, lx, col):
        top = int(y + 3); bottom = floor - lift[i]
        f.rect(lx + legs[i], top, 4, max(2, bottom - top), col)
        f.rect(lx + legs[i], bottom - 2, 5, 2, 'b')
    leg(0, x - 6, 's'); leg(1, x + 6, 's')
    for i in range(8):                                   # wagging tail
        a = i / 7
        f.oval(x - 10 - 4 * a + tail * a * 2, y - 3 + sit - 8 * a, 1.9, 1.9, 'b' if i > 5 else 'f')
    f.oval(x, y + sit / 2, 11, 7 + sit / 3, 'f')
    f.oval(x + 1, y + 4 + sit / 2, 8, 2.6, 'b')
    f.oval(x - 4, y - 3 + sit / 2, 4, 2.6, 'e')
    leg(2, x - 9, 'f'); leg(3, x + 4, 'f')
    hx = x + 14 + lean; hy = y - 8 + head
    f.rect(hx - 7, hy + 7, 8, 2, 'c'); f.rect(hx - 2, hy + 9, 2, 2, 'g')       # collar and tag
    f.oval(hx, hy, 9, 8.2, 'f'); f.oval(hx + 7, hy + 3.5, 4.6, 3.4, 'b'); f.oval(hx + 3, hy - 4, 2, 2.5, 'b')
    if tongue: f.rect(hx + 6, hy + 7, 3, 4, 't')
    f.p = {q: v for q, v in f.p.items() if q[1] < floor}
    f.outline()
    f.rect(hx + 10, hy + 1, 2, 2, 'n')
    for i in range(3): f.dot(hx + 6 + i, hy + 6, 'n')
    if eye == 'open':
        f.rect(hx + 3, hy - 2, 3, 4, 'n'); f.dot(hx + 3, hy - 2, 'w'); f.dot(hx + 4, hy - 2, 'w')
    elif eye == 'happy':
        for a, b in ((2, 0), (3, -1), (4, -1), (5, 0)): f.dot(hx + a, hy + b, 'n')
    else:
        for a, b in ((2, -2), (3, -1), (4, 0), (3, 1), (2, 2)): f.dot(hx + a, hy + b, 'n')
    f.rect(hx + 2, hy + 4, 2, 1, 'k')
    g = Frame()                                          # floppy ear, outlined on its own
    for i in range(6): g.oval(hx - 5 - ear * i / 5, hy - 5 + i * (1.6 - abs(ear) * .15), 2.6 + i * .15, 2.4, 'e')
    g.outline(); f.p.update(g.p)
    return f


def walk(i):
    a = i / 8 * math.tau; s = [round(3 * math.sin(a + p)) for p in (0, math.pi, math.pi, 0)]
    l = [max(0, round(2.4 * math.cos(a + p))) for p in (0, math.pi, math.pi, 0)]
    return puppy(s, l, bob=-round(abs(math.sin(a))), tail=round(2 * math.sin(2 * a)), ear=round(2 * math.sin(a)), tongue=True)

def attack(i):                                           # the game deals the damage on frame 5
    if i < 5:
        return puppy(bob=[0, 1, 2, 2, 2][i], dx=[0, -1, -3, -4, -4][i], tail=(-2, 2)[i % 2], head=[0, 1, 2, 3, 2][i])
    if i < 9:
        k = (3, 3, 2, 1)[i - 5]
        f = puppy((-3, 3, -4, 4), (0, k, 0, k + 1), bob=-k, dx=k, lean=2, tail=-2, ear=3, eye='happy', tongue=True)
        f.heart(62 + (i - 5), 9 - (i - 5) * 2); return f
    return puppy(bob=(0, 1, 0, 0, 0)[i - 9], tail=(2, -2)[i % 2], eye='happy' if i < 11 else 'open', tongue=True)

def hit(i): return puppy((-1, 1, -1, 1), dx=-2 - i, tail=-1, ear=3 + i, eye='ouch', head=1)

def die(i):                                              # sits down happy and fades away among hearts
    f = puppy(sit=min(i, 3) * 2, bob=min(i, 2), tail=(-2, 2)[i % 2], eye='happy', tongue=True)
    if i > 4:
        keep = {5: 4, 6: 3, 7: 2, 8: 0}[i]
        f.p = {q: v for q, v in f.p.items() if (q[0] * 3 + q[1] * 2) % 5 < keep}
    for n, (x, y) in enumerate(((20, 14), (36, 9), (56, 7), (28, 4))):
        if n < i < 8: f.heart(x, max(0, y - i + n + 1))
    return f

rows = [[walk(i) for i in range(8)], [attack(i) for i in range(14)], [hit(i) for i in range(2)], [die(i) for i in range(9)]]

def png(path, w, h, get):
    raw = b''.join(b'\0' + b''.join(bytes(get(x, y)) for x in range(w)) for y in range(h))
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>2I5B', w, h, 8, 6, 0, 0, 0))
                           + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

png(sys.argv[1], W * 14, H * 4, lambda x, y: rows[y // H][x // W].p.get((x % W, y % H), (0, 0, 0, 0)) if x // W < len(rows[y // H]) else (0, 0, 0, 0))
if len(sys.argv) > 2:                                    # enlarged preview: chosen frames
    pick = [rows[0][i] for i in (0, 2, 4, 6)] + [rows[1][i] for i in (0, 3, 5, 7)] + [rows[2][0], rows[2][1], rows[3][3], rows[3][6]]
    z = 5
    png(sys.argv[2], W * 4 * z, H * 3 * z, lambda x, y: pick[y // (H * z) * 4 + x // (W * z)].p.get((x // z % W, y // z % H), (255, 214, 230, 255)))
