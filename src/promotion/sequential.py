"""Let a team look at a running test without raising the risk of a false win.

What it does: computes how often chance crosses a limit, and the limits that keep that risk fixed.
Who calls it: plan.py for the sample size, decide.py for the verdict, validation.py as the target.
What it returns: probabilities and critical values, all by numerical integration, no simulation.

    look 1       look 2       look 3
    B(t1) --+--> B(t2) --+--> B(t3)        B is the running sum of evidence, a random walk.
            |            |                 Mass that leaves at a look is the error spent there.
         leaves       leaves

A limit is written on the z scale: the distance from the null in standard errors.
"""

# Lets annotations name types that are defined later in the file.
from __future__ import annotations

# Logarithms and square roots for single numbers.
import math

# Sequence accepts lists and tuples of looks.
from collections.abc import Sequence

# partial fixes some arguments of a function, so the root finder sees only one.
from functools import partial

# Arrays hold the density of the walk.
import numpy as np

# Finds the point where a function meets zero, inside a known interval.
from scipy.optimize import brentq

# Normal density (pdf), area on the left (cdf) and on the right (sf), and its inverse (isf).
from scipy.stats import norm

# The array type is shared with the market.
from promotion.market import Floats

# Points per look for the integral; the published limits are matched to three decimals.
NODES, WEIGHTS = np.polynomial.legendre.leggauss(96)


# The state of the walk between two looks: places, and probability at each place.
type Walk = tuple[Floats, Floats]
# Before the first look all evidence is at zero, with probability one.
START: Walk = (np.zeros(1), np.ones(1))


# One look asks how much probability leaves on each side.
def _leaving(walk: Walk, edge: float, gap: float, drift: float) -> tuple[float, float]:
    """Return the probability of going above +edge and below -edge at the next look."""
    # Where the walk stands now, and with which weight.
    places, mass = walk
    # Between looks the walk moves by the drift on average.
    centre = places + drift * gap
    # The noise grows with the square root of the new information.
    scale = math.sqrt(gap)
    # Probability above the upper edge from each place.
    above = float(mass @ norm.sf((edge - centre) / scale))
    # Probability below the lower edge from each place.
    below = float(mass @ norm.cdf((-edge - centre) / scale))
    # The caller decides whether both sides count.
    return above, below


# Paths that did not leave carry on to the next look.
def _staying(walk: Walk, edge: float, gap: float, drift: float) -> Walk:
    """Return the walk that is still between the edges after the look."""
    # Where the walk stood, and with which weight.
    places, mass = walk
    # New places cover the open zone; Gauss-Legendre picks the best points for an integral.
    fresh = edge * NODES
    # Noise added since the last look.
    scale = math.sqrt(gap)
    # Every new place is reached from every old one.
    steps = norm.pdf((fresh[:, None] - places - drift * gap) / scale) / scale
    # Weight of each new place: integration weight times density.
    return fresh, edge * WEIGHTS * (steps @ mass)


# Looks are given as shares of the planned information, so the unit does not matter.
def _gaps(fractions: Sequence[float]) -> list[float]:
    """Return the new information at each look, after checking the order."""
    # The first gap starts from zero information.
    gaps = [float(b - a) for a, b in zip([0.0, *fractions], fractions, strict=False)]
    # A look with no new data would divide by zero below.
    if not gaps or min(gaps) <= 0 or fractions[-1] > 1 + 1e-9:
        # Say what a valid list looks like.
        raise ValueError("looks must grow and end at or before 1.0")
    # One gap per look.
    return gaps


# The central question of the project: how often does chance cross the line?
def crossing(limits: Sequence[float], fractions: Sequence[float], drift: float = 0.0) -> tuple[Floats, Floats]:
    """Return the probability of a first crossing at each look, above and below."""
    # All probability starts at zero evidence.
    walk = START
    # Probabilities per look, upper side first.
    above, below = [], []
    # Go through the looks in time order.
    for limit, fraction, gap in zip(limits, fractions, _gaps(fractions), strict=True):
        # The walk lives on the sum scale, so the z limit is rescaled.
        edge = limit * math.sqrt(fraction)
        # What leaves now is counted once, at its first crossing.
        up, down = _leaving(walk, edge, gap, drift)
        # Keep the upper side: a win.
        above.append(up)
        # Keep the lower side: a loss.
        below.append(down)
        # Only the paths inside continue.
        walk = _staying(walk, edge, gap, drift)
    # Arrays, so the caller can sum or accumulate.
    return np.array(above), np.array(below)


