"""contato — the invitation at the end: a paper plane leaves the button, the bot answers."""
import random

from props import *

C = 48


def build(layout="wide", seed=121):
    wide = layout == "wide"
    W, H = (1200, 262) if wide else (720, 430)
    st = Stage(W, H, seed, title="Aberto a novos projetos",
               desc="Convite em papel recortado: um avião de papel sai do botão Fale comigo no LinkedIn e chega a um robô, "
                    "que responde com um balão de mensagem resolvida. Aberto a novos projetos: automações de WhatsApp, "
                    "agentes de IA, produtos web e APIs.")
    rng = st.rng
    frame_open(st, W, H)
    clip = Clip(st, C)
    still = Still(st, n=4, hold=2)
    head = font(900, 72)
    small = font(600, 100)
    bold = font(800, 96)
    mx = 48 if wide else 40

    cut_text(still, st, head, "Aberto a novos projetos", 50 if wide else 46, mx, 88 if wide else 86)
    if wide:
        notes = ["Automações de WhatsApp, agentes de IA, produtos web e APIs."]
    else:
        notes = ["Automações de WhatsApp, agentes de IA,", "produtos web e APIs."]
    ny = 124
    print_d = "".join(small_text(small, t, 21, mx + 2, ny + i * 29) for i, t in enumerate(notes))

    # ---- the button: a gold tag ------------------------------------------------------
    label = "Fale comigo no LinkedIn"
    bw = bold.width(label, 27, tracking=0.3)
    bx, by = mx + 4, (156 if wide else 196)
    btn = cut(rect(bx, by, bw + 46, 56), eps=0.1, wobble=0.7, long_edge=44, rng=rng)
    btn_txt = [c for g in bold.text(label, 27, bx + 23, by + 37.5, tracking=0.3) for c in cut(g, eps=0.25)]
    piv = (bx + (bw + 46) / 2, by + 28)
    still.plate(rot_about(btn, -1.4, *piv), rot_about(btn_txt, -1.4, *piv), kind="gold", jit=0.18)

    # ---- the bot on its stand -------------------------------------------------------
    hx, hy = (1010, 150) if wide else (566, 318)
    pole = cut(rect(hx - 8, hy + 20, 16, 300), eps=0.1, wobble=0.5, long_edge=50, rng=rng)
    still.add(pole, "struct2", jit=0.2, shift=0.3, turn=0.05)
    st.add(still.emit())
    st.add('<path fill="%s" d="%s"/>' % (PAL["muted"], print_d))

    # ---- the plane: launched from the button, lands at the bot ------------------------
    x_a, y_a = bx + bw + 70, by + 20
    x_b, y_b = hx - 96, hy + 6
    arc = 44 if wide else 60
    poses = {}
    n = 13
    for i in range(n):
        u = i / (n - 1)
        e = u * u * (3 - 2 * u) * 0.55 + u * 0.45        # a slow start, then it glides
        x = x_a + (x_b - x_a) * e
        y = y_a + (y_b - y_a) * e - arc * 4 * e * (1 - e)
        dy = (y_b - y_a) - arc * 4 * (1 - 2 * e)
        ang = math.degrees(math.atan2(dy, (x_b - x_a))) * 0.75
        poses[6 + i] = (x, y, ang)
    r = random.Random(rng.random())
    wing, fold = plane(r, 0.86)
    st.add(clip.actor([(wing, "paper")], keys=poses, vis={0: False, 6: True, 6 + n: False}, nudge=(0.6, 1.5, 1), shadow_off=(4, 7),
                      extra='<path fill="%s" d="%s"/>' % (PAL["line"] if THEME[0] == "claro" else "#D9D2C2", path_d(fold))))

    # ---- the bot reacts, then answers ------------------------------------------------
    looks = {0: (-2, 2), 6: (-6, 3), 10: (-6, -2), 14: (-6, 0), 18: (-5, 3), 21: (0, 0), 24: (-2, -4), 40: (-2, 2)}
    head_p, eyes = bot_face(st, clip, random.Random(rng.random()), 0, 0, 0.9, pupil_keys=looks, shut=[(19, 20), (34, 35)])
    hk = {0: (0, 0), 19: (0, 2, 3, 1.04, .95), 20: (0, -8, -4), 21: (0, -11, -3), 22: (0, 1, 1), 23: (0, 0)}
    st.add(clip.actor(head_p, keys=hk, at=(hx, hy), extra=eyes))

    r = random.Random(rng.random())
    bw2, bh2 = 104, 62
    ans = bubble(r, bw2, bh2, 22, "right", 12)
    st.add(clip.actor([(ans, "gold")], keys=dict(pop(23, 1.15)), vis={0: False, 23: True, 44: False},
                      at=(hx - 16, hy - 44), extra='<path fill="%s" d="%s"/>' % (PAL["ink"], path_d(check(r, 0, -43, 0.95, 11))),
                      nudge=(0.45, 1.2, 2), rest=True))

    frame_close(st)
    return st.svg()
