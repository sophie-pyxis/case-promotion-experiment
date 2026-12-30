"""Draw every figure and write the page, from the stored results.

What it does: turns docs/results.json into docs/img/*.svg and docs/index.html.
Who calls it: `python tasks.py docs`; tests/test_docs.py calls build() to find stale files.
What it returns: build() returns file names with their content; main() writes both languages.

    docs/results.json --+--> figures() -> docs/img/*.svg --+
    docs/site/* --------+                                  +--> page() -> docs/index.html, docs/pt/index.html
    source files ----------------------------------------- +
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# The results are stored as JSON.
import json

# Paths work the same on all systems.
from pathlib import Path

# Results hold numbers, texts and nested dictionaries.
from typing import Any

# The language of figures and page.
import words

# The engine that refuses unreadable figures.
from figures import INK, INK_SOFT, KINDS, Figure, sequence

# The opening scene.
from hero import scene

# The template of the page.
from page import Page, render

# The repository is the folder above tools/.
ROOT = Path(__file__).resolve().parents[1]
# Every number in the documents comes from this file.
DATA: dict[str, Any] = json.loads((ROOT / "docs" / "results.json").read_text(encoding="utf-8"))
# Address of the repository.
REPO = "https://github.com/sophie-pyxis/case-promotion-experiment"
# Article with the picture that is used on the page.
ARTICLE = "https://dev.to/sophie-pyxis/six-sigma-o-que-um-grafico-de-controle-revela-quando-a-media-parece-estavel-3klg"


# One way to write a share, so the same number never has two forms.
def percent(value: float) -> str:
    """Return a share as a percentage with one decimal."""
    # One decimal matches the simulation error.
    return f"{value * 100:.1f}%"


# Money always has a sign: a loss must be visible.
def money(value: float) -> str:
    """Return an amount with its sign and two decimals."""
    # The real minus sign is as wide as the plus sign.
    return f"{value:+.2f}".replace("-", "\u2212")


# Bars to both sides of zero show gains and losses on one scale.
def signed_bar(figure: Figure, zero: float, y: float, value: float, scale: float, kind: str, label: str = "") -> None:
    """Draw one bar from zero, with its value at the end."""
    # A loss grows to the left.
    left = zero if value >= 0 else zero + value * scale
    # The bar breathes; its length never changes.
    figure.raw(
        # Place and size follow the value.
        f'<rect class="breathe" x="{left:g}" y="{y:g}" width="{max(abs(value) * scale, 2):g}" height="22" rx="4" '
        # Colour says what kind of number it is.
        f'fill="{KINDS[kind]}" fill-opacity=".88"/>'
    )
    # The number stands outside the bar, on the side where it ends.
    end, anchor = (zero + value * scale + 8, "start") if value >= 0 else (left - 8, "end")
    # Bold, because the number is the message.
    figure.text(end, y + 16, label or money(value), 13.5, INK, bold=True, anchor=anchor)


# Texts for people read better as a table than as nested brackets.
def cells(text: str) -> list[list[str]]:
    """Split a small text table into rows and cells; the vertical bar separates the cells."""
    # Empty lines only give air.
    lines = [line for line in text.strip().splitlines() if line.strip()]
    # Spaces around a cell are layout, not content.
    return [[cell.strip() for cell in line.split("|")] for line in lines]


# A figure is easier to change when all its boxes stand under each other.
def place(figure: Figure, layout: str) -> None:
    """Draw one box per line: name | x y w h | kind | label | sub | icon; a star marks the focus."""
    # Each line of the layout is one box.
    for name, size, kind, label, sub, icon in cells(layout):
        # Four numbers: left, top, width, height.
        x, y, w, h = map(float, size.split())
        # The star is a mark for this function, not part of the name.
        figure.box(name.strip("*"), x, y, w, h, kind, label, sub, icon=icon, focus=name.startswith("*"))


# The opening scene has a title and no other words.
def hero() -> Figure:
    """Return the two stalls at dusk."""
    # Short words, because the scene speaks.
    figure = Figure(
        # Name of the file.
        "hero",
        # The finding in one sentence.
        "The busiest stall is not always the one that earns more",
        # Kind of drawing.
        "Scene",
        # What the parts mean.
        "Two stalls differ only in price. The curtain hides the scales until closing time.",
        # For people who do not see the picture.
        "Two market stalls at dusk. The right one has a crowd and loses coins through a hole in its counter. "
        # The central idea in words.
        "Coins from both flow to a pair of scales behind a red curtain, under a clock.",
        # The height of the scene.
        height=430,
    )
    # All shapes come from one function.
    figure.raw(scene())
    # Drawn like any other figure.
    return figure


# The answer of the project in one picture.
def trap() -> Figure:
    """Compare what the sales chart and the margin say about each discount."""
    # True effects: this is about the market, not about one sample.
    truth = DATA["truth"]
    # Room for three pairs of bars.
    figure = Figure(
        # Name of the file.
        "trap",
        # The finding with its number.
        f"Every discount lifts revenue, but only 10% earns more margin: {money(truth['10%']['margin'])} per advertiser",
        # Kind of drawing.
        "Chart of the true effects",
        # How to read the two colours.
        "Gold is net revenue while the offer is open. Green or red is margin in 28 days. Right of the line is a gain.",
        # For people who do not see the picture.
        "Revenue rises for 10%, 20% and 30% off. Margin rises for 10%, is about zero for 20% and falls for 30%.",
        # Three groups of two bars.
        height=290,
    )
    # Zero sits where losses still have room.
    zero, scale = 330.0, 38.0
    # The line that separates gain from loss.
    figure.raw(
        # Dashes mark a reference, not data.
        f'<line x1="{zero}" y1="4" x2="{zero}" y2="262" stroke="{INK_SOFT}" stroke-dasharray="3 4"/>',
        # The line belongs under the bars.
        behind=True,
    )
    # One group per discount.
    for index, (name, parts) in enumerate(truth.items()):
        # Top of the group.
        y = 14 + index * 88
        # The discount is the name of the group.
        figure.text(24, y + 32, f"{name} off", 17, INK, bold=True)
        # What the sales chart shows.
        signed_bar(figure, zero, y, parts["revenue"], scale, "gold")
        # What is left in the shop.
        signed_bar(figure, zero, y + 30, parts["margin"], scale, "core" if parts["margin"] > 0.25 else "risk")
    # Ready for the check.
    return figure


# Why 20% off fails although it sells most.
def causes() -> Figure:
    """Split the effect of 20% off into its three causes."""
    # The discount with the best revenue.
    parts = DATA["truth"]["20%"]
    # Four steps from good news to the result.
    figure = Figure(
        # Name of the file.
        "causes",
        # The finding with its numbers.
        f"20% off earns {money(parts['extra'])} on new orders and gives all of it back",
        # Kind of drawing.
        "Waterfall chart",
        # How to read the steps.
        "Each bar starts where the one above ended. The last bar is what remains per advertiser in 28 days.",
        # For people who do not see the picture.
        "New orders add margin. The discount on orders that would come anyway and the orders that were only "
        # The second half of the description.
        "moved forward take it away again.",
        # Four rows of bars.
        height=236,
    )
    # Zero and scale of the waterfall.
    zero, scale = 380.0, 40.0
    # Where the next bar starts.
    level = 0.0
    # The three causes in the order of the money.
    rows = [
        # The only gain.
        ("Margin on extra orders", parts["extra"], "core"),
        # Cannibalisation: a gift to demand that existed.
        ("Discount on orders that come anyway", parts["given"], "risk"),
        # Pull-forward: sales borrowed from later weeks.
        ("Orders only moved forward in time", parts["borrowed"], "source"),
    ]
    # Zero is the reference for the result.
    figure.raw(
        # Dashes mark a reference, not data.
        f'<line x1="{zero}" y1="4" x2="{zero}" y2="222" stroke="{INK_SOFT}" stroke-dasharray="3 4"/>',
        # The line belongs under the bars.
        behind=True,
    )
    # One step per cause.
    for index, (label, value, kind) in enumerate(rows):
        # Rows have equal distance.
        y = 14 + index * 54
        # The cause in words.
        figure.text(24, y + 20, label, 14, INK_SOFT)
        # The bar covers the distance from the old level to the new one.
        left = zero + min(level, level + value) * scale
        # The bar breathes; its length never changes.
        figure.raw(
            # Width is the size of the step.
            f'<rect class="breathe" x="{left:g}" y="{y}" width="{abs(value) * scale:g}" height="30" rx="4" fill="{KINDS[kind]}"/>'
        )
        # The number stands inside the bar, in dark letters on a bright colour.
        figure.text(left + abs(value) * scale / 2, y + 20, money(value), 14, "#0b0a09", bold=True, anchor="middle")
        # The next bar starts here.
        level += value
    # The result row.
    figure.text(24, 196, "What is left", 15, INK, bold=True)
    # Almost nothing, slightly negative.
    signed_bar(figure, zero, 180, parts["margin"], scale, "risk")
    # Ready for the check.
    return figure


# The central trap of experimentation.
def peeking() -> Figure:
    """Show how the error grows with each look, and how the plan holds it."""
    # Exact values for one to thirty looks.
    looks = DATA["looks"]
    # The simulated check of the same numbers.
    measured = DATA["validation"]["looking"]
    # Title with the simulated value.
    figure = Figure(
        # Name of the file.
        "peeking",
        # The finding with its numbers.
        f"Twenty looks turn a 5% risk into {percent(measured['twenty looks'][0])}; planned limits keep it at "
        # The remedy in the same sentence.
        f"{percent(measured['alpha spending'][0])}",
        # Kind of drawing.
        "Chart of exact values with simulated points",
        # How to read lines and circles.
        "Red: every look uses the usual 95% limit. Green: limits from the plan. Circles: 10,000 simulated tests with no real effect.",
        # For people who do not see the picture.
        "The chance of a false finding climbs from 5% with one look to 28% with thirty looks. The planned limits stay flat at 5%.",
        # Plot area and axis texts.
        height=310,
    )
    # Place and size of the plot.
    x, y, w, h = 70, 34, 650, 220
    # Marks across: number of looks.
    x_ticks = [((k - 1) / 29, str(k)) for k in (1, 5, 10, 15, 20, 25, 30)]
    # Marks upwards: share of false findings.
    y_ticks = [(k / 6, f"{k * 5}%") for k in range(7)]
    # Grid and names of the axes.
    figure.axes(x, y, w, h, x_ticks, y_ticks, "Times the team looks at the result", "Tests with a false finding")
    # The careless habit.
    figure.line(x, y, w, h, [(row[0], row[1]) for row in looks], "risk", (1, 30), (0, 0.30))
    # The planned rule.
    figure.line(x, y, w, h, [(1, 0.05), (30, 0.05)], "core", (1, 30), (0, 0.30))
    # Simulated points: number of looks, value and colour.
    points = [
        # One look at the end.
        (1, measured["one look"][0], "risk"),
        # Five careless looks.
        (5, measured["five looks"][0], "risk"),
        # Twenty careless looks.
        (20, measured["twenty looks"][0], "risk"),
        # Twenty planned looks.
        (20, measured["alpha spending"][0], "core"),
    ]
    # One circle per study.
    for count, value, kind in points:
        # The place on the canvas.
        px, py = x + (count - 1) / 29 * w, y + h - value / 0.30 * h
        # A ring with a dark centre stands out from the line.
        figure.raw(
            # Colour repeats the line that the point checks.
            f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6.5" fill="#0b0a09" stroke="{KINDS[kind]}" stroke-width="3"/>'
        )
    # Name of the red line, near its end.
    figure.text(300, y + 22, "the usual limit, every time", 13.5, KINDS["risk"], bold=True)
    # Name of the green line, above it.
    figure.text(500, y + h - 48, "limits from the plan", 13.5, KINDS["core"], bold=True)
    # Ready for the check.
    return figure


# Four habits that produce findings out of nothing.
def habits() -> Figure:
    """Compare common mistakes with their remedy, all measured on tests with no effect."""
    # All rates come from the validation studies.
    checks = DATA["validation"]
    # Mistake and remedy side by side: label, study, name of the rate.
    names = cells("""
        Twenty looks, usual limit | looking  | twenty looks    | Twenty looks, planned  | alpha spending
        Weekly rows as people     | unit     | weekly rows     | One row per advertiser | one row per advertiser
        Best of twenty segments   | segments | each on its own | With Holm correction   | Holm correction
    """)
    # Replace each name by its measured share.
    pairs = [(wrong, checks[study][bad][0], right, checks[study][good][0]) for wrong, study, bad, right, good in names]
    # Title with the largest mistake.
    figure = Figure(
        # Name of the file.
        "habits",
        # The finding with its number.
        f"Search twenty segments and you find a winner {percent(pairs[2][1])} of the time, when there is none",
        # Kind of drawing.
        "Chart of simulated error rates",
        # How to read the pairs.
        "Each pair is one mistake (red) and its remedy (green). All tests have no real effect, so 5% is the promise.",
        # For people who do not see the picture.
        "Three mistakes raise false findings to between 15% and 65%. Each remedy brings them back to about 5%.",
        # Three pairs of bars.
        height=252,
    )
    # Pairs stand apart from each other.
    for index, (wrong, high, right, low) in enumerate(pairs):
        # The mistake above its remedy.
        rows = [(wrong, high, percent(high), "risk"), (right, low, percent(low), "core")]
        # One scale for all pairs, or the lengths could not be compared.
        figure.bars(20, 10 + index * 84, 720, rows, label_width=210, top=0.70)
    # Ready for the check.
    return figure


# The one experiment of the story, as the rule sees it.
def verdicts() -> Figure:
    """Show the interval of each discount against the smallest useful gain."""
    # Results of the experiment.
    result = DATA["experiment"]
    # Title with the instruction.
    figure = Figure(
        # Name of the file.
        "verdicts",
        # The finding in words.
        f"Only 10% off is proven to pay: at least {money(result['arms']['10%']['low'])} margin per advertiser",
        # Kind of drawing.
        "Chart of estimates with intervals",
        # How to read the bars.
        "The dot is the estimate, the bar what the data still allows. A bar fully right of the gold line is a launch.",
        # For people who do not see the picture.
        "The interval of 10% lies above the smallest useful gain of 0.25. The interval of 20% contains it. "
        # The third discount.
        "The interval of 30% lies far below it.",
        # Three rows and an axis.
        height=262,
    )
    # Scale of the margin axis.
    zero, scale = 505.0, 74.0
    # One quiet line per unit of margin.
    for unit in range(-5, 3):
        # Place of the unit.
        px = zero + unit * scale
        # The line stays behind the data.
        figure.raw(f'<line x1="{px:g}" y1="20" x2="{px:g}" y2="210" stroke="#3a302a"/>', behind=True)
        # The value under the line.
        figure.text(px, 230, f"{unit:+d}".replace("-", "\u2212") if unit else "0", 13, INK_SOFT, anchor="middle")
    # The smallest useful gain, written in the plan.
    limit = zero + 0.25 * scale
    # Gold means agreed by the business.
    figure.raw(
        # Dashes mark a reference, not data.
        f'<line x1="{limit:g}" y1="20" x2="{limit:g}" y2="210" stroke="{KINDS["gold"]}" stroke-width="2.5" stroke-dasharray="6 4"/>'
    )
    # The name of the gold line.
    figure.text(limit + 8, 14, "smallest useful gain, +0.25", 13, KINDS["gold"], bold=True)
    # Colour of each verdict.
    kinds = {"worth it": "core", "still open": "external", "not worth it": "risk"}
    # One row per discount.
    for index, (name, arm) in enumerate(result["arms"].items()):
        # Middle of the row.
        y = 52 + index * 60
        # Colour by verdict.
        colour = KINDS[kinds[arm["verdict"]]]
        # The discount and its verdict.
        figure.text(20, y - 2, f"{name} off", 15, INK, bold=True)
        # The verdict repeats the colour in words.
        figure.text(20, y + 17, arm["verdict"], 13, colour)
        # Ends of the interval on the canvas.
        left, right = zero + arm["low"] * scale, zero + arm["high"] * scale
        # The interval as a thick bar.
        figure.raw(
            # From the lowest to the highest effect.
            f'<rect class="breathe" x="{left:g}" y="{y - 7}" width="{right - left:g}" height="14" rx="7" fill="{colour}" fill-opacity=".55"/>'
        )
        # The estimate as a dot on the bar.
        figure.raw(
            # A dark ring separates the dot from the bar.
            f'<circle cx="{zero + arm["effect"] * scale:g}" cy="{y}" r="7" fill="{colour}" stroke="#0b0a09" stroke-width="2"/>'
        )
    # What the axis measures.
    figure.text(380, 254, "28-day margin per advertiser, against full price", 13, INK_SOFT, anchor="middle")
    # Ready for the check.
    return figure


# Who does what, and when nobody may look.
def timeline() -> Figure:
    """Show one test from plan to instruction as a sequence."""
    # Length comes from the plan.
    figure = Figure(
        # Name of the file.
        "sequence",
        # The finding with its number.
        f"All rules are fixed before day 1 of {DATA['plan']['days']}, and nobody reads between two looks",
        # Kind of drawing.
        "Sequence",
        # How to read the arrows.
        "Read from top to bottom. Solid arrows are actions, dashed arrows are answers.",
        # For people who do not see the picture.
        "The team writes the plan. The shop asks for an arm for each advertiser. Complete advertisers reach the rule, "
        # The rest of the story.
        "which checks the split, removes noise, compares and returns one instruction.",
        # Head plus eight rows.
        height=478,
    )
    # Columns from left to right: name, words and colour.
    actors = cells("""
        team | Pricing team  | person
        shop | Shop          | app
        rule | Decision rule | core
        data | Margin data   | data
    """)
    # Steps in time order: from, to, words and style; a step to itself is work inside one column.
    steps = cells("""
        team | rule | plan.toml: size, looks, minimum gain | call
        shop | shop | hash of advertiser gives the arm     |
        shop | data | orders, price, cost for 28 days      | call
        data | rule | complete rows                        | call
        rule | rule | is the split fair?                   |
        rule | rule | remove noise, compare                |
        rule | team | continue: wait for the next look     | reply
        rule | team | launch 10% or keep full price        | reply
    """)
    # The kit wants tuples of fixed length.
    sequence(figure, [(a, b, c) for a, b, c in actors], [(a, b, c, d) for a, b, c, d in steps])
    # Ready for the check.
    return figure


# A test is always in exactly one of these states.
def states() -> Figure:
    """Show the life of a test and its only ways out."""
    # Three ends, two of them useful.
    figure = Figure(
        # Name of the file.
        "states",
        # The finding as a sentence.
        "A test has three ways to end, and running out of patience is not one of them",
        # Kind of drawing.
        "State diagram",
        # How to read the boxes.
        "Boxes are states, arrows are the only allowed moves. The last look always ends the test.",
        # For people who do not see the picture.
        "From planned to running to a look. A look returns to running, or ends in launch, full price or refused.",
        # Room for three levels.
        height=400,
    )
    # The only moment with numbers is the look in the middle; three ends stand below it.
    place(
        # The figure that receives the boxes.
        figure,
        # One line per box.
        """
        planned | 40 20 200 70   | gold     | Planned         | rules and size are fixed     | file
        running | 500 20 220 70  | app      | Running         | results stay closed          | clock
        *look   | 270 160 220 76 | control  | Planned look    | split first, then effects    | shield
        refused | 20 310 210 74  | risk     | Refused         | find the lost advertisers    | warning
        launch  | 275 310 210 74 | core     | Launch          | the smallest proven discount | tick
        keep    | 530 310 210 74 | external | Keep full price | no discount is proven        | tick
        """,
    )
    # The first advertiser enters.
    figure.arrow("planned", "running", "first advertiser", out="right", into="left")
    # Enough advertisers are complete.
    figure.arrow("running", "look", "enough complete", out="bottom", into="right", in_at=0.72)
    # Not decided yet, and looks are left.
    figure.arrow("look", "running", "still open", out="top", into="left", in_at=0.85, side="below", dashed=True)
    # The gate failed.
    figure.arrow("look", "refused", "unfair split", out="left", into="top", kind="risk")
    # At least one discount is worth it.
    figure.arrow("look", "launch", "proven")
    # Nothing proven at the end.
    figure.arrow("look", "keep", "last look, no proof", out="bottom", into="top", out_at=0.85, via=274)
    # Ready for the check.
    return figure


# Who uses the system and what it touches.
def context() -> Figure:
    """Show people and systems around the decision rule."""
    # The title names the role of the project.
    figure = Figure(
        # Name of the file.
        "context",
        # The finding as a sentence.
        "One rule stands between the sales chart and the price list",
        # Kind of drawing.
        "Context (C4, level 1)",
        # How to read the colours.
        "Pink is people, grey is outside this project, green is what this project builds.",
        # For people who do not see the picture.
        "The pricing team writes the plan and receives one instruction. The shop supplies rows. The finance team owns cost.",
        # Room for three levels.
        height=390,
    )
    # People above, the project in the middle, other systems below.
    place(
        # The figure that receives the boxes.
        figure,
        # One line per box.
        """
        team    | 270 14 220 74  | person   | Pricing team         | owns the decision             | person
        *rule   | 260 158 240 84 | core     | Promotion experiment | plan, checks and decision rule | graph
        shop    | 20 304 220 74  | external | Online shop          | shows prices, records orders  | window
        finance | 520 304 220 74 | external | Finance              | owns the cost per order       | chart
        """,
    )
    # The question goes down.
    figure.arrow("team", "rule", "plan before the start", out_at=0.25, in_at=0.27, side="left")
    # The answer comes back.
    figure.arrow("rule", "team", "one instruction", out="top", into="bottom", out_at=0.75, in_at=0.77, dashed=True)
    # Down the left side: the shop receives the arm; the shift moves the words under the project.
    down: dict[str, Any] = {"out": "left", "into": "top", "out_at": 0.35, "in_at": 0.6, "label_shift": 24}
    # The assignment goes to the shop.
    figure.arrow("rule", "shop", "arm for each advertiser", **down)
    # Back up under the project: the shift keeps the words away from the line on the left.
    back: dict[str, Any] = {"out": "right", "into": "bottom", "in_at": 0.3, "side": "below", "label_shift": 20}
    # The outcomes return as rows.
    figure.arrow("shop", "rule", "one row per advertiser", **back)
    # Without cost there is only revenue.
    figure.arrow("finance", "rule", "cost of serving", out="top", into="right", in_at=0.5)
    # Ready for the check.
    return figure


# How the code is divided.
def modules() -> Figure:
    """Show the modules and the direction of their calls."""
    # Pure functions in the middle, files at the edge.
    figure = Figure(
        # Name of the file.
        "modules",
        # The finding as a sentence.
        "The same rule serves the study, the 1,000-fold simulation and your own file",
        # Kind of drawing.
        "Components (C4, level 3)",
        # How to read the arrows.
        "Solid arrows show who calls whom, the dashed one brings simulated rows. Green modules need no network and no clock.",
        # For people who do not see the picture.
        "Main, demo and validation call decide. Decide uses data, estimate and plan. Plan uses sequential.",
        # Room for four levels.
        height=470,
    )
    # Callers on top, the rule in the middle, its helpers below.
    place(
        # The figure that receives the boxes.
        figure,
        # One line per box.
        """
        main       | 20 14 220 70   | app     | __main__.py   | report for people          | window
        demo       | 270 14 220 70  | app     | demo.py       | writes results.json        | chart
        validation | 520 14 220 70  | control | validation.py | is the method right?       | shield
        *decide    | 270 150 220 74 | core    | decide.py     | looks and instruction      | graph
        data       | 20 280 220 74  | core    | data.py       | rows and split             | shield
        estimate   | 270 280 220 74 | core    | estimate.py   | CUPED and intervals        | chart
        plan       | 520 280 220 74 | core    | plan.py       | size, looks, days          | file
        sequential | 520 390 220 70 | core    | sequential.py | limits for each look       | clock
        market     | 20 390 220 70  | source  | market.py     | a market with known truth  | globe
        """,
    )
    # People use the rule.
    figure.arrow("main", "decide", out="bottom", into="left", in_at=0.35)
    # The study uses the rule.
    figure.arrow("demo", "decide", "run()")
    # The simulation uses exactly the same rule.
    figure.arrow("validation", "decide", out="bottom", into="right", in_at=0.35)
    # Checked rows first.
    figure.arrow("decide", "data", out="bottom", into="top", out_at=0.2, via=252)
    # Then the comparison.
    figure.arrow("decide", "estimate", "compare()", label_shift=15)
    # With the limits of the plan.
    figure.arrow("decide", "plan", out="bottom", into="top", out_at=0.8, via=252)
    # Limits come from the integration.
    figure.arrow("plan", "sequential", "limits()", side="left")
    # The market stands in for the shop.
    figure.arrow("market", "data", "rows", out="top", into="bottom", dashed=True)
    # Ready for the check.
    return figure


# The rule on one page, for the wall of the team.
def rule() -> Figure:
    """Show the decision rule as questions in a fixed order."""
    # Three questions and four answers.
    figure = Figure(
        # Name of the file.
        "rule",
        # The finding as a sentence.
        "Three questions in a fixed order lead to one instruction",
        # Kind of drawing.
        "Decision diagram",
        # How to read it.
        "Start at the top. Lime boxes are questions, the boxes on the right are answers.",
        # For people who do not see the picture.
        "Is the split fair? Is every discount decided, or is this the last look? Is any interval above the minimum gain? "
        # What a tie does.
        "If several are, the smallest wins unless a larger one is proven better.",
        # Four rows of content.
        height=446,
    )
    # Questions on the left, from top to bottom; answers that end the reading on the right.
    place(
        # The figure that receives the boxes.
        figure,
        # One line per box.
        """
        split   | 40 14 320 74   | control  | Is the split fair?               | probability above 0.001            | shield
        closed  | 40 134 320 74  | control  | Is every discount decided?       | or is this the last look           | clock
        above   | 40 254 320 74  | control  | Is an interval above the minimum? | the whole bar, not only the dot   | chart
        *launch | 40 366 320 70  | core     | Launch the smallest proven discount | a larger one must be proven better |
        stop    | 510 14 230 74  | risk     | Refuse                           | repair the data first              | warning
        wait    | 510 134 230 74 | app      | Continue                         | close the dashboard                | retry
        keep    | 510 254 230 74 | external | Keep full price                  | the discount has to prove itself   | tick
        """,
    )
    # A fair split goes on.
    figure.arrow("split", "closed", "yes")
    # A decided test goes on.
    figure.arrow("closed", "above", "yes")
    # A proven gain ends in a launch.
    figure.arrow("above", "launch", "yes")
    # An unfair split ends here.
    figure.arrow("split", "stop", "no", out="right", into="left", kind="risk")
    # An open test waits.
    figure.arrow("closed", "wait", "no", out="right", into="left")
    # No proof, no discount.
    figure.arrow("above", "keep", "no", out="right", into="left")
    # Ready for the check.
    return figure


# What one row means, and what it feeds.
def model() -> Figure:
    """Show the input row, the plan and the decision."""
    # Two inputs and one output.
    figure = Figure(
        # Name of the file.
        "model",
        # The finding as a sentence.
        "One advertiser is one row, because chance was applied to advertisers",
        # Kind of drawing.
        "Data model",
        # How to read the tables.
        "Left of each row is the column name, right of it the meaning. Dots move from input to output.",
        # For people who do not see the picture.
        "An input row has advertiser, day, discount, margin, past margin and its closing day. Rows and plan give a decision.",
        # Room for two levels.
        height=410,
    )
    # The file that a user can bring; margin_before is the covariate of CUPED.
    rows = """
        advertiser    | unique, one row
        day           | day of entry
        discount      | assigned share
        margin        | 28 days, 0 if no order
        margin_before | 56 days before
        before_until  | must be before day
    """
    # The contract, agreed by the business before the start.
    rules = """
        arms           | 0, 10, 20, 30%
        alpha, power   | 5%, 80%
        minimum_effect | +0.25
        target_effect  | +1.50
        looks          | 5
        salt           | new for each test
    """
    # The answer, with everything that is needed to question it.
    answer = """
        action, discount | the instruction
        look, read       | where it stopped
        split            | probability of the split
        arms             | estimate, interval, verdict
    """
    # Input on the left.
    figure.table("row", 16, 14, 350, "data", "rows.csv", [(a, b) for a, b in cells(rows)])
    # Rules on the right.
    figure.table("plan", 400, 14, 344, "gold", "plan.toml", [(a, b) for a, b in cells(rules)])
    # The result below both.
    figure.table("decision", 190, 254, 380, "core", "Decision", [(a, b) for a, b in cells(answer)])
    # Rows are the evidence.
    figure.arrow("row", "decision", in_at=0.2)
    # The plan holds the rules.
    figure.arrow("plan", "decision", in_at=0.8)
    # Ready for the check.
    return figure


# Bad input must end in a sentence, not in a number.
def failures() -> Figure:
    """Show the faults that are refused and how to recover."""
    # Four faults in, one way out.
    figure = Figure(
        # Name of the file.
        "failures",
        # The finding as a sentence.
        "Four faults that once gave a confident answer now stop with a reason",
        # Kind of drawing.
        "Failure and recovery",
        # How to read the rows.
        "Left: the fault. Middle: what is said. Right: how to repair it.",
        # For people who do not see the picture.
        "An empty arm, a missing value, a repeated advertiser and a late covariate are refused, each with its repair.",
        # Four rows of content.
        height=376,
    )
    # Fault, name of the error, its words, and the repair.
    rows = cells("""
        One arm is empty      | BalanceError | arms not equal  | repair the assignment, start again
        A margin is missing   | DataError    | missing numbers | find the lost orders
        An advertiser repeats | DataError    | rows repeat     | add up to one row each
        Past ends after entry | DataError    | after entry     | close the past before day 1
    """)
    # One row per fault.
    for index, (fault, error, reason, repair) in enumerate(rows):
        # Rows have equal distance.
        y = 10 + index * 92
        # What went wrong.
        figure.box(f"f{index}", 14, y, 208, 72, "risk", fault, icon="warning")
        # What the reader sees.
        figure.box(f"m{index}", 276, y, 208, 72, "control", error, reason, icon="shield")
        # What to do.
        figure.box(f"r{index}", 538, y, 208, 72, "core", "Repair", repair, icon="retry")
        # The gate finds it.
        figure.arrow(f"f{index}", f"m{index}", out="right", into="left", kind="risk")
        # The message leads to the repair.
        figure.arrow(f"m{index}", f"r{index}", out="right", into="left")
    # Ready for the check.
    return figure


# The most tempting mistake with variance reduction.
def covariate() -> Figure:
    """Compare a covariate from before the offer with one from during the offer."""
    # Averages from 4,000 simulated tests.
    checks = DATA["validation"]["intervals"]
    # Title with the wrong estimate.
    figure = Figure(
        # Name of the file.
        "covariate",
        # The finding with its numbers.
        f"A covariate measured during the offer turns a gain of {money(checks['truth'])} into {money(checks['mean late'])}",
        # Kind of drawing.
        "Before and after",
        # How to read the two paths.
        "Left: correct use of the past. Right: the same formula with a number that the offer itself changed.",
        # For people who do not see the picture.
        "The margin before the offer removes noise and keeps the effect. Revenue during the offer removes the effect as well.",
        # Room for three levels.
        height=330,
    )
    # The correct path on the left.
    figure.frame(10, 6, 360, 316, "Measured before the offer", "core")
    # The mistake on the right.
    figure.frame(390, 6, 360, 316, "Measured during the offer", "risk")
    # How often the interval contained the truth: with the past, and with the late number.
    good, late = checks["coverage adjusted"][0], checks["coverage late"][0]
    # The same three steps on both sides; only the first box differs, and with it the result.
    place(
        # The figure that receives the boxes.
        figure,
        # One line per box; the numbers come from the study.
        f"""
        past   | 50 50 280 66   | data | Margin of the 56 days before | equal in all arms, except for chance |
        during | 430 50 280 66  | data | Revenue during the offer | higher because of the discount |
        cuped  | 50 144 280 66  | app  | CUPED | removes {percent(checks["variance removed"])} of the variance |
        same   | 430 144 280 66 | app  | The same formula | removes the effect as well |
        right  | 50 240 280 70  | core | Estimate {money(checks["mean adjusted"])} | truth inside the interval: {percent(good)} | tick
        wrong  | 430 240 280 70 | risk | Estimate {money(checks["mean late"])} | truth inside the interval: {percent(late)} | warning
        """,
    )
    # Four steps, two on each side.
    for source, target in (("past", "cuped"), ("cuped", "right"), ("during", "same"), ("same", "wrong")):
        # Straight down, so the two sides look alike.
        figure.arrow(source, target)
    # Ready for the check.
    return figure


# The order is the order of the page: answer first, then method, then structure.
FIGURES = {
    # Each function draws one figure; the caption says what to take from it.
    trap: "Every discount fills the shop. Only one leaves more money in it.",
    # Why the best seller fails.
    causes: "The discount also goes to orders that would have come at full price, and part of the new orders is missing later.",
    # What the experiment said.
    verdicts: "The question is not 'is it above zero' but 'is it above what the discount costs to run'.",
    # The main trap.
    peeking: "An exact calculation and a simulation agree. The usual limit is honest for one look only.",
    # Other ways to be fooled.
    habits: "Each mistake is common, each looks professional, and each has a remedy of a few lines.",
    # The right and the wrong past.
    covariate: "CUPED is safe because the past cannot know the future. Take that away and it fails without any warning.",
    # The rule on one page.
    rule: "The rule was written before the first advertiser entered.",
    # The life of a test.
    states: "Between two looks the results stay closed.",
    # The process in time.
    timeline: "People decide the rules, code applies them.",
    # The environment of the project.
    context: "Finance is in the picture because margin needs a cost that sales reports do not contain.",
    # The parts of the code.
    modules: "The simulation tests the function that decides, not a copy of it.",
    # The shape of the data.
    model: "The contract of the input is short, and every column has a check.",
    # The refusals and their repair.
    failures: "A refusal costs a day. A wrong launch costs margin every day.",
}


# The table of the README and of the page is written once, here.
def result_rows() -> list[list[str]]:
    """Return one row per discount: sales chart, true margin, estimate, interval, verdict."""
    # Rows in the order of the discounts.
    return [
        # Six cells per discount.
        [
            # The discount as a name.
            f"{name}",
            # The sales chart of the experiment.
            money(DATA["revenue_chart"][name]),
            # The estimate on margin.
            money(arm["effect"]),
            # Its interval, valid for all looks and discounts.
            f"{money(arm['low'])} \u2026 {money(arm['high'])}",
            # The truth that only a simulation can know.
            money(DATA["truth"][name]["margin"]),
            # The verdict in words.
            arm["verdict"],
        ]
        # Smallest discount first.
        for name, arm in DATA["experiment"]["arms"].items()
    ]


# Header of that table: six names in one line of text.
RESULT_NAMES = "Discount | Sales chart, revenue | Margin, estimate | Interval for all looks | Margin, truth | Verdict"
# The same function that reads the other tables splits it.
RESULT_HEADER = cells(RESULT_NAMES)[0]


# Rates are shown with their simulation error, never alone.
def check_rows() -> list[list[str]]:
    """Return one row per validation study: question, promise, measured."""
    # All validation studies together.
    checks = DATA["validation"]

    # One format for all rates.
    def shown(rate: list[float]) -> str:
        """Return a rate with its error."""
        # Two decimals for the error, because it is small.
        return f"{percent(rate[0])} \u00b1 {rate[1] * 100:.2f}"

    # Promise beside result, so the reader can judge: question, promise, study, name of the rate.
    questions = cells("""
        False finding, one look                                 | 5%                  | looking   | one look
        False finding, twenty looks at the usual limit          | 24.8%               | looking   | twenty looks
        False finding, twenty planned looks                     | 5%                  | looking   | alpha spending
        False finding, always-valid interval                    | at most 5%          | looking   | always valid
        Interval contains the truth, with CUPED                 | 95%                 | intervals | coverage adjusted
        Interval contains the truth, covariate measured too late | 95%                | intervals | coverage late
        A discount at the target gain is proven                 | 80%                 | power     | at target
        Any interval of the whole rule is wrong                 | at most 5%          | rule      | any interval wrong
        False finding, weekly rows counted as people            | 5%                  | unit      | weekly rows
        False winner among twenty segments                      | 5%                  | segments  | each on its own
        False winner among twenty segments, Holm                | at most 5%          | segments  | Holm correction
        The rule launches 10%, the only good discount           | as often as possible | rule     | rule picks 10%
        A fair test is refused by the split check               | below 0.5%          | rule      | refused by mistake
    """)
    # The study and the name lead to the measured rate.
    return [[question, promise, shown(checks[study][name])] for question, promise, study, name in questions]


# Header of that table.
CHECK_HEADER = ["Question", "Promise or theory", "Measured, with simulation error"]


# The README shows the same tables as the page.
def markdown(header: list[str], rows: list[list[str]]) -> str:
    """Return a table in Markdown."""
    # Every cell in the current language, because the README exists in two.
    shown = [[words.say(cell) for cell in row] for row in [header, *rows]]
    # A line of dashes separates the header from the rows.
    lines = [shown[0], ["---"] * len(header), *shown[1:]]
    # Cells hold no vertical bars, so no escaping is needed.
    return "\n".join("| " + " | ".join(line) + " |" for line in lines)


# The page is assembled from the same data as the figures.
def page() -> Page:
    """Return the content of the page."""
    # Shortcuts for the texts below.
    plan, checks = DATA["plan"], DATA["validation"]
    # How often the sales chart picks a discount that loses margin.
    bad = checks["rule"]["revenue picks 20%"][0] + checks["rule"]["revenue picks 30%"][0]
    # How often the rule picks the discount that pays.
    good = checks["rule"]["rule picks 10%"][0]
    # The cost of careless looking.
    looks = checks["looking"]["twenty looks"][0]
    # Headline numbers: value, meaning and source.
    numbers = cells(f"""
        {percent(bad)} | of simulated tests: the sales chart picks a discount that loses margin | 1,000 experiments, validation.rule
        {percent(good)} | of the same tests: the rule launches the only discount that pays | the same 1,000 experiments
        {percent(looks)} | false findings after twenty looks at the usual limit; the promise is 5% | 10,000 tests with no effect
        {plan["per_arm"]:,} | advertisers per arm instead of {plan["per_arm_without_past"]:,}, thanks to margin from before the test | plan.toml
    """)
    # What the project does not do, with the largest limit first.
    limits = """
        The market is synthetic. The method is the lesson; the size of the effects is an assumption.
        The metric covers 28 days. Customers who learn to wait for discounts need a longer test, or a group that never gets offers.
        Advertisers are treated as independent. If they compete for the same buyers, chance must be applied to markets.
        Intervals use the normal approximation. It was checked from 1,000 advertisers per arm upwards, not for tiny samples.
        Early stopping needs a verdict on every discount. In this market 20% stays open, so the test usually runs to the end.
        After an early stop the estimate is too high on average. The interval stays valid; the dot does not.
        Different prices for similar customers need a check by legal and communication teams. This project does not cover it.
    """
    # Current decisions: file, choice and reason.
    records = cells("""
        0001-experiment-first         | Decide from an experiment.           | Campaign data measures who got the offer.
        0004-margin-over-28-days      | Measure 28-day margin.               | Revenue hides the cost, the gift and the borrowed orders.
        0005-planned-looks            | Plan the looks and spend the error.  | Free looks turn 5% into a quarter.
        0006-minimum-gain-and-ties    | Beat a minimum gain, not zero.       | A proven gain can still be too small.
        0007-past-margin-as-covariate | Use the past, closed before entry.   | It saves 42% of the advertisers.
        0008-small-toolbox            | NumPy and SciPy, a static page.      | Each further tool had no question to answer.
    """)
    # Folder of the decision records on GitHub.
    folder = f"{REPO}/blob/main/docs/adr"
    # The first four signs of the file name are the number of the decision.
    decisions = [(name[:4], choice, reason, f"{folder}/{name}.md") for name, choice, reason in records]
    # The modules in reading order.
    modules_shown = ["plan", "decide", "estimate", "sequential"]
    # The plan comes first, because it comes first in time.
    code = ["plan.toml", *(f"src/promotion/{name}.py" for name in modules_shown)]
    # Two tables: the story and the proof.
    results = [
        # What one experiment said.
        ("One experiment, money per advertiser against full price", RESULT_HEADER, result_rows()),
        # What thousands of experiments say about the method.
        ("The method, checked against a known truth", CHECK_HEADER, check_rows()),
    ]
    # The picture from the article on control charts.
    picture = "A hand lifts the paper where the limits move. In a control chart, as in a test, limits change for a reason that was agreed before."
    # All parts of the page.
    return Page(
        # The question of the business.
        title="Which discount pays?",
        # The answer comes first.
        lead="A discount almost always sells more. This case shows how to find out whether it also earns more: a test with a plan, "
        # The three ideas.
        "a metric that contains the cost, and a rule that nobody can bend by looking early.",
        # Link at the top.
        repo=REPO,
        # File of the scene.
        hero="hero",
        # The kit wants tuples of three.
        numbers=[(value, meaning, source) for value, meaning, source in numbers],
        # File name and caption of each figure.
        figures=[(draw().name, caption) for draw, caption in FIGURES.items()],
        # Files with explanations.
        code=code,
        # The two tables from above.
        results=results,
        # In plain sight.
        limits=[line.strip() for line in limits.strip().splitlines()],
        # Current decisions only; the records hold the history.
        decisions=decisions,
        # The promise of the simulator.
        simulator_title="Try it: a discount that sells and loses",
        # One picture that helps.
        pictures=[("img/dev/limits-by-hand.jpeg", picture, ARTICLE)],
    )


# One language at a time; words.language() chooses which one.
def build() -> dict[Path, str]:
    """Return the text of every figure and of the page in the current language."""
    # The scene and all figures.
    figures = [hero(), *(draw() for draw in FIGURES)]
    # svg() refuses a figure that is hard to read, in both languages.
    files = {words.figures_folder() / f"{figure.name}.svg": figure.svg() for figure in figures}
    # The page reads the figures from disk, so they are written first.
    for file, text in files.items():
        # The folder of the second language may be new.
        file.parent.mkdir(parents=True, exist_ok=True)
        # newline keeps the files identical on Windows.
        file.write_text(text, encoding="utf-8", newline="\n")
    # The table of the looks travels inside the page, so the page needs no download.
    text = render(page()).replace("LOOKS_TABLE", json.dumps(DATA["looks"]))
    # The page belongs to the same set of files.
    return files | {words.page_file(): text}


# Writes everything; the result is committed, so GitHub can show it.
def main() -> None:
    """Write figures and page in both languages, and list what has no translation."""
    # English and Portuguese, one after the other.
    for code in words.LANGUAGES:
        # Everything inside the block uses this language.
        with words.language(code):
            # Figures were written already; the page is new here.
            for file, text in build().items():
                # The folder of the second page may be new.
                file.parent.mkdir(parents=True, exist_ok=True)
                # newline keeps the files identical on Windows.
                file.write_text(text, encoding="utf-8", newline="\n")
    # An empty dictionary means that both languages are complete.
    print(json.dumps(dict.fromkeys(words.missing, ""), indent=1, ensure_ascii=False))


# Runs only as a script, never on import.
if __name__ == "__main__":
    # No arguments: everything is rebuilt, because it takes a few seconds.
    main()
