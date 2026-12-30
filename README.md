**English** | [Português](README.pt-BR.md)

![Two market stalls at dusk; the busy one loses coins through a hole while a curtain hides the scales](docs/img/hero.svg)

# Which discount pays?

How to find out whether a discount earns money, and not only sales, with a test that nobody can bend.

<!-- portfolio:top -->
[![Interactive page](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/interactive-page.svg)](https://sophie-pyxis.github.io/case-promotion-experiment/)
[![Em português](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/em-portugues.svg)](https://sophie-pyxis.github.io/case-promotion-experiment/pt/)
[![Tests](https://img.shields.io/github/actions/workflow/status/sophie-pyxis/case-promotion-experiment/ci.yml?branch=main&style=for-the-badge&label=tests&labelColor=0b0a09)](https://github.com/sophie-pyxis/case-promotion-experiment/actions/workflows/ci.yml)
[![MIT licence](https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/mit-licence.svg)](LICENSE)

<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">
<!-- /portfolio:top -->

> **Mentoring case study.** Inspired by hiring challenges I have taken and by processes I have run, in the marketing technology sector. Rewritten from scratch with synthetic data and not affiliated with any company. I have 12+ years in data, including research, and have led and hired data teams.

> **Why this repository was rebuilt.** It replaces an earlier version of mine. In 2026 I rebuilt the architecture, code, tests and documentation with the standards I learned in practice and now teach as a mentor. The result is a case to study, present and discuss.

**[Open the interactive page](https://sophie-pyxis.github.io/case-promotion-experiment/)**: every figure, a simulator, and the core of the code explained line by line. Also in [Portuguese](https://sophie-pyxis.github.io/case-promotion-experiment/pt/).

## In one minute

A marketplace wants to launch a discount. The sales chart says yes to 10%, to 20% and to 30%, and its favourite almost always loses margin. Three costs are missing on that chart: the cost of serving an order, the discount given to people who would have paid the full price, and orders that were only moved forward in time.

This project runs the test on margin over 28 days. The rules are written before the start: how many advertisers, how many looks at the result, and the smallest gain that is worth the work. Then it checks its own method against a market where the truth is known.

![Every discount lifts revenue, but only 10% earns more margin](docs/img/trap.svg)

## Run it

You need Python 3.12 or newer. The first run downloads the locked packages from PyPI; after that no network is needed. There is no account, no card, no secret and no Docker.

```sh
make up       # runs the test and prints one instruction
make test     # all tests
make demo     # repeats the experiment thousands of times, about a minute
make docs     # draws the figures and the page again, in both languages
make lint     # style, types, and an explanation for every line
```

Without `make`, for example on Windows: `python tasks.py up`, `test`, `demo`, `docs`, `lint`.

To read your own test, write your rules in `plan.toml` and give a file with one row per advertiser:

```sh
python3 tasks.py up my_rows.csv
```

The columns are `advertiser`, `day`, `discount`, `margin`, `margin_before` and `before_until`. [The data model](docs/architecture.md#data) explains each one. Unsafe data gets a refusal with a reason, not a number.

## The answer

| Discount | Sales chart, revenue | Margin, estimate | Interval for all looks | Margin, truth | Verdict |
| --- | --- | --- | --- | --- | --- |
| 10% | +7.12 | +1.35 | +0.41 … +2.28 | +1.70 | worth it |
| 20% | +7.82 | −0.35 | −1.23 … +0.53 | −0.10 | still open |
| 30% | +8.24 | −3.93 | −4.78 … −3.08 | −3.23 | not worth it |

**Instruction: launch 10% off.** For 20% the test does not prove that it is useless; it only fails to prove that it is useful, and the burden of proof is on the discount. The last column but one is the truth, which only a simulation can show.

![Only 10% off is proven to pay](docs/img/verdicts.svg)

## Why nobody may look early

![Twenty looks turn a 5% risk into 24.0%](docs/img/peeking.svg)

The usual 95% limit is right for one look. A team that opens the dashboard twenty times, and stops on the first good day, is wrong in about one test out of four. The plan gives each look its own limit, and that costs 4.6% more advertisers.

## Is the method right?

Each row repeats an experiment 1,000 to 10,000 times in a market with a known truth. The number after ± is the standard error of the simulation, in percentage points.

| Question | Promise or theory | Measured, with simulation error |
| --- | --- | --- |
| False finding, one look | 5% | 4.6% ± 0.21 |
| False finding, twenty looks at the usual limit | 24.8% | 24.0% ± 0.43 |
| False finding, twenty planned looks | 5% | 4.7% ± 0.21 |
| False finding, always-valid interval | at most 5% | 1.4% ± 0.12 |
| Interval contains the truth, with CUPED | 95% | 94.8% ± 0.35 |
| Interval contains the truth, covariate measured too late | 95% | 0.0% ± 0.00 |
| A discount at the target gain is proven | 80% | 81.8% ± 1.22 |
| Any interval of the whole rule is wrong | at most 5% | 3.9% ± 0.61 |
| False finding, weekly rows counted as people | 5% | 14.9% ± 0.56 |
| False winner among twenty segments | 5% | 65.0% ± 1.07 |
| False winner among twenty segments, Holm | at most 5% | 4.6% ± 0.47 |
| The rule launches 10%, the only good discount | as often as possible | 91.9% ± 0.86 |
| A fair test is refused by the split check | below 0.5% | 0.2% ± 0.14 |

## Decisions

| ADR | Decision | Why |
| --- | --- | --- |
| [0001](docs/adr/0001-experiment-first.md) | Decide from an experiment | Campaign data measures who got the offer |
| [0004](docs/adr/0004-margin-over-28-days.md) | Measure margin over 28 days | Revenue hides the cost, the gift and the borrowed orders |
| [0005](docs/adr/0005-planned-looks.md) | Plan the looks and spend the error | Free looks turn 5% into a quarter |
| [0006](docs/adr/0006-minimum-gain-and-ties.md) | Beat a minimum gain; ties go to the smaller discount | A proven gain can still be too small |
| [0007](docs/adr/0007-past-margin-as-covariate.md) | Remove noise with past margin | 42% fewer advertisers |
| [0008](docs/adr/0008-small-toolbox.md) | NumPy, SciPy and a static page | Each further tool had no question to answer |

[0002](docs/adr/0002-net-revenue-metric.md) and [0003](docs/adr/0003-full-price-by-default.md) were replaced. They stay, because a changed decision teaches more than a perfect one.

## Read the code in this order

1. [`plan.toml`](plan.toml): the rules, before any data.
2. [`plan.py`](src/promotion/plan.py): what follows from them, such as size, limits and days.
3. [`decide.py`](src/promotion/decide.py): the rule, from the split to the instruction.
4. [`estimate.py`](src/promotion/estimate.py): the difference, its error, and CUPED.
5. [`sequential.py`](src/promotion/sequential.py): the mathematics of looking.
6. [`data.py`](src/promotion/data.py) and [`assignment.py`](src/promotion/assignment.py): who gets what, and which rows are refused.
7. [`market.py`](src/promotion/market.py) and [`validation.py`](src/promotion/validation.py): a known truth, and the test of the method.

## Limits

- The market is synthetic. The method is the lesson; the size of the effects is an assumption.
- The metric covers 28 days. Customers who learn to wait for discounts need a longer test, or a group that never gets offers.
- Advertisers are treated as independent. If they compete for the same buyers, chance must be applied to markets.
- Intervals use the normal approximation. It was checked from 1,000 advertisers per arm upwards.
- The test stops early only when every discount has a verdict. In this market 20% stays open, so the test usually runs to the end.
- Segments are not analysed in the report. The study shows why: without a correction, twenty segments produce a false winner in 65.0% of the tests.

## Study it

| Document | For |
| --- | --- |
| [Architecture](docs/architecture.md) | Views by reader, quality attributes with their evidence |
| [Decisions](docs/adr) | Context, options refused, and when to change |
| [Mentoring guide](docs/mentoring.md) | Questions for senior engineers, principal engineers and architects, and the same ideas in other repositories |
| [Sources](docs/references.md) | Papers, a thesis, standards and official documents, each one opened |

<!-- portfolio:bottom -->
<img src="https://raw.githubusercontent.com/sophie-pyxis/sophie-pyxis/main/assets/house/divider.svg" width="100%" alt="">

## More from this portfolio

<table><tr>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-ml-scoring-api"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-ml-scoring-api/main/docs/img/hero.svg" width="100%" alt="Three identical letters fly into a glowing dial and a single seal comes out"></a><br><b><a href="https://github.com/sophie-pyxis/case-ml-scoring-api">Credit scoring API</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/lol-win-prediction"><img src="https://raw.githubusercontent.com/sophie-pyxis/lol-win-prediction/main/docs/img/hero.svg" width="100%" alt="Two mirrored constellations of five abstract sigils face each other over a glowing river"></a><br><b><a href="https://github.com/sophie-pyxis/lol-win-prediction">Win prediction from LoL line-ups</a></b></td>
<td width="33%" valign="top"><a href="https://github.com/sophie-pyxis/case-review-rating-nlp"><img src="https://raw.githubusercontent.com/sophie-pyxis/case-review-rating-nlp/main/docs/img/hero.svg" width="100%" alt="Paper lanterns rise from a night market into five constellations, from one star to five"></a><br><b><a href="https://github.com/sophie-pyxis/case-review-rating-nlp">Star rating from review text</a></b></td>
</tr></table>

[All projects](https://github.com/sophie-pyxis#featured-projects) · [Website](https://sophie-pyxis.github.io/) · [LinkedIn](https://www.linkedin.com/in/sophie-pyxis/) · [Articles](https://dev.to/sophie-pyxis)
<!-- /portfolio:bottom -->

## Licence and credits

[MIT](LICENSE). Written by Sophie Pyxis. Work goes straight to `main` in small commits, and CI checks each one.
