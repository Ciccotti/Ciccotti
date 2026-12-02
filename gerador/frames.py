"""Folha de contato: renderiza quadros de um SVG animado no Chrome headless, pausando as
animações CSS em cada pose (1 pose = 1/12 s).

uso: python3 frames.py ../assets/hero.svg saida 0 24 [passo] [escala] [colunas]
requer: pip install playwright pillow  (e um Chrome/Chromium instalado; ajuste CHROME abaixo)
"""
import pathlib
import sys

from PIL import Image
from playwright.sync_api import sync_playwright

TICK_MS = 1000.0 / 12
CHROME = None   # caminho do executável, ou None para usar o Chromium do Playwright


def render(svg_path, ticks, scale=1.0, bg=None, wrap=True):
    svg_path = pathlib.Path(svg_path).resolve()
    out = []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME) if CHROME else p.chromium.launch()
        import re
        head = svg_path.read_text()[:600]
        m = re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', head)
        w, h = float(m.group(1)), float(m.group(2))
        pg = b.new_page(viewport={"width": int(w * scale), "height": int(h * scale)}, device_scale_factor=1)
        pg.goto(svg_path.as_uri())
        pg.wait_for_timeout(150)
        if bg:
            pg.evaluate("(c)=>{document.documentElement.style.background=c}", bg)
        for t in ticks:
            ms = (t + 0.5) * TICK_MS
            pg.evaluate("(ms)=>{for(const a of document.getAnimations()){a.pause();a.currentTime=ms}}", ms)
            pg.wait_for_timeout(15)
            out.append(pg.screenshot(type="png"))
        b.close()
    return out


def sheet(pngs, cols, pad=6, bg=(13, 17, 23), labels=None, scale=1.0):
    import io
    from PIL import ImageDraw
    ims = [Image.open(io.BytesIO(x)).convert("RGB") for x in pngs]
    if scale != 1.0:
        ims = [im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS) for im in ims]
    w, h = ims[0].size
    rows = (len(ims) + cols - 1) // cols
    S = Image.new("RGB", (cols * (w + pad) + pad, rows * (h + pad) + pad), bg)
    d = ImageDraw.Draw(S)
    for i, im in enumerate(ims):
        x = pad + (i % cols) * (w + pad)
        y = pad + (i // cols) * (h + pad)
        S.paste(im, (x, y))
        if labels:
            d.text((x + 6, y + 4), str(labels[i]), fill=(255, 255, 255))
    return S


if __name__ == "__main__":
    f, outdir, t0, t1 = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    step = int(sys.argv[5]) if len(sys.argv) > 5 else 1
    scale = float(sys.argv[6]) if len(sys.argv) > 6 else 1.0
    cols = int(sys.argv[7]) if len(sys.argv) > 7 else 4
    ticks = list(range(t0, t1, step))
    pngs = render(f, ticks, bg="#0d1117")
    pathlib.Path(outdir).mkdir(parents=True, exist_ok=True)
    name = pathlib.Path(f).stem
    sheet(pngs, cols, labels=ticks, scale=scale).save("%s/%s_%d_%d.png" % (outdir, name, t0, t1))
    print("saved %s/%s_%d_%d.png" % (outdir, name, t0, t1))
