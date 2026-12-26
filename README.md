![Four price tags, each with a bar for its result, and a wheel that assigns them by chance](docs/img/hero.svg)

# Which discount pays?

Choosing a discount from a randomised experiment, on money and not on conversion.

> **Mentoring case study.** Inspired by hiring challenges I have taken and by processes I have run, in the marketing technology sector. Rewritten from scratch with synthetic data and not affiliated with any company. I have 12+ years in data, including research, and have led and hired data teams.

## In one minute

A marketplace ran a 20% campaign and sales went up. The keenest advertisers got most of the offers, so the old data credits the discount with sales that would happen anyway. In this simulation it suggests **+6.17 per advertiser**. The experiment shows **+0.93** for the same discount.

### The campaign flatters the discount

![Of every 617 the campaign shows, 524 were there before](docs/img/gap.svg)

### How the decision is made

![Two questions stand between the test and the price](docs/img/path.svg)

## Decisions

| ADR | Decision | Why |
|---|---|---|
| [0001](docs/adr/0001-experiment-first.md) | Decide from an experiment, not from campaign data | Campaign data mixes the offer with who received it |
| [0002](docs/adr/0002-net-revenue-metric.md) | Measure net revenue per advertiser | More sales at a lower price can lose money |
| [0003](docs/adr/0003-full-price-by-default.md) | With no proof, keep full price | The burden of proof is on the discount |

### What each discount earns

![10% has the best estimate, and 20% is too close to call](docs/img/arms.svg)

## Results

Net revenue per advertiser against full price. The intervals hold for the three arms together at 95%:

| Discount | Campaign data | Experiment |
|---|---|---|
| 10% | not offered | +0.97 [0.73, 1.21] |
| 20% | +6.17 [5.91, 6.44] | +0.93 [0.69, 1.17] |
| 30% | not offered | +0.45 [0.23, 0.67] |

**Recommendation: 10%.** The intervals of 10% and 20% overlap, so the test does not prove that 10% beats 20%. It is the best estimate and gives less away.

## Run it

```sh
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
promotion-experiment
pytest
```

## Limits

- Simulated data. The size of the effect is an assumption, and the method is the lesson.
- One decision, one purchase. Advertisers who learn to wait for discounts are not modelled.

## Study it

| Document | For |
|---|---|
| [Architecture](docs/architecture.md) | Views by reader, C4 levels and quality attributes |
| [Decisions](docs/adr) | Context, decision, options refused and consequences |
| [Mentoring guide](docs/mentoring.md) | Questions for engineers and architects |
| [Sources](docs/references.md) | Papers, theses, books and standards behind the choices |

## Licence and credits

[MIT](LICENSE). Written by Sophie Pyxis. Work goes straight to `main` in small commits, and CI checks each one.
