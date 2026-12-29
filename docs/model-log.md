# Textile wastewater plant: model log

Model step of the third research project (30 December 2026). The question: how should a yearly budget be split between repairing the shared plant at Cisirung, enlarging it, adding storage and improving dyeing schedules, so that the river receives the least COD when its flow is low?

**These are results of a model with many assumed values, not measurements of the plant.**

## Answer

1. **Repair first.** Up to about Rp 25 billion a year the best plan puts everything into repair. This follows partly from the assumption that repair costs 40% of new capacity; if it costs the same, new capacity and schedules take its place.
2. **Schedules come once repair is nearly finished.** They enter at about Rp 30 billion and reach all 24 factories at 35. Before that, a rupiah spent on repair does more.
3. **Schedules alone do little.** With all factories joined they cut the added COD by 10%, because the plant still cannot treat most of the water.
4. **Extra storage does almost nothing until the plant can treat nearly all its inflow.** It appears in the best plan only from Rp 50 billion.
5. **Waiting for a better river day is worth little.** Even with perfect knowledge of the future, letting factories move flow within the week improves the result by 0 to 7%.

| Yearly budget (bn Rp) | Repair (m3/day) | New (m3/day) | Storage (m3) | Factories | Added COD (mg/L) | Days a year above 25 mg/L |
|---|---|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 | 11.4 | 50 |
| 10 | 3,859 | 0 | 0 | 0 | 8.7 | 35 |
| 20 | 7,717 | 0 | 0 | 0 | 6.0 | 16 |
| 30 | 10,997 | 0 | 0 | 6 | 3.3 | 4 |
| 40 | 11,120 | 1,494 | 0 | 24 | 1.7 | 1 |
| 60 | 11,120 | 4,894 | 40,000 | 24 | 1.1 | 0.3 |

At 20 billion, new capacity alone leaves 7.3 mg/L and an equal split leaves 8.0, against 6.0 for the best plan.

## When do schedules pay?

The answer depends on how much water they really save. With 4,000 m3/day working and a programme cost of Rp 250 million per factory, schedules must cut wastewater by about 21% to match repair and 16% to match new capacity. With 12,000 working, the figures fall to 17% and 13%. A programme at Rp 100 million needs only about 9% and 7%.

Two sources disagree on the saving:

- Published cases report 18-21% and 20-30% less fresh water in two factories.
- My own dyehouse test, on generated orders, saves about 6% at best, and under 1% when due dates are tight. It counts only cleaning water between colours.

At 6% the programme never enters the best plan at 20 or 40 billion. **The real saving should be measured in one factory before anyone pays for the programme.**

## Test of the assumptions

I drew 300 sets of 18 values over wide ranges and solved four budgets for each (1,200 best plans).

| Yearly budget | Median cut in added COD | Repair used | Schedules used | New capacity used | Storage used |
|---|---|---|---|---|---|
| 10 | 30% | 93% | 36% | 23% | 17% |
| 20 | 51% | 93% | 50% | 36% | 37% |
| 30 | 64% | 89% | 68% | 55% | 58% |
| 40 | 70% | 82% | 81% | 73% | 81% |

A simple rule (repair, then schedules, then new capacity) is close to the best plan: it gives up 0 to 2 percentage points of the cut at the median, 8 to 10 at the worst tenth, and up to 29 in the worst draw. Schedules are therefore the least settled part of the plan. Cost ranges in these draws never made repair dearer than new capacity.

If the plant already works at 15,000 m3/day, as its operator planned for 2025, almost no repair is left and schedules plus some new capacity become the first choice.

## Method

- **Simulator.** Six-hour steps, 24 factories, one equalisation basin. The operator has no forecast: treat all it can, store the rest, spill when full. Water balance closes to rounding.
- **Harm measure.** COD added by the plant to the river, averaged over time, so low-flow days weigh more. Background pollution and decay are ignored.
- **Choice of plan.** A grid of plans that spend the budget, scored on five random futures with 2002-2007 river flow. The wide test used one future and 2005-2007.
- **Scoring.** River flow of 2008-2012 and 20 other random futures.
- **Check.** A linear programme that knows the future picks the same repair at 10 and 20 billion, and its added COD is 4 to 8% lower across the four budgets, so the simple operating rule loses little.
- **Tests.** 11 pass.

A first version chose plans on a single random future and sometimes lost to the simple rule. It was changed to five.

## Main assumed values

Untreated strength 1,800 mg/L (set so that the 2014 effluent is reproduced), 4,000 m3/day working today (operator statement), repair at 40% of the cost of new capacity, storage at Rp 1.5 million per m3, programme at Rp 250 million per factory a year, 15% water saving, 8% interest over 15 years, 3% of days with the plant down. The full list is in `plant_model.py`, each marked published, press, vendor or ASSUMED.

## Limits

- The plant's present state is the most important unknown.
- Factories are identical in the model. Their real flows were not available.
- Building and running costs come from one vendor newsletter of 2018 and were not adjusted for inflation.
- Money saved by factories on water and dye is not counted, which works against schedules.
- River flow is rebuilt from rainfall.
