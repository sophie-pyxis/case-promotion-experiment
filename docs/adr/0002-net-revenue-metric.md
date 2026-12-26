# 0002: Measure net revenue per advertiser

**Status:** accepted | **Architect:** Sophie Pyxis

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

## Sources

- Kohavi, R., Tang, D. and Xu, Y. (2020). *Trustworthy online controlled experiments*. Cambridge University Press. [Link](https://doi.org/10.1017/9781108653985)
