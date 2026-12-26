"""Check the methods against a world where the right answer is known.

What it does: repeats an experiment thousands of times and counts how often each method is wrong.
Who calls it: demo.py, which stores the counts; the tests use smaller runs of the same functions.
What it returns: `Rate` values, each with its own simulation error.

    World (truth) -> many experiments -> method -> wrong or right? -> Rate(value, error, runs)

A rate from simulation is itself an estimate, so no rate is ever shown without its error.
"""

# Lets annotations name types that are defined later in the file.
from __future__ import annotations

# Square root for the simulation error.
import math

# A counter of the discounts that were chosen.
from collections import Counter

# Skips one named error and nothing else.
from contextlib import suppress

# NamedTuple keeps the results light.
from typing import NamedTuple

# Fast arrays and reproducible chance.
import numpy as np

# Normal limits and tail areas.
from scipy.stats import norm

# The checked rows that the real rule reads.
from promotion.data import Observations

# The rule under test, exactly as a user runs it.
from promotion.decide import run

# A healthy test can be refused by bad luck; that is counted, not hidden.
from promotion.errors import BalanceError

# The estimators under test.
from promotion.estimate import adjust, compare, holm

# The world with a known truth.
from promotion.market import Floats, World

# The plan under test.
from promotion.plan import Plan

# The limits under test.
from promotion.sequential import always_valid, limits

# The usual limit for one look at 95%.
ONE_LOOK = float(norm.isf(0.025))


# A share without its error invites wrong conclusions.
class Rate(NamedTuple):
    """How often something happened in the simulation."""

    # Share of the runs.
    value: float
    # Standard error caused by the limited number of runs.
    error: float
    # Number of runs.
    runs: int


# Every study counts yes and no, so one function turns counts into rates.
def rate(hits: int, runs: int) -> Rate:
    """Return the share of hits with its simulation error."""
    # Share of the runs in which it happened.
    share = hits / runs
    # The binomial formula for the error of a share.
    return Rate(share, math.sqrt(share * (1 - share) / runs), runs)


# An A/A test gives both groups the same price, so every "win" is false.
def evidence_paths(world: World, runs: int, per_arm: int, looks: int, seed: int) -> tuple[Floats, Floats]:
    """Return z values and standard errors of A/A tests at equally spaced looks."""
    # A fixed seed makes the study repeatable.
    rng = np.random.default_rng(seed)
    # Advertisers per arm at each look.
    counts = (np.arange(1, looks + 1) * per_arm) // looks
    # Mean and variance of each group at each look.
    halves: list[tuple[Floats, Floats]] = []
    # Two groups with the same full price.
    for _ in range(2):
        # One row per run, one column per advertiser in order of entry.
        value = world.sample(0.0, (runs, per_arm), rng).value
        # Running totals give every look at once.
        total = np.cumsum(value, axis=1)[:, counts - 1]
        # Running totals of the squares give the variance.
        square = np.cumsum(value**2, axis=1)[:, counts - 1]
        # Mean up to each look.
        mean = total / counts
        # Variance up to each look, corrected for the estimated mean.
        halves.append((mean, (square / counts - mean**2) * counts / (counts - 1)))
    # Two arms add their noise.
    error = np.sqrt((halves[0][1] + halves[1][1]) / counts)
    # Evidence is the difference in units of its error.
    return (halves[0][0] - halves[1][0]) / error, error


# The study behind the headline: what does looking cost?
def looking(world: World, runs: int, per_arm: int, seed: int) -> dict[str, Rate]:
    """Compare four habits on the same A/A tests with twenty looks."""
    # Twenty looks: a month of working days.
    looks = 20
    # The same paths serve every method, so differences come from the method.
    evidence, error = evidence_paths(world, runs, per_arm, looks, seed)
    # Shares of the sample at the looks.
    fractions = [(k + 1) / looks for k in range(looks)]
    # The limits that spend the error slowly.
    planned = np.array(limits(fractions, 0.05))
    # An expected effect of four final errors is where the always-valid interval is tightest.
    expected = 4 * float(error[:, -1].mean())
    # The always-valid limit of each run and look, in units of the error.
    always = np.vectorize(lambda e: always_valid(e, 0.05, expected) / e)(error)
    # Size of the evidence, because a false loss counts as much as a false win.
    size = np.abs(evidence)
    # One entry per habit.
    return {
        # One reading at the end, as the textbook asks.
        "one look": rate(int(np.sum(size[:, -1] > ONE_LOOK)), runs),
        # Every fourth look is a test with five looks.
        "five looks": rate(int(np.sum((size[:, 3::4] > ONE_LOOK).any(axis=1))), runs),
        # The dashboard that is opened every day.
        "twenty looks": rate(int(np.sum((size > ONE_LOOK).any(axis=1))), runs),
        # The rule of this project, with twenty looks.
        "alpha spending": rate(int(np.sum((size > planned).any(axis=1))), runs),
        # The rule that needs no plan for the looks.
        "always valid": rate(int(np.sum((size > always).any(axis=1))), runs),
    }


