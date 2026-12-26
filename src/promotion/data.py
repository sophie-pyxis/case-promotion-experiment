"""Accept only rows that can be analysed: one complete row per advertiser.

What it does: checks the rows, puts them in order of entry and tests the split between arms.
Who calls it: __main__.py for a CSV file, demo.py for the simulated test, decide.py for the split.
What it returns: `Observations`, or a named error that says what to repair.

    rows.csv -> read_csv() -> Observations (checked) -> check_balance() -> estimate.py
                    |                                        |
                 DataError                              BalanceError
"""

# Lets annotations name types that are defined later in the file.
from __future__ import annotations

# The standard reader handles quotes and line ends.
import csv

# Dataclasses give the columns their names.
from dataclasses import dataclass

# Paths work the same on all systems.
from pathlib import Path

# Arrays make the checks fast for a million rows.
import numpy as np

# The chi-square test compares counts with their expectation.
from scipy.stats import chisquare

# The named refusals of this module.
from promotion.errors import BalanceError, DataError

# The type of numeric columns.
from promotion.market import Floats

# The columns of the file, in the words of the README.
COLUMNS = ("advertiser", "day", "discount", "margin", "margin_before", "before_until")
# So small that a healthy test almost never stops for nothing.
SPLIT_LIMIT = 0.001


# Checked once here, so no later module has to doubt its input.
@dataclass(frozen=True)
class Observations:
    """One row per advertiser whose 28 days are complete, in order of entry."""

    # Discount that the assignment gave, not the one that was used.
    arm: Floats
    # Margin of the 28 days; zero for the many who bought nothing.
    value: Floats
    # Margin before entry.
    before: Floats

    # The checks run for every way to build the object.
    def __post_init__(self) -> None:
        """Refuse columns of different length and numbers that do not exist."""
        # Different lengths mean that rows were lost on the way.
        if not len(self.arm) == len(self.value) == len(self.before) > 0:
            # Zero rows end up here too.
            raise DataError("the columns must have the same length and at least one row")
        # A missing value would turn every average into "not a number".
        broken = ~(np.isfinite(self.arm) & np.isfinite(self.value) & np.isfinite(self.before))
        # Dropping the rows would hide a problem that often hits one arm more than the other.
        if broken.any():
            # The count helps to judge the size of the problem.
            raise DataError(f"{int(broken.sum())} rows have missing or infinite numbers; repair them, do not drop them")

    # A look sees the advertisers who entered first.
    def first(self, count: int) -> Observations:
        """Return the first rows in order of entry."""
        # The same cut on every column keeps the rows together.
        return Observations(self.arm[:count], self.value[:count], self.before[:count])

    # Estimates work arm by arm.
    def of(self, discount: float) -> tuple[Floats, Floats]:
        """Return the metric and the past of one arm."""
        # Exact comparison is safe, because the values come from the plan.
        rows = self.arm == discount
        # Two columns for the same people.
        return self.value[rows], self.before[rows]


# A test that lost people unevenly compares two different kinds of people.
def split_probability(arm: Floats, arms: tuple[float, ...]) -> float:
    """Return how likely this split is when the assignment works."""
    # Counting from the plan, not from the data, also finds an arm with nobody in it.
    counts = [int(np.sum(arm == discount)) for discount in arms]
    # An arm outside the plan is a mistake in the data.
    if sum(counts) != len(arm):
        # Name the values that nobody planned.
        raise DataError(f"discounts outside the plan: {sorted(set(arm.tolist()) - set(arms))}")
    # Equal shares are the default of the test.
    return float(chisquare(counts).pvalue)


# The gate in front of every estimate.
def check_balance(arm: Floats, arms: tuple[float, ...]) -> float:
    """Return the probability of the split, or refuse the data."""
    # The test itself.
    probability = split_probability(arm, arms)
    # Below the limit chance is no longer a believable reason.
    if probability < SPLIT_LIMIT:
        # Say what to do, because the usual reaction is to continue anyway.
        advice = "find the lost advertisers before reading on"
        # The probability shows how strong the signal is.
        raise BalanceError(f"the arms are not equal (p = {probability:.2g}); {advice}")
    # The report shows this number.
    return probability


# The door for data that did not come from the simulation.
def read_csv(path: Path) -> Observations:
    """Read one row per advertiser and check the contract."""
    # utf-8-sig accepts the invisible mark that spreadsheets add.
    with path.open(encoding="utf-8-sig", newline="") as file:
        # Each row becomes a dictionary by column name.
        rows = list(csv.DictReader(file))
    # Names of the columns that are not there.
    missing = [name for name in COLUMNS if not rows or name not in rows[0]]
    # Without all columns the checks below cannot run.
    if missing:
        # Name them all at once.
        raise DataError(f"missing rows or columns: {', '.join(missing)}")
    # Chance was applied to advertisers, so an advertiser is the unit of analysis.
    names = {row["advertiser"] for row in rows}
    # Repeated rows look like more evidence than there is.
    if len(names) < len(rows):
        # Say how to repair it.
        raise DataError(f"{len(rows) - len(names)} rows repeat an advertiser; add them up to one row each")
    # Text that is not a number is a data error, not a crash.
    try:
        # Only numeric columns, in the order of COLUMNS.
        table = np.array([[float(row[name]) for name in COLUMNS[1:]] for row in rows])
    # Empty cells and words end up here.
    except (TypeError, ValueError) as problem:
        # Keep the cause, which names the bad text.
        raise DataError(f"a cell is not a number: {problem}") from problem
    # The past must end before the offer starts, or the offer can change it.
    late = int(np.sum(~(table[:, 4] < table[:, 0])))
    # Using such a covariate removes part of the real effect.
    if late:
        # The rule has a name in the literature: pre-treatment covariate.
        raise DataError(f"margin_before was measured after entry for {late} advertisers; use only days before entry")
    # A stable sort keeps the file order inside one day.
    table = table[np.argsort(table[:, 0], kind="stable")]
    # Day and cut-off did their work and are not needed any more.
    return Observations(table[:, 1], table[:, 2], table[:, 3])
