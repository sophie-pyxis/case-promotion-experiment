"""Measure the difference between two arms, and how wrong it may be.

What it does: removes noise with the past of each advertiser, then compares averages.
Who calls it: decide.py for the verdict, validation.py to test it against the truth.
What it returns: an `Effect` with its standard error; intervals are made by the caller's limit.

    value, before -> adjust() -> value with less noise -> compare() -> Effect(difference, error)
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# Square root for the standard error.
import math

# Sequence accepts any ordered list of probabilities.
from collections.abc import Sequence

# NamedTuple keeps the result light.
from typing import NamedTuple

# Averages and variances.
import numpy as np

# A named refusal instead of a silent "not a number".
from promotion.errors import DataError

# The type of numeric columns.
from promotion.market import Floats


# The estimate never travels without its error.
class Effect(NamedTuple):
    """A difference in averages: treated minus control, so positive is good for the discount."""

    # Best estimate, in money per advertiser.
    difference: float
    # Standard error of that estimate.
    error: float

    # Width depends on the plan, so the critical value comes from outside.
    def interval(self, critical: float) -> tuple[float, float]:
        """Return the lowest and highest effect that the data still allows."""
        # The same distance on both sides.
        return self.difference - critical * self.error, self.difference + critical * self.error


# Variances may differ, because a discount changes the spread as well as the mean.
def compare(treated: Floats, control: Floats) -> Effect:
    """Return the difference in means with its unpooled (Welch) error."""
    # With one row there is no spread to measure.
    if min(len(treated), len(control)) < 2:
        # Refuse instead of returning "not a number".
        raise DataError("each arm needs at least two advertisers")
    # ddof=1 corrects for estimating the mean from the same rows.
    variance = treated.var(ddof=1) / len(treated) + control.var(ddof=1) / len(control)
    # Treated minus control everywhere in this project.
    return Effect(float(treated.mean() - control.mean()), math.sqrt(variance))


# CUPED: controlled experiments using pre-experiment data.
def adjust(groups: list[tuple[Floats, Floats]]) -> list[Floats]:
    """Remove from each value the part that the past already explained.

    Safe only when `before` was closed before the offer: then its average is the same in all
    arms, except for chance, and taking it away cannot move the effect.
    """
    # Spread of the past inside the arms, never between them.
    spread = sum(float(np.sum((before - before.mean()) ** 2)) for _, before in groups)
    # A past without variation explains nothing.
    if spread == 0:
        # Give the values back untouched.
        return [value for value, _ in groups]
    # How value and past move together inside the arms.
    shared = sum(float(np.sum((value - value.mean()) * (before - before.mean()))) for value, before in groups)
    # One slope for all arms, so no arm gets its own advantage.
    slope = shared / spread
    # The common average keeps the adjusted values on the old scale.
    centre = float(np.mean(np.concatenate([before for _, before in groups])))
    # Advertisers with a rich past are lowered, the others are raised.
    return [value - slope * (before - centre) for value, before in groups]


# Many segments mean many chances to find a winner that does not exist.
def holm(probabilities: Sequence[float], alpha: float = 0.05) -> list[bool]:
    """Say which findings survive when all segments are judged together."""
    # The strongest finding is judged first.
    order = sorted(range(len(probabilities)), key=lambda index: probabilities[index])
    # Nothing is proven at the start.
    proven = [False] * len(probabilities)
    # Walk from the strongest to the weakest.
    for rank, index in enumerate(order):
        # The limit relaxes as fewer candidates remain.
        if probabilities[index] > alpha / (len(probabilities) - rank):
            # The first failure stops the walk, or weak findings would slip in.
            break
        # This one survived.
        proven[index] = True
    # Same order as the input.
    return proven