# The interval must contain the truth as often as it promises.
def intervals(world: World, runs: int, per_arm: int, seed: int) -> dict[str, float | Rate]:
    """Measure coverage and noise of the estimate, with and without the past."""
    # A fixed seed makes the study repeatable.
    rng = np.random.default_rng(seed)
    # The true effect, from the closed formula.
    truth = world.parts(0.1).total
    # How often each interval contained the truth: plain, adjusted, and wrongly adjusted.
    hits = Counter[str]()
    # Estimates of each method, for their average and their spread.
    found: dict[str, list[float]] = {"plain": [], "adjusted": [], "late": []}
    # One experiment per turn.
    for _ in range(runs):
        # Full price and 10% off, with the same number of people.
        plain, offered = world.sample(0.0, per_arm, rng), world.sample(0.1, per_arm, rng)
        # Value and covariate of the three methods.
        pairs = {
            # No covariate: a constant explains nothing.
            "plain": [(x.value, np.zeros(per_arm)) for x in (offered, plain)],
            # The past, closed before the offer.
            "adjusted": [(x.value, x.before) for x in (offered, plain)],
            # The mistake: revenue DURING the offer, which the offer itself changes.
            "late": [(x.value, x.revenue) for x in (offered, plain)],
        }
        # The same steps for each method.
        for name, groups in pairs.items():
            # Remove the explained part, then compare.
            effect = compare(*adjust(groups))
            # The interval of a single look.
            low, high = effect.interval(ONE_LOOK)
            # Count the interval when the truth is inside.
            hits[name] += low <= truth <= high
            # Keep the estimate.
            found[name].append(effect.difference)
    # Shares, averages and the gain in noise.
    return {
        # The number that every estimate should reach.
        "truth": truth,
        # Coverage without the past.
        "coverage plain": rate(hits["plain"], runs),
        # Coverage with the past.
        "coverage adjusted": rate(hits["adjusted"], runs),
        # Coverage with a covariate measured too late.
        "coverage late": rate(hits["late"], runs),
        # Average estimate of the correct method.
        "mean adjusted": float(np.mean(found["adjusted"])),
        # Average estimate of the mistake: precise and wrong.
        "mean late": float(np.mean(found["late"])),
        # Share of the variance that the past removed.
        "variance removed": float(1 - np.var(found["adjusted"]) / np.var(found["plain"])),
    }


# Chance was applied to advertisers; what if the analysis counts weeks?
def wrong_unit(world: World, runs: int, per_arm: int, seed: int) -> dict[str, Rate]:
    """Run A/A tests on weekly rows and on one row per advertiser."""
    # A fixed seed makes the study repeatable.
    rng = np.random.default_rng(seed)
    # Four weekly rows per advertiser.
    weeks = 4
    # False wins per way of counting.
    hits = Counter[str]()
    # One A/A test per turn.
    for _ in range(runs):
        # Weekly margin of both groups: advertisers by weeks.
        groups = []
        # Two groups at the same full price.
        for _ in range(2):
            # A keen advertiser is keen in all four weeks.
            keen = rng.gamma(world.shape, world.rate / world.shape, (per_arm, 1))
            # So is the size of the package.
            price = rng.lognormal(math.log(world.price), world.spread, (per_arm, 1))
            # Half a window of orders per week.
            groups.append(rng.poisson(keen / 2, (per_arm, weeks)) * price * (1 - world.cost))
        # Rows treated as if they were different people.
        by_week = compare(groups[0].ravel(), groups[1].ravel())
        # One total per advertiser, the unit that chance was applied to.
        by_person = compare(groups[0].sum(axis=1), groups[1].sum(axis=1))
        # Any finding is false here.
        hits["weekly rows"] += abs(by_week.difference) > ONE_LOOK * by_week.error
        # The correct way must stay near 5%.
        hits["one row per advertiser"] += abs(by_person.difference) > ONE_LOOK * by_person.error
    # Shares with their simulation error.
    return {name: rate(hits[name], runs) for name in ("weekly rows", "one row per advertiser")}


