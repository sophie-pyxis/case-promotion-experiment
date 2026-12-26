**English** | [Português](../pt-BR/adr/0005-planned-looks.md)

# 0005: Plan the looks and spend the error

**Status:** accepted on 26 December 2026, supersedes a part of [0003](0003-full-price-by-default.md) | **Architect:** Sophie Pyxis

## Context

A dashboard shows the result every day, and somebody stops the test on the first good day. The usual limit of 1.96 standard errors is right for one look. With twenty looks the exact risk of a false finding is 24.8%, not 5%.

## Decision

Write the number of looks in `plan.toml`. At each look use a limit from an alpha-spending function of the O'Brien-Fleming type (Lan and DeMets, 1983). The limits come from numerical integration in `sequential.py`. The intervals in the report use the same limits, so they hold for all looks together.

## Options refused

- **One look at the end:** cheapest and honest, but nobody can stop a harmful discount early. Set `looks = 1` to choose it.
- **An always-valid interval:** allows a look at any moment. It is implemented and tested here. In the simulation it made false findings in 1.4% of the tests instead of the allowed 5%. That caution is paid for with wider intervals and a longer test. Choose it when nobody can commit to a number of looks.
- **Bonferroni over the looks:** ignores that the looks share most of their data, so it wastes advertisers.
- **A Bayesian stopping rule:** a good tool with an agreed prior. It does not promise an error rate, which is what this business asked for.

## Consequences

- Twenty planned looks need 4.6% more advertisers than one look.
- Early limits are very strict: 5.78 standard errors at the first of five looks.
- After an early stop, the estimate is too high on average. The interval stays valid.

## When to change

When looks cannot be planned, or when a test must run without an end. Then use `always_valid`.
