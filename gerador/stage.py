"""Shared stage: palette, type, and the SVG document builder used by every asset."""
import pathlib
import random

from cutlib import *

PAL = {
    "field": "#4A3FB6",   # violet construction paper — the set
    "deep": "#3D3399",    # the same paper in shade
    "paper": "#F6F1E7",   # white card
    "gold": "#FFC233",    # marigold card
    "tomato": "#FF5C49",  # red card
    "ink": "#15121E",     # black card / shadows
}

_ARCHIVO = str(pathlib.Path(__file__).parent / "node_modules/@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2")
_fonts = {}


def font(wght, wdth):
    key = (wght, wdth)
    if key not in _fonts:
        _fonts[key] = Font(_ARCHIVO, {"wght": wght, "wdth": wdth})
    return _fonts[key]


SHADOW = (5.0, 7.0)   # where the lamp throws the shadow
SHADOW_OP = 0.30


class Stage:
    def __init__(self, w, h, seed=1, title="", desc=""):
        self.w, self.h = w, h
        self.rng = random.Random(seed)
        self.title, self.desc = title, desc
        self.css = []
        self.defs = []
        self.body = []
        self._names = set()

    # -- css helpers ---------------------------------------------------------
    def rule(self, s):
        self.css.append(s)

    def steps(self, name, n, poses, prop="transform"):
        """Register step keyframes once; poses = {tick: value}."""
        if name in self._names:
            return name
        self._names.add(name)
        self.css.append(keyframes(name, n, poses, prop))
        return name

    def steps_multi(self, name, n, rows):
        """rows = {tick: 'prop:value;prop:value'} (already css declarations)."""
        if name in self._names:
            return name
        self._names.add(name)
        out = []
        last = None
        for t in sorted(rows):
            if rows[t] == last:
                continue
            out.append("%s{%s}" % (pct(t, n), rows[t]))
            last = rows[t]
        self.css.append("@keyframes %s{%s}" % (name, "".join(out)))
        return name

    def add(self, s):
        self.body.append(s)

    # -- output --------------------------------------------------------------
    def svg(self):
        head = (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" role="img" aria-labelledby="t d">'
            % (self.w, self.h)
        )
        meta = "<title id=\"t\">%s</title><desc id=\"d\">%s</desc>" % (self.title, self.desc)
        base = (
            "*{animation-timing-function:step-end!important}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}.q0,.rm{visibility:visible!important}}"
        )
        style = "<style>%s%s</style>" % (base, "".join(self.css))
        defs = "<defs>%s</defs>" % "".join(self.defs) if self.defs else ""
        return head + meta + style + defs + "".join(self.body) + "</svg>"


class Still:
    """Pieces that stay put. Like a real set, they are re-shot on every exposure:
    each of the `n` poses is a slightly different photograph (tiny nudges, edges that
    never land twice in the same place). Only one pose is visible at a time."""

    def __init__(self, stage, n=4, hold=2, name="q"):
        self.st = stage
        self.n = n
        self.hold = hold
        self.name = name
        self.items = []

    def add(self, shape, fill, shadow=True, jit=0.35, shift=0.5, turn=0.22, intro=None, intro_kind=0, about=None, extra="", soff=None):
        self.items.append(dict(shape=shape, fill=fill, shadow=shadow, jit=jit, shift=shift, turn=turn,
                               intro=intro, kind=intro_kind, about=about, extra=extra, soff=soff))

    def emit(self):
        st = self.st
        n, hold = self.n, self.hold
        total = n * hold
        out = []
        st.rule(".%s{visibility:hidden}" % self.name)
        for k in range(n):
            rows = {}
            if k > 0:
                rows[0] = "visibility:hidden"
            rows[k * hold] = "visibility:visible"
            if (k + 1) * hold < total:
                rows[(k + 1) * hold] = "visibility:hidden"
            nm = st.steps_multi("%s%d" % (self.name, k), total, rows)
            st.rule(".%s%d{animation:%s %s infinite}" % (self.name, k, nm, seconds(total)))
            rng = random.Random(st.rng.random())
            shadows, bodies = [], []
            for it in self.items:
                sh = it["shape"]
                if it["jit"]:
                    sh = jitter(sh, it["jit"], rng)
                sh = nudge(sh, rng, it["shift"], it["turn"], it["about"])
                cls = ""
                if it["intro"] is not None:
                    cls = ' class="in in%d" style="animation-delay:%s"' % (it["kind"], seconds(it["intro"]))
                if it["shadow"]:
                    shadows.append('<path%s d="%s"/>' % (cls, path_d(translate(sh, *(it["soff"] or SHADOW)))))
                bodies.append('<path%s fill="%s"%s d="%s"/>' % (cls, it["fill"], it["extra"], path_d(sh)))
            g = '<g class="%s %s%d">' % (self.name, self.name, k)
            g += '<g fill="%s" opacity="%s">%s</g>' % (PAL["ink"], SHADOW_OP, "".join(shadows))
            g += "".join(bodies) + "</g>"
            out.append(g)
        return "".join(out)


