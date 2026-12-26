"""Check the rule that turns evidence into one instruction.

What it does: gives the rule clear cases, ties, small samples and the market itself.
Who calls it: pytest.
What it returns: nothing; a failed assertion stops the CI.

    rows -> run() -> Decision(action, discount, look)
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# replace makes a changed copy of a frozen plan.
from dataclasses import replace

# Paths work the same on all systems.
from pathlib import Path

# Arrays and reproducible chance.
import numpy as np

# pytest checks the expected errors.
import pytest

# The command line version.
from promotion.__main__ import main

# Checked rows, and the columns of a file.
from promotion.data import COLUMNS, Observations

# The rule under test.
from promotion.decide import Action, Verdict, choose, judge, run

# The named refusal.
from promotion.errors import DataError

# The world with a known truth.
from promotion.market import World

# The plan and its reader.
from promotion.plan import load

# Fresh rows of the market.
from promotion.validation import rows

# The plan of the repository.
PLAN = load(Path(__file__).resolve().parents[1] / "plan.toml")
# A small plan makes hand-made data possible.
SMALL = replace(PLAN, arms=(0.0, 0.1), deviation=5.0, looks=4, target_effect=2.25)


# Hand-made rows with a known effect and little noise.
def _made(effect: float, count: int = SMALL.total) -> Observations:
    """Return rows in which the discount adds a fixed amount."""
    # A fixed seed keeps the test stable.
    rng = np.random.default_rng(1)
    # Two arms take turns, which is a perfect split.
    arm = np.resize([0.0, 0.1], count)
    # The effect plus noise that is smaller than planned.
    return Observations(arm, effect * (arm > 0) + rng.normal(0, 1, count), np.zeros(count))


# The three answers and their borders.
def test_the_verdict_compares_the_interval_with_the_minimum() -> None:
    """Zero has no special role: a discount must pay for its own cost."""
    # Proven to be positive, but too small to pay for itself.
    assert judge(0.0001, 0.0003, 0.25) is Verdict.NOT_WORTH
    # Proven to be large enough.
    assert judge(0.30, 0.90, 0.25) is Verdict.WORTH
    # Exactly on the border is not proven.
    assert judge(0.25, 0.90, 0.25) is Verdict.OPEN


# The first version chose between equal discounts by luck.
def test_a_tie_goes_to_the_smaller_discount() -> None:
    """A larger discount must be proven better, not only look better."""
    # A generator for three groups of advertisers.
    rng = np.random.default_rng(2)
    # 20% looks slightly better than 10%, but only by noise; 30% is clearly better.
    adjusted = {d: rng.normal(mean, 1, 1_000) for d, mean in ((0.1, 1.0), (0.2, 1.02), (0.3, 2.0))}
    # The tie goes to 10%.
    assert choose([0.1, 0.2], adjusted, 2.0) == 0.1
    # A proven advantage wins.
    assert choose([0.1, 0.2, 0.3], adjusted, 2.0) == 0.3


# A clear answer should not wait for the end.
def test_clear_evidence_ends_the_test_early() -> None:
    """Both a clear win and a clear loss stop before the last look."""
    # A gain far above the target.
    win = run(SMALL, _made(6.0))
    # Launch, and before look four.
    assert (win.action, win.discount) == (Action.LAUNCH, 0.1)
    # The remaining advertisers were saved.
    assert win.look < SMALL.looks
    # A clear loss.
    loss = run(SMALL, _made(-6.0))
    # Full price stays, also early.
    assert (loss.action, loss.discount) == (Action.KEEP, 0.0)
    # The test ended before the last look.
    assert loss.look < SMALL.looks


# "Not proven" in the middle of a test is not a result.
def test_an_unfinished_test_says_continue() -> None:
    """Before the last look an open question means wait; at the last look it means full price."""
    # An effect exactly on the threshold can never be proven.
    halfway = run(SMALL, _made(0.25, SMALL.total // 2))
    # No instruction for the shop yet.
    assert (halfway.action, halfway.look) == (Action.CONTINUE, 2)
    # The same market at the end.
    final = run(SMALL, _made(0.25))
    # No proof means no discount.
    assert (final.action, final.discount) == (Action.KEEP, 0.0)


# Reading before the first planned look is peeking.
def test_too_few_advertisers_are_refused() -> None:
    """The message says how many are needed."""
    # Ten people are far below the first look.
    with pytest.raises(DataError, match="the first look needs"):
        # The rule refuses before computing anything.
        run(SMALL, _made(6.0, 10))


# Adding people until the result is good is a classic mistake.
def test_advertisers_after_the_planned_end_change_nothing() -> None:
    """The size was fixed before the start."""
    # The planned rows.
    planned = _made(0.25)
    # 500 more people with a huge effect, added later.
    extra = np.resize([0.0, 0.1], 500)
    # All rows together.
    longer = Observations(
        # The arms continue in turns.
        np.concatenate([planned.arm, extra]),
        # The late rows would turn the result around.
        np.concatenate([planned.value, extra * 1_000]),
        # No past for anybody.
        np.zeros(len(planned.arm) + 500),
    )
    # The decision is identical.
    assert run(SMALL, longer) == run(SMALL, planned)


# More sales can mean less money.
def test_a_discount_that_sells_more_but_loses_margin_is_not_launched() -> None:
    """The metric is margin; the sales chart cannot overrule it."""
    # A market in which only 20% and 30% are on offer.
    plan = replace(PLAN, arms=(0.0, 0.2, 0.3))
    # One experiment, with the revenue that the chart would show.
    observations, revenue = rows(World(), plan, np.random.default_rng(4))
    # The chart is clearly positive.
    assert revenue[observations.arm == 0.2].mean() > revenue[observations.arm == 0.0].mean() + 3
    # The rule keeps full price.
    assert run(plan, observations).action is Action.KEEP


# A recommendation that changes with the seed is a coin.
def test_the_same_market_gets_the_same_recommendation() -> None:
    """Twelve experiments in one market lead to one launch, or to caution."""
    # New advertisers each time.
    picks = {run(PLAN, rows(World(), PLAN, np.random.default_rng(seed))[0]).discount for seed in range(12)}
    # 20% and 30% never win; full price would be the careful mistake.
    assert picks <= {0.0, 0.1}
    # The good discount is found.
    assert 0.1 in picks


# The way in for data that did not come from the simulation.
def test_the_command_line_reads_a_file_and_refuses_a_bad_one(
    # Folder for the files of this test.
    tmp_path: Path,
    # Reads what was printed.
    capsys: pytest.CaptureFixture[str],
    # Starts the command in the repository.
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A good file gets one instruction; a bad file gets a reason and exit code 2."""
    # The plan is read from the current folder.
    monkeypatch.chdir(Path(__file__).resolve().parents[1])
    # One simulated experiment, saved as a user would save it.
    data, _ = rows(World(), PLAN, np.random.default_rng(5))
    # Column order as documented.
    lines = [",".join(COLUMNS)]
    # The three columns of the simulated experiment, side by side.
    table = zip(data.arm, data.value, data.before, strict=True)
    # One line per advertiser, in order of entry; the past ended a day before the test.
    lines += [f"a{i},{i},{arm},{value},{before},-1" for i, (arm, value, before) in enumerate(table)]
    # The file of the user.
    path = tmp_path / "mine.csv"
    # The encoding is fixed, as in the repository.
    path.write_text("\n".join(lines), encoding="utf-8")
    # Zero is the code for success.
    assert main([str(path)]) == 0
    # The last instruction is in the report.
    assert "Instruction: launch 10.0% off" in capsys.readouterr().out
    # A file that does not exist.
    assert main([str(tmp_path / "missing.csv")]) == 2
    # The reason goes to the error channel.
    assert "Refused" in capsys.readouterr().err


# The built-in study is the first thing that a newcomer sees.
def test_the_built_in_study_prints_one_instruction(
    # Reads what was printed.
    capsys: pytest.CaptureFixture[str],
    # Starts the command in the repository.
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The report shows the plan, the split and the instruction."""
    # The plan is read from the current folder.
    monkeypatch.chdir(Path(__file__).resolve().parents[1])
    # No file name means the built-in market.
    assert main([]) == 0
    # Everything that was printed.
    text = capsys.readouterr().out
    # The fingerprint of the rules must be visible.
    assert PLAN.fingerprint in text
    # Exactly one instruction.
    assert text.count("Instruction:") == 1
