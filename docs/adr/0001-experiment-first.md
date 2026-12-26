# 0001: Decide from an experiment, not from campaign data

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Past offers went to advertisers who were already likely to buy.

## Decision

Assign discounts at random and compare each arm with full price. Use old data only to plan the test.

## Options refused

- Before and after: confuses the offer with the season.
- Propensity models: depend on having measured every reason for the offer. Use them when a test is impossible.

## Consequences

- A clear answer.
- Some advertisers pay a different price for a while. Check the law and the communication first.

## Sources

- Kohavi, R., Tang, D. and Xu, Y. (2020). *Trustworthy online controlled experiments*. Cambridge University Press. [Link](https://doi.org/10.1017/9781108653985)
- Rosenbaum, P. R. and Rubin, D. B. (1983). The central role of the propensity score in observational studies for causal effects. *Biometrika*, 70(1). [Link](https://doi.org/10.1093/biomet/70.1.41)
