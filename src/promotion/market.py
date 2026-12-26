"""Play a marketplace where the true effect of each discount is known to the cent.

What it does: draws advertisers, their past orders and their orders in and after the offer.
Who calls it: demo.py for one study, validation.py for thousands, the tests for the truth.
What it returns: a `Sample` of arrays, and exact means from closed formulas.

    advertiser (rate, price) -> orders before -> [discount] -> orders in window -> orders after
                                    |                                |                  |
                                    +-> covariate for CUPED          +---- margin ------+
"""

# Lets annotations name types that are defined later in the file.
from __future__ import annotations

# Square root for the exact standard deviation.
import math

# Dataclasses give the world and its samples named, typed parts.
from dataclasses import dataclass, field

# Fast arrays and a reproducible random generator.
import numpy as np

# The type of all numeric columns.
from numpy.typing import NDArray

# One name for the array type keeps the signatures short.
type Floats = NDArray[np.float64]
# Size of a draw: a count, or runs by advertisers.
type Shape = int | tuple[int, int]


# Frozen, because a world that changes during a study has no truth.
@dataclass(frozen=True)
class Sample:
    """What happened to a group of advertisers that got the same discount."""

    # Margin in the 56 days before the test; the offer cannot have changed it.
    before: Floats
    # Net revenue while the offer was open: the number on the sales chart.
    revenue: Floats
    # Margin while the offer was open.
    window: Floats
    # Margin in the 14 days after the offer closed.
    after: Floats

    # The decision metric is derived, so it can never disagree with its parts.
    @property
    def value(self) -> Floats:
        """Return 28-day margin per advertiser, the metric of the decision."""
        # Adding the weeks after the offer gives back what was only borrowed.
        return self.window + self.after


# The parts say WHY a discount wins or loses, which one total cannot.
@dataclass(frozen=True)
class Parts:
    """The change in 28-day margin per advertiser, split by cause."""

    # Margin on orders that exist only because of the offer.
    extra: float
    # Discount given on orders that would have come at full price (cannibalisation).
    given: float
    # Margin on orders that were moved forward from the weeks after (pull-forward).
    borrowed: float

    # The three causes add up to the effect.
    @property
    def total(self) -> float:
        """Return the true effect on 28-day margin."""
        # Costs are stored as negative numbers, so a plain sum is right.
        return self.extra + self.given + self.borrowed


