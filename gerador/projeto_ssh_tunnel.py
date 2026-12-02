"""projeto-ssh-tunnel.svg — a reverse SSH tunnel, opened from the inside, crossing a firewall."""
import random

from props import *

W, H = 1200, 330
C = 48
TY = 172          # tunnel axis
X_A, X_B = 300, 930
NSEG = 14


def build(seed=61):
    st = Stage(W, H, seed, title="Túnel SSH reverso",
               desc="Stop motion em papel recortado: de um servidor numa rede privada sai um túnel que atravessa "
                    "um muro de firewall até um notebook; um cadeado fecha a conexão e pacotes passam por dentro.")
    rng = st.rng
    sheet_open(st, W, H)
    clip = Clip(st, C)
    lab = font(700, 100)

    # ---- fixed set ------------------------------------------------------------------
    still = Still(st, n=4, hold=2)
    # firewall
    wall = cut(rect(566, -20, 78, 276), eps=0.1, wobble=0.8, long_edge=60, rng=rng)
    still.add(wall, PAL["tomato"], jit=0.2, shift=0.3, turn=0.03)
    # laptop
    lid = cut(rrect(108, 92, 186, 124, 12, 5), eps=0.7, wobble=0.5, long_edge=60, rng=rng)
    still.add(lid, PAL["ink"], jit=0.2, shift=0.35, turn=0.06)
    base = cut(poly((84, 216), (318, 216), (332, 236), (70, 236)), eps=0.1, wobble=0.4, long_edge=60, rng=rng)
    still.add(base, PAL["paper"], jit=0.2, shift=0.35, turn=0.06)
    # the machine inside the private network
    tower = cut(rrect(936, 74, 126, 166, 12, 5), eps=0.7, wobble=0.5, long_edge=60, rng=rng)
    still.add(tower, PAL["paper"], jit=0.2, shift=0.35, turn=0.06)
    st.add(still.emit())
    # captions
    caption = ""
    for txt, x in (("você", 201), ("firewall", 605), ("rede privada", 999)):
        for g in lab.text(txt, 23, x, 290, anchor="middle"):
            caption += path_d(cut(g, eps=0.25))
    st.add('<path fill="%s" d="%s"/>' % (PAL["paper"], caption))

    # bricks (drawn on the wall)
    mortar = ""
    for j in range(0, 8):
        y = 14 + j * 34
        mortar += path_d(rect(566, y, 78, 3.2))
        xs = (592, 620) if j % 2 == 0 else (606,)
        for x in xs:
            mortar += path_d(rect(x, y, 3.2, min(34, 254 - y)))
    st.add('<path fill="#D9422F" d="%s"/>' % mortar)

    # laptop screen + prompt with a typing cursor
    st.add('<path fill="%s" d="%s"/>' % (PAL["deep"], path_d(cut(rrect(120, 104, 162, 100, 6, 3), eps=0.5, rng=rng))))
    st.add('<path fill="%s" d="%s"/>' % (PAL["gold"], path_d(cut(thick([(138, 124), (152, 135), (138, 146)], 6.5), eps=0.1))))
    typed = ""
    for i in range(5):
        typed += clip.show('<path fill="%s" d="%s"/>' % (PAL["paper"], path_d(rrect(162 + i * 16, 129, 11, 11, 2, 2))), {0: False, 16 + i * 2: True, 42: False})
    st.add(typed)
    st.add(clip.show('<path fill="%s" d="%s"/>' % (PAL["gold"], path_d(rect(162, 150, 16, 5))),
                     {t: (t // 3) % 2 == 0 for t in range(0, C, 3)}))
    # tower details: vents + lamps
    st.add('<path fill="%s" d="%s"/>' % (PAL["ink"], path_d(bars(954, 96, (90, 90, 90), 9, 9))))
    for i in range(2):
        x = 962 + i * 22
        st.add('<path fill="%s" d="%s"/>' % (PAL["ink"], path_d(circle(x, 214, 7, 14))))
    st.add(clip.show('<path fill="%s" d="%s"/>' % (PAL["gold"], path_d(circle(962, 214, 5, 12))), {0: True, 46: False}))
    st.add(clip.show('<path fill="%s" d="%s"/>' % (PAL["tomato"], path_d(circle(984, 214, 5, 12))),
                     {0: False, 16: True, 18: False, 22: True, 24: False, 28: True, 30: False, 34: True, 36: False, 40: False}))

    # ---- the tunnel: laid segment by segment from the private side ------------------
    seg_w = (X_B - X_A) / NSEG
    for i in range(NSEG):                       # i = 0 is next to the tower
        x1 = X_B - i * seg_w
        r = random.Random(rng.random())
        seg = cut(rect(x1 - seg_w - 1.5, TY - 17, seg_w + 3, 34), eps=0.1, wobble=0.6, long_edge=30, rng=r)
        t_in = 1 + i
        t_out = 40 + (NSEG - 1 - i) // 2        # taken apart from the laptop side back
        st.add(clip.show(pieces_svg([(seg, "ink")], shadow_off=(4, 6)), {0: False, t_in: True, t_out: False}, rest=True))

    # packets (only once the tunnel is whole)
    st.defs.append('<clipPath id="tube"><path d="%s"/></clipPath>' % path_d(rect(X_A + 4, TY - 17, X_B - X_A - 8, 34)))
    PITCH, STEP = 105, 6
    packs = ""
    for k in range(-5, 7):
        packs += '<path fill="%s" d="%s"/>' % (PAL["paper"], path_d(cut(rrect(X_A + k * PITCH, TY - 8, 22, 16, 4, 2), eps=0.3)))
    ease = [0, .08, .34, .7, .95, 1.0]
    keys = {t: (((t - 16) // STEP + ease[(t - 16) % STEP]) * PITCH if 16 <= t < 40 else 0, 0) for t in range(C)}
    flow = clip.actor([], keys=keys, nudge=(0, 0, 0), extra=packs, shadow=False)
    st.add(clip.show('<g clip-path="url(#tube)">%s</g>' % flow, {0: False, 16: True, 40: False}, rest=True))

    # the lock that closes the connection
    r = random.Random(rng.random())
    disc = cut(circle(0, 0, 34, 40), eps=0.7, rng=r)
    body = cut(rrect(-14, -6, 28, 22, 5, 3), eps=0.4)
    shackle = cut(ring(0, -7, 12.5, 7, 28), eps=0.4)
    shackle = [[(x, min(y, -5)) for (x, y) in c] for c in shackle]
    lock = clip.actor([(disc, "gold")], keys=dict(pop(15, 1.2)), vis={0: False, 15: True, 40: False}, at=(605, TY),
                      extra=pieces_svg([(shackle, "ink"), (body, "ink")], shadow=False), nudge=(0.4, 2.5, 2), shadow_off=(4, 6), rest=True)
    st.add(lock)

    sheet_close(st, W, H)
    return st.svg()
