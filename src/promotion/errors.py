"""Name every reason to refuse an analysis, so nobody reads a number that means nothing.

What it does: defines the errors of the project.
Who calls it: plan, data, estimate and decide raise them; __main__ prints them.
What it returns: nothing; each class is a name with a meaning.

    bad plan -> PlanError     bad rows -> DataError     broken split -> BalanceError
"""


# One parent lets the command line catch our refusals and nothing else.
class ExperimentError(ValueError):
    """The experiment cannot be read safely."""


# Raised before any data is touched.
class PlanError(ExperimentError):
    """The plan is impossible or contradicts itself."""


# Raised while the rows are checked.
class DataError(ExperimentError):
    """The rows break the contract of one complete row per advertiser."""


# A broken split usually means lost users, which no statistic can bring back.
class BalanceError(ExperimentError):
    """The arms do not have the sizes that the assignment promised."""
