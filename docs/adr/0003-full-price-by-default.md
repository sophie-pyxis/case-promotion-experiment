# 0003: With no proof, keep full price

**Status:** accepted | **Architect:** Sophie Pyxis

## Context

Teams tend to launch the arm with the highest average, even when it is noise.

## Decision

Recommend a discount only when its whole interval is above zero, with Bonferroni for three comparisons. Refuse to read a test with unbalanced arms.

## Options refused

- Highest average wins: chooses noise.

## Consequences

- Fewer false wins.
- Small real effects need a larger sample.

## Sources

- Efron, B. (1979). Bootstrap methods: another look at the jackknife. *The Annals of Statistics*, 7(1). [Link](https://doi.org/10.1214/aos/1176344552)
- Fabijan, A. et al. (2019). Diagnosing sample ratio mismatch in online controlled experiments. *KDD 2019*. [Link](https://doi.org/10.1145/3292500.3330722)