def intro_rules(st):
    """A piece being placed by hand: dropped a little crooked, then straightened."""
    kinds = [
        [(9, -17, 8), (3, -5, -4), (-1, 1, 1.5)],
        [(-8, -15, -9), (-2, -6, 3.5), (1, 1, -1)],
        [(5, -20, 5), (-3, -4, -5), (1, -1, 2)],
        [(4, -12, 2.2), (-2, -3, -1.2), (1, 0, 0.5)],   # wide pieces: strips, tags
    ]
    st.rule(".in{transform-box:fill-box;transform-origin:center;animation-duration:%s;animation-fill-mode:both;animation-iteration-count:1}" % seconds(5))
    for i, k in enumerate(kinds):
        rows = {0: "opacity:0"}
        for j, (x, y, r) in enumerate(k):
            rows[j + 1] = "opacity:1;transform:translate(%spx,%spx) rotate(%sdeg)" % (x, y, r)
        rows[4] = "opacity:1;transform:none"
        st.steps_multi("in%d" % i, 5, rows)
        st.rule(".in%d{animation-name:in%d}" % (i, i))


def thick(pts, w):
    """Polyline -> polygon of constant width (mitred), for check marks, bolts, arrows."""
    n = len(pts)
    left, right = [], []
    for i in range(n):
        if i == 0:
            dx, dy = pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]
        elif i == n - 1:
            dx, dy = pts[-1][0] - pts[-2][0], pts[-1][1] - pts[-2][1]
        else:
            ax, ay = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]
            bx, by = pts[i + 1][0] - pts[i][0], pts[i + 1][1] - pts[i][1]
            la, lb = math.hypot(ax, ay), math.hypot(bx, by)
            dx, dy = ax / la + bx / lb, ay / la + by / lb
        L = math.hypot(dx, dy) or 1e-9
        nx, ny = -dy / L, dx / L
        k = 1.0
        if 0 < i < n - 1:
            ax, ay = pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]
            la = math.hypot(ax, ay)
            cosang = (nx * (-ay / la) + ny * (ax / la))
            k = 1.0 / max(0.35, abs(cosang))
        left.append((pts[i][0] + nx * w / 2 * k, pts[i][1] + ny * w / 2 * k))
        right.append((pts[i][0] - nx * w / 2 * k, pts[i][1] - ny * w / 2 * k))
    return [left + right[::-1]]


