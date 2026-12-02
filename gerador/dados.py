"""Lê dados.json (a fotografia dos números do perfil) e calcula o que os cartões mostram."""
import datetime
import json
import pathlib

MESES = "JFMAMJJASOND"
MESES_ABREV = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
MESES_NOME = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]


def carregar():
    d = json.loads((pathlib.Path(__file__).parent / "dados.json").read_text(encoding="utf-8"))
    inicio = datetime.date.fromisoformat(d["contribuicoes"]["inicio"])
    dias = [(inicio + datetime.timedelta(days=i), v) for i, v in enumerate(d["contribuicoes"]["dias"])]
    fim = dias[-1][0]

    seq = maior = 0
    for _, v in dias:
        seq = seq + 1 if v > 0 else 0
        maior = max(maior, seq)

    por_mes = {}
    for dia, v in dias:
        por_mes[(dia.year, dia.month)] = por_mes.get((dia.year, dia.month), 0) + v
    # os 12 meses completos mais recentes (o mês em curso fica de fora)
    ultimo = (fim.year, fim.month)
    amanha = fim + datetime.timedelta(days=1)
    completos = [m for m in sorted(por_mes) if m != ultimo or amanha.month != fim.month]
    meses = [(a, m, por_mes[(a, m)]) for a, m in completos[-12:]]

    return {
        "coletado_em": datetime.date.fromisoformat(d["coletado_em"]),
        "total": sum(v for _, v in dias),
        "dias_ativos": sum(1 for _, v in dias if v > 0),
        "maior_sequencia": maior,
        "melhor_dia": max(dias, key=lambda x: x[1]),
        "meses": meses,
        "repos": d["repositorios"],
    }


if __name__ == "__main__":
    import pprint
    pprint.pprint(carregar())
