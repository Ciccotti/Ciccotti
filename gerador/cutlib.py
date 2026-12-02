"""cutlib — tiny toolkit for cut-paper, stop-motion SVG.

Fonts are converted to outlines (no font dependency at render time), outlines are
"cut" into facets like scissor work, and every moving thing is quantised to a
shared 12-poses-per-second clock (animation "on twos").
"""
import io
import math
import random

import uharfbuzz as hb
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

# ----------------------------------------------------------------------------
# fonts -> polylines
# ----------------------------------------------------------------------------


class _FlatPen(BasePen):
    def __init__(self, glyph_set, steps=14):
        super().__init__(glyph_set)
        self.contours = []
        self.cur = None
        self.steps = steps

    def _moveTo(self, p):
        self._flush()
        self.cur = [p]

    def _lineTo(self, p):
        self.cur.append(p)

    def _curveToOne(self, p1, p2, p3):
        p0 = self.cur[-1]
        n = self.steps
        for i in range(1, n + 1):
            t = i / n
            mt = 1 - t
            x = mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0] + 3 * mt * t * t * p2[0] + t ** 3 * p3[0]
            y = mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1] + 3 * mt * t * t * p2[1] + t ** 3 * p3[1]
            self.cur.append((x, y))

    def _flush(self):
        if self.cur and len(self.cur) > 2:
            c = self.cur
            if _dist(c[0], c[-1]) < 1e-6:
                c = c[:-1]
            self.contours.append(c)
        self.cur = None

    def _closePath(self):
        self._flush()

    def _endPath(self):
        self._flush()