# "It works for customers in the north" is often just luck.
def segments(world: World, runs: int, per_arm: int, seed: int, count: int = 20) -> dict[str, Rate]:
    """Look for a winning segment in A/A tests, with and without a correction."""
    # Each segment is an independent A/A test, so one long list can be folded.
    evidence, _ = evidence_paths(world, runs * count, per_arm, 1, seed)
    # Two-sided probability of each segment, one row per test.
    chances = 2 * norm.sf(np.abs(evidence)).reshape(runs, count)
    # Tests in which at least one segment looks like a finding.
    alone = int(np.sum((chances < 0.05).any(axis=1)))
    # Tests in which a finding survives the correction.
    together = sum(any(holm(list(row))) for row in chances)
    # Two rates on the same data.
    return {"each on its own": rate(alone, runs), "Holm correction": rate(together, runs)}


# Fresh rows for the complete rule.
def rows(world: World, plan: Plan, rng: np.random.Generator, null: bool = False) -> tuple[Observations, Floats]:
    """Return one simulated experiment, and the revenue that the sales chart would show."""
    # Chance decides the arm of each advertiser, in order of entry.
    arm = rng.choice(plan.arms, plan.total)
    # Columns to fill arm by arm.
    value, before, revenue = np.empty(plan.total), np.empty(plan.total), np.empty(plan.total)
    # Each arm lives in the world of its discount.
    for discount in plan.arms:
        # The rows of this arm.
        mask = arm == discount
        # In the null world every label means full price.
        people = world.sample(0.0 if null else discount, int(mask.sum()), rng)
        # The metric, the past and the sales chart of the same people.
        value[mask], before[mask], revenue[mask] = people.value, people.before, people.revenue
    # The rule sees margin only; revenue is kept apart.
    return Observations(arm, value, before), revenue


# The whole rule, from split to launch, judged as one machine.
def whole_rule(world: World, plan: Plan, runs: int, seed: int, null: bool = False) -> dict[str, Rate]:
    """Count what the complete procedure recommends over many experiments."""
    # A fixed seed makes the study repeatable.
    rng = np.random.default_rng(seed)
    # Recommendations of the rule and of the sales chart.
    chosen, charted = Counter[float](), Counter[float]()
    # Runs with a wrong interval, and healthy runs that the split check refused.
    wrong, refused = 0, 0
    # The true effect of each discount in this world.
    truth = {d: 0.0 if null else world.parts(d).total for d in plan.discounts}
    # One experiment per turn.
    for _ in range(runs):
        # New people every time.
        observations, revenue = rows(world, plan, rng, null)
        # Mean revenue per arm, as the sales chart shows it.
        chart = {d: float(revenue[observations.arm == d].mean()) for d in plan.arms}
        # The sales chart takes the arm with the highest revenue.
        charted[max(chart, key=lambda d: chart[d])] += 1
        # The split is fair here, so every refusal is a false alarm.
        try:
            # The same function that the command line uses.
            decision = run(plan, observations)
        # About one healthy test in a few hundred ends here.
        except BalanceError:
            # Count the price of the gate.
            refused += 1
            # A refused test gives no recommendation.
            continue
        # Full price is counted as 0.0.
        chosen[decision.discount] += 1
        # One interval that misses its truth is enough to call the run wrong.
        wrong += any(not arm.low <= truth[arm.discount] <= arm.high for arm in decision.arms)
    # One rate per possible recommendation, plus the joint error.
    return {
        # How often each discount was launched.
        **{f"rule picks {d:.0%}": rate(chosen[d], runs) for d in plan.arms},
        # How often the sales chart would have launched it.
        **{f"revenue picks {d:.0%}": rate(charted[d], runs) for d in plan.arms},
        # Any of the intervals misses its truth.
        "any interval wrong": rate(wrong, runs),
        # A fair split that looked broken.
        "refused by mistake": rate(refused, runs),
    }


# The sample size formula promises a power; here it has to deliver.
def power_at_target(world: World, plan: Plan, runs: int, seed: int) -> Rate:
    """Measure how often a discount that earns exactly the target is proven."""
    # A fixed seed makes the study repeatable.
    rng = np.random.default_rng(seed)
    # Moving the metric of the 10% arm puts its true effect exactly on the target.
    shift = plan.target_effect - world.parts(0.1).total
    # Successes of the rule.
    hits = 0
    # One experiment per turn.
    for _ in range(runs):
        # New people every time.
        observations, _ = rows(world, plan, rng)
        # Only the 10% arm is moved.
        value = observations.value + np.where(observations.arm == 0.1, shift, 0.0)
        # A refused test proves nothing, so it lowers the power.
        with suppress(BalanceError):
            # The complete rule reads the moved data.
            decision = run(plan, Observations(observations.arm, value, observations.before))
            # The first arm is 10%, the smallest discount.
            hits += decision.arms[0].low > plan.minimum_effect
    # Compare this with plan.power.
    return rate(hits, runs)
