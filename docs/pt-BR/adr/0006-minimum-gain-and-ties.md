[English](../../adr/0006-minimum-gain-and-ties.md) | **Português**

# 0006: Superar um ganho mínimo e, no empate, ficar com o menor desconto

**Status:** aceita em 26 de dezembro de 2026, substitui parte da [0003](0003-full-price-by-default.md) | **Arquitetura:** Sophie Pyxis

## Contexto

Com anunciantes suficientes, um ganho de um centavo é estatisticamente significativo. Ele não paga a operação de um desconto. E, quando dois descontos estão provados, a maior média pode ser sorte.

## Decisão

- Um desconto **vale a pena** só quando o intervalo inteiro está acima de `minimum_effect`.
- Ele **não vale a pena** quando o intervalo inteiro está abaixo. Todo o resto fica **em aberto**, e na última olhada o preço cheio permanece.
- Entre vários descontos provados vence o menor, a não ser que um maior seja provado melhor em uma comparação direta.
- O erro é dividido pelo número de descontos (Bonferroni).

## Opções recusadas

- **Intervalo acima de zero:** lança ganhos que não se pagam.
- **Estimativa acima do mínimo, intervalo acima de zero:** mais fácil de passar, mas metade dos descontos que estão exatamente no mínimo cumpriria a primeira condição.
- **Teste de Dunnett em vez de Bonferroni:** amostras um pouco menores, porém mais difícil de explicar e de combinar com várias olhadas.

## Consequências

- O tamanho da amostra é planejado para a distância entre o alvo e o mínimo, não entre o alvo e zero.
- "Não provado" e "provado inútil" são respostas diferentes, e o relatório mostra as duas.

## Quando mudar

Quando houver mais de quatro ou cinco descontos. Bonferroni fica caro, e um desenho que elimina braços fracos durante o teste é melhor.
