"""card-apis.svg — records leaving the database, one packet at a time, and landing as JSON."""
import random

from props import *

W, H = 560, 380
C = 24
PITCH = 54     # distance between two packets in the pipe
STEP = 6       # poses per packet


def build(seed=51):
    st = Stage(W, H, seed, title="APIs e dados",
               desc="Stop motion em papel recortado: de um banco de dados em três camadas saem pacotes por um cano "
                    "até um cartão com chaves de JSON, que acende uma linha a cada pacote recebido.")
    rng = st.rng
    frame_open(st, W, H, outline=False)
    clip = Clip(st, C)

    DBX, DBY = 126, 196
    CX, CY = 426, 190            # the JSON card
    PY = 212                     # pipe axis

    # ---- fixed: pipe and card ------------------------------------------------------
    still = Still(st, n=4, hold=2)
    pipe = cut(rect(DBX + 40, PY - 15, CX - 78 - DBX - 40, 30), eps=0.1, wobble=0.5, long_edge=50, rng=rng)
    still.add(pipe, "struct", jit=0.2, shift=0.3, turn=0.04)
    card = cut(rrect(CX - 84, CY - 112, 168, 224, 14, 5), eps=0.7, wobble=0.6, long_edge=60, rng=rng)
    still.add(card, "paper", jit=0.2, shift=0.35, turn=0.08)
    f = font(900, 80)
    for ch, x in (("{", CX - 60), ("}", CX + 60)):
        g = f.text(ch, 150, x, CY + 46, anchor="middle")
        for sh in g:
            still.add(cut(sh, eps=0.9), PAL["ink"], jit=0.15, shift=0.3, turn=0.1, shadow=False)
    st.add(still.emit())

    # JSON lines; each one lights up when its packet arrives
    lines = [(-30, 52), (-18, 40), (-18, 48), (-30, 34)]
    for i, (x, wd) in enumerate(lines):
        y = CY - 52 + i * 30
        shape = rrect(CX + x, y, wd, 11, 5, 3)
        st.add('<path fill="%s" d="%s"/>' % (PAL["ink"], path_d(shape)))
        t0 = (i * STEP + 4) % C
        hot = rrect(CX + x - 2, y - 2, wd + 4, 15, 6, 3)
        st.add(clip.show('<path fill="%s" d="%s"/>' % (PAL["tomato"], path_d(hot)), {0: False, t0: True, (t0 + 3) % C: False} if t0 + 3 < C else {0: True, (t0 + 3) % C: False, t0: True}))

    # ---- packets inside the pipe ---------------------------------------------------
    x_in, x_out = DBX + 46, CX - 82
    st.defs.append('<clipPath id="pipe"><path d="%s"/></clipPath>' % path_d(rect(x_in, PY - 15, x_out - x_in, 30)))
    packs = ""
    for k in range(-5, 5):
        packs += '<path fill="%s" d="%s"/>' % (PAL["eye"], path_d(cut(rrect(x_in + k * PITCH, PY - 7, 16, 14, 3, 2), eps=0.3)))
    ease = [0, .08, .34, .7, .95, 1.0]
    keys = {t: ((divmod(t, STEP)[0] + ease[t % STEP]) * PITCH, 0) for t in range(C)}
    st.add('<g clip-path="url(#pipe)">%s</g>' % clip.actor([], keys=keys, nudge=(0, 0, 0), extra=packs, shadow=False))

    # ---- the database: three slabs; the top one lifts as each record leaves ----------
    for k in range(3):
        r = random.Random(rng.random())
        slab = cut(rrect(-62, -19, 124, 38, 19, 6), eps=0.8, wobble=0.4, long_edge=40, rng=r)
        led = circle(40, 0, 5, 12)
        keys = {}
        for n in range(C // STEP):
            t0 = n * STEP + k
            keys[t0 % C] = (0, -6 + k, 0, 1, 1)
            keys[(t0 + 1) % C] = (0, 2, 0, 1.02, .95)
            keys[(t0 + 2) % C] = (0, 0)
        st.add(clip.actor([(slab, "gold")], keys=keys, at=(DBX, DBY - 48 + k * 48), extra=pieces_svg([(led, "ink")], shadow=False), nudge=(0.4, 0.5, 3)))

    frame_close(st)
    return st.svg()
