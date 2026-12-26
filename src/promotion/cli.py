"""Compare what the old campaign suggests with what the experiment proves."""

from __future__ import annotations

from .analyse import effects, recommend, sample_ratio_ok
from .simulate import advertisers


def show(title: str, results) -> None:
    print(f"\n{title}\ndiscount  net revenue per advertiser vs full price")
    for e in results:
        print(f"{e.discount:>7.0%}   {e.difference:+.3f}  [{e.low:+.3f}, {e.high:+.3f}]")
    print(f"recommendation: {recommend(results):.0%}")


def main() -> None:
    show("Campaign data (not randomised)", effects(advertisers(80_000, 1, randomised=False)))
    experiment = advertisers(200_000, 2, randomised=True)
    if not sample_ratio_ok(experiment):
        raise SystemExit("the arms are not balanced: fix the assignment before reading results")
    show("Randomised experiment", effects(experiment))


if __name__ == "__main__":
    main()