class Font:
    def __init__(self, path, axes=None):
        f = TTFont(path)
        if axes and "fvar" in f:
            f = instancer.instantiateVariableFont(f, axes, inplace=False)
        f.flavor = None
        buf = io.BytesIO()
        f.save(buf)
        data = buf.getvalue()
        self.tt = TTFont(io.BytesIO(data))
        self.gs = self.tt.getGlyphSet()
        self.upm = self.tt["head"].unitsPerEm
        self.order = self.tt.getGlyphOrder()
        self._face = hb.Face(data)
        self._font = hb.Font(self._face)
        os2 = self.tt["OS/2"]
        self.cap = getattr(os2, "sCapHeight", 0) or 700
        self.xh = getattr(os2, "sxHeight", 0) or 500

    def shape(self, text, size, tracking=0.0, features=None):
        """-> ([(glyph_name, x, y, char)], total_width) in px, y down."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self._font, buf, features or {})
        s = size / self.upm
        out = []
        x = 0.0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            name = self.order[info.codepoint]
            ch = text[info.cluster] if info.cluster < len(text) else ""
            out.append((name, x + pos.x_offset * s, -pos.y_offset * s, ch))
            x += pos.x_advance * s + tracking
        if out:
            x -= tracking
        return out, x

    def glyph(self, name, size):
        """Flattened contours of one glyph at origin (baseline at y=0, y down)."""
        pen = _FlatPen(self.gs)
        self.gs[name].draw(pen)
        pen._flush()
        s = size / self.upm
        return [[(x * s, -y * s) for (x, y) in c] for c in pen.contours]

    def text(self, text, size, x=0.0, y=0.0, tracking=0.0, anchor="start"):
        """-> list of glyph shapes; each is a list of contours, already positioned."""
        run, w = self.shape(text, size, tracking)
        ox = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
        shapes = []
        for name, gx, gy, ch in run:
            cs = self.glyph(name, size)
            if not cs:
                continue
            shapes.append(translate(cs, ox + gx, y + gy))
        return shapes

    def width(self, text, size, tracking=0.0):
        return self.shape(text, size, tracking)[1]


# ----------------------------------------------------------------------------
# geometry
# ----------------------------------------------------------------------------


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def translate(cs, dx, dy):
    return [[(x + dx, y + dy) for (x, y) in c] for c in cs]


def affine(cs, m):
    a, b, c, d, e, f = m
    return [[(a * x + c * y + e, b * x + d * y + f) for (x, y) in k] for k in cs]


def rot_about(cs, deg, cx, cy, sx=1.0, sy=None):
    sy = sx if sy is None else sy
    r = math.radians(deg)
    co, si = math.cos(r), math.sin(r)
    out = []
    for k in cs:
        o = []
        for (x, y) in k:
            x0, y0 = (x - cx) * sx, (y - cy) * sy
            o.append((cx + x0 * co - y0 * si, cy + x0 * si + y0 * co))
        out.append(o)
    return out


def bbox(cs):
    xs = [p[0] for c in cs for p in c]
    ys = [p[1] for c in cs for p in c]
    return min(xs), min(ys), max(xs), max(ys)


def center(cs):
    x0, y0, x1, y1 = bbox(cs)
    return (x0 + x1) / 2, (y0 + y1) / 2


def _rdp_open(pts, eps):
    if len(pts) < 3:
        return pts
    keep = [False] * len(pts)
    keep[0] = keep[-1] = True
    stack = [(0, len(pts) - 1)]
    while stack:
        i0, i1 = stack.pop()
        ax, ay = pts[i0]
        bx, by = pts[i1]
        dx, dy = bx - ax, by - ay
        L = math.hypot(dx, dy) or 1e-9
        best, bi = -1.0, -1
        for i in range(i0 + 1, i1):
            px, py = pts[i]
            d = abs((px - ax) * dy - (py - ay) * dx) / L
            if d > best:
                best, bi = d, i
        if best > eps:
            keep[bi] = True
            stack.append((i0, bi))
            stack.append((bi, i1))
    return [p for p, k in zip(pts, keep) if k]


def rdp_closed(c, eps):
    """Ramer-Douglas-Peucker on a closed contour."""
    n = len(c)
    if n < 5:
        return c
    i0 = 0
    i1 = max(range(n), key=lambda i: _dist(c[i], c[i0]))
    a = c[i0:i1 + 1]
    b = c[i1:] + c[:1]
    ra = _rdp_open(a, eps)
    rb = _rdp_open(b, eps)
    return ra[:-1] + rb[:-1]


def resample_closed(c, step):
    """Insert points so that no edge is longer than `step`."""
    out = []
    n = len(c)
    for i in range(n):
        a, b = c[i], c[(i + 1) % n]
        d = _dist(a, b)
        k = max(1, int(math.ceil(d / step)))
        for j in range(k):
            t = j / k
            out.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))
    return out


def cut(cs, eps=1.6, wobble=0.0, long_edge=None, rng=None):
    """Scissor-cut look: simplify curves into facets, optionally make long straight
    cuts slightly unsteady."""
    rng = rng or random
    out = []
    for c in cs:
        k = rdp_closed(c, eps)
        if long_edge:
            k2 = []
            n = len(k)
            for i in range(n):
                a, b = k[i], k[(i + 1) % n]
                k2.append(a)
                d = _dist(a, b)
                if d > long_edge:
                    m = int(d // long_edge)
                    nx, ny = -(b[1] - a[1]) / d, (b[0] - a[0]) / d
                    for j in range(1, m + 1):
                        t = j / (m + 1) + rng.uniform(-0.08, 0.08)
                        off = rng.uniform(-wobble, wobble)
                        k2.append((a[0] + (b[0] - a[0]) * t + nx * off, a[1] + (b[1] - a[1]) * t + ny * off))
            k = k2
        if len(k) >= 3:
            out.append(k)
    return out


def jitter(cs, amt, rng):
    return [[(x + rng.uniform(-amt, amt), y + rng.uniform(-amt, amt)) for (x, y) in c] for c in cs]


def nudge(cs, rng, shift=0.6, turn=0.35, about=None):
    """A tiny rigid move, like a piece touched between two exposures."""
    cx, cy = about or center(cs)
    return translate(rot_about(cs, rng.uniform(-turn, turn), cx, cy), rng.uniform(-shift, shift), rng.uniform(-shift, shift))


def path_d(cs, prec=1):
    parts = []
    for c in cs:
        if len(c) < 2:
            continue
        pts = [(round(x, prec), round(y, prec)) for (x, y) in c]
        seg = ["M%s %s" % (_n(pts[0][0]), _n(pts[0][1]))]
        px, py = pts[0]
        for (x, y) in pts[1:]:
            seg.append("l%s %s" % (_n(round(x - px, prec)), _n(round(y - py, prec))))
            px, py = x, y
        parts.append("".join(seg) + "z")
    return "".join(parts)


def _n(v):
    s = ("%.2f" % v).rstrip("0").rstrip(".")
    if s in ("-0", ""):
        s = "0"
    if s.startswith("0."):
        s = s[1:]
    elif s.startswith("-0."):
        s = "-" + s[2:]
    return s


# ----------------------------------------------------------------------------
# primitive shapes (as high-res polylines, to be cut afterwards)
# ----------------------------------------------------------------------------


def rect(x, y, w, h):
    return [[(x, y), (x + w, y), (x + w, y + h), (x, y + h)]]


def poly(*pts):
    return [list(pts)]


def circle(cx, cy, r, n=72):
    return [[(cx + r * math.cos(2 * math.pi * i / n), cy + r * math.sin(2 * math.pi * i / n)) for i in range(n)]]


def ellipse(cx, cy, rx, ry, n=72):
    return [[(cx + rx * math.cos(2 * math.pi * i / n), cy + ry * math.sin(2 * math.pi * i / n)) for i in range(n)]]


def rrect(x, y, w, h, r, n=10):
    r = min(r, w / 2, h / 2)
    pts = []
    corners = [(x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)]
    for (cx, cy, a0) in corners:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return [pts]


def reverse(cs):
    return [list(reversed(c)) for c in cs]


def ring(cx, cy, r_out, r_in, n=72):
    return circle(cx, cy, r_out, n) + reverse(circle(cx, cy, r_in, n))


# ----------------------------------------------------------------------------
# the frame clock
# ----------------------------------------------------------------------------

FPS = 12  # poses per second: 24 fps film, shot "on twos"
TICK = 1.0 / FPS


def pct(i, n):
    """Keyframe percentage for tick i of n."""
    return ("%.4f" % (100.0 * i / n)).rstrip("0").rstrip(".") + "%"


def keyframes(name, n, poses, prop="transform"):
    """Step keyframes: poses is {tick: value}. Value holds until the next key."""
    ticks = sorted(poses)
    rows = []
    last = None
    for t in ticks:
        v = poses[t]
        if v == last:
            continue
        rows.append("%s{%s:%s}" % (pct(t, n), prop, v))
        last = v
    return "@keyframes %s{%s}" % (name, "".join(rows))


def seconds(ticks):
    return ("%.4f" % (ticks * TICK)).rstrip("0").rstrip(".") + "s"
