# A small pixel drawing kit: flat shapes with a rim of shade and an outline, faces with moods.
import functools, math, random, struct, zlib

OUT = '#38203f'
sin, cos, pi, tau = math.sin, math.cos, math.pi, math.tau


def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else c
def mix(a, b, t): return tuple(round(p + (q - p) * t) for p, q in zip(rgb(a), rgb(b)))
def dark(c, t=.28): return mix(c, '#4a1f5c', t)
def light(c, t=.4): return mix(c, '#ffffff', t)


def ell(x, y, rx, ry=None, a=0):
    i, j = math.floor(x), math.floor(y) # the same shape somewhere else is only moved
    return {(u + i, v + j) for u, v in _ell(round(x - i, 2), round(y - j, 2), round(rx, 2), None if ry is None else round(ry, 2), round(a, 2))}


@functools.lru_cache(20000)
def _ell(x, y, rx, ry, a):
    ry = rx if ry is None else ry
    rx, ry = max(rx, .5), max(ry, .5); m = max(rx, ry) + 1; ca, sa = cos(a), sin(a); s = set()
    for j in range(math.floor(y - m), math.ceil(y + m) + 1):
        for i in range(math.floor(x - m), math.ceil(x + m) + 1):
            u, v = i - x, j - y
            if ((u * ca + v * sa) / rx) ** 2 + ((v * ca - u * sa) / ry) ** 2 <= 1.0: s.add((i, j))
    return s


def poly(*pts):
    s = set(); n = len(pts)
    for j in range(math.floor(min(p[1] for p in pts)), math.ceil(max(p[1] for p in pts)) + 1):
        xs = []
        for k in range(n):
            (x0, y0), (x1, y1) = pts[k], pts[(k + 1) % n]
            if (y0 <= j < y1) or (y1 <= j < y0): xs.append(x0 + (j - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            for i in range(math.ceil(a - .5), math.floor(b + .5) + 1): s.add((i, j))
    return s


# A bent stroke, from width w0 at the start to w1 at the end.
def line(pts, w0, w1=None):
    w1 = w0 if w1 is None else w1; s = set(); n = len(pts) - 1
    for k in range(n):
        (x0, y0), (x1, y1) = pts[k], pts[k + 1]; m = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 1.5))
        for q in range(m + 1):
            t = q / m; w = w0 + (w1 - w0) * (k + t) / n; x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            s |= ell(x, y, w / 2) if w > 1.6 else {(round(x), round(y))}
    return s


def curve(p, q, r, n=10):
    return [((1 - t) ** 2 * p[0] + 2 * t * (1 - t) * q[0] + t * t * r[0], (1 - t) ** 2 * p[1] + 2 * t * (1 - t) * q[1] + t * t * r[1]) for t in (i / n for i in range(n + 1))]


def star(x, y, r, a=-pi / 2, n=5, inner=.48):
    return poly(*[(x + cos(a + pi * k / n) * (r if k % 2 == 0 else r * inner), y + sin(a + pi * k / n) * (r if k % 2 == 0 else r * inner)) for k in range(2 * n)])


def heart(x, y, r):
    return ell(x - r * .45, y - r * .3, r * .55) | ell(x + r * .45, y - r * .3, r * .55) | poly((x - r, y - r * .1), (x + r, y - r * .1), (x, y + r))


def grow(s): return s | {(x + a, y + b) for x, y in s for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))}