# What happens to a team that uses 1.96 every time it opens the dashboard.
def false_alarm(looks: int, alpha: float = 0.05) -> float:
    """Return the real error rate when every look uses the limit of a single look."""
    # Looks at equal distances, the usual habit.
    fractions = [(k + 1) / looks for k in range(looks)]
    # The limit that is right only for one look.
    limits = [float(norm.isf(alpha / 2))] * looks
    # Any crossing, on any side, at any look, is a false alarm.
    return float(sum(map(np.sum, crossing(limits, fractions))))


# The spending function says how much error may be used up by each moment.
def spent(fraction: float, alpha: float) -> float:
    """Return the error allowed so far: almost none early, all of alpha at the end."""
    # Half of the error belongs to each side: wins and losses.
    side = alpha / 2
    # Lan and DeMets' version of the O'Brien-Fleming rule, for one side.
    one_side = 2 * norm.sf(norm.isf(side / 2) / math.sqrt(min(fraction, 1.0)))
    # Both sides together, as the published tables do.
    return float(2 * one_side)


# The search for a limit needs to know how far off a guess is.
def _excess(walk: Walk, root: float, gap: float, budget: float, limit: float) -> float:
    """Return the error spent at this limit minus the budget."""
    # Both sides count, because the test has two sides.
    return sum(_leaving(walk, limit * root, gap, 0.0)) - budget


# Limits follow from the plan alone; the data cannot influence them.
def limits(fractions: Sequence[float], alpha: float) -> list[float]:
    """Return the critical value of each look, so that the total error is alpha."""
    # All probability starts at zero evidence.
    walk = START
    # The limits found so far.
    found: list[float] = []
    # Error used up to the look before.
    used = 0.0
    # Each limit depends only on the looks before it.
    for fraction, gap in zip(fractions, _gaps(fractions), strict=True):
        # The error that may be spent at this look.
        budget = spent(fraction, alpha) - used
        # From the z scale to the scale of the walk.
        root = math.sqrt(fraction)
        # The function whose zero is the limit; the values of this look are fixed with partial.
        excess = partial(_excess, walk, root, gap, budget)
        # Limits between 0.5 and 38 cover every plan; beyond 38 the normal tail is zero.
        limit = float(brentq(excess, 0.5, 38.0, xtol=1e-9))
        # Keep it for the caller.
        found.append(limit)
        # The paths inside go on.
        walk = _staying(walk, limit * root, gap, 0.0)
        # The spending function already holds the running total.
        used += budget
    # One limit per look.
    return found


# Looking often costs advertisers; this says how many.
def drift_for(power: float, limits_: Sequence[float], fractions: Sequence[float]) -> float:
    """Return the final z value that the true effect needs, to be proven with this power."""

    # The chance to win grows with the drift, so there is one solution.
    def missing(drift: float) -> float:
        """Return power at this drift minus the wanted power."""
        # Only the upper side is a win.
        return float(np.sum(crossing(limits_, fractions, drift)[0])) - power

    # A drift of 15 is far beyond any useful plan.
    return float(brentq(missing, 0.0, 15.0, xtol=1e-9))


# The alternative with no fixed number of looks.
def always_valid(error: float, alpha: float, expected: float) -> float:
    """Return the half-width of an interval that holds at every moment at once.

    `error` is the standard error now; `expected` is the size of effect where it is tightest.
    """
    # Information now, measured in units of the expected effect.
    ratio = (expected / error) ** 2
    # Normal-mixture boundary: wider than 1.96 errors, but true for ever.
    return error * math.sqrt((ratio + 1) / ratio * (math.log(ratio + 1) + 2 * math.log(1 / alpha)))
