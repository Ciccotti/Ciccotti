"""Gera todos os SVGs do perfil em ../assets e o ../README.md a partir do modelo.

    npm install            # baixa a fonte Archivo (SIL OFL), usada só para extrair os contornos
    pip install -r requirements.txt
    python3 build.py

Cada cartão sai em duas versões, uma para o tema escuro e outra para o tema claro do
GitHub (fundo transparente nas duas), e os mais largos ganham também um formato de celular.
"""
import pathlib
import re

import atividade
import card_agentes
import card_apis
import card_automacao
import card_web
import contato
import dados
import hero
import labels
import linguagens
import projeto_ssh_tunnel
import rodape
import stack
from props import milhar
from stage import use_theme

AQUI = pathlib.Path(__file__).resolve().parent
OUT = AQUI.parent / "assets"

# (nome do arquivo, função, argumentos)
CARTOES = [
    ("hero", hero.build, {"layout": "wide"}),
    ("hero-mobile", hero.build, {"layout": "tall"}),
    ("atividade", atividade.build, {"layout": "wide"}),
    ("atividade-mobile", atividade.build, {"layout": "tall"}),
    ("linguagens", linguagens.build, {"layout": "wide"}),
    ("linguagens-mobile", linguagens.build, {"layout": "tall"}),
    ("card-automacao", card_automacao.build, {}),
    ("card-agentes", card_agentes.build, {}),
    ("card-web", card_web.build, {}),
    ("card-apis", card_apis.build, {}),
    ("stack", stack.build, {"layout": "wide"}),
    ("stack-mobile", stack.build, {"layout": "tall"}),
    ("projeto-ssh-tunnel", projeto_ssh_tunnel.build, {}),
    ("contato", contato.build, {"layout": "wide"}),
    ("contato-mobile", contato.build, {"layout": "tall"}),
    ("rodape", rodape.build, {"layout": "wide"}),
    ("rodape-mobile", rodape.build, {"layout": "tall"}),
]


# Largura máxima, em pixels, com que o formato de celular é desenhado na página.
LARGURA_CELULAR = 560


def com_tamanho(svg, largura=None):
    """Grava no SVG o tamanho em que ele deve aparecer (width e height).

    O README não fixa a largura das imagens que têm formato de celular: quem decide é o
    próprio arquivo. O formato largo ocupa a coluna inteira (o GitHub limita toda imagem
    a 100% da coluna) e o de celular para em LARGURA_CELULAR, em vez de esticar até virar
    um pôster numa janela de largura média."""
    w, h = (int(v) for v in re.search(r'viewBox="0 0 (\d+) (\d+)"', svg).groups())
    lw = largura or w
    return svg.replace('viewBox="', 'width="%d" height="%d" viewBox="' % (lw, round(lw * h / w)), 1)


def svgs():
    arquivos = {}
    for tema in ("escuro", "claro"):
        use_theme(tema)
        for nome, fn, kw in CARTOES:
            largura = LARGURA_CELULAR if nome.endswith("-mobile") else None
            arquivos["%s-%s.svg" % (nome, tema)] = com_tamanho(fn(**kw), largura)
    use_theme("escuro")
    for nome, texto in labels.LABELS.items():
        arquivos[nome + ".svg"] = com_tamanho(labels.build(texto)[0])
    return arquivos


def readme():
    """Preenche o modelo com os números de dados.json, para texto e cartões nunca divergirem."""
    D = dados.carregar()
    cd = D["coletado_em"]
    melhor_dia, melhor_v = D["melhor_dia"]
    langs = D["repos"]["por_linguagem"]
    meses = D["meses"]
    campos = {
        "total": milhar(D["total"]),
        "total_en": "{:,}".format(D["total"]),
        "dias_ativos": str(D["dias_ativos"]),
        "sequencia": str(D["maior_sequencia"]),
        "melhor_dia": str(melhor_v),
        "meses_valores": ", ".join(milhar(v) for _, _, v in meses[:-1]) + " e " + milhar(meses[-1][2]),
        "mes_inicio": "%s de %d" % (dados.MESES_NOME[meses[0][1] - 1], meses[0][0]),
        "mes_fim": "%s de %d" % (dados.MESES_NOME[meses[-1][1] - 1], meses[-1][0]),
        "repos_total": str(D["repos"]["total"]),
        "repos_privados": str(D["repos"]["privados"]),
        "repos_codigo": str(sum(n for _, n in langs)),
        "linguagens_lista": ", ".join("%s %d" % (a, b) for a, b in langs[:-1]) + " e %s %d" % tuple(langs[-1]),
        "ts_repos": str(dict(langs).get("TypeScript", 0)),
        "data": "%d de %s de %d" % (cd.day, dados.MESES_NOME[cd.month - 1], cd.year),
        "data_en": cd.strftime("%B %-d, %Y"),
    }
    texto = (AQUI / "modelo_readme.md").read_text(encoding="utf-8")
    for chave, valor in campos.items():
        texto = texto.replace("{{%s}}" % chave, valor)
    assert "{{" not in texto, "campo sem valor no modelo: " + texto[texto.index("{{"):][:40]
    return texto


def main():
    OUT.mkdir(exist_ok=True)
    arquivos = svgs()
    for velho in OUT.glob("*.svg"):
        if velho.name not in arquivos:
            velho.unlink()
    total = 0
    for nome, svg in arquivos.items():
        (OUT / nome).write_text(svg, encoding="utf-8")
        total += len(svg.encode("utf-8"))
    print("%d SVGs, %.0f kB no total" % (len(arquivos), total / 1024))
    (AQUI.parent / "README.md").write_text(readme(), encoding="utf-8")
    print("README.md atualizado")


if __name__ == "__main__":
    main()
