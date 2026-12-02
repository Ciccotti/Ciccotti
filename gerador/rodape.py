"""rodape.svg — twelve poses of a bouncing ball on a strip of film: the whole trick, laid bare."""
import random

from props import *

C = 24
FW = 100               # one frame of film
SY, SH = 24, 104       # the strip
FLOOR = SY + 82
APEX = 36


def ball_pose(k):
    """12 poses: 0 = squashed on the floor, then up and down along a parabola."""
    if k == 0:
        return (FLOOR + 4.5, 1.32, 0.66)
    u = (k - 0.5) / 11.0                      # 0..1 through the air
    y = FLOOR - APEX * 4 * u * (1 - u)
    v = abs(1 - 2 * u)                        # speed: fastest near the floor
    return (y, 1 - 0.14 * v, 1 + 0.2 * v)


def build(layout="wide", seed=91):
    W, H = (1200, 196) if layout == "wide" else (720, 232)
    st = Stage(W, H, seed, title="Feito quadro a quadro",
               desc="Uma tira de filme com doze quadros de uma bola quicando; no quadro em destaque, as doze poses "
                    "tocadas em sequência viram movimento. Legenda: animado quadro a quadro, 12 poses por segundo, só SVG e CSS.")
    rng = st.rng
    sheet_open(st, W, H)
    clip = Clip(st, C)

    # the strip: frames -2..14 so the picture is whole for the entire travel
    strip = '<path fill="%s" opacity="%s" d="%s"/>' % (PAL["ink"], SHADOW_OP, path_d(rect(-300, SY + 7, 1900, SH)))
    strip += '<path fill="%s" d="%s"/>' % (PAL["ink"], path_d(rect(-300, SY, 1900, SH)))
    holes, wins, balls = "", "", ""
    for i in range(-3, 28):
        x = i * FW + (W / 2 - FW / 2) % FW
        for j in range(4):
            hx = x + 7 + j * 25
            holes += path_d(rrect(hx, SY + 6, 12, 8, 2.5, 2)) + path_d(rrect(hx, SY + SH - 14, 12, 8, 2.5, 2))
        r = random.Random(rng.random())
        wins += path_d(cut(rrect(x + 8, SY + 21, FW - 16, SH - 42, 6, 3), eps=0.5, rng=r))
        y, sx, sy = ball_pose(i % 12)
        b = cut(ellipse(x + FW / 2, y - 11 * sy, 11 * sx, 11 * sy, 30), eps=0.45, rng=r)
        balls += path_d(b)
    strip += '<path fill="%s" d="%s"/><path fill="%s" d="%s"/><path fill="%s" d="%s"/>' % (
        PAL["paper"], holes, PAL["deep"], wins, PAL["gold"], balls)
    keys = {2 * k: (-FW * k, 0) for k in range(12)}
    st.add(clip.actor([], keys=keys, nudge=(0.5, 0, 2), extra=strip, shadow=False))

    # the gate: one frame singled out
    still = Still(st, n=4, hold=2)
    gx = W / 2 - FW / 2
    L, T = 20, 6.5
    for (cx, cy, dx, dy) in ((gx + 2, SY + 14, 1, 1), (gx + FW - 2, SY + 14, -1, 1), (gx + 2, SY + SH - 14, 1, -1), (gx + FW - 2, SY + SH - 14, -1, -1)):
        corner = poly((cx, cy), (cx + dx * L, cy), (cx + dx * L, cy + dy * T), (cx + dx * T, cy + dy * T), (cx + dx * T, cy + dy * L), (cx, cy + dy * L))
        still.add(cut(corner, eps=0.1), PAL["tomato"], jit=0.15, shift=0.3, turn=0.05, shadow=False)
    f = font(650, 100)
    if layout == "wide":
        lines = [("Animado quadro a quadro: 12 poses por segundo, só SVG e CSS.", 22.5, 170)]
    else:
        lines = [("Animado quadro a quadro:", 29, 174), ("12 poses por segundo, só SVG e CSS.", 29, 210)]
    st.add(still.emit())
    caption = ""
    for cap, size, y in lines:
        for g in f.text(cap, size, W / 2, y, anchor="middle", tracking=0.2):
            caption += path_d(cut(g, eps=0.22))
    st.add('<path fill="%s" d="%s"/>' % (PAL["paper"], caption))

    sheet_close(st, W, H)
    return st.svg()
