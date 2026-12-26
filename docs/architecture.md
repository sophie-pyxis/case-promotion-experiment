# Architecture: Which discount pays?

## Who reads what

Organised as ISO/IEC/IEEE 42010 suggests: a reader, their concern and the view that answers it.

| Reader | Concern | View |
|---|---|---|
| Commercial director | Which price do I set? | What each discount earns |
| Analyst | Why do the two numbers differ? | The campaign flatters the discount |
| Data scientist | What must hold before I read the test? | How the decision is made |
| Principal architect | What do our reports hide? | What a sales chart hides |

### What a sales chart hides

![A sales chart shows one part in five of the story](img/iceberg.svg)

## Quality attributes

Names from ISO/IEC 25010. An attribute without evidence is a wish.

| Attribute | How the design gives it | Evidence |
|---|---|---|
| Functional correctness | Intervals contain the known truth | `test_the_experiment_covers_the_truth` |
| Reliability | Fixed seeds, same answer each run | `promotion-experiment` |
| Usability | One recommendation, with its interval | Command output |
| Performance efficiency | Bootstrap memory does not grow with draws | Not measured |

## Where it sits in an enterprise method

| Document | TOGAF ADM phase |
|---|---|
| README, *In one minute* | A, Architecture Vision |
| Views above | B, C and D, Business, Information Systems and Technology |
| Decision records | E, Opportunities and Solutions |
| CI and tests | G, Implementation Governance |

