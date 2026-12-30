[English](README.md) | **Português**

![Duas barracas de feira ao anoitecer; a mais cheia perde moedas por um buraco, e uma cortina esconde a balança](docs/img/pt/hero.svg)

# Qual desconto compensa?

Como descobrir se um desconto traz dinheiro, e não só vendas, com um teste que ninguém consegue dobrar.

<!-- portfolio:top -->
[![Página interativa](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/pagina-interativa.svg)](https://sophie-pyxis.github.io/case-promotion-experiment/pt/)
[![In English](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/in-english.svg)](https://sophie-pyxis.github.io/case-promotion-experiment/)
[![Testes](https://img.shields.io/github/actions/workflow/status/sophie-pyxis/case-promotion-experiment/ci.yml?branch=main&style=for-the-badge&label=testes&labelColor=0b0a09)](https://github.com/sophie-pyxis/case-promotion-experiment/actions/workflows/ci.yml)
[![Licença MIT](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/licenca-mit.svg)](LICENSE)

<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">
<!-- /portfolio:top -->

> **Estudo de caso para mentoria.** Inspirado em desafios de contratação que fiz e em processos que conduzi, no setor de tecnologia de marketing. Reescrito do zero com dados sintéticos e sem vínculo com nenhuma empresa. Tenho mais de 12 anos em dados, incluindo pesquisa, e já liderei e contratei times de dados.

> **Por que este repositório foi refeito.** Ele substitui uma versão anterior minha. Em 2026, refiz a arquitetura, o código, os testes e a documentação com os padrões que aprendi na prática e que hoje ensino em mentorias. O resultado é um case para estudar, apresentar e discutir.

**[Abra a página interativa](https://sophie-pyxis.github.io/case-promotion-experiment/pt/)**: todas as figuras, um simulador e o núcleo do código explicado linha por linha. Também em [inglês](https://sophie-pyxis.github.io/case-promotion-experiment/).

## Em um minuto

Um marketplace quer lançar um desconto. O gráfico de vendas diz sim para 10%, para 20% e para 30%, e o favorito dele quase sempre perde margem. Três custos não aparecem nesse gráfico: o custo de atender um pedido, o desconto dado a quem pagaria o preço cheio e os pedidos que foram apenas antecipados.

Este projeto faz o teste pela margem em 28 dias. As regras são escritas antes do início: quantos anunciantes, quantas olhadas no resultado e qual é o menor ganho que compensa o trabalho. Depois, o projeto confere o próprio método em um mercado cuja verdade é conhecida.

![Todo desconto aumenta a receita, mas só o de 10% aumenta a margem](docs/img/pt/trap.svg)

## Como rodar

Você precisa de Python 3.12 ou mais novo. A primeira execução baixa do PyPI os pacotes travados; depois disso não é preciso rede. Não há conta, cartão, segredo nem Docker.

```sh
make up       # faz o teste e imprime uma instrução
make test     # todos os testes
make demo     # repete o experimento milhares de vezes, cerca de um minuto
make docs     # redesenha as figuras e a página, nos dois idiomas
make lint     # estilo, tipos e uma explicação para cada linha
```

Sem `make`, por exemplo no Windows: `python tasks.py up`, `test`, `demo`, `docs`, `lint`.

Para ler o seu próprio teste, escreva as suas regras em `plan.toml` e passe um arquivo com uma linha por anunciante:

```sh
python3 tasks.py up my_rows.csv
```

As colunas são `advertiser`, `day`, `discount`, `margin`, `margin_before` e `before_until`. [O modelo de dados](docs/pt-BR/architecture.md#dados) explica cada uma. Dados inseguros recebem uma recusa com motivo, não um número.

## A resposta

| Desconto | Gráfico de vendas, receita | Margem, estimativa | Intervalo para todas as olhadas | Margem, verdade | Veredito |
| --- | --- | --- | --- | --- | --- |
| 10% | +7,12 | +1,35 | +0,41 … +2,28 | +1,70 | vale a pena |
| 20% | +7,82 | −0,35 | −1,23 … +0,53 | −0,10 | em aberto |
| 30% | +8,24 | −3,93 | −4,78 … −3,08 | −3,23 | não vale a pena |

**Instrução: lançar 10% de desconto.** No caso de 20%, o teste não prova que o desconto é inútil; ele só não consegue provar que é útil, e é o desconto que precisa se provar. A penúltima coluna é a verdade, que só uma simulação pode mostrar.

![Só 10% off tem ganho provado](docs/img/pt/verdicts.svg)

## Por que ninguém pode olhar antes da hora

![Vinte olhadas levam um risco de 5% a 24,0%](docs/img/pt/peeking.svg)

O limite comum de 95% está certo para uma olhada. Um time que abre o dashboard vinte vezes, e para no primeiro dia bom, erra em cerca de um teste a cada quatro. O plano dá um limite próprio a cada olhada, e isso custa 4,6% a mais de anunciantes.

## O método está certo?

Cada linha repete um experimento de 1.000 a 10.000 vezes em um mercado com verdade conhecida. O número depois de ± é o erro-padrão da simulação, em pontos percentuais.

| Pergunta | Promessa ou teoria | Medido, com erro de simulação |
| --- | --- | --- |
| Falso achado, uma olhada | 5% | 4,6% ± 0,21 |
| Falso achado, vinte olhadas com o limite comum | 24,8% | 24,0% ± 0,43 |
| Falso achado, vinte olhadas planejadas | 5% | 4,7% ± 0,21 |
| Falso achado, intervalo sempre válido | no máximo 5% | 1,4% ± 0,12 |
| O intervalo contém a verdade, com CUPED | 95% | 94,8% ± 0,35 |
| O intervalo contém a verdade, covariável medida tarde demais | 95% | 0,0% ± 0,00 |
| Um desconto no ganho-alvo é provado | 80% | 81,8% ± 1,22 |
| Algum intervalo da regra completa está errado | no máximo 5% | 3,9% ± 0,61 |
| Falso achado, semanas contadas como pessoas | 5% | 14,9% ± 0,56 |
| Falso vencedor entre vinte segmentos | 5% | 65,0% ± 1,07 |
| Falso vencedor entre vinte segmentos, Holm | no máximo 5% | 4,6% ± 0,47 |
| A regra lança 10%, o único desconto bom | o máximo possível | 91,9% ± 0,86 |
| Um teste justo é recusado pela checagem da divisão | abaixo de 0,5% | 0,2% ± 0,14 |

## Decisões

| ADR | Decisão | Motivo |
| --- | --- | --- |
| [0001](docs/pt-BR/adr/0001-experiment-first.md) | Decidir com um experimento | Dados de campanha medem quem recebeu a oferta |
| [0004](docs/pt-BR/adr/0004-margin-over-28-days.md) | Medir a margem em 28 dias | A receita esconde o custo, o presente e os pedidos antecipados |
| [0005](docs/pt-BR/adr/0005-planned-looks.md) | Planejar as olhadas e gastar o erro aos poucos | Olhar à vontade transforma 5% em um quarto |
| [0006](docs/pt-BR/adr/0006-minimum-gain-and-ties.md) | Superar um ganho mínimo; no empate, vence o menor desconto | Um ganho provado ainda pode ser pequeno demais |
| [0007](docs/pt-BR/adr/0007-past-margin-as-covariate.md) | Tirar ruído com a margem passada | 42% menos anunciantes |
| [0008](docs/pt-BR/adr/0008-small-toolbox.md) | NumPy, SciPy e uma página estática | Cada ferramenta a mais não tinha pergunta para responder |

A [0002](docs/pt-BR/adr/0002-net-revenue-metric.md) e a [0003](docs/pt-BR/adr/0003-full-price-by-default.md) foram substituídas. Elas continuam aqui, porque uma decisão que mudou ensina mais que uma perfeita.

## Leia o código nesta ordem

1. [`plan.toml`](plan.toml): as regras, antes de qualquer dado.
2. [`plan.py`](src/promotion/plan.py): o que decorre delas, como tamanho, limites e dias.
3. [`decide.py`](src/promotion/decide.py): a regra, da divisão até a instrução.
4. [`estimate.py`](src/promotion/estimate.py): a diferença, o erro dela e o CUPED.
5. [`sequential.py`](src/promotion/sequential.py): a matemática de olhar.
6. [`data.py`](src/promotion/data.py) e [`assignment.py`](src/promotion/assignment.py): quem recebe o quê e quais linhas são recusadas.
7. [`market.py`](src/promotion/market.py) e [`validation.py`](src/promotion/validation.py): uma verdade conhecida e o teste do método.

O código e os comentários existem só em inglês britânico; a página mostra as explicações nos dois idiomas.

## Limites

- O mercado é sintético. A lição é o método; o tamanho dos efeitos é uma premissa.
- A métrica cobre 28 dias. Clientes que aprendem a esperar o desconto pedem um teste mais longo, ou um grupo que nunca recebe oferta.
- Os anunciantes são tratados como independentes. Se disputam os mesmos compradores, o sorteio precisa ser por mercado.
- Os intervalos usam a aproximação normal. Ela foi conferida a partir de 1.000 anunciantes por braço.
- O teste só para antes do fim quando todo desconto tem veredito. Neste mercado o de 20% fica em aberto, então o teste costuma ir até o fim.
- O relatório não analisa segmentos. O estudo mostra por quê: sem correção, vinte segmentos produzem um falso vencedor em 65,0% dos testes.

## Para estudar

| Documento | Para |
| --- | --- |
| [Arquitetura](docs/pt-BR/architecture.md) | Visões por leitor, atributos de qualidade com a evidência de cada um |
| [Decisões](docs/pt-BR/adr) | Contexto, opções recusadas e quando mudar |
| [Guia de mentoria](docs/pt-BR/mentoring.md) | Perguntas para engenharia sênior, principal e arquitetura principal, e as mesmas ideias em outros repositórios |
| [Fontes](docs/pt-BR/references.md) | Artigos, uma tese, normas e documentos oficiais, todos abertos |

<!-- portfolio:bottom -->
<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">

## Mais deste portfólio

<table><tr>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-ml-scoring-api/main/docs/img/pt/hero.svg" width="100%" alt="Três cartas iguais voam até um mostrador aceso e sai um único selo"></a><br><b><a href="https://github.com/sophie-pyxis/case-ml-scoring-api/blob/main/README.pt-BR.md">API de escore de crédito</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/lol-win-prediction/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/lol-win-prediction/main/docs/img/pt/hero.svg" width="100%" alt="Duas constelações espelhadas de cinco sigilos abstratos se encaram sobre um rio luminoso"></a><br><b><a href="https://github.com/sophie-pyxis/lol-win-prediction/blob/main/README.pt-BR.md">Previsão de vitória pelas escalações do LoL</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-review-rating-nlp/blob/main/README.pt-BR.md"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-review-rating-nlp/main/docs/img/pt/hero.svg" width="100%" alt="Lanternas de papel sobem de uma feira noturna até cinco constelações, de uma a cinco estrelas"></a><br><b><a href="https://github.com/sophie-pyxis/case-review-rating-nlp/blob/main/README.pt-BR.md">Estrelas a partir do texto da avaliação</a></b></td>
</tr></table>

[Todos os projetos](https://github.com/sophie-pyxis/sophie-pyxis/blob/main/README.pt-BR.md#projetos-em-destaque) · [Site](https://sophie-pyxis.github.io/?lang=pt) · [LinkedIn](https://www.linkedin.com/in/sophie-pyxis/) · [Artigos](https://dev.to/sophie-pyxis)
<!-- /portfolio:bottom -->

## Licença e créditos

[MIT](LICENSE). Escrito por Sophie Pyxis. O trabalho vai direto para `main` em commits pequenos, e a CI confere cada um.
