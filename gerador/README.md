# Gerador das animações

Os SVGs de [`../assets`](../assets) e o [`README.md`](../README.md) do perfil não foram montados à mão: saem deste código. Cada SVG é uma pequena animação em stop motion de papel recortado, feita só com SVG e CSS, sem GIF e sem JavaScript.

## Como o efeito é construído

- **Letras recortadas.** Os contornos da fonte Archivo são extraídos com fontTools, simplificados em facetas (Ramer–Douglas–Peucker) e levemente tremidos, como um corte de tesoura. Nenhum SVG usa `<text>` ou fonte embutida: tudo vira `<path>`, então o resultado é idêntico em qualquer navegador.
- **Relógio de 12 poses por segundo.** É o ritmo clássico do stop motion (24 quadros por segundo, uma pose a cada dois quadros). Toda animação usa `step-end`: nada é interpolado. Cada pose é definida no código, e o espaçamento entre elas faz o papel do easing.
- **Peças paradas são refotografadas.** Num set de verdade, nada fica exatamente no mesmo lugar entre duas fotos. Por isso cada peça parada existe em quatro versões ligeiramente diferentes, que se alternam a cada duas poses.
- **Peças em movimento são reposicionadas à mão.** Cada ator recebe uma posição por pose, com um pequeno desvio aleatório (e reproduzível: tudo usa sementes fixas).
- **Fundo do GitHub.** Os cartões têm fundo transparente e saem em duas versões, `-escuro` e `-claro`; o `<picture>` do README escolhe a certa pelo tema de quem está vendo. Os cartões largos têm ainda um formato `-mobile`, usado em janelas estreitas (veja [Tema e largura no README](#tema-e-largura-no-readme)).
- **Acessibilidade.** Com `prefers-reduced-motion`, as animações param num quadro que faz sentido sozinho, e cada imagem leva um texto alternativo com a informação que mostra.

## Rodando

```bash
cd gerador
npm install                       # baixa a fonte Archivo (só para extrair os contornos)
pip install -r requirements.txt
python3 build.py                  # regrava ../assets e ../README.md
```

Para conferir uma animação pose a pose, `frames.py` monta uma folha de contato com o Chrome headless (requer `pip install playwright pillow`):

```bash
python3 frames.py ../assets/hero-escuro.svg saida 0 48
```

## Os números

Os cartões de atividade e de linguagens, e os números citados no README, vêm de [`dados.json`](dados.json):

- **Contribuições.** `python3 coletar.py` baixa o calendário público de contribuições (que já inclui os repositórios privados) e atualiza o arquivo. Depois é só rodar `build.py`.
- **Linguagens.** A linguagem principal de cada repositório próprio com código, sem forks. Como a maioria é privada, essa lista é atualizada à mão em `dados.json`.

O `README.md` é gerado a partir de [`modelo_readme.md`](modelo_readme.md): o texto se edita lá, e os campos entre `{{chaves}}` são preenchidos com os números.

## Tema e largura no README

Os blocos que têm formato de celular usam um `<picture>` com quatro opções, sempre nesta ordem:

```html
<picture>
  <source media="(prefers-color-scheme: light) and (min-width: 901px)" srcset="assets/hero-claro.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-mobile-claro.svg">
  <source media="(max-width: 900px)" srcset="assets/hero-mobile-escuro.svg">
  <img src="assets/hero-escuro.svg" alt="…">
</picture>
```

A ordem não é gosto, é contorno de um comportamento do GitHub. Para quem fixou um tema em Settings → Appearance (em vez de "Sync with system"), a página de perfil reescreve toda `<source>` que cita `prefers-color-scheme` e joga fora o resto da condição: a opção vira "sempre" ou "nunca", e a largura deixa de contar. Só as opções que falam apenas de largura passam intactas. Com a ordem acima:

| Quem vê | Janela até 900 px | Janela maior |
| --- | --- | --- |
| Tema automático, claro ou escuro | formato de celular | formato largo |
| Tema escuro fixo | formato de celular | formato largo |
| Tema claro fixo | formato largo | formato largo |

O tema sai certo em todos os casos. O único desvio é o tema claro fixo numa janela estreita, que recebe o formato largo em vez do de celular. Colocar a opção de celular antes da larga, ou juntar largura e tema na mesma condição de outro jeito, faz o formato de celular aparecer esticado no computador de quem fixou o tema.

O corte em 900 px segue a página de perfil: de 768 a 1011 px de janela ela já tem duas colunas, e a do README fica com 400 a 640 px.

As imagens desses blocos não levam `width` no README. O tamanho vem do próprio SVG, gravado por `com_tamanho` em `build.py`: o formato largo ocupa a coluna inteira e o de celular para em `LARGURA_CELULAR` (560 px), centralizado.

## Onde mexer

| Para mudar | Arquivo |
| --- | --- |
| Texto do perfil | `modelo_readme.md` |
| Nome, saudação e cargo do letreiro | `hero.py` |
| Tecnologias das etiquetas | `stack.py` (lista `ROWS`) |
| Títulos das seções | `labels.py` (dicionário `LABELS`) |
| Cores de cada tema | `stage.py` (dicionário `THEMES`) |
| Cartões de dados | `atividade.py`, `linguagens.py` |
| Cenas do que eu faço | `card_*.py` |
| Banner do projeto em destaque | `projeto_ssh_tunnel.py` |
| Convite de contato | `contato.py` |
| Tira de filme do rodapé | `rodape.py` |
| Largura máxima do formato de celular | `build.py` (`LARGURA_CELULAR`) |

`cutlib.py` cuida da geometria e do relógio de poses; `stage.py`, dos temas, do documento SVG, das peças paradas (`Still`) e das que se movem (`Clip`); `props.py` guarda as peças reutilizadas, como os balões, o robô e as letras recortadas.

## Créditos

Tipografia: [Archivo](https://fonts.google.com/specimen/Archivo), da Omnibus-Type, sob a SIL Open Font License.
