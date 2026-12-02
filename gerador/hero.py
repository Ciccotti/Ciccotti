"""hero — the title card and the message line.

The name is laid down letter by letter (once), then the machine loops every 2 seconds:
the belt brings a message, the bot stamps it as done, a new message is placed and typed.
"""
import random

from props import *

C = 24            # scene loop: 24 poses = 2 s
P = 135           # distance between two bubbles on the belt

LAYOUTS = {
    # wide: name on the left, machine on the right (desktop)
    "wide": dict(W=1200, H=430, text=(0, 0), scene=(0, 0), disc=(988, 196, 176), floor=None, slots=4),
    # tall: machine on top, name below (phones)
    "tall": dict(W=720, H=806, text=(-18, 392), scene=(-673, 0), disc=(315, 196, 176), floor=400, slots=5),
}


def build(layout="wide", intro=True, seed=11):
    L = LAYOUTS[layout]
    W, H = L["W"], L["H"]
    tx, ty = L["text"]
    sx, sy = L["scene"]
    S = [838 + sx + i * P for i in range(L["slots"] + 1)]      # belt slots: S[0] spawn, S[1] under the press
    BELT_Y = 318 + sy

    st = Stage(W, H, seed,
               title="Matheus Ciccotti — desenvolvedor full stack",
               desc="Letreiro em papel recortado, animado em stop motion: o nome é montado letra a letra e "
                    "uma esteira leva balões de mensagem até um robô, que carimba cada um como resolvido.")
    rng = st.rng
    intro_rules(st)
    frame_open(st, W, H)

    # a disc of card behind the machine
    dx, dy, dr = L["disc"]
    st.add('<path fill="%s" d="%s"/>' % (PAL["deep"], path_d(cut(circle(dx, dy, dr, 96), eps=1.2, rng=rng))))

    still = Still(st, n=4, hold=2)

    # ---- the machine: fixed parts ---------------------------------------------------
    foot = L["floor"] or H + 20
    for px in (826 + sx, 1134 + sx):
        post = cut(rect(px, BELT_Y + 10, 14, foot - BELT_Y - 10), eps=0.1, wobble=0.5, long_edge=40, rng=rng)
        still.add(post, "struct2", jit=0.2, shift=0.3, turn=0.05)
    belt_shape = rrect(792 + sx, BELT_Y, 620, 20, 10)
    still.add(cut(belt_shape, eps=0.5, wobble=0.5, long_edge=60, rng=rng), "struct", jit=0.2, shift=0.3, turn=0.05)
    if L["floor"]:      # on phones the machine stands on a strip of floor, the name goes below it
        floor = cut(rect(-20, L["floor"], W + 40, 9), eps=0.1, wobble=0.8, long_edge=80, rng=rng)
        still.add(floor, "struct2", jit=0.15, shift=0.25, turn=0.02, shadow=False)

    # ---- greeting tag ---------------------------------------------------------------
    t_font = font(800, 92)
    tw = t_font.width("Olá, eu sou", 25)
    tag = cut(rect(66 + tx, 38 + ty, tw + 32, 42), eps=0.1, wobble=0.6, long_edge=40, rng=rng)
    tag_txt = [c for g in t_font.text("Olá, eu sou", 25, 82 + tx, 68 + ty) for c in cut(g, eps=0.25)]
    piv = (66 + tx + (tw + 32) / 2, 59 + ty)
    still.plate(rot_about(tag, -3.2, *piv), rot_about(tag_txt, -3.2, *piv), kind="gold", jit=0.18,
                intro=1 if intro else None, intro_kind=3)

    # ---- the name, cut letter by letter --------------------------------------------
    d_font = font(900, 66)
    cap = 104
    size = cap * d_font.upm / d_font.cap
    tick = 3
    for word, base in (("MATHEUS", 200), ("CICCOTTI", 318)):
        for sh in d_font.text(word, size, 62 + tx, base + ty, tracking=size * 0.022):
            sh = cut(sh, eps=1.5, wobble=0.7, long_edge=36, rng=rng)
            cx, cy = center(sh)
            sh = rot_about(sh, rng.uniform(-2.0, 2.0), cx, cy)
            sh = translate(sh, 0, rng.uniform(-2.5, 2.5))
            still.add(sh, "text", intro=tick if intro else None, intro_kind=rng.randrange(3))
            tick += 1

    # ---- role strip: the words are cut out of it ------------------------------------
    r_font = font(800, 96)
    role = "Desenvolvedor full stack"
    rw = r_font.width(role, 29, tracking=0.4)
    strip = cut(rect(60 + tx, 346 + ty, rw + 40, 46), eps=0.1, wobble=0.7, long_edge=44, rng=rng)
    strip_txt = [c for g in r_font.text(role, 29, 80 + tx, 379 + ty, tracking=0.4) for c in cut(g, eps=0.25)]
    piv = (60 + tx + (rw + 40) / 2, 369 + ty)
    still.plate(rot_about(strip, 1.1, *piv), rot_about(strip_txt, 1.1, *piv), kind="plate", jit=0.18,
                intro=(tick + 2) if intro else None, intro_kind=3)
    st.add(still.emit())

    # ---- how far the belt has travelled at each pose (spacing does the easing) ------
    f = [0, .04, .13, .27, .44, .62, .78, .90, .975, 1.018, 1.0] + [1.0] * (C - 11)
    clip = Clip(st, C, seed=seed + 1)
    jr = random.Random(seed + 1)
    belt_keys = {t: (f[t] * P + (jr.uniform(-.4, .4) if 0 < t < 11 else 0), jr.uniform(-.5, .5) if 0 < t < 11 else 0) for t in range(C)}

    # stripes travelling with the belt (clipped to it)
    st.defs.append('<clipPath id="beltclip"><path d="%s"/></clipPath>' % path_d(belt_shape))
    stripes = ""
    for i in range(-6, 26):
        x = 792 + sx + i * (P / 5.0)
        stripes += path_d(poly((x, BELT_Y), (x + 9, BELT_Y), (x + 3, BELT_Y + 20), (x - 6, BELT_Y + 20)))
    st.add('<g clip-path="url(#beltclip)">%s</g>' % clip.actor([], keys=belt_keys, nudge=(0, 0, 0), shadow=False,
                                                              extra='<path fill="%s" d="%s"/>' % (PAL["struct2"], stripes)))

    # rollers: a white disc with one spoke; one full turn per loop
    for i, rx in enumerate([812 + sx + k * 174 for k in range(4 if layout == "tall" else 3)]):
        ry = BELT_Y + 10
        hub = cut(circle(rx, ry, 17, 40), eps=0.6, rng=rng)
        spoke = rrect(rx - 2.6, ry - 14, 5.2, 16.5, 2.2, 3)
        poses = {t: "rotate(%.1fdeg)" % (360 * f[t] + i * 40 + (jr.uniform(-3, 3) if 0 < t < 11 else 0)) for t in range(C)}
        nm = st.steps("rol%d" % i, C, poses)
        st.rule(".rol%d{transform-origin:%spx %spx;animation:%s %s infinite}" % (i, rx, ry, nm, seconds(C)))
        st.add('%s<path fill="%s" d="%s"/><g class="rol%d"><path fill="%s" d="%s"/></g>' % (
            shadow_svg(hub, (3, 4)), PAL["paper"], path_d(hub), i, PAL["ink"], path_d(spoke)))

    # ---- bubbles riding the belt ----------------------------------------------------
    def rr():
        return random.Random(rng.random())

    squash = {14: (0, 0, 0, 1.08, .84), 15: (0, 0, 0, 1.08, .84), 16: (0, 0, 0, .96, 1.06), 17: (0, 0, 0, 1.01, .99), 18: (0, 0)}
    ink = PAL["ink"]
    riders = ""
    # the one that arrives under the press: white until the stamp lands, gold after
    r = rr()
    riders += clip.actor([(bubble(r), "paper")], keys=squash, vis={0: True, 15: False}, at=(S[0], BELT_Y),
                         extra='<path fill="%s" d="%s"/>' % (ink, path_d(dots())))
    r = rr()
    riders += clip.actor([(bubble(r), "gold")], keys=squash, vis={0: False, 15: True}, at=(S[0], BELT_Y),
                         extra='<path fill="%s" d="%s"/>' % (ink, path_d(check(r))))
    for s in S[1:]:
        r = rr()
        riders += clip.actor([(bubble(r), "gold")], at=(s, BELT_Y), extra='<path fill="%s" d="%s"/>' % (ink, path_d(check(r))))
    st.add(clip.actor([], keys=belt_keys, nudge=(0, 0, 0), extra=riders, shadow=False))

    # the new message: placed on the belt, then it "types"
    r = rr()
    typing = ""
    for i, x in enumerate((-22, 0, 22)):
        typing += clip.show('<path fill="%s" d="%s"/>' % (ink, path_d(circle(x, -47, 6.3, 16))), {0: False, 19 + i: True})
    st.add(clip.actor([(bubble(r), "paper")], keys=pop(16), vis={0: False, 16: True}, at=(S[0], BELT_Y), extra=typing))

    # ---- scraps knocked loose by the stamp -----------------------------------------
    sr = random.Random(seed + 5)
    for ang, col in ((200, "paper"), (238, "gold"), (300, "paper"), (338, "gold"), (270, "tomato")):
        a = math.radians(ang)
        keys = {}
        for j, dist in enumerate((34, 58, 72)):
            keys[14 + j] = (S[1] + math.cos(a) * dist * 1.25, (BELT_Y - 62) + math.sin(a) * dist * 0.8 + j * j * 4, sr.randrange(360))
        tri = cut(poly((-8, -6), (9, -3), (-2, 9)), eps=0.1)
        st.add(clip.actor([(tri, col)], keys=keys, vis={0: False, 14: True, 17: False}, nudge=(0, 0, 0), shadow=False))

    # ---- the press: a small robot with a stamp --------------------------------------
    hx, hy = S[1], 150 + sy
    py = {0: (0, 0), 11: (0, -5), 12: (0, -11), 13: (0, -12), 14: (0, 47), 16: (0, 26), 17: (0, 7), 18: (0, -4), 19: (0, 1), 20: (0, 0)}
    arm = cut(rect(hx - 13, -90, 26, hy - 30 + 90), eps=0.1, wobble=0.5, long_edge=50, rng=rng)
    neck = cut(rect(hx - 22, hy + 30, 44, 12), eps=0.1)
    plate = cut(rrect(hx - 54, hy + 40, 108, 13, 4, 3), eps=0.4, wobble=0.4, long_edge=40, rng=rng)
    looks = {0: (0, 0), 3: (2, 4), 4: (3, 4), 8: (2, 4), 9: (1, 4), 10: (0, 4), 12: (0, 5), 14: (0, 0),
             16: (-5, 3), 17: (-6, 3), 20: (-3, 1), 21: (0, 0)}
    head, eyes = bot_face(st, clip, rr(), hx, hy, 1.0, pupil_keys=looks, shut=[(14, 16), (22, 23)])
    st.add(clip.actor([(arm, "struct"), (neck, "struct2"), (plate, "struct2")] + head, keys=py, nudge=(0.5, 0, 2), extra=eyes))

    frame_close(st)
    return st.svg()
