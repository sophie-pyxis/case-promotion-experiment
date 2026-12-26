[English](../../adr/0005-planned-looks.md) | **Português**

# 0005: Planejar as olhadas e gastar o erro aos poucos

**Status:** aceita em 26 de dezembro de 2026, substitui parte da [0003](0003-full-price-by-default.md) | **Arquitetura:** Sophie Pyxis

## Contexto

Um dashboard mostra o resultado todo dia, e alguém encerra o teste no primeiro dia bom. O limite comum de 1,96 erros-padrão está certo para uma olhada. Com vinte, o risco exato de um falso achado é de 24,8%, não de 5%.

## Decisão

Escrever o número de olhadas em `plan.toml`. A cada olhada, usar um limite de uma função de gasto de alfa do tipo O'Brien-Fleming (Lan e DeMets, 1983). Os limites vêm de integração numérica em `sequential.py`. Os intervalos do relatório usam os mesmos limites, então valem para todas as olhadas juntas.

## Opções recusadas

- **Uma olhada no fim:** a mais barata e honesta, mas ninguém consegue parar cedo um desconto que faz mal. Use `looks = 1` para escolhê-la.
- **Um intervalo sempre válido:** permite olhar a qualquer momento. Está implementado e testado aqui. Na simulação, ele fez falsos achados em 1,4% dos testes, em vez dos 5% permitidos. Essa cautela é paga com intervalos mais largos e um teste mais longo. Escolha-o quando ninguém puder se comprometer com um número de olhadas.
- **Bonferroni sobre as olhadas:** ignora que as olhadas compartilham a maior parte dos dados, então desperdiça anunciantes.
- **Uma regra de parada bayesiana:** uma boa ferramenta quando há uma priori combinada. Ela não promete uma taxa de erro, que foi o que este negócio pediu.

## Consequências

- Vinte olhadas planejadas pedem 4,6% a mais de anunciantes que uma olhada.
- Os primeiros limites são muito rígidos: 5,78 erros-padrão na primeira de cinco olhadas.
- Depois de uma parada antecipada, a estimativa é, em média, alta demais. O intervalo continua válido.

## Quando mudar

Quando não der para planejar as olhadas, ou quando um teste precisar rodar sem fim. Nesse caso, use `always_valid`.
