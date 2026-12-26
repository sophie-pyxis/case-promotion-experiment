**English** | [Português](../pt-BR/adr/0003-full-price-by-default.md)

# 0003: With no proof, keep full price

**Status:** superseded by [0005](0005-planned-looks.md) and [0006](0006-minimum-gain-and-ties.md) on 26 December 2026 | **Architect:** Sophie Pyxis

## Context

Teams tend to launch the arm with the highest average, even when it is noise.

## Decision

Recommend a discount only when its whole interval is above zero, with Bonferroni for three comparisons. Refuse to read a test with unbalanced arms.

## Options refused

- Highest average wins: chooses noise.

## Consequences

- Fewer false wins.
- Small real effects need a larger sample.

## Why it was replaced

The principle stays: the burden of proof is on the discount. Three details were not enough. The interval was right for one look only. Zero is not the point where a discount starts to pay. Between two proven discounts, the higher average still won, so the answer changed with the seed.
