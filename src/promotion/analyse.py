"""Choose a discount from a randomised experiment, on net revenue per advertiser."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Effect:
    discount: float
    difference: float
    low: float
    high: float


def sample_ratio_ok(frame: pd.DataFrame, limit: float = 0.001) -> bool:
    """Chi-square test for equal arms. A broken split makes every later number worthless."""
    from scipy.stats import chisquare

    return bool(chisquare(frame["discount"].value_counts()).pvalue > limit)


def effects(
    frame: pd.DataFrame, control: float = 0.0, confidence: float = 0.95, draws: int = 4000
) -> list[Effect]:
    """Difference to control per arm. Bonferroni keeps the error rate over all arms."""
    rng = np.random.default_rng(0)
    arms = {d: g["net_revenue"].to_numpy() for d, g in frame.groupby("discount")}
    base = arms.pop(control)
    tail = (1 - confidence) / 2 / len(arms)

    def means(values: np.ndarray) -> np.ndarray:
        # One draw at a time keeps memory flat for any sample size.
        size = len(values)
        return np.array([values[rng.integers(0, size, size)].mean() for _ in range(draws)])

    base_means = means(base)
    result = []
    for discount, values in sorted(arms.items()):
        low, high = np.quantile(means(values) - base_means, [tail, 1 - tail])
        result.append(Effect(discount, values.mean() - base.mean(), float(low), float(high)))
    return result


def recommend(results: list[Effect]) -> float:
    """The best arm that is surely above control. With no such arm, keep the full price."""
    proven = [e for e in results if e.low > 0]
    return max(proven, key=lambda e: e.difference).discount if proven else 0.0
