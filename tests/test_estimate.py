"""Check the estimators against SciPy, against theory and against the true market.

What it does: compares differences, errors and adjustments with independent answers.
Who calls it: pytest.
What it returns: nothing; a failed assertion stops the CI.

    compare() -> scipy.stats     adjust() -> theory of CUPED     World -> closed formulas
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# Arrays and reproducible chance.
import numpy as np

# pytest checks errors and approximate numbers.
import pytest

# An independent implementation of the same test.
from scipy.stats import ttest_ind

# The named refusal.
from promotion.errors import DataError

# The functions under test.
from promotion.estimate import adjust, compare, holm

# The world with a known truth.
from promotion.market import World, campaign

# One generator for the small random inputs.
RNG = np.random.default_rng(7)


# A wrong sign would launch the discount that loses most.
def test_a_positive_effect_is_good_for_the_discount() -> None:
    """The difference is treated minus control."""
    # The treated group earned one unit more.
    assert compare(np.array([2.0, 4.0]), np.array([1.0, 3.0])).difference == 1.0


# Our formula and SciPy must agree on groups of different size and spread.
def test_the_error_equals_scipy() -> None:
    """The unpooled error is the one of Welch's test."""
    # Two groups that differ in size and in spread.
    treated, control = RNG.exponential(3, 400), RNG.normal(2, 1, 900)
    # Our own estimate of the difference.
    effect = compare(treated, control)
    # The evidence of both must be equal.
    assert effect.difference / effect.error == pytest.approx(ttest_ind(treated, control, equal_var=False).statistic)


# One person has no spread.
def test_an_arm_with_one_advertiser_is_refused() -> None:
    """The error is a clear refusal and not "not a number"."""
    # The words say what is needed.
    with pytest.raises(DataError, match="at least two"):
        # One treated advertiser.
        compare(np.array([1.0]), np.array([1.0, 2.0]))


# The adjustment must remove noise and nothing else.
def test_the_past_removes_noise_and_keeps_the_effect() -> None:
    """With correlation r the variance falls by the square of r."""
    # The past of two groups of advertisers.
    past = RNG.normal(size=(2, 200_000))
    # The metric follows the past with correlation 0.8; the first group gets +1.
    value = 0.8 * past + 0.6 * RNG.normal(size=(2, 200_000)) + np.array([[1.0], [0.0]])
    # Adjust both groups together.
    treated, control = adjust([(value[0], past[0]), (value[1], past[1])])
    # The effect is still there.
    assert compare(treated, control).difference == pytest.approx(1.0, abs=0.01)
    # 1 minus 0.64 is left.
    assert treated.var() == pytest.approx(0.36, abs=0.01)


# New advertisers have no past.
def test_a_past_without_variation_changes_nothing() -> None:
    """The adjustment must not divide by zero."""
    # Values with an empty past.
    value = np.array([1.0, 2.0, 5.0])
    # The same values come back.
    assert adjust([(value, np.zeros(3))])[0].tolist() == [1.0, 2.0, 5.0]


# Twenty segments give twenty chances to be fooled.
def test_holm_is_stricter_than_one_test_at_a_time() -> None:
    """A finding of 0.03 does not survive among four."""
    # 0.001 passes 0.05/4; 0.02 fails 0.05/3, so everything after it fails too.
    assert holm([0.03, 0.001, 0.02, 0.04]) == [False, True, False, False]
    # All of these pass their own step.
    assert holm([0.012, 0.016, 0.024, 0.04]) == [True, True, True, True]


# The truth is computed in closed form, so it needs a check of its own.
@pytest.mark.parametrize("discount", [0.0, 0.1, 0.2, 0.3])
def test_the_exact_truth_equals_the_simulated_market(discount: float) -> None:
    """Means, spread and correlation agree with a large sample."""
    # The premises that are being checked.
    world = World()
    # A sample far larger than any test.
    people = world.sample(discount, 400_000, np.random.default_rng(int(discount * 10)))
    # The sum of the parts, on top of two windows at full price.
    expected = 2 * world.rate * world.price * (1 - world.cost) + world.parts(discount).total
    # Four standard errors of this sample are 0.3.
    assert people.value.mean() == pytest.approx(expected, abs=0.3)
    # Net revenue in the window.
    assert people.revenue.mean() == pytest.approx(world.rate * world.price + world.revenue_effect(discount), abs=0.3)
    # Exact spread and correlation.
    deviation, correlation = world.spread_of_value(discount)
    # Heavy tails make the spread itself noisy.
    assert people.value.std() == pytest.approx(deviation, rel=0.02)
    # The number that decides how much CUPED helps.
    assert np.corrcoef(people.value, people.before)[0, 1] == pytest.approx(correlation, abs=0.01)


# The reason for ADR-0001.
def test_the_campaign_overstates_the_discount() -> None:
    """Keen customers got the offer, so the comparison measures keenness."""
    # The old campaign with 20% off.
    effect = compare(*campaign(World(), 40_000, 0.2, np.random.default_rng(3)))
    # Even the lowest believable value is many times the truth.
    assert effect.interval(1.96)[0] > 3 * World().revenue_effect(0.2)
