[English](../../adr/0002-net-revenue-metric.md) | **Português**

# 0002: Medir a receita líquida por anunciante

**Status:** substituída pela [0004](0004-margin-over-28-days.md) em 26 de dezembro de 2026 | **Arquitetura:** Sophie Pyxis

## Contexto

Um desconto quase sempre aumenta a conversão, então a conversão sempre diz sim.

## Decisão

Usar a receita depois do desconto, dividida por todos os que estão no braço, compradores ou não.

## Opções recusadas

- Taxa de conversão: ignora o preço.
- Receita por comprador: ignora quem não comprou.

## Consequências

- Um número com o qual o negócio pode agir.
- Margem e recompra ficam de fora.

## Por que foi substituída

O problema era a última linha. A receita líquida corrigiu um erro e manteve outro: ela ignora o custo de atender um pedido. Um teste na primeira versão mostrou que ela recomendava um desconto que perde margem. Dividir por todos os que estão no braço estava certo, e continua.
