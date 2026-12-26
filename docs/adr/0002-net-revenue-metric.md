**English** | [Português](../pt-BR/adr/0002-net-revenue-metric.md)

# 0002: Measure net revenue per advertiser

**Status:** superseded by [0004](0004-margin-over-28-days.md) on 26 December 2026 | **Architect:** Sophie Pyxis

## Context

A discount nearly always raises conversion, so conversion always says yes.

## Decision

Use revenue after discount, divided by everyone in the arm, buyers or not.

## Options refused

- Conversion rate: ignores price.
- Revenue per buyer: ignores who did not buy.

## Consequences

- One number the business can act on.
- Margin and repeat purchases are not included.

## Why it was replaced

The last line was the problem. Net revenue corrected one mistake and kept another: it ignores the cost of serving an order. A test on the first version showed that it recommended a discount that loses margin. Dividing by everyone in the arm was right, and stays.
