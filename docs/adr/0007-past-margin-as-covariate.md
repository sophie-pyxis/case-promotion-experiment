**English** | [Português](../pt-BR/adr/0007-past-margin-as-covariate.md)

# 0007: Use past margin to remove noise, closed before entry

**Status:** accepted on 26 December 2026 | **Architect:** Sophie Pyxis

## Context

Advertisers differ far more from each other than any discount can change them. Most of that difference was there before the test.

## Decision

Adjust the metric with margin of the 56 days before entry (CUPED: Deng, Xu, Kohavi and Walker, 2013). One slope serves all arms. The file must say on which day the past was closed, and rows closed on or after the day of entry are refused.

## Options refused

- **No adjustment:** needs 30,054 advertisers per arm instead of 17,356.
- **A covariate from the time of the offer:** has a stronger link with the metric, and that is the trap. The offer changes it, so the adjustment removes the effect. In the simulation a gain of +1.70 became −4.19, with a narrow interval.
- **A machine learning model as covariate:** can remove more noise. It needs training, versioning and an explanation. One number from the past already does most of the work.

## Consequences

- 42% fewer advertisers for the same power.
- New advertisers have no past. They stay in the test with a past of zero, and help less.

## When to change

When the correlation in history falls below about 0.3. The saving is then under 10% and does not justify the extra column.
