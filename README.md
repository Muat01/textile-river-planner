# Textile River Planner

[![tests](https://github.com/Muat01/textile-river-planner/actions/workflows/tests.yml/badge.svg)](https://github.com/Muat01/textile-river-planner/actions/workflows/tests.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-22C98A.svg)](LICENSE)

**A treatment plant shared by textile factories cannot cope, and the river pays. Should the money go to repair, new capacity, storage or better dyeing schedules?** This project answers it for a plant on the upper Citarum in Indonesia, with a simulator, a plan search and river flow rebuilt from weather data.

**[Read the paper (PDF)](paper/paper.pdf)** · [Literature review](docs/literature-review.md) · [Data sources](data/SOURCE.md)

![Added COD by budget and strategy, and the gain per rupiah of each option](docs/plans.png)

> The results come from a model with many assumed values. They are not measurements of the plant and not advice on what to build.

## Results

COD is the oxygen that the waste can use up, a common measure of organic pollution. The table shows how much the plant adds to the river, as a yearly mean.

| Yearly budget (billion Rp) | Best plan | Added COD (mg/L) | Days a year above 25 mg/L |
|---:|---|---:|---:|
| 0 | nothing | 11.4 | 50 |
| 10 | repair | 8.7 | 35 |
| **20** | **repair** | **6.0** | **16** |
| 30 | repair, schedules in 6 factories | 3.3 | 4 |
| 40 | repair, schedules in all 24, some new capacity | 1.7 | 1 |

- **Repair first.** At 20 billion, new capacity alone leaves 7.3 mg/L and an equal split leaves 8.0.
- **Schedules wait their turn.** Alone they cut the added COD by 10%, because the plant still cannot treat most of the water. They pay once repair is nearly complete.
- **Storage matters last,** and waiting for a better river day gains 0 to 7% even with perfect foresight.
- **The open question is the saving.** Schedules must cut wastewater by about 21% to match repair. Published cases report 18 to 30%; my simplified dyehouse gives about 6%. Someone should measure it before paying for it.

![River flow in 2007, and COD added by month](docs/river.png)

## What is real and what is assumed

| Real or published | Assumed by me |
|---|---|
| Daily river flow in 2007 (Indonesian gauge yearbook) | River flow in other years, rebuilt from NASA rainfall |
| Inflow and design capacity of the plant (2016, read from a search extract) | Identical factories, hourly and weekly pattern |
| Quality of the outflow: six samples published in 2014 | Untreated strength, chosen to match those samples |
| Legal limits of 2025 | Cost of repair, storage and the scheduling programme |
| Building and running costs: **one** vendor newsletter of 2018 | Water saved by schedules (15%) |
| Capacity working today: operator statement in the press | Dyeing orders are generated |

**Main weaknesses:** the plant's present state is unknown, and "repair before new capacity" follows from the assumption that repair costs 40% of building new. If the plant already treats 15,000 m³ a day, schedules and new capacity come first. This is a working paper and has not been peer reviewed.

## How it works

1. **`build_flow.py`** fits a rainfall-runoff model (GR4J) to one year of measured flow and rebuilds 2002 to 2012.
2. **`plant_model.py`** simulates the plant in six-hour steps: treat what it can, store the rest, spill when full. A kilogram of COD counts more when the river is low.
3. **`experiments.py`** picks the best plan for each budget on 2002 to 2007, scores it on 2008 to 2012, and repeats the choice for 300 sets of assumptions. A linear program with perfect foresight gives a bound.
4. **`dyehouse.py`** reorders dye batches to save cleaning water without adding delay.

## Run it

```bash
pip install -r requirements.txt pytest
python -m pytest -q        # tests, a few seconds
python experiments.py      # all results, about 15 minutes
python figures.py          # figures
python build_flow.py       # optional: rebuild river flow, about a minute
```

To try your own numbers, change `Params` in `plant_model.py`.

## Files

| Path | Content |
|---|---|
| `plant_model.py`, `dyehouse.py`, `flow_model.py` | The three models |
| `experiments.py`, `figures.py`, `build_flow.py` | Every result, figure and flow series |
| `data/` | Tables, with the [source and status](data/SOURCE.md) of each value |
| `results/` | Saved output |
| `paper/` | LaTeX source and PDF |
| `tests/` | Model checks, and checks that the paper and this page match the results |

## Next steps

- The plant's present capacity and outflow quality, and a real quote for repair.
- Water per kilogram in one dyehouse, before and after resequencing.
- Flow and strength of each factory.

## Author

Muatasem Hadi, master's student in Industrial Engineering, Telkom University.
