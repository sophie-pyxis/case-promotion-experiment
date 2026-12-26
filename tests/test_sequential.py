"""Compare the limits and the error rates with published tables.

What it does: checks the numerical integration against numbers from the literature.
Who calls it: pytest.
What it returns: nothing; a failed assertion stops the CI.

    sequential.py -> limits, false_alarm -> published values (see docs/references.md)
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# Square root for the simple check of power.
import math

# Sums over the looks.
import numpy as np

# pytest checks errors and approximate numbers.
import pytest

# Normal limits for the case of one look.
from scipy.stats import norm

# The functions under test.
from promotion.sequential import always_valid, crossing, drift_for, false_alarm, limits, spent

# Five equal looks, the plan of this repository.
FIVE = (0.2, 0.4, 0.6, 0.8, 1.0)


# Number of looks, and the published error of testing at the 5% level each time.
PUBLISHED = [(1, 0.05), (2, 0.083), (3, 0.107), (5, 0.142), (10, 0.193), (20, 0.248)]


# The danger of peeking has been in print since 1969.
@pytest.mark.parametrize(("looks", "published"), PUBLISHED)
def test_peeking_error_equals_the_published_table(looks: int, published: float) -> None:
    """Armitage, McPherson and Rowe (1969): repeated tests at the 5% level."""
    # The table has three decimals.
    assert false_alarm(looks) == pytest.approx(published, abs=0.0006)


# The limits of this method are standard output of statistical packages.
def test_limits_equal_the_published_values() -> None:
    """O'Brien-Fleming type spending, five looks, 5% on two sides."""
    # Four decimals, as commonly printed.
    assert limits(FIVE, 0.05) == pytest.approx([4.8769, 3.3569, 2.6803, 2.2898, 2.0310], abs=2e-4)


# The promise of the method, for equal and for uneven looks.
@pytest.mark.parametrize("fractions", [(1.0,), FIVE, (0.1, 0.15, 0.7, 1.0), tuple(k / 30 for k in range(1, 31))])
def test_the_total_error_is_exactly_alpha(fractions: tuple[float, ...]) -> None:
    """All looks together use up the error once."""
    # Any level must work, not only 5%.
    for alpha in (0.05, 0.05 / 3):
        # Probability of a crossing at any look, on any side.
        total = sum(map(np.sum, crossing(limits(fractions, alpha), fractions)))
        # The integral is precise to six decimals.
        assert total == pytest.approx(alpha, abs=1e-6)


# With one look the method must be the ordinary test.
def test_one_look_is_the_ordinary_test() -> None:
    """The special case has the well-known answer."""
    # 1.96 for 5% on two sides.
    assert limits([1.0], 0.05) == pytest.approx([norm.isf(0.025)])
    # The sum of the limits for error and power.
    assert drift_for(0.8, limits([1.0], 0.05), [1.0]) == pytest.approx(norm.isf(0.025) + norm.isf(0.2), abs=1e-4)


# Error that is spent cannot be taken back.
def test_spending_grows_to_alpha() -> None:
    """Almost nothing is spent early, and everything at the end."""
    # Values at the five looks.
    path = [spent(fraction, 0.05) for fraction in FIVE]
    # The order must be the order of time.
    assert path == sorted(path)
    # The first look may use less than one in a hundred thousand.
    assert path[0] < 1e-5
    # The end uses the whole budget.
    assert path[-1] == pytest.approx(0.05)


# A look without new people has no information.
@pytest.mark.parametrize("fractions", [[], [0.5, 0.5], [0.6, 0.4], [0.5, 1.2]])
def test_impossible_looks_are_refused(fractions: list[float]) -> None:
    """Looks must move forward and end at the planned size."""
    # The words say what a valid list looks like.
    with pytest.raises(ValueError, match="looks must grow"):
        # The check runs before any integral.
        limits(fractions, 0.05)


# Freedom to look at any time is paid with width.
def test_the_always_valid_interval_is_wider_than_the_planned_one() -> None:
    """The comparison behind the choice in ADR-0005."""
    # Half-width at the end, in standard errors, tuned for an effect of four errors.
    free = always_valid(0.25, 0.05, 1.0) / 0.25
    # The planned rule needs 2.03 at its last look.
    assert limits(FIVE, 0.05)[-1] < free
    # The formula, written out for this case: ratio = 16.
    assert free == pytest.approx(math.sqrt(17 / 16 * (math.log(17) + 2 * math.log(20))))
