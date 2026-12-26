"""Run the whole study once and write docs/results.json, the source of every number in the documents.

What it does: plays one planned experiment, the old campaign and the validation studies.
Who calls it: `python tasks.py demo`; __main__.py uses experiment() for its report.
What it returns: a dictionary; main() writes it to docs/results.json.

    plan.toml -> experiment() --+
    old campaign -> biased() ---+--> study() -> docs/results.json -> tools/build_docs.py, README
    validation studies ---------+
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# The results travel as JSON, which every language can read.
import json

# Paths work the same on all systems.
from pathlib import Path

# The results hold numbers, texts and nested dictionaries.
from typing import Any

# Arrays and reproducible chance.
import numpy as np

# The studies that test the methods.
from promotion import validation

# The assignment that a real shop would use.
from promotion.assignment import assign

# The checked rows.
from promotion.data import Observations

# The rule and its answer.
from promotion.decide import Decision, run

# A plain comparison, for the campaign and the sales chart.
from promotion.estimate import compare

# The world with a known truth.
from promotion.market import Floats, World, campaign

# The rules of the test.
from promotion.plan import Plan, load

# Exact error rates for the comparison with the simulation.
from promotion.sequential import drift_for, false_alarm, limits

# The rules in the current folder, so an installed package reads the plan of its user.
PLAN = Path("plan.toml")
# The file that all documents read; tasks.py always starts in the repository.
RESULTS = Path("docs/results.json")
# The date of the study; chosen before the first run and never changed for a nicer result.
SEED = 20261225


# One experiment, in the same steps as in a real shop.
def experiment(plan: Plan, world: World, seed: int = SEED) -> tuple[Observations, Floats]:
    """Assign named advertisers with the hash and let the market react."""
    # Chance of the market; the assignment has its own, from the salt.
    rng = np.random.default_rng(seed)
    # The hash decides, exactly as it would in production.
    arm = np.array([assign(f"advertiser-{number}", plan) for number in range(plan.total)])
    # Columns to fill arm by arm.
    value, before, revenue = np.empty(plan.total), np.empty(plan.total), np.empty(plan.total)
    # Each arm lives in the world of its discount.
    for discount in plan.arms:
        # The rows of this arm.
        mask = arm == discount
        # The people of this arm.
        people = world.sample(discount, int(mask.sum()), rng)
        # The metric, the past and the sales chart of the same people.
        value[mask], before[mask], revenue[mask] = people.value, people.before, people.revenue
    # Margin goes to the rule, revenue to the chart that misleads.
    return Observations(arm, value, before), revenue


# Results for the documents: rounded once, here.
def described(decision: Decision) -> dict[str, Any]:
    """Return a decision as plain data."""
    # One entry per discount.
    arms = {
        # Four decimals here, two in the documents, so nothing is rounded twice.
        f"{arm.discount:.0%}": {
            # Best estimate in margin per advertiser.
            "effect": round(arm.effect.difference, 4),
            # Lower end of the interval.
            "low": round(arm.low, 4),
            # Upper end of the interval.
            "high": round(arm.high, 4),
            # The verdict in words.
            "verdict": arm.verdict.value,
        }
        # Smallest discount first.
        for arm in decision.arms
    }
    # The instruction and where the test stopped.
    return {
        # What the business does.
        "action": decision.action.value,
        # At which discount.
        "discount": decision.discount,
        # Number of the look.
        "look": decision.look,
        # Advertisers that were read.
        "read": decision.read,
        # Probability of the split.
        "split": round(decision.split, 3),
        # The evidence per discount.
        "arms": arms,
    }


# Rates are stored with their error, always.
def plain(rates: dict[str, Any]) -> dict[str, Any]:
    """Return rates as lists of value, error and runs, with four decimals."""
    # A Rate becomes three numbers; a plain number stays one.
    return {
        # Four decimals keep one hundredth of a percent.
        name: [round(r.value, 4), round(r.error, 4), r.runs] if isinstance(r, validation.Rate) else round(r, 4)
        # Order of the study.
        for name, r in rates.items()
    }


# Everything about the premises and the plan.
def premises(plan: Plan, world: World) -> dict[str, Any]:
    """Return the plan, what follows from it and the truth of the world."""
    # The same plan without the help of the past needs this many more people.
    without = 1 / (1 - plan.correlation**2)
    # The truth per discount, split by cause.
    truth = {
        # Names of the parts match the figures.
        f"{d:.0%}": {
            # Margin on new orders.
            "extra": round(world.parts(d).extra, 3),
            # Discount on orders that would have come anyway.
            "given": round(world.parts(d).given, 3),
            # Margin lost in the weeks after.
            "borrowed": round(world.parts(d).borrowed, 3),
            # The sum of the three.
            "margin": round(world.parts(d).total, 3),
            # What the sales chart shows.
            "revenue": round(world.revenue_effect(d), 3),
        }
        # All discounts of the plan.
        for d in plan.discounts
    }
    # Two blocks: decisions and assumptions.
    return {
        # What was fixed before the start.
        "plan": {
            # Proof that the file did not change afterwards.
            "fingerprint": plan.fingerprint,
            # Advertisers per arm.
            "per_arm": plan.per_arm,
            # Advertisers in total.
            "total": plan.total,
            # Length in days.
            "days": plan.days,
            # Critical value of each look.
            "critical": [round(c, 3) for c in plan.critical],
            # Size without the past.
            "per_arm_without_past": round(plan.per_arm * without),
            # Smallest provable effect with half of the people.
            "detectable_half": round(plan.detectable(plan.per_arm // 2), 3),
            # Smallest provable effect as planned.
            "detectable": round(plan.detectable(plan.per_arm), 3),
        },
        # What the world really does.
        "truth": truth,
    }


# The numbers that need one experiment or one campaign.
def observed(plan: Plan, world: World) -> dict[str, Any]:
    """Return the experiment, the sales chart and the old campaign."""
    # The one experiment of the story.
    observations, revenue = experiment(plan, world)
    # Revenue of the control arm.
    control = revenue[observations.arm == 0.0]
    # Net revenue in the window, compared as a dashboard would.
    chart = {
        # A simple difference of averages.
        f"{d:.0%}": round(compare(revenue[observations.arm == d], control).difference, 4)
        # One bar per discount.
        for d in plan.discounts
    }
    # The campaign has its own chance, one step away from the experiment.
    biased = compare(*campaign(world, 40_000, 0.2, np.random.default_rng(SEED + 1)))
    # Three views on the same discounts.
    return {
        # The answer of the project.
        "experiment": described(run(plan, observations)),
        # The answer of the sales chart.
        "revenue_chart": chart,
        # The answer of the old campaign, with a one-look interval.
        "campaign": {
            # The biased estimate.
            "revenue": round(biased.difference, 4),
            # Lower end: far from the truth.
            "low": round(biased.interval(validation.ONE_LOOK)[0], 4),
            # Upper end: narrow and wrong.
            "high": round(biased.interval(validation.ONE_LOOK)[1], 4),
        },
    }


# The exact numbers for one to thirty looks; the page uses them too.
def looks_table() -> list[list[float]]:
    """Return looks, error with 1.96 every time, and sample factor and drift when the error is controlled."""
    # Reference: the drift that one look needs for 80% power.
    single = drift_for(0.8, limits([1.0], 0.05), [1.0])
    # One row per number of looks.
    table: list[list[float]] = []
    # Thirty looks is a month of daily dashboards.
    for looks in range(1, 31):
        # Looks at equal distances.
        fractions = [(k + 1) / looks for k in range(looks)]
        # The drift that the controlled test needs.
        needed = drift_for(0.8, limits(fractions, 0.05), fractions)
        # Sample grows with the square of the drift.
        table.append([looks, round(false_alarm(looks), 4), round((needed / single) ** 2, 4), round(needed, 5)])
    # Read by the figures and by the simulator.
    return table


# The complete study; the numbers of runs keep it near one minute.
def study() -> dict[str, Any]:
    """Return every number that the documents use."""
    # The rules and the world.
    plan, world = load(PLAN), World()
    # Premises, observations and tests of the methods, in the order of the page.
    return {
        # Shown on the page, so a reader can repeat the run.
        "seed": SEED,
        # Plan and truth.
        **premises(plan, world),
        # The experiment and its rivals.
        **observed(plan, world),
        # Exact error rates by number of looks.
        "looks": looks_table(),
        # Each study has its own seed, so adding one does not change the others.
        "validation": {
            # The cost of looking.
            "looking": plain(validation.looking(world, 10_000, 4_000, SEED + 2)),
            # Coverage and noise.
            "intervals": plain(validation.intervals(world, 4_000, 4_000, SEED + 3)),
            # Advertisers or weeks.
            "unit": plain(validation.wrong_unit(world, 4_000, 1_000, SEED + 4)),
            # Twenty segments with no real difference.
            "segments": plain(validation.segments(world, 2_000, 1_000, SEED + 5)),
            # The complete rule in the real world.
            "rule": plain(validation.whole_rule(world, plan, 1_000, SEED + 6)),
            # The complete rule when no discount does anything.
            "null": plain(validation.whole_rule(world, plan, 1_000, SEED + 7, null=True)),
            # The promise of the sample size.
            "power": plain({"at target": validation.power_at_target(world, plan, 1_000, SEED + 8)}),
        },
    }


# The entry point of the task.
def main() -> None:
    """Write the results file."""
    # Tell the reader why the prompt does not come back at once.
    print("Repeating the experiment thousands of times; this takes about a minute.", flush=True)
    # Sorted keys would hide the story, so the order stays as written above.
    text = json.dumps(study(), indent=1) + "\n"
    # newline keeps the file identical on Windows.
    RESULTS.write_text(text, encoding="utf-8", newline="\n")
    # The name of the file is the next thing to open.
    print(f"wrote {RESULTS}")


# Runs only as a script, never on import.
if __name__ == "__main__":
    # No arguments: the study is fixed on purpose.
    main()
