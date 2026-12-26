"""Print the plan, the evidence and one instruction, for the built-in study or for your own file.

What it does: runs the planned looks on the data and explains the answer in plain words.
Who calls it: `python tasks.py up`, or `python tasks.py up my_rows.csv`.
What it returns: exit code 0 with a report, or 2 with the reason for a refusal.

    [rows.csv] or simulated market -> decide.run() -> report() -> screen
                                          |
                                   ExperimentError -> "Refused: ..." and exit code 2
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# sys gives the arguments and the exit code.
import sys

# Paths work the same on all systems.
from pathlib import Path

# Reads and checks a file from the user.
from promotion.data import read_csv

# The rule and the parts of its answer.
from promotion.decide import Action, Decision, run

# The built-in study.
from promotion.demo import PLAN, experiment

# Every refusal of this project has this parent.
from promotion.errors import ExperimentError

# The market of the built-in study.
from promotion.market import World

# The rules of the test.
from promotion.plan import Plan, load


# Text for people; numbers for machines are in docs/results.json.
def report(plan: Plan, decision: Decision) -> str:
    """Return the report as one text."""
    # Lines collect here and are joined at the end.
    lines = [
        # The fingerprint proves which rules were used.
        f"Plan {plan.fingerprint}: {plan.per_arm} advertisers per arm, {plan.looks} looks, {plan.days} days",
        # The smallest useful gain is part of the question.
        f"A discount must earn more than {plan.minimum_effect:+.2f} margin per advertiser in 28 days",
        # The split comes before any effect.
        f"Look {decision.look} of {plan.looks}, {decision.read} advertisers, split p = {decision.split:.2f}",
        # Air before the table.
        "",
        # Header of the table.
        "discount   margin   interval for all looks   verdict",
    ]
    # One line per discount.
    for arm in decision.arms:
        # The sign is always shown, so a loss cannot be missed.
        interval = f"[{arm.low:+.2f}, {arm.high:+.2f}]"
        # Fixed widths keep the columns straight.
        lines.append(f"{arm.discount:>8.1%}   {arm.effect.difference:+6.2f}   {interval:<22}   {arm.verdict}")
    # A launch needs the size of the discount beside it.
    target = f" {decision.discount:.1%} off" if decision.action is Action.LAUNCH else ""
    # The instruction is the last line, where the eye ends.
    return "\n".join([*lines, "", f"Instruction: {decision.action}{target}"])


# Thin on purpose: reading, deciding and printing are separate.
def main(arguments: list[str]) -> int:
    """Run the report and return the exit code."""
    # Refusals become one clear sentence instead of a stack trace.
    try:
        # The rules come first, always.
        plan = load(PLAN)
        # A file name replaces the built-in market.
        rows = read_csv(Path(arguments[0])) if arguments else experiment(plan, World())[0]
        # Decide and show.
        print(report(plan, run(plan, rows)))
    # Unsafe data and missing files end here.
    except (ExperimentError, OSError) as refusal:
        # Errors go to their own channel, so scripts can separate them.
        print(f"Refused: {refusal}", file=sys.stderr)
        # Two means "not analysed", which differs from "keep full price".
        return 2
    # The next step for a curious reader.
    print("\nThe page with figures and simulator: docs/index.html (open it in a browser)")
    # Success for the shell.
    return 0


# Runs only as a script, never on import.
if __name__ == "__main__":
    # The words after the module name are the arguments.
    sys.exit(main(sys.argv[1:]))
