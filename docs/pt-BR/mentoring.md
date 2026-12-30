[English](../mentoring.md) | **Português**

# Guia de mentoria: Qual desconto compensa?

Leia primeiro o README e responda sem ajuda. Depois compare com os pontos abaixo. Uma boa resposta cita um número, um risco e o que faria você mudar de ideia.

## Engenharia sênior

1. **A divisão deu 50,8% e 49,2%. Isso é um problema?**
   Depende da contagem. Com 1.000 anunciantes é normal; com 100.000 é um sistema quebrado. Uma boa resposta usa o teste qui-quadrado, um limite rígido como 0,001, e procura as pessoas perdidas em vez de corrigir os números.
2. **Por que uma linha por anunciante, e não uma por semana?**
   O sorteio foi aplicado a anunciantes. As semanas de uma pessoa se parecem, então somam linhas, mas pouca evidência. Uma boa resposta cita o efeito medido: 14,9% de falsos achados em vez de 5%.
3. **O arquivo tem 200 linhas sem margem. Você descarta?**
   Não. Linhas ausentes raramente faltam por acaso, e podem faltar mais em um dos braços. Uma boa resposta separa "sem pedido" (zero) de "desconhecido".
4. **Como testar um código cuja resposta é aleatória?**
   Com uma verdade conhecida, uma semente fixa e uma tolerância tirada do erro da simulação. Uma boa resposta também compara com valores publicados.

## Engenharia principal

1. **A diretoria de vendas abre o dashboard toda manhã. O que você muda?**
   Não a diretoria. O dashboard mostra andamento e qualidade dos dados, mas nenhum efeito entre as olhadas. Uma boa resposta conhece o custo das duas opções: olhadas planejadas ou um intervalo sempre válido.
2. **De quantos anunciantes você precisa, e qual entrada pesa mais?**
   O tamanho cai com o quadrado da distância entre o alvo e o ganho mínimo. Metade da distância pede quatro vezes mais gente. Uma boa resposta pede a dispersão do histórico e a correlação com o passado.
3. **Alguém propõe a receita da primeira semana como covariável, porque a correlação é maior. O que você diz?**
   A oferta muda esse número. O ajuste remove parte do efeito, e o intervalo estreito esconde isso. Uma boa resposta explica sem fórmula.
4. **O desconto funciona para clientes do Norte. Você lança lá?**
   Primeiro pergunte quantos segmentos foram examinados. Com vinte segmentos e nenhum efeito, um "vencedor" aparece em cerca de dois a cada três testes. Uma boa resposta planeja um teste novo para o Norte.
5. **O que quebra com dez vezes o volume?**
   Não é a aritmética. Efeitos pequenos e inúteis viram significativos, então o ganho mínimo importa mais. Carregar um CSV na memória é o primeiro limite técnico.

## Arquitetura principal

1. **Quem é dono do menor ganho útil?**
   O negócio, antes do início e por escrito. Uma boa resposta explica por que ciência de dados não deve escolher sozinha.
2. **O efeito some depois de um mês. Cite três motivos e o que o desenho teria mostrado.**
   Antecipação de pedidos, novidade e clientes que aprenderam a esperar. O primeiro aparece no segundo período. Os outros dois pedem um teste mais longo, ou um grupo que nunca recebe oferta.
3. **Que outros times esta decisão obriga?**
   Finanças fornece o custo por pedido, o jurídico confere preços diferentes, o suporte responde às dúvidas e a loja precisa manter o sorteio estável.
4. **Quando um teste é a ferramenta errada?**
   Quando as pessoas influenciam umas às outras, quando são poucas, quando o dano não pode ser desfeito ou quando a decisão já está tomada.
5. **Você herda doze relatórios que dizem "significativo". Como decide em quais confiar?**
   Peça o plano, o número de olhadas, o número de métricas e segmentos, e a divisão. Repita os importantes.

## A mesma ideia em outros repositórios

Leia as duas decisões lado a lado. A ideia é a mesma, e os motivos não.

| Ideia | Aqui | Lá |
|---|---|---|
| Uma decisão substituída continua legível | [0003](adr/0003-full-price-by-default.md) | [ADR Hub: aprovação e efeito são duas datas](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/pt-BR/adr/0008-two-dates.md) |
| Nada do futuro entra no passado | [0007](adr/0007-past-margin-as-covariate.md) | [Estrelas da avaliação: usar o texto e mais nada](https://github.com/sophie-pyxis/case-review-rating-nlp/blob/main/docs/pt-BR/adr/0001-no-leakage.md) |
| A medida fácil pode enganar | [0004](adr/0004-margin-over-28-days.md) | [Escalações de LoL: ordem do tempo e log loss](https://github.com/sophie-pyxis/lol-win-prediction/blob/main/docs/pt-BR/adr/0006-time-order-and-proper-scores.md) |

**Compare.** Neste caso o vazamento é um número medido depois da entrada; nas estrelas é um texto copiado. Que checagem teria achado os dois?

Que nível cada decisão teria na sua empresa, e quem aprovaria? O [guia de decisão](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/pt-BR/decision-guide.md) do ADR Hub ajuda a responder.

O curso gratuito [Sopa Architecture Formation](https://sophie-pyxis.github.io/sopa-architecture-formation/pt/#casos) mostra as aulas que usam este repositório.
