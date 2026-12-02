"""stack — the tools, pinned up as paper tags.
A little hop runs through the wall, one tag after the other."""
import random

from props import *

ROWS = [
    ("Front-end", ["TypeScript", "React", "TanStack", "Tailwind CSS", "Vite"], "plate"),
    ("Back-end", ["Python", "FastAPI", "PostgreSQL", "Supabase", "Drizzle ORM"], "gold"),
    ("IA e automação", ["Claude API", "WhatsApp Cloud API", "Web scraping"], "plate"),
    ("Infra e testes", ["Coolify", "Google Cloud", "Linux", "Nginx", "Playwright", "Vitest"], "gold"),
    ("Também uso", ["PHP", "Laravel", "Java", "MySQL"], "plate"),
]
TAG_H, GAP = 42, 15


def plan(layout):
    """Where every row name and every tag goes. -> (W, H, [(name, x, y)], [(txt, kind, cx, cy, w)])"""
    tagf = font(700, 100)
    names, tags = [], []
    if layout == "wide":
        W, pitch = 1200, 66
        for i, (name, items, kind) in enumerate(ROWS):
            names.append((name, 46, 40 + i * pitch + 34))
            x = 318
            for txt in items:
                w = tagf.width(txt, 23, tracking=0.2) + 34
                tags.append((txt, kind, x + w / 2, 40 + i * pitch + 22, w))
                x += w + GAP
        return W, 40 + pitch * len(ROWS) + 2, names, tags
    W, y = 720, 30
    for name, items, kind in ROWS:
        names.append((name, 40, y + 30))
        y += 50
        x = 40
        for txt in items:
            w = tagf.width(txt, 23, tracking=0.2) + 34
            if x + w > W - 36:
                x, y = 40, y + TAG_H + 12
            tags.append((txt, kind, x + w / 2, y + TAG_H / 2, w))
            x += w + GAP
        y += TAG_H + 30
    return W, y + 4, names, tags


def build(layout="wide", seed=71):
    W, H, names, tags = plan(layout)
    C = len(tags) * 3 + 24
    st = Stage(W, H, seed, title="Com o que eu trabalho",
               desc="Etiquetas de papel com as tecnologias: " + "; ".join("%s: %s" % (a, ", ".join(b)) for a, b, _ in ROWS) + ".")
    rng = st.rng
    frame_open(st, W, H)
    clip = Clip(st, C)
    head = font(900, 72)
    tagf = font(700, 100)

    # row names, cut letter by letter
    still = Still(st, n=4, hold=2)
    for name, x, y in names:
        cut_text(still, st, head, name, 31, x, y, soff=(2.5, 3.5))
    st.add(still.emit())

    # a few shared "breathing" loops, so two dozen tags don't need two dozen keyframe sets
    NB = 6
    for b in range(NB):
        r = random.Random(seed * 7 + b)
        rows = {t: "translate(%.1fpx,%.1fpx) rotate(%.2fdeg)" % (r.uniform(-.5, .5), r.uniform(-.4, .4), r.uniform(-.5, .5)) for t in range(0, 8, 2)}
        st.steps("br%d" % b, 8, rows)
        st.rule(".br%d{animation:br%d %s infinite}" % (b, b, seconds(8)))

    for k, (txt, kind, cx, cy, wd) in enumerate(tags):
        r = random.Random(rng.random())
        tw = wd - 34
        plate = cut(rect(-wd / 2, -TAG_H / 2, wd, TAG_H), eps=0.1, wobble=0.6, long_edge=38, rng=r)
        letters = [c for g in tagf.text(txt, 23, -tw / 2, 8.2, tracking=0.2) for c in cut(g, eps=0.22)]
        rot = r.uniform(-1.6, 1.6)
        plate_r = rot_about(plate, rot, 0, 0)
        fill = PAL["plate"] if kind == "plate" else PAL["gold"]
        under = PAL["under"] if kind == "plate" else PAL["ink"]
        t0 = k * 3
        keys = {0: (0, 0), t0: (0, -7, 3), t0 + 1: (0, -11, -3.5), t0 + 2: (0, 1.5, 0, 1.03, .94), t0 + 3: (0, 0)}
        inner = '<g class="br%d">%s<path fill="%s" d="%s"/><path fill="%s" fill-rule="evenodd" d="%s"/></g>' % (
            k % NB, shadow_svg(plate_r, (4, 5.5)), under, path_d(plate_r),
            fill, path_d(rot_about(plate + letters, rot, 0, 0)))
        st.add(clip.actor([], keys=keys, at=(cx, cy + r.uniform(-2, 2)), nudge=(0, 0, 0), extra=inner, shadow=False))

    frame_close(st)
    return st.svg()
