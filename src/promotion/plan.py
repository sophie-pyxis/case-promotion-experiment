"""Fix the rules of the test before it starts: size, looks, limits and the smallest useful gain.

What it does: reads plan.toml, refuses an impossible plan and computes what follows from it.
Who calls it: __main__.py and demo.py; decide.py receives the plan and may not change it.
What it returns: a `Plan`; its properties are the sample size, the limits and the duration.

    plan.toml -> load() -> Plan -> per_arm, critical, days
                   |
                   +-> fingerprint: the proof that the rules came first
"""

# Lets annotations name types that are defined later in the file.
from __future__ import annotations

# The fingerprint is a standard hash.
import hashlib

# Rounding up and square roots.
import math

# TOML is readable for people and part of Python.
import tomllib

# Dataclasses check nothing by themselves, so __post_init__ does it.
from dataclasses import dataclass

# Limits are expensive enough to compute only once per plan.
from functools import cached_property

# Paths work the same on all systems.
from pathlib import Path

# The error that this module raises.
from promotion.errors import PlanError

# The two functions that turn looks into limits and size.
from promotion.sequential import drift_for, limits


# Frozen: nobody can move the goal after seeing the score.
@dataclass(frozen=True)
class Plan:
    """The rules of one test; the comments in plan.toml explain each field."""

    # Discounts to compare, with 0.0 as the control.
    arms: tuple[float, ...]
    # Total risk of a wrong verdict.
    alpha: float
    # Chance to prove a discount that earns target_effect.
    power: float
    # Margin per advertiser that a discount must beat.
    minimum_effect: float
    # The gain that the test must be able to see.
    target_effect: float
    # Number of times that the result may be read.
    looks: int
    # Standard deviation of the metric in history.
    deviation: float
    # Correlation of the metric with past margin in history.
    correlation: float
    # Advertisers who enter per day.
    daily_traffic: int
    # Days until an advertiser is complete.
    follow_up_days: int
    # Seed word of the assignment.
    salt: str
    # Hash of the file; empty when the plan was made in code.
    fingerprint: str = ""

    # A bad plan must fail now, not after two months of discounts.
    def __post_init__(self) -> None:
        """Refuse a plan that cannot lead to a decision."""
        # Each rule has the words that the reader will see.
        rules = {
            # Every comparison is made against full price.
            "arms need 0.0 as control and at least one discount": 0.0 in self.arms and len(self.arms) > 1,
            # A repeated arm would be compared with itself.
            "arms must differ and lie between 0 and 1": len(set(self.arms)) == len(self.arms)
            # A discount of 100% has no revenue, and above it the shop pays the customer.
            and all(0 <= arm < 1 for arm in self.arms),
            # Outside these ranges the formulas have no meaning.
            "alpha and power must lie between 0 and 1": 0 < self.alpha < 1 and self.alpha < self.power < 1,
            # With no distance between the two, the sample would be infinite.
            "target_effect must be larger than minimum_effect": self.target_effect > self.minimum_effect,
            # No looks means no result.
            "looks must be 1 or more": self.looks >= 1,
            # A spread of zero would promise a test with no advertisers.
            "deviation must be positive": self.deviation > 0,
            # A perfect link does not exist and would remove all noise.
            "correlation must lie between -1 and 1": -1 < self.correlation < 1,
            # Without traffic the test never ends.
            "daily_traffic must be positive": self.daily_traffic > 0,
            # Negative waiting time is a typing mistake.
            "follow_up_days must not be negative": self.follow_up_days >= 0,
        }
        # Collect every broken rule, so the author fixes them in one go.
        broken = [words for words, holds in rules.items() if not holds]
        # One broken rule is enough to stop.
        if broken:
            # Join the messages in one line.
            raise PlanError("; ".join(broken))

    # The control is not a candidate.
    @property
    def discounts(self) -> tuple[float, ...]:
        """Return the arms that compete with full price, smallest first."""
        # The smallest discount comes first, because it wins a tie.
        return tuple(sorted(arm for arm in self.arms if arm > 0))

    # Looks are equally spaced in advertisers, not in days.
    @property
    def fractions(self) -> tuple[float, ...]:
        """Return the share of the sample that each look sees."""
        # The last look always sees everything.
        return tuple((k + 1) / self.looks for k in range(self.looks))

    # Three discounts are three chances to be fooled.
    @property
    def alpha_per_arm(self) -> float:
        """Return the risk that each comparison may take (Bonferroni)."""
        # Dividing is simple, and holds for any relation between the arms.
        return self.alpha / len(self.discounts)

    # The limits are the stopping rule, so they belong to the plan.
    @cached_property
    def critical(self) -> tuple[float, ...]:
        """Return the critical z value of each look."""
        # Computed from the plan alone, before any data.
        return tuple(limits(self.fractions, self.alpha_per_arm))

    # How far the truth must be from the threshold, in standard errors at the end.
    @cached_property
    def drift(self) -> float:
        """Return the final z value that gives the planned power."""
        # This already includes the price of looking more than once.
        return drift_for(self.power, self.critical, self.fractions)

    # Knowing the past of each advertiser removes part of the noise.
    @property
    def noise(self) -> float:
        """Return the standard deviation that is left after CUPED."""
        # The share explained by the past is the squared correlation.
        return self.deviation * math.sqrt(1 - self.correlation**2)

    # The size follows from the question; it is never a round number somebody liked.
    @property
    def per_arm(self) -> int:
        """Return the advertisers needed in each arm."""
        # The test must tell the target from the minimum, not from zero.
        distance = self.target_effect - self.minimum_effect
        # Two arms add their noise, which gives the factor of two.
        return math.ceil(2 * (self.drift * self.noise / distance) ** 2)

    # The whole test, control included.
    @property
    def total(self) -> int:
        """Return the advertisers needed in all arms."""
        # Equal arms keep the assignment simple.
        return self.per_arm * len(self.arms)

    # The question of a director with a fixed budget of people.
    def detectable(self, per_arm: int) -> float:
        """Return the smallest true effect that this many advertisers can prove."""
        # The sample size formula, solved for the effect.
        return self.minimum_effect + self.drift * self.noise * math.sqrt(2 / per_arm)

    # The calendar includes the wait for the last advertiser.
    @property
    def days(self) -> int:
        """Return the length of the test in days, in whole weeks."""
        # People enter for this many days.
        entering = math.ceil(self.total / self.daily_traffic)
        # Whole weeks give every weekday the same weight.
        return math.ceil(entering / 7) * 7 + self.follow_up_days


# Files come from people, so the messages must help them.
def load(path: Path) -> Plan:
    """Read a plan from a TOML file."""
    # Line ends are made equal, or Windows would change the fingerprint.
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    # A broken file and a wrong key get the same named error.
    try:
        # The parser knows numbers, lists and texts.
        fields = tomllib.loads(text)
        # A tuple cannot be changed after loading.
        arms = tuple(float(arm) for arm in fields.pop("arms"))
        # Twelve signs are enough to compare by eye.
        return Plan(arms=arms, fingerprint=hashlib.sha256(text.encode()).hexdigest()[:12], **fields)
    # Missing keys, unknown keys and broken syntax land here.
    except (KeyError, TypeError, tomllib.TOMLDecodeError) as problem:
        # Keep the cause for whoever debugs it.
        raise PlanError(f"{path.name} is not a valid plan: {problem}") from problem
