"""linguagens — one square of card per repository, sorted by its main language.

The squares are laid down one by one, held, then picked up again.
"""
import random

import dados
from props import *

C = 96
COLORS = ["struct", "gold", "tomato", "paper", "muted"]     # one card colour per language, in order
TILE, GAP, GROUP_GAP = 44, 8, 34


def build(layout="wide", seed=111):
    D = dados.carregar()
    langs = D["repos"]["por_linguagem"]
    n_total = sum(n for _, n in langs)
    wide = layout == "wide"
    W = 1200 if wide else 720
    mx = 48 if wide else 40

    # where each group starts: one row when there is room, wrapped on phones
    rows, x, y = [], mx + 8, 0
    for name, n in langs:
        wgroup = n * TILE + (n - 1) * GAP
        if x + wgroup > W - mx:
            x, y = mx + 8, y + 1
        rows.append((x, y))
        x += wgroup + GROUP_GAP
    n_rows = rows[-1][1] + 1
    row_h = 112
    top = 176 if wide else 198
    H = top + n_rows * row_h + 6

    st = Stage(W, H, seed, title="Meus repositórios, por linguagem",
               desc="Quadrados de papel, um por repositório, agrupados pela linguagem principal: "
                    + ", ".join("%s %d" % (a, b) for a, b in langs)
                    + ". São %d repositórios próprios com código; %d dos %d repositórios da conta são privados."
                    % (n_total, D["repos"]["privados"], D["repos"]["total"]))
    rng = st.rng
    frame_open(st, W, H)
    clip = Clip(st, C)
    still = Still(st, n=4, hold=2)
    head = font(900, 72)
    small = font(600, 100)
    bold = font(750, 100)

    cut_text(still, st, head, "Meus repositórios, por linguagem", 44 if wide else 36, mx, 80 if wide else 74)
    notes = ["Um quadrado por repositório com código próprio; %d dos %d repositórios da conta são privados." % (D["repos"]["privados"], D["repos"]["total"])]
    if not wide:
        notes = ["Um quadrado por repositório com código próprio;", "%d dos %d repositórios da conta são privados." % (D["repos"]["privados"], D["repos"]["total"])]
    print_d = "".join(small_text(small, t, 19 if wide else 21, mx + 2, 114 + i * 28) for i, t in enumerate(notes))

    k = 0
    names = ""
    for gi, ((name, n), (gx, gy)) in enumerate(zip(langs, rows)):
        ty = top + gy * row_h
        col = COLORS[gi % len(COLORS)]
        names_x = gx
        # name + count above the group
        cut_text(still, st, head, str(n), 30, names_x, ty - 12, tracking=0.5, soff=(2.5, 3.5))
        nw = head.width(str(n), 30, 0.5)
        names += small_text(bold, name, 20, names_x + nw + 9, ty - 13)
        for j in range(n):
            r = random.Random(rng.random())
            tile = cut(rrect(-TILE / 2, -TILE / 2, TILE, TILE, 7, 3), eps=0.5, wobble=0.5, long_edge=22, rng=r)
            tile = rot_about(tile, r.uniform(-3, 3), 0, 0)
            t_in = 3 + k * 2
            t_out = 86 + (n_total - 1 - k) // 3
            keys = dict(pop(t_in))
            st.add(clip.actor([(tile, col)], keys=keys, vis={0: False, t_in: True, t_out: False},
                              at=(gx + TILE / 2 + j * (TILE + GAP), ty + TILE / 2 + r.uniform(-1.5, 1.5)),
                              nudge=(0.35, 0.6, 3), shadow_off=(3, 4), rest=True))
            k += 1

    st.add(still.emit())
    st.add('<path fill="%s" d="%s"/>' % (PAL["muted"], print_d))
    st.add('<path fill="%s" d="%s"/>' % (PAL["text"], names))
    frame_close(st)
    return st.svg()