def paper_flecks(st, w, h, tile=260, n=210, seed=3):
    """Fibres in the card stock: a tiled scatter of tiny light and dark strokes."""
    r = random.Random(seed)
    light, dark = [], []
    for i in range(n):
        x, y = r.uniform(0, tile), r.uniform(0, tile)
        a = r.uniform(0, math.pi)
        L = r.uniform(1.5, 5.5)
        dx, dy = math.cos(a) * L, math.sin(a) * L
        seg = "M%.1f %.1fl%.1f %.1f" % (x, y, dx, dy)
        (light if i % 2 else dark).append(seg)
    st.defs.append(
        '<pattern id="flk" width="%d" height="%d" patternUnits="userSpaceOnUse">'
        '<path d="%s" stroke="#fff" stroke-width=".9" opacity=".10" fill="none"/>'
        '<path d="%s" stroke="#15121E" stroke-width=".9" opacity=".09" fill="none"/></pattern>'
        % (tile, tile, "".join(light), "".join(dark)))
    return '<rect width="%d" height="%d" fill="url(#flk)"/>' % (w, h)


def exposure_flicker(st, w, h, seed=4):
    """Every exposure is lit a hair differently — the tell-tale flicker of stop motion."""
    r = random.Random(seed)
    n = 14
    rows = {}
    for t in range(0, n, 2):
        rows[t] = "%.3f" % r.choice([0, 0.012, 0.022, 0.03, 0.008, 0.018])
    nm = st.steps("flick", n, rows, prop="opacity")
    st.rule(".flick{animation:%s %s infinite}" % (nm, seconds(n)))
    return '<rect class="flick" width="%d" height="%d" fill="#fff" opacity="0"/>' % (w, h)


# ----------------------------------------------------------------------------
# moving things
# ----------------------------------------------------------------------------


def _tf(x=0.0, y=0.0, r=0.0, sx=1.0, sy=1.0):
    parts = []
    if abs(x) > 0.04 or abs(y) > 0.04:
        parts.append("translate(%spx,%spx)" % (_n1(x), _n1(y)))
    if abs(r) > 0.04:
        parts.append("rotate(%sdeg)" % _n1(r))
    if abs(sx - 1) > 0.004 or abs(sy - 1) > 0.004:
        parts.append("scale(%s,%s)" % (_n2(sx), _n2(sy)))
    return " ".join(parts) or "none"


