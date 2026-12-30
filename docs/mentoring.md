**English** | [Português](pt-BR/mentoring.md)

# Mentoring guide: Which discount pays?

Read the README first and answer alone. Then compare with the points below. A good answer names a number, a risk, and what would change your mind.

## Senior engineer

1. **The split came out as 50.8% and 49.2%. Is that a problem?**
   It depends on the count. With 1,000 advertisers it is normal; with 100,000 it is a broken system. A good answer uses a chi-square test, a strict limit such as 0.001, and looks for the lost people instead of correcting the numbers.
2. **Why is one row per advertiser and not one per week?**
   Chance was applied to advertisers. Weeks of one person are similar, so they add rows but little evidence. A good answer quotes the measured effect: 14.9% false findings instead of 5%.
3. **The file has 200 rows without a margin. Do you drop them?**
   No. Missing rows are rarely missing by chance, and may be missing more often in one arm. A good answer separates "no order" (zero) from "unknown".
4. **How do you test code whose answer is random?**
   With a known truth, a fixed seed, and a tolerance taken from the simulation error. A good answer also tests against published values.

## Principal engineer

1. **The sales director opens the dashboard every morning. What do you change?**
   Not the director. The dashboard shows progress and data quality, but no effect between looks. A good answer knows the cost of both options: planned looks, or an always-valid interval.
2. **How many advertisers do you need, and which input matters most?**
   Size falls with the square of the distance between target and minimum gain. Half of the distance needs four times the people. A good answer asks for the spread from history and for the correlation with the past.
3. **Somebody proposes revenue in the first week as covariate, because the correlation is higher. What do you say?**
   The offer changes that number. The adjustment removes part of the effect, and the narrow interval hides it. A good answer explains it without a formula.
4. **The discount works for customers in the north. Do you launch it there?**
   First ask how many segments were examined. With twenty segments and no effect, a "winner" appears in about two tests out of three. A good answer plans a new test for the north.
5. **What breaks at ten times the volume?**
   Not the arithmetic. Small, useless effects become significant, so the minimum gain matters more. Reading a CSV into memory is the first technical limit.

## Principal architect

1. **Who owns the smallest useful gain?**
   The business, before the start, in writing. A good answer explains why data science must not choose it alone.
2. **The effect disappears after a month. Name three reasons, and what the design would have shown.**
   Pull-forward, novelty, and customers who learned to wait. The first is visible in the second period. The other two need a longer test, or a group that never gets offers.
3. **Which other teams does this decision bind?**
   Finance supplies the cost per order, legal checks different prices, support answers the questions, and the shop must keep the assignment stable.
4. **When is a test the wrong tool?**
   When people influence each other, when there are too few of them, when the harm cannot be undone, or when the decision is already made.
5. **You inherit twelve reports that say "significant". How do you decide which ones to trust?**
   Ask for the plan, the number of looks, the number of metrics and segments, and the split. Repeat the important ones.

## The same idea in other repositories

Read the two decisions side by side. The idea is the same, and the reasons are not.

| Idea | Here | There |
|---|---|---|
| A replaced decision stays readable | [0003](adr/0003-full-price-by-default.md) | [ADR Hub: approval and effect are two dates](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/adr/0008-two-dates.md) |
| Nothing from the future enters the past | [0007](adr/0007-past-margin-as-covariate.md) | [Star rating: use the text and nothing else](https://github.com/sophie-pyxis/case-review-rating-nlp/blob/main/docs/adr/0001-no-leakage.md) |
| The easy measure can deceive | [0004](adr/0004-margin-over-28-days.md) | [LoL line-ups: time order and log loss](https://github.com/sophie-pyxis/lol-win-prediction/blob/main/docs/adr/0006-time-order-and-proper-scores.md) |

**Compare.** In this case the leak is a number measured after entry; in the star rating it is a copied text. Which check would have found both?

Which level would each decision have in your company, and who would approve it? The [decision guide](https://github.com/sophie-pyxis/adr_hub/blob/main/docs/decision-guide.md) of ADR Hub helps you to answer.

The free course [Sopa Architecture Formation](https://sophie-pyxis.github.io/sopa-architecture-formation/#casos) lists the lessons that use this repository.
