**English** | [Português](../pt-BR/adr/0001-experiment-first.md)

# 0001: Decide from an experiment, not from campaign data

**Status:** accepted, reviewed on 26 December 2026 | **Architect:** Sophie Pyxis

## Context

Past offers went to advertisers who were already likely to buy. In the simulated campaign, that habit makes 20% off look nearly seven times better than it is, even on revenue.

## Decision

Assign discounts at random and compare each arm with full price. The unit of chance is the advertiser, and a hash of the advertiser's name gives the arm. Use old data only to plan the test.

## Options refused

- **Before and after:** confuses the offer with the season.
- **Propensity models:** depend on having measured every reason for the offer. Use them when a test is impossible.
- **Chance per visit:** the same person would see two prices, and the visits of one person are not independent evidence.

## Consequences

- A clear answer, with a known risk of error.
- Some advertisers pay a different price for a while. Check the law and the communication first.

## When to change

When advertisers start to influence each other, for example because they bid for the same buyers. Chance must then be applied to markets, not to advertisers.
