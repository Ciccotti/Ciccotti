"""card-web.svg — a page assembled block by block, clicked, and shipped."""
import random

from props import *

W, H = 560, 380
C = 36


def build(seed=41):
    st = Stage(W, H, seed, title="Produtos web",
               desc="Stop motion em papel recortado: uma janela de navegador recebe, peça por peça, um destaque, "
                    "um botão e três cartões; um cursor clica no botão e um selo de publicado aparece.")
    rng = st.rng
    sheet_open(st, W, H)
    clip = Clip(st, C)

    X0, Y0, WW, WH = 78, 54, 404, 290

    # ---- fixed: the window ---------------------------------------------------------
    still = Still(st, n=4, hold=2)
    win = cut(rrect(X0, Y0, WW, WH, 14, 5), eps=0.7, wobble=0.6, long_edge=70, rng=rng)
    still.add(win, PAL["paper"], jit=0.2, shift=0.35, turn=0.06)
    st.add(still.emit())
    bar = cut(poly((X0 + 1, Y0 + 36), (X0 + 1, Y0 + 14), (X0 + 5, Y0 + 5), (X0 + 14, Y0 + 1), (X0 + WW - 14, Y0 + 1), (X0 + WW - 5, Y0 + 5), (X0 + WW - 1, Y0 + 14), (X0 + WW - 1, Y0 + 36)), eps=0.1)
    st.add('<path fill="%s" d="%s"/>' % (PAL["ink"], path_d(bar)))
    for i, col in enumerate(("tomato", "gold", "paper")):
        st.add('<path fill="%s" d="%s"/>' % (PAL[col], path_d(cut(circle(X0 + 22 + i * 19, Y0 + 19, 6, 14), eps=0.5, rng=rng))))
    st.add('<path fill="#3A3257" d="%s"/>' % path_d(rrect(X0 + 96, Y0 + 11, 220, 16, 8, 3)))  # address bar

    # ---- blocks, in the order they are laid down ------------------------------------
    cx0, cy0 = X0 + 22, Y0 + 54
    blocks = []     # (tick_in, tick_out, at, pieces)
    r = random.Random(rng.random())
    hero = cut(rrect(0, 0, 360, 96, 10, 4), eps=0.6, wobble=0.5, long_edge=60, rng=r)
    blocks.append((3, 34, (cx0, cy0), [(hero, "gold")], {4: (0, 0, 0, 1.05, 1.05)}))
    blocks.append((5, 33, (cx0 + 22, cy0 + 20), [(bars(0, 0, (170, 118), 10, 8), "ink")], None))
    btn = cut(rrect(-56, -15, 112, 30, 15, 5), eps=0.6, rng=r)
    blocks.append((8, 33, (cx0 + 78, cy0 + 72), [(btn, "tomato"), (bars(-30, -3.5, (60,), 7, 0), "paper")],
                   {20: (0, 1, 0, .93, .9), 21: (0, 0, 0, 1.04, 1.04), 22: (0, 0)}))
    for i in range(3):
        card = cut(rrect(0, 0, 110, 66, 9, 4), eps=0.6, wobble=0.5, long_edge=40, rng=r)
        inner = bars(12, 14, (58, 78, 44), 6, 7)
        blocks.append((11 + i * 2, 32, (cx0 + i * 125, cy0 + 110), [(card, "deep"), (inner, "#6E63D6")], None))

    for (tin, tout, at, pieces, more) in blocks:
        x0, y0, x1, y1 = bbox(pieces[0][0])          # pop from the middle of the block, not its corner
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        pieces = [(translate(shp, -mx, -my), col) for shp, col in pieces]
        at = (at[0] + mx, at[1] + my)
        keys = dict(pop(tin))
        if more:
            keys.update(more)
        st.add(clip.actor(pieces[:1], keys=keys, vis={0: False, tin: True, tout: False}, at=at, rest=True,
                          extra=pieces_svg(pieces[1:], shadow=False), shadow_off=(3, 4), nudge=(0.35, 0.3, 2)))

    # click sparks
    for i, ang in enumerate((205, 250, 300, 345)):
        a = math.radians(ang)
        bx, by = cx0 + 78, cy0 + 72
        k = {20: (bx + math.cos(a) * 62, by + math.sin(a) * 30, ang), 21: (bx + math.cos(a) * 80, by + math.sin(a) * 42, ang + 30)}
        st.add(clip.actor([(cut(poly((-8, -2.5), (8, -2.5), (8, 2.5), (-8, 2.5)), eps=0.1), "ink")], keys=k,
                          vis={0: False, 20: True, 22: False}, nudge=(0, 0, 0), shadow=False))

    # published
    r = random.Random(rng.random())
    seal = [(cut(star(r, 0, 0, 34, 27, 10), eps=0.1), "tomato"), (check(r, 0, 1, 0.82, 11), "paper")]
    st.add(clip.actor(seal, keys=dict(pop(23, 1.25)), vis={0: False, 23: True, 32: False}, at=(X0 + WW - 6, Y0 + 44), nudge=(0.4, 3, 2), rest=True))

    # the cursor
    r = random.Random(rng.random())
    cur = arrow_cursor(r, 1.15)
    bx, by = cx0 + 96, cy0 + 76
    ck = {15: (520, 400), 16: (430, 330), 17: (330, 262), 18: (238, 204), 19: (bx + 4, by + 4), 20: (bx, by, 0, .88, .88),
          21: (bx, by), 28: (bx + 6, by + 10), 30: (bx + 80, by + 120), 31: (520, 420)}
    st.add(clip.actor([(cur, "ink")], keys=ck, vis={0: False, 15: True, 32: False}, nudge=(0.4, 0.6, 2), shadow_off=(4, 6),
                      extra='<path fill="none" stroke="%s" stroke-width="3" stroke-linejoin="round" d="%s"/>' % (PAL["paper"], path_d(cur))))

    sheet_close(st, W, H)
    return st.svg()
