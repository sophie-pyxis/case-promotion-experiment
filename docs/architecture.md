**English** | [Português](pt-BR/architecture.md)

# Architecture: Which discount pays?

Organised as ISO/IEC/IEEE 42010 suggests: a reader, their concern, and the view that answers it.

| Reader | Concern | View |
| --- | --- | --- |
| Commercial director | Which price do I set, and how sure are we? | [The answer](../README.md#the-answer) |
| Finance | Where does the margin go? | [Causes](#causes) |
| Data scientist | What must hold before I read a number? | [The rule](#the-rule) and [Failures](#failures) |
| Engineer | What calls what, and where do I change it? | [Components](#components) and [Data](#data) |
| Principal architect | What has to be agreed between teams? | [Context](#context) and [The process](#the-process) |

## Context

![One rule stands between the sales chart and the price list](img/context.svg)

The project needs one number that sales reports do not contain: the cost of serving an order. That makes finance a partner of the design, not a reader of the result.

## Causes

![20% off earns +6.72 on new orders and gives all of it back](img/causes.svg)

The simulation can split the effect exactly. In a real test, cannibalisation is read from the control arm (its orders times the discount), and pull-forward is the difference between arms after the offer closes.

## The process

![All rules are fixed before day 1 of 77](img/sequence.svg)

![A test has three ways to end](img/states.svg)

The team agrees on three business numbers: the smallest useful gain, the gain that would be a pity to miss, and the number of looks. Everything else is computed.

## The rule

![Three questions in a fixed order lead to one instruction](img/rule.svg)

## Components

![The same rule serves the study, the simulation and your own file](img/modules.svg)

Rules are separate from input and output, because the simulation has to call exactly the function that decides. There is no layer of interfaces and adapters: one CSV reader and one text report do not need it.

## Data

![One advertiser is one row](img/model.svg)

| Column | Meaning | Refused when |
| --- | --- | --- |
| `advertiser` | Name or number, unique | it appears twice |
| `day` | Day of entry as a number, for example days since the start | it is not a number |
| `discount` | The discount that was **assigned**, used or not | it is not in the plan |
| `margin` | Margin of the 28 days after entry; 0 for no order | it is missing or infinite |
| `margin_before` | Margin of the period before entry | it is missing or infinite |
| `before_until` | Last day of that period, on the same scale as `day` | it is not before `day` |

Only advertisers whose 28 days are complete belong in the file.

## The covariate

![A covariate measured during the offer turns a gain into a loss](img/covariate.svg)

## Failures

![Four faults that once gave a confident answer now stop with a reason](img/failures.svg)

![Three common mistakes and their remedies](img/habits.svg)

## Quality attributes

Names from ISO/IEC 25010. An attribute without evidence is a wish.

| Attribute | How the design gives it | Evidence |
| --- | --- | --- |
| Functional correctness | Limits by numerical integration | `test_limits_equal_the_published_values`, `test_peeking_error_equals_the_published_table` |
| Functional correctness | Intervals contain the known truth | 94.8% measured, 95% promised |
| Functional appropriateness | The metric contains the cost | `test_a_discount_that_sells_more_but_loses_margin_is_not_launched` |
| Reliability | One seed per study, locked packages | `test_the_stored_experiment_can_be_repeated` |
| Reliability | Bad data is refused | the tests in `tests/test_data.py` |
| Security: accountability | Fingerprint of the plan in the report | `test_the_fingerprint_shows_a_late_edit` |
| Security: confidentiality | No network, no cloud package | `test_a_connection_is_refused`, `test_no_cloud_package_is_installed` |
| Interaction capability | One instruction, both languages, keyboard | `test_the_built_in_study_prints_one_instruction`, `test_figures_and_pages_are_up_to_date` |
| Maintainability | Every line has a reason, every figure is rebuilt | `test_every_line_of_this_repository_is_explained` |
| Performance efficiency | 1,000 whole experiments of 69,424 advertisers | part of `make demo`, about 70 seconds in all on an Apple silicon laptop |

## Where it sits in an enterprise method

| Document | TOGAF ADM phase |
| --- | --- |
| README, *In one minute* | A, Architecture Vision |
| Context, process and rule | B, Business Architecture |
| Data and components | C, Information Systems Architectures |
| ADR 0008 | D, Technology Architecture |
| Decision records | E, Opportunities and Solutions |
| CI and tests | G, Implementation Governance |
| *When to change* in each ADR | H, Architecture Change Management |

BIAN is not used: it describes banking, and this case is a marketplace.

## What the local version does not show

- **Assignment in production.** The hash is the real method, but nothing here measures its delay or what happens when the shop shows a cached price.
- **Late and corrected data.** Refunds after day 28 need a rule of their own.
- **Access rights.** In a company, the people who read interim results should not be the people who want the discount.
- **Many tests at once.** Overlapping tests need a registry of plans.

There is no cloud version. A test of this size fits in the memory of a laptop, so a cloud design would answer a question that nobody asked.