def _n1(v):
    s = ("%.1f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def _n2(v):
    s = ("%.3f" % v).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


class Clip:
    """One loop of C poses. An actor is a group whose position is set by hand on every
    pose: sparse keys are held (never tweened) and a small nudge is added every few
    poses, because nothing sits perfectly still between two exposures."""

    def __init__(self, st, C, prefix="a", seed=None):
        self.st, self.C, self.prefix = st, C, prefix
        self.i = 0
        self.rng = random.Random(st.rng.random() if seed is None else seed)

    def _name(self):
        self.i += 1
        return "%s%d" % (self.prefix, self.i)

    def track(self, keys, default=(0, 0, 0, 1, 1)):
        """Sparse {tick: (x, y, r, sx, sy)} -> dense list, holding the last key."""
        cur = default
        if keys:
            last = max(keys)
            cur = _pad(keys[last])          # the loop wraps: start from the final pose
        out = []
        for t in range(self.C):
            if keys and t in keys:
                cur = _pad(keys[t])
            out.append(cur)
        return out

    def keys_css(self, keys=None, nudge=(0.5, 0.7, 2), phase=0):
        tr = self.track(keys)
        amp_t, amp_r, every = nudge
        rows = {}
        j = (0.0, 0.0, 0.0)
        for t in range(self.C):
            if every and (t + phase) % every == 0:
                j = (self.rng.uniform(-amp_t, amp_t), self.rng.uniform(-amp_t, amp_t) * 0.7, self.rng.uniform(-amp_r, amp_r))
            x, y, r, sx, sy = tr[t]
            rows[t] = _tf(x + j[0], y + j[1], r + j[2], sx, sy)
        return rows

    def actor(self, pieces, keys=None, vis=None, at=(0, 0), nudge=(0.5, 0.7, 2), shadow=True, extra="", phase=None, shadow_off=None, rest=False):
        """pieces: [(shape, fill)] in local coords (origin = pivot). Returns svg.
        rest=True keeps the actor in the still frame shown when motion is reduced."""
        st = self.st
        nm = self._name()
        rows = self.keys_css(keys, nudge, self.rng.randrange(2) if phase is None else phase)
        st.steps(nm, self.C, rows)
        anims = ["%s %s infinite" % (nm, seconds(self.C))]
        hidden0 = ""
        if vis:
            vrows = {t: ("visible" if v else "hidden") for t, v in vis.items()}
            if 0 not in vrows:
                vrows[0] = vrows[max(vrows)]
            st.steps(nm + "v", self.C, vrows, prop="visibility")
            anims.append("%sv %s infinite" % (nm, seconds(self.C)))
            if vrows[0] == "hidden":
                hidden0 = "visibility:hidden;"
        st.rule(".%s{%sanimation:%s}" % (nm, hidden0, ",".join(anims)))
        inner = ""
        if shadow and pieces:
            so = shadow_off or SHADOW
            allc = [c for shp, _ in pieces for c in shp]
            inner += '<path fill="%s" opacity="%s" d="%s"/>' % (PAL["ink"], SHADOW_OP, path_d(translate(allc, *so)))
        for shp, fill in pieces:
            inner += '<path fill="%s" d="%s"/>' % (PAL.get(fill, fill), path_d(shp))
        g = '<g class="%s%s">%s%s</g>' % (nm, " rm" if rest else "", inner, extra)
        if at != (0, 0):
            g = '<g transform="translate(%s %s)">%s</g>' % (_n1(at[0]), _n1(at[1]), g)
        return g

    def show(self, svg_inner, vis, cls=None, rest=False):
        """Wrap raw svg in a group that is only visible on some poses."""
        st = self.st
        nm = cls or self._name()
        vrows = {t: ("visible" if v else "hidden") for t, v in vis.items()}
        if 0 not in vrows:
            vrows[0] = vrows[max(vrows)]
        st.steps(nm, self.C, vrows, prop="visibility")
        st.rule(".%s{%sanimation:%s %s infinite}" % (nm, "visibility:hidden;" if vrows[0] == "hidden" else "", nm, seconds(self.C)))
        return '<g class="%s%s">%s</g>' % (nm, " rm" if rest else "", svg_inner)


def _pad(k):
    k = tuple(k)
    return k + (0, 0, 0, 1, 1)[len(k):]


def pop(t, big=1.13):
    """Placed on the set: appears small, overshoots, settles."""
    return {t: (0, 0, 0, .35, .35), t + 1: (0, 0, 0, big, big), t + 2: (0, 0, 0, .96, .96), t + 3: (0, 0, 0, 1, 1)}


def pieces_svg(pieces, shadow=True, shadow_off=None):
    s = ""
    if shadow:
        allc = [c for shp, _ in pieces for c in shp]
        s += '<path fill="%s" opacity="%s" d="%s"/>' % (PAL["ink"], SHADOW_OP, path_d(translate(allc, *(shadow_off or SHADOW))))
    for shp, fill in pieces:
        s += '<path fill="%s" d="%s"/>' % (PAL.get(fill, fill), path_d(shp))
    return s


def sheet_open(st, w, h, pad=5, fill=None):
    """Start the violet sheet with its hand-cut edge; everything after is clipped to it."""
    sh = cut(rect(pad, pad, w - 2 * pad, h - 2 * pad), eps=0.1, wobble=1.3, long_edge=85, rng=st.rng)
    st.defs.append('<clipPath id="sheet"><path d="%s"/></clipPath>' % path_d(sh))
    st.add('<g clip-path="url(#sheet)"><rect width="%d" height="%d" fill="%s"/>' % (w, h, fill or PAL["field"]))


def sheet_close(st, w, h, flecks=True, flicker=True):
    if flecks:
        st.add(paper_flecks(st, w, h))
    if flicker:
        st.add(exposure_flicker(st, w, h))
    st.add("</g>")
