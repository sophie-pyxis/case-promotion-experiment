import numpy as np
import pandas as pd
import pytest

from promotion.analyse import Effect, effects, recommend, sample_ratio_ok
from promotion.simulate import advertisers


@pytest.fixture(scope="module")
def truth():
    """The real effect, from a population far larger than any test."""
    means = advertisers(4_000_000, 99, randomised=True).groupby("discount")["net_revenue"].mean()
    return means - means[0.0]


def test_the_experiment_covers_the_truth(truth):
    for effect in effects(advertisers(200_000, 2, randomised=True), draws=1000):
        assert effect.low <= truth[effect.discount] <= effect.high


def test_campaign_data_overstates_the_discount(truth):
    """The reason for ADR-0001: keen advertisers were the ones who got the offer."""
    (campaign,) = effects(advertisers(80_000, 1, randomised=False), draws=1000)
    assert campaign.low > truth[0.2] * 2


def test_no_proof_means_full_price():
    assert recommend([Effect(0.1, 2.0, -0.1, 4.1), Effect(0.2, -1.0, -2.0, -0.5)]) == 0.0


def test_a_discount_that_sells_more_can_still_lose_money():
    rows = pd.DataFrame({"discount": np.repeat([0.0, 0.3], 1000), "net_revenue": 0.0})
    rows.loc[:499, "net_revenue"] = 10.0  # 500 sales at full price
    rows.loc[1000:1599, "net_revenue"] = 7.0  # 600 sales at 30% off
    assert recommend(effects(rows, draws=500)) == 0.0


def test_unbalanced_arms_are_detected():
    frame = pd.DataFrame({"discount": [0.0] * 5000 + [0.1] * 4000})
    assert not sample_ratio_ok(frame)
    assert sample_ratio_ok(advertisers(20_000, 5, randomised=True))
