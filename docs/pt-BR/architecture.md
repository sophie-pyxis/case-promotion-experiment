[English](../architecture.md) | **Português**

# Arquitetura: Qual desconto compensa?

Organizada como sugere a ISO/IEC/IEEE 42010: um leitor, a preocupação dele e a visão que responde.

| Leitor | Preocupação | Visão |
| --- | --- | --- |
| Diretoria comercial | Que preço defino, e com que segurança? | [A resposta](../../README.pt-BR.md#a-resposta) |
| Finanças | Para onde vai a margem? | [Causas](#causas) |
| Ciência de dados | O que precisa valer antes de eu ler um número? | [A regra](#a-regra) e [Falhas](#falhas) |
| Engenharia | Quem chama quem, e onde eu mudo? | [Componentes](#componentes) e [Dados](#dados) |
| Arquitetura principal | O que precisa ser combinado entre os times? | [Contexto](#contexto) e [O processo](#o-processo) |

## Contexto

![Uma regra fica entre o gráfico de vendas e a tabela de preços](../img/pt/context.svg)

O projeto precisa de um número que o relatório de vendas não traz: o custo de atender um pedido. Por isso, finanças participa do desenho, em vez de só ler o resultado.

## Causas

![20% off ganha +6,72 em pedidos novos e devolve tudo](../img/pt/causes.svg)

A simulação separa o efeito com exatidão. Em um teste real, a canibalização é lida no braço de controle (os pedidos dele vezes o desconto), e a antecipação é a diferença entre os braços depois que a oferta fecha.

## O processo

![Todas as regras são fixadas antes do dia 1 de 77](../img/pt/sequence.svg)

![Um teste tem três jeitos de terminar](../img/pt/states.svg)

O time combina três números de negócio: o menor ganho útil, o ganho que seria uma pena não ver e o número de olhadas. Todo o resto é calculado.

## A regra

![Três perguntas em ordem fixa levam a uma instrução](../img/pt/rule.svg)

## Componentes

![A mesma regra serve ao estudo, à simulação e ao seu próprio arquivo](../img/pt/modules.svg)

As regras ficam separadas da entrada e da saída porque a simulação precisa chamar exatamente a função que decide. Não há camada de interfaces e adaptadores: um leitor de CSV e um relatório em texto não precisam dela.

## Dados

![Um anunciante é uma linha](../img/pt/model.svg)

| Coluna | Significado | Recusada quando |
| --- | --- | --- |
| `advertiser` | Nome ou número, único | aparece duas vezes |
| `day` | Dia de entrada em número, por exemplo dias desde o início | não é um número |
| `discount` | O desconto **sorteado**, usado ou não | não está no plano |
| `margin` | Margem dos 28 dias após a entrada; 0 sem pedido | falta ou é infinita |
| `margin_before` | Margem do período anterior à entrada | falta ou é infinita |
| `before_until` | Último dia desse período, na mesma escala de `day` | não é anterior a `day` |

Só entram no arquivo os anunciantes com os 28 dias completos.

## A covariável

![Uma covariável medida durante a oferta transforma um ganho em perda](../img/pt/covariate.svg)

## Falhas

![Quatro falhas que antes davam uma resposta confiante agora param com um motivo](../img/pt/failures.svg)

![Três erros comuns e seus remédios](../img/pt/habits.svg)

## Atributos de qualidade

Os nomes vêm da ISO/IEC 25010, em inglês como na norma. Um atributo sem evidência é um desejo.

| Atributo | Como o desenho entrega | Evidência |
| --- | --- | --- |
| Functional correctness | Limites por integração numérica | `test_limits_equal_the_published_values`, `test_peeking_error_equals_the_published_table` |
| Functional correctness | Os intervalos contêm a verdade conhecida | 94,8% medidos, 95% prometidos |
| Functional appropriateness | A métrica inclui o custo | `test_a_discount_that_sells_more_but_loses_margin_is_not_launched` |
| Reliability | Uma semente por estudo, pacotes travados | `test_the_stored_experiment_can_be_repeated` |
| Reliability | Dado ruim é recusado | os testes em `tests/test_data.py` |
| Security: accountability | Impressão digital do plano no relatório | `test_the_fingerprint_shows_a_late_edit` |
| Security: confidentiality | Sem rede, sem pacote de nuvem | `test_a_connection_is_refused`, `test_no_cloud_package_is_installed` |
| Interaction capability | Uma instrução, dois idiomas, teclado | `test_the_built_in_study_prints_one_instruction`, `test_figures_and_pages_are_up_to_date` |
| Maintainability | Toda linha tem um motivo, toda figura é refeita | `test_every_line_of_this_repository_is_explained` |
| Performance efficiency | 1.000 experimentos inteiros de 69.424 anunciantes | parte do `make demo`, cerca de 70 segundos no total em um notebook com Apple silicon |

## Onde se encaixa em um método corporativo

| Documento | Fase do TOGAF ADM |
| --- | --- |
| README, *Em um minuto* | A, Architecture Vision |
| Contexto, processo e regra | B, Business Architecture |
| Dados e componentes | C, Information Systems Architectures |
| ADR 0008 | D, Technology Architecture |
| Registros de decisão | E, Opportunities and Solutions |
| CI e testes | G, Implementation Governance |
| *Quando mudar* em cada ADR | H, Architecture Change Management |

O BIAN não é usado: ele descreve bancos, e este caso é um marketplace.

## O que a versão local não mostra

- **O sorteio em produção.** O hash é o método real, mas nada aqui mede a demora dele, nem o que acontece quando a loja mostra um preço em cache.
- **Dados atrasados e corrigidos.** Devoluções depois do dia 28 precisam de uma regra própria.
- **Acessos.** Em uma empresa, quem lê resultados parciais não deveria ser quem quer o desconto.
- **Muitos testes ao mesmo tempo.** Testes sobrepostos precisam de um registro de planos.

Não há versão em nuvem. Um teste deste tamanho cabe na memória de um notebook, então um desenho em nuvem responderia a uma pergunta que ninguém fez.
