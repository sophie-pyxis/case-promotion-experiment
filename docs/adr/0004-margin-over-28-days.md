**English** | [Português](../pt-BR/adr/0004-margin-over-28-days.md)

# 0004: Measure margin per advertiser over 28 days

**Status:** accepted on 26 December 2026, supersedes [0002](0002-net-revenue-metric.md) | **Architect:** Sophie Pyxis

## Context

Three costs of a discount are invisible on a sales chart:

1. **The cost of serving.** It does not fall with the price, so the whole discount comes out of margin.
2. **Cannibalisation.** Orders that would have come at full price get the discount too.
3. **Pull-forward.** Some orders are only moved from next week to this week.

## Decision

The metric is margin per advertiser: 14 days with the offer plus 14 days after it. Everyone who was assigned counts, buyer or not.

## Options refused

- **Net revenue:** in this market it approves all three discounts, and two of them lose margin.
- **Margin during the offer only:** approves 20% off, because the borrowed orders are not missing yet.
- **Lifetime value:** needs a model of the future. A model inside the metric makes the test depend on its assumptions.

## Consequences

- The test takes 14 days longer.
- Finance becomes part of the design, because only finance knows the cost of an order.
- The size of cannibalisation can be read from the control arm: its orders times the discount. Pull-forward is the difference between arms in the second period.

## When to change

When orders are still missing after day 28. Compare weeks three and four between arms: if the gap is not closing, the window is too short.
