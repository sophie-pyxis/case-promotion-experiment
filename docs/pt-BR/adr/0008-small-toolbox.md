[English](../../adr/0008-small-toolbox.md) | **Português**

# 0008: NumPy e SciPy, uma página estática, nenhum servidor

**Status:** aceita em 26 de dezembro de 2026 | **Arquitetura:** Sophie Pyxis

## Contexto

O projeto precisa rodar em qualquer computador com um comando, e o método precisa ser legível.

## Decisão

- **NumPy** para arrays e acaso reproduzível. **SciPy** para a distribuição normal, o teste qui-quadrado e um buscador de raízes.
- O relatório é texto no terminal. As figuras e o simulador são um arquivo HTML que abre sem servidor.
- O simulador calcula fórmulas fechadas em JavaScript. Um teste envia 64 conjuntos de premissas às duas linguagens e compara as respostas.

## Opções recusadas

- **pandas:** a versão 1 usava para uma tabela de três colunas. Arrays fazem o mesmo com uma dependência a menos.
- **O bootstrap:** a versão 1 usava para uma diferença de médias. A fórmula dá o mesmo intervalo na hora, e isso importa quando um experimento é repetido 1.000 vezes.
- **Uma biblioteca de testes sequenciais em grupo:** esconderia justamente a ideia que este repositório ensina. Os limites são comparados com valores publicados.
- **Um servidor web ou notebook:** nenhum responde a uma pergunta que a página deixe em aberto.

## Consequências

- O módulo sequencial é nosso, então a prova também é nossa: tabelas publicadas e simulação.
- Sem `node`, o teste do simulador é pulado, com um aviso.

## Quando mudar

Quando vários times rodarem testes ao mesmo tempo. Eles precisam de um serviço comum para planos, sorteio e resultados, não de um repositório.
