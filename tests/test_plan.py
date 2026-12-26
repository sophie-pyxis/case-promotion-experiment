"""Check the rules that are fixed before the test starts.

What it does: compares sizes with textbook formulas and feeds impossible plans.
Who calls it: pytest.
What it returns: nothing; a failed assertion stops the CI.

    plan.toml -> load() -> size, limits, days     bad plan -> PlanError
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# replace makes a changed copy of a frozen plan.
from dataclasses import replace

# Paths work the same on all systems.
from pathlib import Path

# The broken values have many types.
from typing import Any

# pytest checks errors and approximate numbers.
import pytest

# Normal limits for the textbook formula.
from scipy.stats import norm

# The assignment that uses the plan.
from promotion.assignment import assign

# The named refusal.
from promotion.errors import PlanError

# The world that history came from.
from promotion.market import World

# The module under test.
from promotion.plan import load

# The plan of the repository.
PLAN = load(Path(__file__).resolve().parents[1] / "plan.toml")


# With one discount and one look our size must equal the textbook.
def test_size_equals_the_textbook_formula() -> None:
    """The general method contains the simple case."""
    # One comparison, one look, no help from the past, threshold at zero.
    simple = replace(PLAN, arms=(0.0, 0.1), looks=1, correlation=0.0, minimum_effect=0.0)
    # Sum of the two normal limits: error and power.
    sum_of_limits = norm.isf(0.025) + norm.isf(0.2)
    # Two groups, common variance.
    expected = 2 * (sum_of_limits * PLAN.deviation / PLAN.target_effect) ** 2
    # One person of difference comes from rounding up.
    assert simple.per_arm == pytest.approx(expected, abs=1.01)


# Size and detectable effect are the same formula, read in two directions.
def test_detectable_effect_is_the_inverse_of_the_size() -> None:
    """The planned size can just prove the target."""
    # The planned size must lead back to the target.
    assert PLAN.detectable(PLAN.per_arm) == pytest.approx(PLAN.target_effect, abs=1e-3)
    # Fewer people can prove only larger effects.
    assert PLAN.detectable(PLAN.per_arm // 2) > PLAN.target_effect


# Each comfort has a price in advertisers.
def test_more_looks_and_more_arms_need_more_people() -> None:
    """The plan charges for looks and for discounts."""
    # One look is the cheapest.
    assert replace(PLAN, looks=1).per_arm < PLAN.per_arm < replace(PLAN, looks=20).per_arm
    # Fewer discounts share the error among fewer comparisons.
    assert replace(PLAN, arms=(0.0, 0.1)).per_arm < PLAN.per_arm


# The premises of the plan must come from history, not from hope.
def test_the_plan_matches_history() -> None:
    """Spread and correlation in plan.toml agree with the market before the test."""
    # Exact values for full price, the only price in history.
    deviation, correlation = World().spread_of_value(0.0)
    # Two per cent is closer than any real history could be.
    assert PLAN.deviation == pytest.approx(deviation, rel=0.02)
    # A plan should not hope for a stronger link than history shows.
    assert correlation - 0.03 < PLAN.correlation <= correlation


# Whole weeks, plus the wait for the last advertiser.
def test_the_calendar_counts_whole_weeks_and_the_wait() -> None:
    """69,424 people at 1,500 a day need 47 days, so 7 weeks, plus 28 days."""
    # 49 + 28 days.
    assert PLAN.days == 77


# Every impossible plan must be refused with its reason.
# One changed field per case, and the words that the refusal must contain.
IMPOSSIBLE: list[tuple[dict[str, Any], str]] = [
    # There is nothing to compare with.
    ({"arms": (0.1, 0.2)}, "control"),
    # The same discount twice.
    ({"arms": (0.0, 0.1, 0.1)}, "differ"),
    # The shop would pay the customer.
    ({"arms": (0.0, 1.2)}, "between 0 and 1"),
    # The sample would be infinite.
    ({"target_effect": 0.25}, "larger than minimum"),
    # No reading, no answer.
    ({"looks": 0}, "looks"),
    # Error above one has no meaning.
    ({"alpha": 1.5}, "alpha"),
    # No noise is not realistic.
    ({"deviation": 0.0}, "deviation"),
    # A perfect link would need no test.
    ({"correlation": 1.0}, "correlation"),
    # Nobody enters the test.
    ({"daily_traffic": 0}, "traffic"),
    # Time does not run backwards.
    ({"follow_up_days": -1}, "follow_up"),
]


# Each case is a test of its own, so one failure does not hide the next.
@pytest.mark.parametrize(("change", "words"), IMPOSSIBLE)
def test_an_impossible_plan_is_refused(change: dict[str, Any], words: str) -> None:
    """The refusal says which rule is broken."""
    # The words help the author to repair the plan.
    with pytest.raises(PlanError, match=words):
        # The check runs when the copy is made.
        replace(PLAN, **change)


# The fingerprint is the proof that the rules did not move.
def test_the_fingerprint_shows_a_late_edit(tmp_path: Path) -> None:
    """One changed number changes the fingerprint; Windows line ends do not."""
    # The original text.
    text = (Path(__file__).resolve().parents[1] / "plan.toml").read_text(encoding="utf-8")
    # A copy for the edits.
    copy = tmp_path / "plan.toml"
    # A tempting edit in the last week.
    copy.write_text(text.replace("minimum_effect = 0.25", "minimum_effect = 0.00"), encoding="utf-8")
    # The report would show another fingerprint.
    assert load(copy).fingerprint != PLAN.fingerprint
    # The same plan saved by a Windows editor.
    copy.write_bytes(text.replace("\n", "\r\n").encode())
    # The content is equal, so the fingerprint is too.
    assert load(copy).fingerprint == PLAN.fingerprint


# A typing mistake in the file must not look like a crash.
@pytest.mark.parametrize("text", ["alpha = ", "alpha = 0.05", "arms = [0.0, 0.1]\nalfa = 1"])
def test_a_broken_file_gets_a_named_error(text: str, tmp_path: Path) -> None:
    """Broken syntax, missing fields and unknown fields are refused by name."""
    # One broken file per case.
    path = tmp_path / "plan.toml"
    # The encoding is fixed, as in the repository.
    path.write_text(text, encoding="utf-8")
    # The name of the file is part of the message.
    with pytest.raises(PlanError, match=r"plan\.toml is not a valid plan"):
        # Reading is enough to find the fault.
        load(path)


# The unit of chance is the advertiser, for the whole test.
def test_an_advertiser_always_gets_the_same_arm() -> None:
    """The assignment is stable, fair and new for each test."""
    # Many names, as the shop would send them.
    names = [f"a{number}" for number in range(8_000)]
    # The first answer.
    arms = [assign(name, PLAN) for name in names]
    # A second visit must not change the price.
    assert arms == [assign(name, PLAN) for name in names]
    # 2,000 expected per arm; 5 standard deviations are 194.
    assert all(abs(arms.count(arm) - 2_000) < 194 for arm in PLAN.arms)
    # A new salt draws again: one in four stays by chance.
    other = [assign(name, replace(PLAN, salt="next test")) for name in names]
    # Without a new draw, last month's discount group would get the next discount as well.
    assert sum(a == b for a, b in zip(arms, other, strict=True)) / 8_000 == pytest.approx(0.25, abs=0.03)
