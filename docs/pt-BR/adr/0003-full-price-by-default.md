[English](../../adr/0003-full-price-by-default.md) | **Português**

# 0003: Sem prova, manter o preço cheio

**Status:** substituída pela [0005](0005-planned-looks.md) e pela [0006](0006-minimum-gain-and-ties.md) em 26 de dezembro de 2026 | **Arquitetura:** Sophie Pyxis

## Contexto

Os times tendem a lançar o braço com a maior média, mesmo quando ela é ruído.

## Decisão

Recomendar um desconto só quando o intervalo inteiro está acima de zero, com Bonferroni para três comparações. Recusar a leitura de um teste com braços desequilibrados.

## Opções recusadas

- A maior média vence: escolhe ruído.

## Consequências

- Menos vitórias falsas.
- Efeitos reais pequenos pedem uma amostra maior.

## Por que foi substituída

O princípio fica: é o desconto que precisa se provar. Três detalhes não bastavam. O intervalo só estava certo para uma olhada. O zero não é o ponto em que um desconto começa a compensar. E, entre dois descontos provados, a maior média ainda vencia, então a resposta mudava com a semente.