# All premises in one place; every number here is an assumption, not a finding.
@dataclass(frozen=True)
class World:
    """The premises of the synthetic marketplace."""

    # Mean orders per advertiser in 14 days at full price.
    rate: float = 0.6
    # Gamma shape: 1.0 means a few advertisers buy much more than the rest.
    shape: float = 1.0
    # Mean list price of one order.
    price: float = 40.0
    # Spread of the logarithm of price between advertisers.
    spread: float = 0.5
    # Cost of serving one order, as a share of the LIST price: a discount does not reduce it.
    cost: float = 0.40
    # Share of the extra orders that were only moved forward in time.
    borrowed: float = 0.20
    # Relative growth in orders at each discount; the steps shrink as the discount grows.
    lifts: dict[float, float] = field(default_factory=lambda: {0.0: 0.0, 0.1: 0.45, 0.2: 0.70, 0.3: 0.92})
    # The past covers four windows, which makes it a steadier signal than one.
    past_windows: int = 4

    # Sampling and truth use the same premises, so they can be compared.
    def sample(self, discount: float, size: Shape, rng: np.random.Generator) -> Sample:
        """Draw advertisers who all got one discount."""
        # Growth in orders that this discount causes.
        lift = self.lifts[discount]
        # Each advertiser has a personal rate, so past and future orders are linked.
        rate = rng.gamma(self.shape, self.rate / self.shape, size)
        # A lognormal has this centre when its mean must equal the list price.
        centre = math.log(self.price) - self.spread**2 / 2
        # Each advertiser also has a personal price, because plans differ in size.
        price = rng.lognormal(centre, self.spread, size)
        # Past orders depend on the advertiser only.
        past = rng.poisson(rate * self.past_windows)
        # The offer multiplies the rate while it is open.
        during = rng.poisson(rate * (1 + lift))
        # Borrowed orders are missing afterwards.
        later = rng.poisson(rate * (1 - self.borrowed * lift))
        # What the advertiser paid during the offer.
        revenue = during * price * (1 - discount)
        # Margin of one full-price order.
        full = price * (1 - self.cost)
        # Cost is taken from the list price, so the whole discount comes out of margin.
        window = during * price * (1 - discount - self.cost)
        # Hand back the four measures of the same people.
        return Sample(past * full, revenue, window, later * full)

    # The truth in closed form costs nothing and has no simulation error.
    def parts(self, discount: float) -> Parts:
        """Return the exact effect on margin, split by cause."""
        # Money that passes at list price per advertiser and window.
        volume = self.rate * self.price
        # Growth in orders that this discount causes.
        lift = self.lifts[discount]
        # Only new orders earn the reduced margin here.
        extra = volume * lift * (1 - discount - self.cost)
        # Every order that would have come anyway gives the discount away.
        given = -volume * discount
        # Each borrowed order would have earned the full margin later.
        borrowed = -volume * lift * self.borrowed * (1 - self.cost)
        # Named parts, so a figure can show them one by one.
        return Parts(extra, given, borrowed)

    # The number that the sales chart would celebrate.
    def revenue_effect(self, discount: float) -> float:
        """Return the exact effect on net revenue in the window."""
        # Orders grow and price falls; the product minus one is the change.
        return self.rate * self.price * ((1 + self.lifts[discount]) * (1 - discount) - 1)

    # Planning needs the noise of the metric before any test data exists.
    def spread_of_value(self, discount: float) -> tuple[float, float]:
        """Return the exact standard deviation of the metric and its link with the past."""
        # Growth in orders that this discount causes.
        lift = self.lifts[discount]
        # Margin per order, as a share of price, while the offer is open.
        open_share = 1 - discount - self.cost
        # The same share at full price.
        full_share = 1 - self.cost
        # Later orders shrink by the borrowed share.
        kept = 1 - self.borrowed * lift
        # Expected value per unit of rate and price.
        gain = open_share * (1 + lift) + full_share * kept
        # Second moment of the personal rate, from the gamma distribution.
        rate_square = self.rate**2 * (1 + 1 / self.shape)
        # Second moment of the personal price, from the lognormal distribution.
        price_square = self.price**2 * math.exp(self.spread**2)
        # A Poisson count adds its own mean to the variance.
        counting = self.rate * (open_share**2 * (1 + lift) + full_share**2 * kept)
        # Variance is the mean square minus the squared mean.
        variance = price_square * (rate_square * gain**2 + counting) - (self.rate * self.price * gain) ** 2
        # Same steps for the past, which always has the full margin.
        windows = self.past_windows
        # Mean of the past margin.
        past_mean = windows * self.rate * self.price * full_share
        # Its mean square, before the price is taken into account.
        past_square = full_share**2 * (windows**2 * rate_square + windows * self.rate)
        # Variance of the past margin.
        past_variance = price_square * past_square - past_mean**2
        # Past and future share the person, not the counting noise.
        shared = price_square * full_share * windows * rate_square * gain - past_mean * self.rate * self.price * gain
        # Correlation is the covariance on a scale from -1 to 1.
        return math.sqrt(variance), shared / math.sqrt(variance * past_variance)


# The old campaign is kept to show what happens without randomisation.
def campaign(world: World, size: int, discount: float, rng: np.random.Generator) -> tuple[Floats, Floats]:
    """Return revenue of advertisers with and without the offer, when sales staff chose who got it."""
    # Everybody at full price and everybody with the offer: two versions of the same market.
    plain, offered = world.sample(0.0, size, rng), world.sample(discount, size, rng)
    # Staff offered the discount to the customers with the best history.
    keen_plain = plain.before > np.quantile(plain.before, 0.7)
    # The same habit in the other half of the market.
    keen_offered = offered.before > np.quantile(offered.before, 0.7)
    # Keen customers got the offer; the rest did not, and that is the whole problem.
    return offered.revenue[keen_offered], plain.revenue[~keen_plain]
