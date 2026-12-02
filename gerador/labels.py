"""Section labels: a strip of violet card with hand-cut white letters.
The same file serves both themes, so the colours are fixed here."""
from props import *

STRIP, LETTERS = "#5145C8", "#F6F1E7"

LABELS = {
    "label-o-que-eu-faco": "O que eu faço",
    "label-stack": "Com o que eu trabalho",
    "label-projeto": "Projeto em destaque",
    "label-contato": "Vamos conversar",
}


def build(text, seed=81):
    f = font(900, 72)
    size = 46
    tw = f.width(text, size, tracking=0.6)
    W, H = int(tw + 70), 84
    st = Stage(W, H, seed + len(text), title=text, desc="Etiqueta de seção em papel recortado.")
    rng = st.rng
    strip = cut(rect(5, 9, W - 10, H - 20), eps=0.1, wobble=1.1, long_edge=60, rng=rng)
    strip = rot_about(strip, rng.uniform(-0.5, 0.5), W / 2, H / 2)
    st.add('<path fill="%s" d="%s"/>' % (STRIP, path_d(strip)))
    still = Still(st, n=4, hold=2)
    for g in f.text(text, size, 34, 57, tracking=0.6):
        sh = cut(g, eps=0.85, wobble=0.5, long_edge=26, rng=rng)
        cx, cy = center(sh)
        sh = translate(rot_about(sh, rng.uniform(-1.8, 1.8), cx, cy), 0, rng.uniform(-1.2, 1.2))
        still.add(sh, LETTERS, jit=0.25, shift=0.45, turn=0.28, soff=(3, 4.2))
    st.add(still.emit().replace('fill="%s" opacity="%s"' % (PAL["shadow"], PAL["shadow_op"]), 'fill="#15121E" opacity=".3"'))
    return st.svg(), W, H
