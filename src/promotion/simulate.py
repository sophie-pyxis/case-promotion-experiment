"""A synthetic marketplace where the true effect of each discount is known."""

from __future__ import annotations

import numpy as np
import pandas as pd

DISCOUNTS = (0.0, 0.1, 0.2, 0.3)
# Share of advertisers who buy at each discount, for an average level of intent.
LIFT = {0.0: 0.0, 0.1: 0.35, 0.2: 0.50, 0.3: 0.58}


def advertisers(rows: int, seed: int, randomised: bool) -> pd.DataFrame:
    """In the campaign data, keen advertisers got more discounts. In the experiment, chance did."""
    rng = np.random.default_rng(seed)
    intent = rng.normal(size=rows)
    if randomised:
        discount = rng.choice(DISCOUNTS, rows)
    else:
        discount = np.where(intent + rng.normal(size=rows) > 0.8, 0.2, 0.0)
    logit = -2.2 + 0.9 * intent + np.vectorize(LIFT.get)(discount)
    bought = rng.random(rows) < 1 / (1 + np.exp(-logit))
    price = rng.lognormal(3.6, 0.5, rows)
    return pd.DataFrame(
        {
            "discount": discount,
            "bought": bought,
            "net_revenue": np.where(bought, price * (1 - discount), 0.0),
        }
    )
