"""Test the methods by experiment, and the stored results against theory.

What it does: runs small versions of the studies and checks the large ones in docs/results.json.
Who calls it: pytest.
What it returns: nothing; a failed assertion stops the CI.

    small study -> plausible?     docs/results.json -> within four simulation errors of theory?

Four errors: a correct program fails such a check about once in 16,000 times.
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# The stored results.
import json

# Paths work the same on all systems.
from pathlib import Path

# pytest compares approximate numbers.
import pytest

# The studies and the world.
from promotion import validation

# The built-in study.
from promotion.demo import experiment, observed

# The world with a known truth.
from promotion.market import World

# The plan reader.
from promotion.plan import load

# Exact error rates.
from promotion.sequential import false_alarm

# The repository is the folder above tests/.
ROOT = Path(__file__).resolve().parents[1]
# The numbers that the documents show.
STORED = json.loads((ROOT / "docs" / "results.json").read_text(encoding="utf-8"))
# The validation part, used by most tests here.
CHECKS = STORED["validation"]


# A stored rate against the value that theory promises.
def _near(stored: list[float], expected: float, slack: float = 0.0) -> bool:
    """Say whether a rate is within four simulation errors of its target."""
    # Slack covers skewed data, where theory itself is an approximation.
    return abs(stored[0] - expected) < 4 * stored[1] + slack


# The most important table of the repository.
def test_peeking_costs_what_theory_says_and_the_plan_repairs_it() -> None:
    """Simulated error rates agree with the exact integration."""
    # Error rates of the four habits.
    looking = CHECKS["looking"]
    # Skewed margins shift the rates by less than one point.
    assert _near(looking["one look"], 0.05, 0.01)
    # Five careless looks.
    assert _near(looking["five looks"], false_alarm(5), 0.01)
    # Twenty careless looks.
    assert _near(looking["twenty looks"], false_alarm(20), 0.01)
    # Twenty planned looks keep the promise.
    assert _near(looking["alpha spending"], 0.05, 0.01)
    # The always-valid rule may only be more careful.
    assert looking["always valid"][0] < 0.05


# An interval that promises 95% must deliver it.
def test_intervals_contain_the_truth_and_a_late_covariate_breaks_them() -> None:
    """Coverage is right with a covariate from before, and lost with one from after."""
    # Coverage and averages.
    intervals = CHECKS["intervals"]
    # Without the past.
    assert _near(intervals["coverage plain"], 0.95, 0.005)
    # With the past.
    assert _near(intervals["coverage adjusted"], 0.95, 0.005)
    # The correct method has no bias.
    assert intervals["mean adjusted"] == pytest.approx(intervals["truth"], abs=0.05)
    # The late covariate turns a gain into a loss.
    assert intervals["mean late"] < 0 < intervals["truth"]
    # Theory: the squared correlation, about 0.46 between the two arms.
    assert intervals["variance removed"] == pytest.approx(0.46, abs=0.04)


# The unit of chance must be the unit of analysis.
def test_weekly_rows_create_false_findings() -> None:
    """Counting weeks as people multiplies the error."""
    # Both ways of counting.
    unit = CHECKS["unit"]
    # The correct way.
    assert _near(unit["one row per advertiser"], 0.05, 0.01)
    # The wrong way has at least twice the error.
    assert unit["weekly rows"][0] > 0.10


# Segments are where wishful thinking lives.
def test_segments_need_a_correction() -> None:
    """Twenty honest tests find something in 64% of the cases; Holm brings it back to 5%."""
    # Both ways of reading.
    segments = CHECKS["segments"]
    # The formula for twenty independent chances.
    assert _near(segments["each on its own"], 1 - 0.95**20, 0.03)
    # With the correction.
    assert _near(segments["Holm correction"], 0.05, 0.01)


# The complete machine, not only its parts.
def test_the_whole_rule_keeps_its_promises() -> None:
    """Error at most 5%, power at least 80%, and never a discount that loses margin."""
    # Both worlds: with effects and without.
    for name in ("rule", "null"):
        # Joint error over all discounts and looks.
        assert CHECKS[name]["any interval wrong"][0] < 0.05 + 4 * CHECKS[name]["any interval wrong"][1]
        # A fair split is almost never refused.
        assert CHECKS[name]["refused by mistake"][0] < 0.02
    # The discounts that lose margin.
    assert CHECKS["rule"]["rule picks 20%"][0] == CHECKS["rule"]["rule picks 30%"][0] == 0
    # The sales chart picks one of them almost always.
    assert CHECKS["rule"]["revenue picks 20%"][0] + CHECKS["rule"]["revenue picks 30%"][0] > 0.95
    # The promise of the sample size.
    assert _near(CHECKS["power"]["at target"], 0.80, 0.01)


# The studies must run here too, not only once on the computer of the author.
def test_a_small_version_of_each_study_runs() -> None:
    """Fresh small studies show the same picture as the stored ones."""
    # The premises of the market.
    world = World()
    # One thousand A/A tests with twenty looks.
    looking = validation.looking(world, 1_000, 1_000, 1)
    # Careless looks are several times worse than planned ones.
    assert looking["twenty looks"].value > 2.5 * looking["alpha spending"].value
    # Coverage from 300 experiments.
    intervals = validation.intervals(world, 300, 1_000, 2)
    # The two shares to compare.
    late, right = intervals["coverage late"], intervals["coverage adjusted"]
    # The dictionary also holds plain numbers, so the type is checked first.
    assert isinstance(late, validation.Rate) and isinstance(right, validation.Rate)
    # The late covariate misses the truth far more often.
    assert late.value < right.value
    # Weeks against people.
    unit = validation.wrong_unit(world, 400, 300, 3)
    # The wrong unit finds more that does not exist.
    assert unit["weekly rows"].value > unit["one row per advertiser"].value
    # Segments with and without correction.
    segments = validation.segments(world, 200, 200, 4)
    # The correction must help.
    assert segments["each on its own"].value > 3 * segments["Holm correction"].value
    # The plan of the repository.
    plan = load(ROOT / "plan.toml")
    # Twenty complete experiments at the target.
    assert validation.power_at_target(world, plan, 20, 5).value > 0.4
    # Ten complete experiments in the real world.
    assert validation.whole_rule(world, plan, 10, 6)["rule picks 30%"].value == 0


# A reader who repeats the run must find the same numbers.
def test_the_stored_experiment_can_be_repeated() -> None:
    """The experiment of the story comes out the same."""
    # The plan of the repository.
    plan = load(ROOT / "plan.toml")
    # The rules in the results are the rules in the file.
    assert STORED["plan"]["fingerprint"] == plan.fingerprint
    # The same seed gives the same people.
    fresh = observed(plan, World())
    # The instruction is identical.
    assert fresh["experiment"]["action"] == STORED["experiment"]["action"]
    # The estimates agree on every system.
    for arm, numbers in STORED["experiment"]["arms"].items():
        # Rounding may differ in the last digit between processors.
        assert fresh["experiment"]["arms"][arm]["effect"] == pytest.approx(numbers["effect"], abs=0.002)
    # Every advertiser of the plan took part.
    assert len(experiment(plan, World())[0].arm) == plan.total
