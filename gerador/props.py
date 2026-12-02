"""Cut-paper props shared by the scenes. All shapes are in local coordinates."""
from stage import *
from stage import _tf


def bubble(r, w=100, h=66, rad=25, tail="left", tail_h=14):
    """Speech bubble standing on its tail; origin = bottom centre."""
    body = rrect(-w / 2, -(h + tail_h), w, h, rad, 8)
    out = cut(body, eps=1.0, rng=r)
    if tail == "left":
        out += cut(poly((-w / 2 + 20, -tail_h - 4), (-w / 2 + 42, -tail_h - 3), (-w / 2 + 14, 0)), eps=0.1)
    elif tail == "right":
        out += cut(poly((w / 2 - 42, -tail_h - 3), (w / 2 - 20, -tail_h - 4), (w / 2 - 14, 0)), eps=0.1)
    return out


def dots(y=-47, gap=22, rad=6.3, k=3):
    out = []
    for x in (-gap, 0, gap)[:k]:
        out += circle(x, y, rad, 16)
    return out


def check(r, cx=0, cy=-47, s=1.0, w=11.5):
    pts = [(cx - 19 * s, cy), (cx - 6 * s, cy + 13 * s), (cx + 20 * s, cy - 15 * s)]
    return cut(thick(pts, w * s), eps=0.1, wobble=0.5, long_edge=14, rng=r)


def bars(x0, y0, widths, h=7.5, gap=7.5):
    """Lines of 'writing'."""
    out = []
    for i, wd in enumerate(widths):
        out += rrect(x0, y0 + i * (h + gap), wd, h, 3, 3)
    return out


def bolt(r, cx=0, cy=0, s=1.0):
    pts = [(8, -30), (-14, 4), (-1, 4), (-9, 30), (15, -6), (2, -6)]
    return cut([[(cx + x * s, cy + y * s) for x, y in pts]], eps=0.1, wobble=0.4, long_edge=18, rng=r)


def arrow_cursor(r, s=1.0):
    pts = [(0, 0), (0, 34), (9, 26), (15, 40), (22, 37), (16, 23), (27, 23)]
    return cut([[(x * s, y * s) for x, y in pts]], eps=0.1)


def star(r, cx, cy, ro, ri, n=4, rot=0):
    pts = []
    for i in range(n * 2):
        a = math.radians(rot + i * 180 / n)
        rr = ro if i % 2 == 0 else ri
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return cut([pts], eps=0.1)


def plane(r, s=1.0):
    """A folded paper plane pointing right; origin = its centre."""
    wing = [[(-34 * s, -16 * s), (36 * s, 0), (-34 * s, 18 * s), (-20 * s, 1 * s)]]
    fold = [[(-20 * s, 1 * s), (36 * s, 0), (-12 * s, 12 * s)]]
    return cut(wing, eps=0.1), cut(fold, eps=0.1)


def bot_face(st, clip, r, cx, cy, s=1.0, pupil_keys=None, shut=None, fill="tomato", w=128, h=68):
    """Head with eyes. Returns (pieces for the head, svg for eyes) — eyes are raw svg so
    the pupils can glance around and the lids can shut on chosen poses."""
    head = cut(rrect(cx - w * s / 2, cy - h * s / 2, w * s, h * s, 16 * s, 6), eps=0.9, wobble=0.5, long_edge=40, rng=r)
    ey = cy - 3 * s
    eo = ""
    for ex in (-26 * s, 26 * s):
        eo += '<path fill="%s" d="%s"/>' % (PAL["eye"], path_d(cut(circle(cx + ex, ey, 13.5 * s, 28), eps=0.6, rng=r)))
    pup = "".join(path_d(circle(cx + ex, ey, 6 * s, 16)) for ex in (-26 * s, 26 * s))
    nm = clip._name()
    rows = {}
    cur = (0, 0)
    for t in range(clip.C):
        if pupil_keys and t in pupil_keys:
            cur = pupil_keys[t]
        elif pupil_keys and t == 0:
            cur = pupil_keys[max(pupil_keys)]
        rows[t] = _tf(cur[0] * s, cur[1] * s)
    st.steps(nm, clip.C, rows)
    st.rule(".%s{animation:%s %s infinite}" % (nm, nm, seconds(clip.C)))
    eo += '<path class="%s" fill="%s" d="%s"/>' % (nm, "#15121E", pup)
    es = "".join(path_d(cut(rrect(cx + ex - 13 * s, ey - 2 * s, 26 * s, 6.5 * s, 3 * s, 2), eps=0.3)) for ex in (-26 * s, 26 * s))
    shut = shut or {}
    vis_open = {0: True}
    vis_shut = {0: False}
    for a, b in shut:
        vis_open[a] = False
        vis_open[b] = True
        vis_shut[a] = True
        vis_shut[b] = False
    eyes = clip.show(eo, vis_open) + clip.show('<path fill="%s" d="%s"/>' % ("#15121E", es), vis_shut)
    return [(head, fill)], eyes


# ----------------------------------------------------------------------------
# lettering
# ----------------------------------------------------------------------------


def cut_text(still, st, f, txt, size, x, y, fill="text", anchor="start", tracking=0.5, tilt=1.6, drop=1.0, soff=(3, 4.2), **kw):
    """Hand-cut lettering: every letter is its own piece of card, a little crooked."""
    rng = st.rng
    eps = max(0.3, size * 0.019)
    for g in f.text(txt, size, x, y, tracking=tracking, anchor=anchor):
        sh = cut(g, eps=eps, wobble=size * 0.011, long_edge=max(14, size * 0.55), rng=rng)
        cx, cy = center(sh)
        sh = translate(rot_about(sh, rng.uniform(-tilt, tilt), cx, cy), 0, rng.uniform(-drop, drop))
        still.add(sh, fill, jit=min(0.3, size * 0.006), shift=0.4, turn=0.25, soff=soff, **kw)


def small_text(f, txt, size, x, y, anchor="start", tracking=0.2):
    """Small print: plain outlines, not cut by hand (path data only)."""
    return "".join(path_d(cut(g, eps=0.2)) for g in f.text(txt, size, x, y, tracking=tracking, anchor=anchor))


def milhar(n):
    """7017 -> '7.017' (Brazilian thousands separator)."""
    return ("{:,}".format(int(n))).replace(",", ".")