class Pic:
    def __init__(self, w, h): self.w, self.h, self.p = w, h, {}

    # One part: shapes that belong together, in one colour.
    def part(self, col, *shapes, rim=True, shade=True, edge=None):
        s = set().union(*shapes)
        if not s: return s
        if rim:
            e = rgb(edge) if edge else dark(col, .5)
            for q in grow(s) - s: self.p[q] = e
        size = min(max(q[0] for q in s) - min(q[0] for q in s), max(q[1] for q in s) - min(q[1] for q in s))
        d = 0 if size < 4 else 1 if size < 13 else 2 if size < 26 else 3
        c, lo, hi = rgb(col), dark(col), light(col)
        for x, y in s:
            self.p[x, y] = c if not d or not shade else lo if (x + (d + 1) // 2, y + d) not in s else hi if (x - (d + 1) // 2, y - d) not in s and size > 7 else c
        return s

    def dots(self, col, *pts):
        for q in pts: self.p[round(q[0]), round(q[1])] = rgb(col)

    # Only on what is already drawn: spots, stripes, bellies.
    def paint(self, col, s, on=None):
        for q in s:
            if q in self.p and (on is None or q in on): self.p[q] = rgb(col)

    def outline(self, col=OUT):
        s = set(self.p)
        for q in grow(s) - s: self.p[q] = rgb(col)

    def cut(self, keep):
        self.p = {q: c for q, c in self.p.items() if keep(*q)}

    def under(self, other):
        for q, c in other.p.items(): self.p.setdefault(q, c)

    def over(self, other): self.p.update(other.p)

    def mirror(self, x):
        self.p = {(round(2 * x - q[0]), q[1]): c for q, c in self.p.items()}


# mood: open, happy, hurt, sleepy
def eye(c, x, y, r, mood='open', col='#2c1738', side=1):
    x, y = round(x), round(y)
    if mood == 'happy':
        c.dots(col, (x - 1, y), (x, y - 1), (x + 1, y)); r >= 10 and c.dots(col, (x - 2, y + 1), (x + 2, y + 1))
    elif mood == 'hurt':
        c.dots(col, (x - side, y - 1), (x, y), (x - side, y + 1)) if r < 10 else c.dots(col, (x - 2 * side, y - 2), (x - side, y - 1), (x, y), (x - side, y + 1), (x - 2 * side, y + 2))
    elif mood == 'sleepy': c.dots(col, (x - 1, y), (x, y), (x + 1, y))
    elif r < 6: c.dots(col, (x, y), (x, y - 1))
    elif r < 10: c.dots(col, *[(x + a, y + b) for a in (0, 1) for b in (-1, 0, 1)]); c.dots('#ffffff', (x, y - 1))
    elif r < 16: c.dots(col, *[(x + a, y + b) for a in (-1, 0, 1) for b in (-2, -1, 0, 1, 2)]); c.dots('#ffffff', (x - 1, y - 2), (x, y - 2), (x - 1, y - 1)); c.dots('#8f6bb0', (x + 1, y + 2))
    else: c.part(col, ell(x, y, r * .13, r * .2), rim=False, shade=False); c.part('#ffffff', ell(x - r * .04, y - r * .09, r * .06), rim=False, shade=False)


def ears(c, x, y, r, kind, col, inner='#ff9cc4', f=1, w=0):
    if kind == 'point':
        for s in (-1, 1):
            a = (x + s * r * .62, y - r * .62)
            c.part(col, poly((a[0] - r * .42, a[1] + r * .2), (a[0] + s * r * .22, a[1] - r * .85), (a[0] + r * .42, a[1] + r * .2)))
            if r > 5: c.paint(inner, poly((a[0] - r * .18, a[1] + r * .1), (a[0] + s * r * .16, a[1] - r * .45), (a[0] + r * .2, a[1] + r * .1)))
    elif kind == 'round':
        for s in (-1, 1):
            c.part(col, ell(x + s * r * .75, y - r * .72, r * .38))
            if r > 5: c.paint(inner, ell(x + s * r * .75, y - r * .68, r * .19))
    elif kind == 'long':
        for s in (-1, 1):
            c.part(col, ell(x + s * r * .42 - w * f, y - r * 1.35, r * .24, r * .72, s * .15 - w * .1))
            if r > 5: c.paint(inner, ell(x + s * r * .42 - w * f, y - r * 1.3, r * .1, r * .45, s * .15))
    elif kind == 'mouse': # long, with dark tips
        for s in (-1, 1):
            q = ell(x + s * r * .78, y - r * 1.15, r * .24, r * .72, s * .42)
            c.part(col, q); c.paint('#3a2a33', {p for p in q if p[1] < y - r * 1.38})


def face(c, x, y, r, mood='open', f=1, blush='#ff8fb0', mouth='smile', nose=None, gap=.42, eyes=True, look=.16):
    x += f * r * look
    if eyes:
        for s in (-1, 1): eye(c, x + s * r * gap, y + r * .08, r, mood, side=-s)
    if blush and r > 5:
        for s in (-1, 1): c.paint(blush, ell(x + s * r * .72, y + r * .42, max(1, r * .15), max(.6, r * .1)))
    x, m = round(x), round(y + r * .42)
    if nose: c.dots(nose, *([(x, m - 1)] if r < 8 else [(x - 1, m - 2), (x, m - 2), (x + 1, m - 2), (x, m - 1)]))
    if r < 5: return
    if mouth == 'open': c.part('#b3304f', ell(x, m + r * .16, max(1, r * .15), max(1, r * .18)), rim=False, shade=False)
    elif r < 9: c.dots('#5a2a40', (x - 1, m), (x, m + 1), (x + 1, m))
    else: c.dots('#5a2a40', (x - 2, m), (x - 1, m + 1), (x, m), (x + 1, m + 1), (x + 2, m))


def write(path, w, h, get):
    raw = bytearray()
    for y in range(h):
        raw.append(0)
        for x in range(w): raw += bytes(get(x, y))
    chunk = lambda t, d: struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d))
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>2I5B', w, h, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(bytes(raw), 9)) + chunk(b'IEND', b''))
