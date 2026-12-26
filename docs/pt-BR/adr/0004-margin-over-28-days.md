[English](../../adr/0004-margin-over-28-days.md) | **Português**

# 0004: Medir a margem por anunciante em 28 dias

**Status:** aceita em 26 de dezembro de 2026, substitui a [0002](0002-net-revenue-metric.md) | **Arquitetura:** Sophie Pyxis

## Contexto

Três custos de um desconto não aparecem no gráfico de vendas:

1. **O custo de atender.** Ele não cai com o preço, então o desconto inteiro sai da margem.
2. **A canibalização.** Pedidos que viriam a preço cheio também recebem o desconto.
3. **A antecipação.** Alguns pedidos só mudam da semana que vem para esta.

## Decisão

A métrica é a margem por anunciante: 14 dias com a oferta mais 14 dias depois dela. Todos os sorteados contam, comprando ou não.

## Opções recusadas

- **Receita líquida:** neste mercado ela aprova os três descontos, e dois deles perdem margem.
- **Só a margem durante a oferta:** aprova o de 20%, porque os pedidos antecipados ainda não fazem falta.
- **Valor do cliente ao longo da vida:** precisa de um modelo do futuro. Um modelo dentro da métrica faz o teste depender das premissas dele.

## Consequências

- O teste dura 14 dias a mais.
- Finanças entra no desenho, porque só ela conhece o custo de um pedido.
- O tamanho da canibalização pode ser lido no braço de controle: os pedidos dele vezes o desconto. A antecipação é a diferença entre os braços no segundo período.

## Quando mudar

Quando ainda faltarem pedidos depois do dia 28. Compare as semanas três e quatro entre os braços: se a diferença não estiver fechando, a janela é curta demais.
