**English** | [Português](../pt-BR/adr/0006-minimum-gain-and-ties.md)

# 0006: Beat a minimum gain, and give ties to the smaller discount

**Status:** accepted on 26 December 2026, supersedes a part of [0003](0003-full-price-by-default.md) | **Architect:** Sophie Pyxis

## Context

With enough advertisers, a gain of one cent is statistically significant. It does not pay for running a discount. And when two discounts are proven, the higher average may be luck.

## Decision

- A discount is **worth it** only when its whole interval is above `minimum_effect`.
- It is **not worth it** when its whole interval is below. Everything else is **still open**, and at the last look full price stays.
- Among several proven discounts the smallest wins, unless a larger one is proven better in a direct comparison.
- The error is divided by the number of discounts (Bonferroni).

## Options refused

- **Interval above zero:** launches gains that do not pay for themselves.
- **Estimate above the minimum, interval above zero:** easier to pass, but half of the discounts that are exactly at the minimum would pass the first condition.
- **Dunnett's test instead of Bonferroni:** slightly smaller samples, but more difficult to explain and to combine with several looks.

## Consequences

- The sample size is planned for the distance between target and minimum, not between target and zero.
- "Not proven" and "proven useless" are different answers, and the report shows both.

## When to change

When the number of discounts grows beyond four or five. Bonferroni then becomes expensive, and a design that drops weak arms during the test is better.
