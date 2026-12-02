# Gerador das animações

Os SVGs de [`../assets`](../assets) não foram desenhados num editor: saem deste código. Cada arquivo é uma pequena animação em stop motion de papel recortado, feita só com SVG e CSS, sem GIF e sem JavaScript.

## Como o efeito é construído

- **Letras recortadas.** Os contornos da fonte Archivo são extraídos com fontTools, simplificados em facetas (Ramer–Douglas–Peucker) e levemente tremidos, como um corte de tesoura. Nenhum SVG usa `<text>` ou fonte embutida: tudo vira `<path>`, então o resultado é idêntico em qualquer navegador.
- **Relógio de 12 poses por segundo.** É o ritmo clássico do stop motion (24 quadros por segundo, uma pose a cada dois quadros). Toda animação usa `step-end`: nada é interpolado. Cada pose é definida no código, e o espaçamento entre elas faz o papel do easing.
- **Peças paradas são refotografadas.** Num set de verdade, nada fica exatamente no mesmo lugar entre duas fotos. Por isso cada peça parada existe em quatro versões ligeiramente diferentes, que se alternam a cada duas poses.
- **Peças em movimento são reposicionadas à mão.** Cada ator recebe uma posição por pose, com um pequeno desvio aleatório (e reproduzível: tudo usa sementes fixas).
- **Luz e papel.** Uma camada varia a exposição em alguns por cento a cada pose, e um padrão de fibras dá textura de cartolina.
- **Acessibilidade.** Com `prefers-reduced-motion`, as animações param num quadro que faz sentido sozinho.

## Rodando

```bash
cd gerador
npm install                       # baixa a fonte Archivo (só para extrair os contornos)
pip install -r requirements.txt
python3 build.py                  # regrava todos os SVGs em ../assets
```

Para conferir uma animação pose a pose, `frames.py` monta uma folha de contato com o Chrome headless (requer `pip install playwright pillow`):

```bash
python3 frames.py ../assets/hero.svg saida 0 48
```

## Onde mexer

| Para mudar | Arquivo |
| --- | --- |
| Nome, saudação e cargo do letreiro | `hero.py` |
| Tecnologias das etiquetas | `stack.py` (lista `ROWS`) |
| Títulos das seções | `labels.py` (dicionário `LABELS`) |
| Cores | `stage.py` (dicionário `PAL`) |
| Cenas dos cartões | `card_*.py` |
| Banner do projeto em destaque | `projeto_ssh_tunnel.py` |
| Tira de filme do rodapé | `rodape.py` |

`cutlib.py` cuida da geometria e do relógio de poses; `stage.py`, do documento SVG, das peças paradas (`Still`) e das que se movem (`Clip`); `props.py` guarda as peças reutilizadas, como os balões e o robô.

## Créditos

Tipografia: [Archivo](https://fonts.google.com/specimen/Archivo), da Omnibus-Type, sob a SIL Open Font License.
