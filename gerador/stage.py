"""Shared stage: themes, type, and the SVG document builder used by every asset.

Every asset is drawn on a transparent background so it takes the colour of the
GitHub page, and is generated twice: once for the dark theme, once for the light one.
"""
import pathlib
import random

from cutlib import *

THEMES = {
    # for GitHub's dark themes: paper pieces are light, the page shows through as "ink"
    "escuro": {
        "text": "#F6F1E7",      # hand-cut lettering laid straight on the page
        "paper": "#F6F1E7",     # white card
        "plate": "#F6F1E7",     # strips and tags with words cut out of them
        "under": "#12141C",     # what shows through those cut-out words
        "gold": "#FFC233",
        "tomato": "#FF5C49",
        "ink": "#15121E",       # marks drawn on cards
        "struct": "#5D51D8",    # machines, frames, bodies
        "struct2": "#4338B4",   # the same card, in shade
        "block": "#5D51D8",     # coloured blocks inside cards
        "block2": "#9D94F2",
        "deep": "#171B2C",      # backdrops, barely off the page colour
        "screen": "#12151F",
        "muted": "#8B949E",     # captions
        "line": "#30363D",      # the frame around each card
        "eye": "#F6F1E7",
        "shadow": "#000000",
        "shadow_op": 0.5,
        "outline": None,
    },
    # for GitHub's light themes: lettering is dark, white cards get a hairline
    "claro": {
        "text": "#1F2328",
        "paper": "#FEFEFD",
        "plate": "#4A3FB6",
        "under": "#FFFFFF",
        "gold": "#FFC233",
        "tomato": "#FF5C49",
        "ink": "#1F2328",
        "struct": "#4A3FB6",
        "struct2": "#3A3096",
        "block": "#4A3FB6",
        "block2": "#A49CF0",
        "deep": "#ECEAFB",
        "screen": "#E6E3FA",
        "muted": "#59636E",
        "line": "#D1D9E0",
        "eye": "#FFFFFF",
        "shadow": "#1F2328",
        "shadow_op": 0.16,
        "outline": "#C4CBD4",
    },
}

PAL = dict(THEMES["escuro"])
THEME = ["escuro"]


def use_theme(name):
    """Switch the palette in place (modules hold a reference to PAL)."""
    PAL.clear()
    PAL.update(THEMES[name])
    THEME[0] = name


_ARCHIVO = str(pathlib.Path(__file__).parent / "node_modules/@fontsource-variable/archivo/files/archivo-latin-standard-normal.woff2")
_fonts = {}


def font(wght, wdth):
    key = (wght, wdth)
    if key not in _fonts:
        _fonts[key] = Font(_ARCHIVO, {"wght": wght, "wdth": wdth})
    return _fonts[key]


SHADOW = (5.0, 7.0)   # where the lamp throws the shadow


def shadow_svg(shapes, off=None, cls=""):
    return '<path%s fill="%s" opacity="%s" d="%s"/>' % (cls, PAL["shadow"], PAL["shadow_op"], path_d(translate(shapes, *(off or SHADOW))))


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
        out = head + meta + style + defs + "".join(self.body) + "</svg>"
        if PAL["outline"]:
            # white cards on a white page need a hairline to exist at all
            out = out.replace('fill="%s"' % PAL["paper"],
                              'fill="#FFFFFF" stroke="%s" stroke-width="1.4" stroke-linejoin="round"' % PAL["outline"])
        return out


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

    def add(self, shape, fill, shadow=True, jit=0.35, shift=0.5, turn=0.22, intro=None, intro_kind=0, about=None, extra="", soff=None, sync=None):
        """sync: pieces sharing a key are nudged together (a tag and what lies under it)."""
        self.items.append(dict(shape=shape, fill=fill, shadow=shadow, jit=jit, shift=shift, turn=turn,
                               intro=intro, kind=intro_kind, about=about, extra=extra, soff=soff, sync=sync))

    def plate(self, shape, letters, kind="plate", about=None, **kw):
        """A strip or tag with its words cut out of it; an underlay shows through."""
        key = "plate%d" % len(self.items)
        about = about or center(shape)
        fill = PAL["plate"] if kind == "plate" else PAL[kind]
        under = PAL["under"] if kind == "plate" else PAL["ink"]
        base = dict(kw)
        base.pop("jit", None)
        self.add(shape, under, shadow=False, jit=0, sync=key, about=about, **base)
        self.add(shape + letters, fill, extra=' fill-rule="evenodd"', sync=key, about=about, **kw)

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
            seed = st.rng.random()
            rng = random.Random(seed)
            shadows, bodies = [], []
            for i, it in enumerate(self.items):
                sh = it["shape"]
                if it["jit"]:
                    sh = jitter(sh, it["jit"], rng)
                nr = random.Random("%r/%s" % (seed, it["sync"])) if it["sync"] else rng
                sh = nudge(sh, nr, it["shift"], it["turn"], it["about"])
                cls = ""
                if it["intro"] is not None:
                    cls = ' class="in in%d" style="animation-delay:%s"' % (it["kind"], seconds(it["intro"]))
                if it["shadow"]:
                    shadows.append('<path%s d="%s"/>' % (cls, path_d(translate(sh, *(it["soff"] or SHADOW)))))
                bodies.append('<path%s fill="%s"%s d="%s"/>' % (cls, PAL.get(it["fill"], it["fill"]), it["extra"], path_d(sh)))
            g = '<g class="%s %s%d">' % (self.name, self.name, k)
            if shadows:
                g += '<g fill="%s" opacity="%s">%s</g>' % (PAL["shadow"], PAL["shadow_op"], "".join(shadows))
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
        inner = pieces_svg(pieces, shadow=shadow, shadow_off=shadow_off) if pieces else ""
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
        s += shadow_svg([c for shp, _ in pieces for c in shp], shadow_off)
    for shp, fill in pieces:
        s += '<path fill="%s" d="%s"/>' % (PAL.get(fill, fill), path_d(shp))
    return s


def frame_open(st, w, h, pad=3, radius=18, outline=True):
    """Every card is a window onto the set: a hairline frame with a hand-cut wobble,
    nothing behind it but the page. Everything drawn after this is clipped to it."""
    fr = cut(rrect(pad, pad, w - 2 * pad, h - 2 * pad, radius, 5), eps=0.35, wobble=0.9, long_edge=110, rng=st.rng)
    st.defs.append('<clipPath id="frame"><path d="%s"/></clipPath>' % path_d(fr))
    st._frame = fr if outline else None
    st.add('<g clip-path="url(#frame)">')


def frame_close(st):
    st.add("</g>")
    if st._frame:
        st.add('<path fill="none" stroke="%s" stroke-width="1.6" stroke-linejoin="round" d="%s"/>' % (PAL["line"], path_d(st._frame)))
