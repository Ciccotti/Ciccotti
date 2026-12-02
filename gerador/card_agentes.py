"""card-agentes.svg — an agent that reaches for its tools, one at a time."""
import random

from props import *

W, H = 560, 380
C = 36


def build(seed=31):
    st = Stage(W, H, seed, title="Agentes de IA",
               desc="Stop motion em papel recortado: um robô olha para três ferramentas — um documento, um banco de dados "
                    "e uma conversa —, envia um pulso para cada uma e elas respondem com um selo de concluído.")
    rng = st.rng
    frame_open(st, W, H, outline=False)
    clip = Clip(st, C)

    BX, BY = 168, 168                       # the bot's head
    tiles = [(430, 92), (430, 190), (430, 288)]
    TS = 78

    # ---- fixed set: body, antenna stick, wires --------------------------------------
    still = Still(st, n=4, hold=2)
    body = cut(poly((BX - 70, 400), (BX - 52, 236), (BX + 52, 236), (BX + 70, 400)), eps=0.1, wobble=0.6, long_edge=50, rng=rng)
    still.add(body, "struct", jit=0.2, shift=0.35, turn=0.08)
    neck = cut(rect(BX - 15, 200, 30, 44), eps=0.1)
    still.add(neck, "struct2", jit=0.15, shift=0.3, turn=0.05, shadow=False)
    stick = cut(rect(BX - 3.5, 84, 7, 44), eps=0.1)
    still.add(stick, "struct2", jit=0.15, shift=0.3, turn=0.1)
    wires = []
    for (tx, ty) in tiles:
        a = (BX + 84, BY + (ty - BY) * 0.28)
        b = (tx - TS / 2 - 6, ty)
        wires.append((a, b))
        w = cut(thick([a, ((a[0] + b[0]) / 2, a[1]), ((a[0] + b[0]) / 2, b[1]), b], 5), eps=0.1)
        still.add(w, "struct2", jit=0.15, shift=0.25, turn=0.03, shadow=False)
    st.add(still.emit())

    # antenna lamp: gold, flashing white while the agent is calling a tool
    lamp_g = cut(circle(BX, 80, 11, 24), eps=0.6, rng=rng)
    lamp_w = cut(circle(BX, 80, 13.5, 24), eps=0.6, rng=rng)
    on = {0: False}
    for i in range(3):
        on[12 * i + 1] = True
        on[12 * i + 2] = False
        on[12 * i + 3] = True
        on[12 * i + 4] = False
    st.add(pieces_svg([(lamp_g, "gold")], shadow_off=(3, 4)))
    st.add(clip.show(pieces_svg([(lamp_w, "paper")], shadow=False), on))

    # ---- tools ---------------------------------------------------------------------
    def icon(i, r):
        if i == 0:      # a document
            page = cut(poly((-17, -23), (8, -23), (18, -13), (18, 23), (-17, 23)), eps=0.1)
            return [(page, "paper"), (bars(-10, -8, (20, 20, 13), 4.5, 5), "ink")]
        if i == 1:      # a database
            out = []
            for k in range(3):
                out += rrect(-21, -23 + k * 16.5, 42, 12.5, 6, 3)
            return [(out, "ink")]
        b = bubble(r, 46, 30, 11, "left", 8)   # a conversation
        return [(translate(b, 0, 20), "paper"), (translate(dots(-23, 11.5, 3.4), 0, 20), "ink")]

    for i, (tx, ty) in enumerate(tiles):
        t0 = 12 * i
        r = random.Random(rng.random())
        tile = cut(rrect(-TS / 2, -TS / 2, TS, TS, 15, 5), eps=0.8, wobble=0.5, long_edge=30, rng=r)
        ic = icon(i, r)
        keys = {0: (0, 0), t0 + 4: (0, -9, 3), t0 + 5: (0, -13, -4), t0 + 6: (0, 2, 1.5, 1.04, .96), t0 + 7: (0, 0)}
        badge_r = random.Random(rng.random())
        badge = [(cut(circle(TS / 2 - 6, -TS / 2 + 6, 16, 26), eps=0.6, rng=badge_r), "paper"),
                 (check(badge_r, TS / 2 - 6.5, -TS / 2 + 6, 0.5, 9), "ink")]
        bk = dict(pop(t0 + 6, 1.2))
        badge_svg = clip.actor(badge, keys=bk, vis={0: False, t0 + 6: True, 34: False}, shadow_off=(2.5, 3.5), nudge=(0.3, 2, 3), rest=True)
        st.add(clip.actor([(tile, "gold")], keys=keys, at=(tx, ty), extra=pieces_svg(ic, shadow=False) + badge_svg))
        # the pulse running down the wire
        a, b = wires[i]
        mid = (a[0] + b[0]) / 2
        path = [(a[0] + 6, a[1]), (mid, (a[1] + b[1]) / 2), (b[0] - 8, b[1])]
        pk = {t0 + 1 + j: (px, py, 45 * j) for j, (px, py) in enumerate(path)}
        sq = cut(rect(-7, -7, 14, 14), eps=0.1)
        st.add(clip.actor([(sq, "paper")], keys=pk, vis={0: False, t0 + 1: True, t0 + 4: False}, nudge=(0, 0, 0), shadow_off=(2, 3)))

    # ---- the bot's head ------------------------------------------------------------
    r = random.Random(rng.random())
    looks = {0: (2, 1)}
    for i, (tx, ty) in enumerate(tiles):
        looks[12 * i] = (6, (-4, 1, 5)[i])
        looks[12 * i + 8] = (3, (-1, 1, 2)[i])
    head, eyes = bot_face(st, clip, r, 0, 0, 1.18, pupil_keys=looks, shut=[(9, 10), (21, 22), (33, 34)])
    hk = {0: (0, 0)}
    for i in range(3):
        hk[12 * i] = (0, 0, (-2.5, 0, 2.5)[i])
        hk[12 * i + 1] = (0, -3, (-3.5, 0, 3.5)[i])
        hk[12 * i + 3] = (0, 0, (-2, 0, 2)[i])
        hk[12 * i + 8] = (0, 0, 0)
    st.add(clip.actor(head, keys=hk, at=(BX, BY), extra=eyes))

    frame_close(st)
    return st.svg()
