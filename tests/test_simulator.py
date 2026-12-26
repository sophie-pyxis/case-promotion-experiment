"""Prove that the simulator on the page computes the same as Python.

What it does: sends many premises to simulator.js through node and compares every number.
Who calls it: pytest; the test is skipped, with a message, on a computer without node.
What it returns: nothing; a failed assertion stops the CI.

    premises -> Python (World, Plan) --+--> equal?
             -> node (simulator.js) ---+
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# All combinations of the premises.
import itertools

# The language that both sides understand.
import json

# Finds node on the computer.
import shutil

# Runs node as a separate program.
import subprocess

# replace makes a changed copy of a frozen plan.
from dataclasses import replace

# Paths work the same on all systems.
from pathlib import Path

# pytest compares approximate numbers.
import pytest

# The world with a known truth.
from promotion.market import World

# The plan and its reader.
from promotion.plan import load

# The repository is the folder above tests/.
ROOT = Path(__file__).resolve().parents[1]
# Path of node, or nothing.
NODE = shutil.which("node")
# The names of the sliders, in the order used below.
NAMES = ("baseline", "discount", "lift", "margin", "borrowed", "traffic", "looks")


# The Python answer for one set of premises.
def _expected(premises: dict[str, float]) -> dict[str, float]:
    """Return the numbers that the page must show."""
    # The discount and its growth in orders.
    discount, lift = premises["discount"], premises["lift"]
    # The market with these premises.
    world = World(
        # Orders per advertiser.
        rate=premises["baseline"],
        # Cost is what margin leaves over.
        cost=1 - premises["margin"],
        # Share of moved orders.
        borrowed=premises["borrowed"],
        # Full price and one discount.
        lifts={0.0: 0.0, discount: lift},
    )
    # The truth, split by cause.
    parts = world.parts(discount)
    # Noise at full price and its link with the past.
    deviation, correlation = world.spread_of_value(0.0)
    # The rules of the repository, for two arms.
    plan = load(ROOT / "plan.toml")
    # Distance between truth and threshold; a loss is as provable as a gain.
    distance = abs(parts.total - plan.minimum_effect)
    # The plan that this question needs.
    asked = replace(
        # Start from the file.
        plan,
        # One discount against full price.
        arms=(0.0, discount),
        # The slider of the looks.
        looks=int(premises["looks"]),
        # The slider of the traffic.
        daily_traffic=int(premises["traffic"]),
        # The size depends on the distance only.
        target_effect=plan.minimum_effect + distance,
        # Noise of this market.
        deviation=deviation,
        # Help from the past in this market.
        correlation=correlation,
    )
    # The same names as in the JavaScript answer.
    return {
        # Margin on new orders.
        "extra": parts.extra,
        # Discount on existing demand.
        "given": parts.given,
        # Margin missing later.
        "borrowed": parts.borrowed,
        # The number that decides.
        "total": parts.total,
        # What the chart shows.
        "revenue": world.revenue_effect(discount),
        # Sample size of each arm.
        "perArm": asked.per_arm,
        # Length on the calendar.
        "days": asked.days,
    }


# A skip is visible in the report, so nobody believes that it was checked.
@pytest.mark.skipif(NODE is None, reason="node is not installed; the simulator was not compared")
def test_the_page_and_python_agree() -> None:
    """Sixty-four corners of the premises give the same seven numbers."""
    # Two values per slider, far from each other; three looks settings share the last place.
    grid = itertools.product((0.2, 1.2), (0.05, 0.3), (0.1, 0.9), (0.3, 0.8), (0.0, 0.5), (300, 4_000))
    # Looks change with the position, so all sizes of the table are used.
    cases = [dict(zip(NAMES, (*case, 1 + index % 30), strict=True)) for index, case in enumerate(grid)]
    # The table that Python wrote for the page.
    table = json.loads((ROOT / "docs" / "results.json").read_text(encoding="utf-8"))["looks"]
    # A small program that answers all cases at once.
    program = (
        # The file that the page uses, unchanged.
        f"const {{ answer }} = require({json.dumps(str(ROOT / 'docs' / 'site' / 'simulator.js'))});"
        # Cases come from standard input, answers go to standard output.
        "const { cases, table } = JSON.parse(require('fs').readFileSync(0, 'utf8'));"
        # One answer per case.
        "console.log(JSON.stringify(cases.map((p) => answer(p, table))));"
    )
    # Data on standard input avoids limits on the length of a command.
    sent = json.dumps({"cases": cases, "table": table})
    # The type checker cannot see that skipif already excluded None.
    assert NODE is not None
    # A failure in node must fail the test.
    done = subprocess.run([NODE, "-e", program], input=sent, capture_output=True, text=True, check=True, timeout=60)
    # Compare case by case.
    for premises, shown in zip(cases, json.loads(done.stdout), strict=True):
        # The Python side.
        for name, value in _expected(premises).items():
            # Rounding of the table and of whole weeks allows a tiny difference.
            slack = {"perArm": max(1.0, value * 1e-4), "days": 7 if value > 5_000 else 0}.get(name, 1e-9)
            # The message shows the premises that disagree.
            assert shown[name] == pytest.approx(value, abs=slack), (name, premises)
