"""Feed broken data to the gate and expect a refusal with a reason.

What it does: builds small files and arrays with one fault each.
Who calls it: pytest.
What it returns: nothing; a failed assertion stops the CI.

    good rows -> Observations     fault -> DataError or BalanceError
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# Paths work the same on all systems.
from pathlib import Path

# Arrays for the direct cases.
import numpy as np

# pytest checks the expected errors.
import pytest

# The gate under test.
from promotion.data import COLUMNS, Observations, check_balance, read_csv

# The named refusals.
from promotion.errors import BalanceError, DataError

# Four arms, as in the plan.
ARMS = (0.0, 0.1, 0.2, 0.3)


# A helper that writes rows in the documented format.
def _file(folder: Path, *rows: str) -> Path:
    """Write a CSV file with the right header."""
    # One file per test.
    path = folder / "rows.csv"
    # The header comes from the code, so both stay equal.
    path.write_text("\n".join([",".join(COLUMNS), *rows]) + "\n", encoding="utf-8")
    # The name goes to read_csv.
    return path


# The first version counted only the arms that it could see.
def test_an_arm_that_received_nobody_is_detected() -> None:
    """A missing arm is the worst split of all."""
    # Three perfect arms; nobody has 30%.
    arm = np.repeat([0.0, 0.1, 0.2], 1_000)
    # The reason must be the split.
    with pytest.raises(BalanceError, match="not equal"):
        # The plan says that there are four arms.
        check_balance(arm, ARMS)


# Chance makes small differences; a broken system makes large ones.
def test_a_broken_split_is_refused_and_a_normal_one_is_not() -> None:
    """The gate separates bad luck from lost advertisers."""
    # 50 advertisers of difference among 40,000 are normal.
    normal = np.repeat(ARMS, [10_000, 10_050, 9_980, 9_970])
    # The gate lets it pass.
    assert check_balance(normal, ARMS) > 0.5
    # One arm lost five per cent of its people.
    broken = np.repeat(ARMS, [10_000, 10_000, 10_000, 9_500])
    # The analysis must stop.
    with pytest.raises(BalanceError):
        # The same function, the other answer.
        check_balance(broken, ARMS)


# A price that nobody planned is a mistake in the shop.
def test_a_discount_outside_the_plan_is_refused() -> None:
    """The error names the unknown discount."""
    # 25% is not in the plan.
    with pytest.raises(DataError, match=r"0\.25"):
        # Rows with the unknown value.
        check_balance(np.array([0.0, 0.1, 0.25]), ARMS)


# The first version turned one missing value into "keep full price".
@pytest.mark.parametrize("bad", [np.nan, np.inf])
def test_missing_values_stop_the_analysis(bad: float) -> None:
    """A hole in the data is reported, not averaged."""
    # The message counts the broken rows.
    with pytest.raises(DataError, match="1 rows have missing"):
        # One broken value among good ones.
        Observations(np.array([0.0, 0.1]), np.array([bad, 1.0]), np.zeros(2))


# Columns of different length mean lost rows.
def test_uneven_or_empty_columns_are_refused() -> None:
    """Every advertiser needs every column."""
    # Three arms but two values.
    with pytest.raises(DataError, match="same length"):
        # The constructor checks at once.
        Observations(np.zeros(3), np.zeros(2), np.zeros(3))
    # No rows at all.
    with pytest.raises(DataError, match="at least one row"):
        # Averages of nothing do not exist.
        Observations(np.zeros(0), np.zeros(0), np.zeros(0))


# Visits or weeks of one advertiser are not new evidence.
def test_repeated_advertisers_are_refused(tmp_path: Path) -> None:
    """One advertiser is one row, because chance was applied to advertisers."""
    # Advertiser a appears in two weeks.
    path = _file(tmp_path, "a,1,0.0,5,1,0", "a,8,0.0,6,1,0", "b,1,0.1,5,1,0")
    # The message says how to repair it.
    with pytest.raises(DataError, match="1 rows repeat an advertiser"):
        # The check runs while reading.
        read_csv(path)


# CUPED is safe only with information from before the offer.
@pytest.mark.parametrize("until", ["10", "12", "nan"])
def test_a_covariate_measured_after_entry_is_refused(until: str, tmp_path: Path) -> None:
    """The entry day itself is already too late, and an unknown day is not trusted."""
    # The advertiser entered on day 10.
    path = _file(tmp_path, f"a,10,0.0,5,1,{until}")
    # The rule in words.
    with pytest.raises(DataError, match="after entry"):
        # The check runs while reading.
        read_csv(path)


# Looks depend on time, so the order of the file must not matter.
def test_rows_are_put_in_order_of_entry(tmp_path: Path) -> None:
    """A look must see the first advertisers, not the first lines."""
    # The later advertiser comes first in the file.
    rows = read_csv(_file(tmp_path, "late,9,0.1,7,2,0", "early,3,0.0,5,1,0"))
    # The early one is now in front.
    assert rows.value.tolist() == [5.0, 7.0]
    # All columns moved together.
    assert (rows.arm.tolist(), rows.before.tolist()) == ([0.0, 0.1], [1.0, 2.0])


# Files from people have holes and words.
def test_bad_files_get_named_errors(tmp_path: Path) -> None:
    """An empty cell, a word and a missing column are three clear refusals."""
    # An empty cell and a word.
    for cell in ("", "ten"):
        # Neither is a number.
        with pytest.raises(DataError, match="not a number"):
            # The margin is broken.
            read_csv(_file(tmp_path, f"a,1,0.0,{cell},1,0"))
    # A file with other columns.
    path = tmp_path / "other.csv"
    # Only one of the six columns is there.
    path.write_text("advertiser\na\n", encoding="utf-8")
    # All missing names are listed.
    with pytest.raises(DataError, match="day, discount, margin"):
        # The check runs before the numbers.
        read_csv(path)
