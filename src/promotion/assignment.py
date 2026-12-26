"""Give each advertiser one arm by chance, and always the same one.

What it does: turns the name of an advertiser into an arm with a hash.
Who calls it: the shop, before it shows a price; demo.py plays that part here.
What it returns: the discount for this advertiser.

    salt + advertiser id -> SHA-256 -> remainder by number of arms -> discount
"""

# Lets annotations use modern syntax on every supported version.
from __future__ import annotations

# SHA-256 spreads similar names evenly over the arms.
import hashlib

# The plan holds the arms and the salt.
from promotion.plan import Plan


# No table of assignments is stored, so none can be lost or edited.
def assign(advertiser: str, plan: Plan) -> float:
    """Return the discount for one advertiser; the unit of chance is the person, not the visit."""
    # The salt makes this draw independent of every other test.
    digest = hashlib.sha256(f"{plan.salt}:{advertiser}".encode()).digest()
    # Eight bytes make the bias of the remainder far too small to matter.
    return plan.arms[int.from_bytes(digest[:8]) % len(plan.arms)]
