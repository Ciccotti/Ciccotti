"""Atualiza as contribuições em dados.json a partir do calendário público do GitHub.

    python3 coletar.py && python3 build.py

O calendário em github.com/users/<usuário>/contributions é público e já inclui as
contribuições em repositórios privados (quando essa opção está ligada no perfil).
As linguagens por repositório não mudam aqui: elas dependem de repositórios privados
e são atualizadas à mão em dados.json.
"""
import datetime
import json
import pathlib
import re
import urllib.request

USUARIO = "Ciccotti"
ARQUIVO = pathlib.Path(__file__).parent / "dados.json"


def calendario(usuario):
    req = urllib.request.Request("https://github.com/users/%s/contributions" % usuario,
                                 headers={"User-Agent": "perfil-gerador", "X-Requested-With": "XMLHttpRequest"})
    html = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
    datas = dict(re.findall(r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="(contribution-day-component-[\d-]+)"', html))
    if not datas:   # a ordem dos atributos pode variar
        datas = {b: a for a, b in re.findall(r'id="(contribution-day-component-[\d-]+)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html)}
    por_id = {}
    for alvo, texto in re.findall(r'<tool-tip[^>]*for="(contribution-day-component-[\d-]+)"[^>]*>([^<]*)</tool-tip>', html):
        m = re.match(r"\s*(No|\d[\d,]*) contribution", texto)
        if m:
            por_id[alvo] = 0 if m.group(1) == "No" else int(m.group(1).replace(",", ""))
    dias = {}
    for chave, valor in datas.items():
        data, ident = (chave, valor) if chave[:2] == "20" else (valor, chave)
        if ident in por_id:
            dias[data] = por_id[ident]
    if len(dias) < 300:
        raise SystemExit("calendário incompleto (%d dias): o formato da página pode ter mudado" % len(dias))
    return dias


def main():
    dias = calendario(USUARIO)
    ordem = sorted(dias)
    inicio = datetime.date.fromisoformat(ordem[0])
    fim = datetime.date.fromisoformat(ordem[-1])
    serie = [dias.get(str(inicio + datetime.timedelta(days=i)), 0) for i in range((fim - inicio).days + 1)]
    d = json.loads(ARQUIVO.read_text(encoding="utf-8"))
    d["coletado_em"] = str(fim)
    d["contribuicoes"] = {"inicio": str(inicio), "dias": serie}
    s = json.dumps(d, ensure_ascii=False, indent=1)
    s = re.sub(r"\[\s*((?:-?\d+,\s*)+-?\d+)\s*\]", lambda m: "[" + re.sub(r"\s+", "", m.group(1)) + "]", s)
    ARQUIVO.write_text(s + "\n", encoding="utf-8")
    print("%d dias, de %s a %s: %d contribuições" % (len(serie), inicio, fim, sum(serie)))


if __name__ == "__main__":
    main()
