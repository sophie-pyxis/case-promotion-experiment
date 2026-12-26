"""Turn a running test into one instruction: continue, launch a discount, or keep full price.

What it does: reads the data at the planned looks only and applies the rule written in the plan.
Who calls it: __main__.py, demo.py and validation.py.
What it returns: a `Decision` with a verdict per discount and the instruction.

    look k -> split ok? -> CUPED -> interval at the limit of look k -> verdict per discount
                 |                                                          |
            BalanceError            all closed, or last look? -> choose() <-+-> else: next look
"""

# Lets annotations name types that are defined later in the file.
from __future__ import annotations

# Dataclasses give the answer its named parts.
from dataclasses import dataclass

# Names instead of loose words prevent spelling mistakes.
from enum import StrEnum

# The gate and the checked rows.
from promotion.data import Observations, check_balance

# A named refusal for a test without enough rows.
from promotion.errors import DataError

# The two steps of the estimate.
from promotion.estimate import Effect, adjust, compare

# The type of numeric columns.
from promotion.market import Floats

# The rules that were fixed before the start.
from promotion.plan import Plan


# Three answers per discount: "not proven" is different from "proven useless".
class Verdict(StrEnum):
    """What the data says about one discount."""

    # The whole interval is above the minimum effect.
    WORTH = "worth it"
    # The whole interval is below the minimum effect.
    NOT_WORTH = "not worth it"
    # The interval contains the minimum effect.
    OPEN = "still open"


# What the business does next.
class Action(StrEnum):
    """The instruction to the business."""

    # Read nothing more until the next planned look.
    CONTINUE = "continue the test"
    # One discount is proven.
    LAUNCH = "launch"
    # No discount is proven, so nothing changes.
    KEEP = "keep full price"


# One row of the report.
@dataclass(frozen=True)
class Arm:
    """The result of one discount against full price."""

    # The discount as a share of the list price.
    discount: float
    # Difference in 28-day margin per advertiser.
    effect: Effect
    # Lower end of the interval at this look.
    low: float
    # Upper end of the interval at this look.
    high: float
    # What the interval means under the plan.
    verdict: Verdict


# The whole answer, ready to print or to store.
@dataclass(frozen=True)
class Decision:
    """The instruction, the evidence behind it and where the test stopped."""

    # What to do.
    action: Action
    # The discount to use from now on; 0.0 is full price.
    discount: float
    # Number of the look that gave the answer.
    look: int
    # Advertisers that were read.
    read: int
    # Probability of the split between arms.
    split: float
    # One result per discount, smallest discount first.
    arms: tuple[Arm, ...]


# The rule compares the interval with the smallest useful gain, not with zero.
def judge(low: float, high: float, minimum: float) -> Verdict:
    """Return the verdict that an interval allows."""
    # Even the worst believable effect pays for itself.
    if low > minimum:
        # Statistically proven and large enough to matter.
        return Verdict.WORTH
    # Even the best believable effect does not pay for itself.
    if high < minimum:
        # This is knowledge too: the discount can be closed.
        return Verdict.NOT_WORTH
    # Both are still possible.
    return Verdict.OPEN


# Several discounts can be worth it, and the best estimate among them may be luck.
def choose(proven: list[float], adjusted: dict[float, Floats], critical: float) -> float:
    """Return the smallest proven discount, unless a larger one is proven better."""
    # Start with the discount that gives least away.
    best = proven[0]
    # Larger discounts have to earn their place.
    for rival in proven[1:]:
        # A direct comparison; two separate intervals cannot answer this.
        low, _ = compare(adjusted[rival], adjusted[best]).interval(critical)
        # Only a proven advantage justifies a larger discount.
        if low > 0:
            # The rival becomes the one to beat.
            best = rival
    # One discount goes to the shop.
    return best


# One look at the data, with the limit that belongs to it.
def read_look(plan: Plan, seen: Observations, look: int) -> Decision:
    """Judge every discount at one planned look."""
    # A broken split stops everything before any effect is computed.
    split = check_balance(seen.arm, plan.arms)
    # Control first, then the discounts from small to large.
    order = (0.0, *plan.discounts)
    # The past removes part of the noise in all arms at once.
    adjusted = dict(zip(order, adjust([seen.of(arm) for arm in order]), strict=True))
    # Early looks need far stronger evidence than the last one.
    critical = plan.critical[look - 1]
    # Results collect here.
    arms: list[Arm] = []
    # Each discount is compared with full price.
    for discount in plan.discounts:
        # Positive means that the discount earns more margin.
        effect = compare(adjusted[discount], adjusted[0.0])
        # This interval stays true for all looks together.
        low, high = effect.interval(critical)
        # The verdict follows from the interval alone.
        arms.append(Arm(discount, effect, low, high, judge(low, high, plan.minimum_effect)))
    # The discounts that passed.
    proven = [arm.discount for arm in arms if arm.verdict is Verdict.WORTH]
    # An open question and a look left mean: wait.
    waiting = look < plan.looks and any(arm.verdict is Verdict.OPEN for arm in arms)
    # The order of the tests is the rule: wait, launch, or change nothing.
    action = Action.CONTINUE if waiting else Action.LAUNCH if proven else Action.KEEP
    # Full price stays until a discount has earned the change.
    discount = choose(proven, adjusted, critical) if action is Action.LAUNCH else 0.0
    # Everything that the report needs.
    return Decision(action, discount, look, len(seen.arm), split, tuple(arms))


# The loop that a dashboard should run instead of showing a live p-value.
def run(plan: Plan, observations: Observations) -> Decision:
    """Go through the planned looks and stop at the first final answer."""
    # Rows after the planned size are ignored: adding people until it works is peeking too.
    sizes = [round(plan.total * fraction) for fraction in plan.fractions]
    # Only looks that have all their advertisers may be opened.
    ready = [(look, size) for look, size in enumerate(sizes, start=1) if size <= len(observations.arm)]
    # Before the first look there is nothing to read.
    if not ready:
        # Tell the team when to come back.
        raise DataError(f"the first look needs {sizes[0]} complete advertisers, there are {len(observations.arm)}")
    # Looks in time order.
    for look, size in ready:
        # Each look sees everyone who is complete by then.
        decision = read_look(plan, observations.first(size), look)
        # A final answer ends the test and saves the remaining advertisers.
        if decision.action is not Action.CONTINUE:
            # Later looks are never opened.
            break
    # Either the final answer or the state at the last look that was possible.
    return decision
