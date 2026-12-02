"""Gera todos os SVGs do perfil em ../assets.

    npm install            # baixa a fonte Archivo (SIL OFL), usada só para extrair os contornos
    pip install -r requirements.txt
    python3 build.py
"""
import pathlib

import card_agentes
import card_apis
import card_automacao
import card_web
import hero
import labels
import projeto_ssh_tunnel
import rodape
import stack

OUT = pathlib.Path(__file__).resolve().parent.parent / "assets"


def main():
    OUT.mkdir(exist_ok=True)
    files = {
        "hero.svg": hero.build("wide"),
        "hero-mobile.svg": hero.build("tall"),
        "card-automacao.svg": card_automacao.build(),
        "card-agentes.svg": card_agentes.build(),
        "card-web.svg": card_web.build(),
        "card-apis.svg": card_apis.build(),
        "stack.svg": stack.build("wide"),
        "stack-mobile.svg": stack.build("tall"),
        "projeto-ssh-tunnel.svg": projeto_ssh_tunnel.build(),
        "rodape.svg": rodape.build("wide"),
        "rodape-mobile.svg": rodape.build("tall"),
    }
    for name, text in labels.LABELS.items():
        files[name + ".svg"] = labels.build(text)[0]
    total = 0
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8")
        total += len(svg.encode("utf-8"))
        print("%-28s %6.1f kB" % (name, len(svg.encode("utf-8")) / 1024))
    print("%-28s %6.1f kB" % ("total", total / 1024))


if __name__ == "__main__":
    main()
