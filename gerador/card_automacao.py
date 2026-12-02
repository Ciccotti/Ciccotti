"""card-automacao.svg — a phone, a conversation, and the bot that answers it."""
import random

from props import *

W, H = 560, 380
C = 30
R = 62  # one row of the conversation


def build(seed=21):
    st = Stage(W, H, seed, title="Automação de WhatsApp",
               desc="Stop motion em papel recortado: num celular, uma conversa sobe a cada mensagem; "
                    "o cliente escreve e um robô responde na hora com um balão marcado como resolvido.")
    rng = st.rng
    frame_open(st, W, H, outline=False)
    clip = Clip(st, C)

    # ---- fixed set: the phone and the bot's stand -----------------------------------
    still = Still(st, n=4, hold=2)
    phone = cut(rrect(132, 22, 262, 420, 30, 6), eps=0.8, wobble=0.6, long_edge=60, rng=rng)
    still.add(phone, "struct", jit=0.2, shift=0.35, turn=0.08)
    pole = cut(rect(462, 205, 16, 260), eps=0.1, wobble=0.5, long_edge=50, rng=rng)
    still.add(pole, "struct2", jit=0.2, shift=0.3, turn=0.05)
    st.add(still.emit())

    # the screen (a window cut in the phone) — the feed is clipped to it
    scr = rrect(146, 38, 234, 420, 18, 5)
    st.defs.append('<clipPath id="scr"><path d="%s"/></clipPath>' % path_d(scr))
    st.add('<path fill="%s" d="%s"/>' % (PAL["screen"], path_d(cut(scr, eps=0.6, rng=rng))))
    st.add('<path fill="%s" d="%s"/>' % (PAL["struct2"], path_d(rrect(232, 27, 62, 6, 3, 3))))  # speaker slot
    st.add('<g clip-path="url(#scr)">')

    YB = 338                      # baseline of the newest message
    XL, XR = 238, 288             # centres: customer (left), bot (right)
    BW, BH, TH = 148, 42, 9

    def white(r):
        return bubble(r, BW, BH, 15, "left", TH)

    def gold(r):
        return bubble(r, BW, BH, 15, "right", TH)

    def w_marks():
        return bars(-BW / 2 + 16, -TH - BH + 11, (96, 64), 6.5, 6.5)

    def g_marks(r):
        return check(r, -BW / 2 + 28, -TH - BH / 2 - 1, 0.55, 10) + bars(-BW / 2 + 50, -TH - BH + 11, (78, 50), 6.5, 6.5)

    ease = [0, .1, .42, .8, 1.03, 1.0]
    feed = {}
    for i, e in enumerate(ease):
        feed[i] = (0, -R * e)
        feed[14 + i] = (0, -R * (1 + e))
    feed[20] = (0, -2 * R)

    # everything already said (shadows come from the bubbles only, not from the writing)
    rows = ""
    for k in range(0, 7):
        r = random.Random(rng.random())
        if k % 2 == 0:
            b, m, col, x = gold(r), g_marks(r), "gold", XR
        else:
            b, m, col, x = white(r), w_marks(), "paper", XL
        rows += '<g transform="translate(%s %s)">%s%s</g>' % (x, YB - k * R, pieces_svg([(b, col)], shadow_off=(3, 4)), pieces_svg([(m, "ink")], shadow=False))
    st.add(clip.actor([], keys=feed, nudge=(0.3, 0, 2), extra=rows, shadow=False))

    # the customer's new message: placed, typed, sent
    r = random.Random(rng.random())
    k = dict(pop(6))
    for i, e in enumerate(ease):
        k[14 + i] = (0, -R * e)
    k[20] = (0, -R)
    typing = ""
    for i in range(3):
        typing += clip.show('<path fill="%s" d="%s"/>' % (PAL["ink"], path_d(circle(-BW / 2 + 30 + i * 19, -TH - BH / 2, 5.2, 14))), {0: False, 9 + i: True, 12: False})
    sent = clip.show(pieces_svg([(w_marks(), "ink")], shadow=False), {0: False, 12: True})
    st.add(clip.actor([(white(r), "paper")], keys=k, vis={0: False, 6: True}, at=(XL, YB), extra=typing + sent, shadow_off=(3, 4)))

    # the bot's answer
    r = random.Random(rng.random())
    st.add(clip.actor([(gold(r), "gold")], keys=pop(20), vis={0: False, 20: True}, at=(XR, YB),
                      extra=clip.show(pieces_svg([(g_marks(r), "ink")], shadow=False), {0: False, 22: True}), shadow_off=(3, 4)))
    st.add("</g>")

    # ---- the bot -------------------------------------------------------------------
    r = random.Random(rng.random())
    head, eyes = bot_face(st, clip, r, 0, 0, 0.82,
                          pupil_keys={0: (-5, 3), 6: (-6, 4), 13: (-6, 1), 19: (-6, 5), 24: (-4, 2)},
                          shut=[(13, 14), (26, 27)])
    hk = {0: (0, 0), 13: (0, -7, -3), 14: (0, -10, -4), 15: (0, -2, 2), 16: (0, 0)}
    st.add(clip.actor(head, keys=hk, at=(470, 188), extra=eyes))

    # the spark of the automation
    r = random.Random(rng.random())
    bk = {13: (0, 0, -12, .5, .5), 14: (-6, 4, 6, 1.15, 1.15), 15: (-12, 8, -4, 1, 1), 16: (-18, 12, 8, .7, .7)}
    st.add(clip.actor([(bolt(r, 0, 0, 0.8), "gold")], keys=bk, vis={0: False, 13: True, 17: False}, at=(408, 232), nudge=(0, 0, 0)))

    frame_close(st)
    return st.svg()
