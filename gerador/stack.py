"""stack.svg / stack-mobile.svg — the tools, pinned up as paper tags.
A little hop runs through the wall, one tag after the other."""
import random

from props import *

ROWS = [
    ("Front-end", ["TypeScript", "React", "TanStack", "Tailwind CSS", "Vite"], "paper"),
    ("Back-end", ["Python", "FastAPI", "PostgreSQL", "Supabase", "Drizzle ORM"], "gold"),
    ("IA e automação", ["Claude API", "WhatsApp Cloud API", "Web scraping"], "paper"),
    ("Infra e testes", ["Coolify", "Google Cloud", "Linux", "Nginx", "Playwright", "Vitest"], "gold"),
    ("Também uso", ["PHP", "Laravel", "Java", "MySQL"], "paper"),
]
TAG_H, GAP = 42, 15


def plan(layout):
    """Where every row name and every tag goes. -> (W, H, [(name, x, y)], [(txt, col, cx, cy, w)])"""
    tagf = font(700, 100)
    names, tags = [], []
    if layout == "wide":
        W, pitch = 1200, 66
        for i, (name, items, col) in enumerate(ROWS):
            names.append((name, 46, 44 + i * pitch + 34))
            x = 318
            for txt in items:
                w = tagf.width(txt, 23, tracking=0.2) + 34
                tags.append((txt, col, x + w / 2, 44 + i * pitch + 22, w))
                x += w + GAP
        return W, 44 + pitch * len(ROWS) + 6, names, tags
    W, y = 720, 34
    for name, items, col in ROWS:
        names.append((name, 40, y + 30))
        y += 50
        x = 40
        for txt in items:
            w = tagf.width(txt, 23, tracking=0.2) + 34
            if x + w > W - 36:
                x, y = 40, y + TAG_H + 12
            tags.append((txt, col, x + w / 2, y + TAG_H / 2, w))
            x += w + GAP
        y += TAG_H + 30
    return W, y + 8, names, tags


def build(layout="wide", seed=71):
    W, H, names, tags = plan(layout)
    C = len(tags) * 3 + 24
    st = Stage(W, H, seed, title="Stack",
               desc="Etiquetas de papel com as tecnologias: " + "; ".join("%s: %s" % (a, ", ".join(b)) for a, b, _ in ROWS) + ".")
    rng = st.rng
    sheet_open(st, W, H)
    clip = Clip(st, C)
    head = font(900, 72)
    tagf = font(700, 100)

    # row names, cut letter by letter
    still = Still(st, n=4, hold=2)
    for name, x, y in names:
        for g in head.text(name, 31, x, y, tracking=0.5):
            sh = cut(g, eps=0.7, wobble=0.4, long_edge=22, rng=rng)
            cx, cy = center(sh)
            sh = translate(rot_about(sh, rng.uniform(-1.6, 1.6), cx, cy), 0, rng.uniform(-1, 1))
            still.add(sh, PAL["paper"], jit=0.22, shift=0.4, turn=0.25, soff=(2.5, 3.5))
    st.add(still.emit())

    # a few shared "breathing" loops, so two dozen tags don't need two dozen keyframe sets
    NB = 6
    for b in range(NB):
        r = random.Random(seed * 7 + b)
        rows = {t: "translate(%.1fpx,%.1fpx) rotate(%.2fdeg)" % (r.uniform(-.5, .5), r.uniform(-.4, .4), r.uniform(-.5, .5)) for t in range(0, 8, 2)}
        st.steps("br%d" % b, 8, rows)
        st.rule(".br%d{animation:br%d %s infinite}" % (b, b, seconds(8)))

    for k, (txt, col, cx, cy, wd) in enumerate(tags):
        r = random.Random(rng.random())
        tw = wd - 34
        plate = cut(rect(-wd / 2, -TAG_H / 2, wd, TAG_H), eps=0.1, wobble=0.6, long_edge=38, rng=r)
        letters = [c for g in tagf.text(txt, 23, -tw / 2, 8.2, tracking=0.2) for c in cut(g, eps=0.22)]
        rot = r.uniform(-1.6, 1.6)
        t0 = k * 3
        keys = {0: (0, 0), t0: (0, -7, 3), t0 + 1: (0, -11, -3.5), t0 + 2: (0, 1.5, 0, 1.03, .94), t0 + 3: (0, 0)}
        inner = '<g class="br%d"><path fill="%s" opacity="%s" d="%s"/><path fill="%s" fill-rule="evenodd" d="%s"/></g>' % (
            k % NB, PAL["ink"], SHADOW_OP, path_d(translate(rot_about(plate, rot, 0, 0), 4, 5.5)),
            PAL[col], path_d(rot_about(plate + letters, rot, 0, 0)))
        st.add(clip.actor([], keys=keys, at=(cx, cy + r.uniform(-2, 2)), nudge=(0, 0, 0), extra=inner, shadow=False))

    sheet_close(st, W, H)
    return st.svg()
