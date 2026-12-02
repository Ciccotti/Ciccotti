"""atividade — the last twelve months on GitHub, stacked brick by brick.

One brick of card = 100 contributions. The columns rise together, two poses per
level, hold, and are cleared from the top before the loop starts again.
"""

import dados
from props import *

C = 96            # 8 s
UNIT = 100        # contributions per brick


def build(layout="wide", seed=101):
    D = dados.carregar()
    wide = layout == "wide"
    W, H = (1200, 470) if wide else (720, 760)
    meses = D["meses"]
    pico = max(range(len(meses)), key=lambda i: meses[i][2])
    a0, m0, _ = meses[0]
    a1, m1, _ = meses[-1]
    periodo = "de %s/%d a %s/%d" % (dados.MESES_ABREV[m0 - 1], a0, dados.MESES_ABREV[m1 - 1], a1)
    cd = D["coletado_em"]
    melhor_dia, melhor_v = D["melhor_dia"]

    st = Stage(W, H, seed, title="Meu último ano no GitHub",
               desc="Gráfico em papel recortado: colunas de tijolos mostram as contribuições por mês, %s. "
                    "%s contribuições no último ano, %d dias com atividade, maior sequência de %d dias, %d contribuições no melhor dia. "
                    "Dados de %d/%d/%d, incluindo repositórios privados."
                    % (periodo, milhar(D["total"]), D["dias_ativos"], D["maior_sequencia"], melhor_v, cd.day, cd.month, cd.year))
    rng = st.rng
    frame_open(st, W, H)
    clip = Clip(st, C)
    still = Still(st, n=4, hold=2)
    head = font(900, 72)
    small = font(600, 100)
    bold = font(750, 100)

    # ---- title and small print ------------------------------------------------------
    mx = 48 if wide else 40
    cut_text(still, st, head, "Meu último ano no GitHub", 44 if wide else 41, mx, 80 if wide else 76)
    notes = ["Contribuições por mês, %s, com repositórios privados." % periodo] if wide else \
            ["Contribuições por mês, %s," % periodo, "com repositórios privados."]
    sub = "".join(small_text(small, t, 19 if wide else 21, mx + 2, (114 if wide else 114) + i * 28) for i, t in enumerate(notes))

    # ---- chart geometry -------------------------------------------------------------
    n = len(meses)
    colw, gap = (44, 18) if wide else (38, 15)
    x0 = 56 if wide else 44
    base = 408 if wide else 452
    u = 17.0                    # height of one brick, gap included
    bh = u - 3.5

    ground = cut(rect(x0 - 12, base + 3, n * colw + (n - 1) * gap + 24, 5), eps=0.1, wobble=0.5, long_edge=70, rng=rng)
    still.add(ground, "struct2", jit=0.12, shift=0.25, turn=0.02, shadow=False)

    levels = {}
    labels = ""
    for i, (ano, mes, v) in enumerate(meses):
        x = x0 + i * (colw + gap)
        full, part = divmod(v, UNIT)
        col = "gold" if i == pico else "struct"
        for k in range(full):
            b = cut(rect(x, base - (k + 1) * u + 3.5, colw, bh), eps=0.1, wobble=0.45, long_edge=26, rng=rng)
            levels.setdefault(k, []).append((b, col))
        top = full * u
        if part >= 8:
            ph = max(3.0, bh * part / UNIT)
            b = cut(rect(x, base - full * u - ph, colw, ph), eps=0.1, wobble=0.35, long_edge=26, rng=rng)
            levels.setdefault(full, []).append((b, col))
            top += ph + 3.5
        # the month's initial below, its total above
        labels += small_text(bold, dados.MESES[mes - 1], 19 if wide else 20, x + colw / 2, base + 31, anchor="middle")
        f_val = bold if i == pico else small
        val = small_text(f_val, milhar(v), 16.5 if wide else 15, x + colw / 2, base - top - 9, anchor="middle", tracking=0)
        if i == pico:
            st.add('<path fill="%s" d="%s"/>' % (PAL["text"], val))
        else:
            labels += val

    top_level = max(levels)
    for k in sorted(levels):
        vis = {0: False, 2 + 2 * k: True, 88 + (top_level - k) // 3: False}
        st.add(clip.actor(levels[k], vis=vis, nudge=(0.35, 0, 3), shadow_off=(2.5, 3.5), rest=True))

    # ---- the four numbers -----------------------------------------------------------
    stats = [
        (milhar(D["total"]), "contribuições no último ano"),
        (str(D["dias_ativos"]), "dias com atividade"),
        (str(D["maior_sequencia"]), "dias seguidos, a maior sequência"),
        (str(melhor_v), "contribuições no melhor dia"),
    ]
    if wide:
        spots = [(868, 112 + j * 93) for j in range(4)]
        num, lab = 56, 18.5
    else:
        spots = [(44, 566), (372, 566), (44, 682), (372, 682)]
        num, lab = 60, 20
    for (sx, sy), (big, txt) in zip(spots, stats):
        cut_text(still, st, head, big, num, sx, sy, tracking=1.0)
        labels += small_text(small, txt, lab, sx + 2, sy + (27 if wide else 30))

    st.add(still.emit())
    st.add('<path fill="%s" d="%s"/>' % (PAL["muted"], sub + labels))
    frame_close(st)
    return st.svg()
