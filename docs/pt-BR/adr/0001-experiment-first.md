[English](../../adr/0001-experiment-first.md) | **Português**

# 0001: Decidir com um experimento, não com dados de campanha

**Status:** aceita, revisada em 26 de dezembro de 2026 | **Arquitetura:** Sophie Pyxis

## Contexto

As ofertas passadas foram para anunciantes que já tendiam a comprar. Na campanha simulada, esse hábito faz 20% de desconto parecer quase sete vezes melhor do que é, mesmo na receita.

## Decisão

Sortear os descontos e comparar cada braço com o preço cheio. A unidade do sorteio é o anunciante, e um hash do nome dele define o braço. Os dados antigos servem só para planejar o teste.

## Opções recusadas

- **Antes e depois:** confunde a oferta com a época do ano.
- **Modelos de propensão:** dependem de ter medido todos os motivos da oferta. Use quando um teste for impossível.
- **Sorteio por visita:** a mesma pessoa veria dois preços, e as visitas de uma pessoa não são evidências independentes.

## Consequências

- Uma resposta clara, com risco de erro conhecido.
- Alguns anunciantes pagam um preço diferente por um tempo. Confira antes a lei e a comunicação.

## Quando mudar

Quando os anunciantes passarem a influenciar uns aos outros, por exemplo porque disputam os mesmos compradores. Aí o sorteio precisa ser por mercado, não por anunciante.
