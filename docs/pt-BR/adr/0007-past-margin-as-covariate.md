[English](../../adr/0007-past-margin-as-covariate.md) | **Português**

# 0007: Usar a margem passada para tirar ruído, fechada antes da entrada

**Status:** aceita em 26 de dezembro de 2026 | **Arquitetura:** Sophie Pyxis

## Contexto

Os anunciantes diferem entre si muito mais do que qualquer desconto consegue mudá-los. A maior parte dessa diferença já existia antes do teste.

## Decisão

Ajustar a métrica com a margem dos 56 dias anteriores à entrada (CUPED: Deng, Xu, Kohavi e Walker, 2013). Uma única inclinação serve a todos os braços. O arquivo precisa dizer em que dia o passado foi fechado, e linhas fechadas no dia da entrada ou depois são recusadas.

## Opções recusadas

- **Sem ajuste:** precisa de 30.054 anunciantes por braço em vez de 17.356.
- **Uma covariável do período da oferta:** tem ligação mais forte com a métrica, e essa é a armadilha. A oferta muda a covariável, então o ajuste remove o efeito. Na simulação, um ganho de +1,70 virou −4,19, com um intervalo estreito.
- **Um modelo de machine learning como covariável:** pode tirar mais ruído. Precisa de treino, versão e explicação. Um único número do passado já faz a maior parte do trabalho.

## Consequências

- 42% menos anunciantes para o mesmo poder.
- Anunciantes novos não têm passado. Eles ficam no teste com passado zero e ajudam menos.

## Quando mudar

Quando a correlação no histórico cair abaixo de cerca de 0,3. A economia fica então abaixo de 10% e não justifica a coluna extra.
