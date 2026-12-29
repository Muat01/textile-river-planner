# Textile wastewater at Cisirung: data log

Data step of the third research project (30 December 2026). Every value in `plant_facts.csv` carries a status: published, regulation, press, vendor, assumed or missing.

## Main findings

1. **The plant's effluent was close to untreated in 2014.** Six daily samples of its outflow averaged 1,443 mg/L of COD (1,216 to 1,667) and suspended solids barely changed between inlet and outlet (988 and 971 mg/L).
2. **At that quality the plant alone can break the river limit in the driest months.** If all the 2016 factory inflow (207 L/s) left at the 2014 quality, it would add a median of 34 mg/L of COD to the river in August and September, against a class II limit of 25. From July to October it would pass 25 on about 52% of days, or 74% if the flow model is not corrected for its low bias. In March and April it adds about 5.
3. **At the 2025 legal limit the effect nearly disappears.** With 115 mg/L the added COD never exceeds about 10 to 11 mg/L.
4. **Capacity is moving.** The operator said it had handled about 4,000 m3 a day for years, planned 8,000 in 2024 and 15,000 in 2025. The factories sent about 17,850 in 2016. Whether the plans were met is unknown.

Points 2 and 3 are calculations, not measurements. They ignore pollution already in the river and any decay, and assume flow near the plant is proportional to catchment area.

## Files

| File | Content | Origin |
|---|---|---|
| `river_flow_daily_2007.csv` | Measured daily flow at Nanjung and Dayeuhkolot, 365 days | Balai Hidrologi 2007 yearbook, copy at luk.staff.ugm.ac.id/stat/data/DebitSungaiCitarum2007.pdf |
| `river_flow_reconstructed_2002_2012.csv` | Daily flow rebuilt from rainfall: at Nanjung, near the plant, and near the plant after monthly correction | our model, `flow_model.py` and `build_flow.py` |
| `nasa_power_daily.csv` | Daily rain, temperature, humidity, wind and sun, 2001-2012 | NASA POWER |
| `plant_effluent_2014.csv` | Six daily effluent samples | Ayu & Roosmini 2014, Jurnal Teknik Lingkungan 20(2), 109-119, Table 3 |
| `plant_facts.csv` | Flows, capacity, limits, costs, assumptions and gaps | listed row by row |

## Checks

- **Gauge tables.** They came through an automatic reading of the PDF. All 24 monthly figures computed from the daily values match the printed ones (one differs by 1 mm from rounding), as do both annual means.
- **Dayeuhkolot is unusable for absolute flow.** Its record implies 5,633 mm of runoff in 2007 from about 2,335 mm of rain. Nanjung gives 1,286 mm, which is plausible. The two rise and fall together (rank correlation 0.91).
- **Majalaya is also unusable.** Its published 1993-2002 mean, 181 m3/s, exceeds the 73 m3/s measured downstream at Nanjung.
- **Rainfall after 2012 was left out.** The NASA series jumps from 2,224 mm a year (2001-2012) to 3,211 (2013-2025, not in this folder). That looks like a change in the product, though I did not trace the cause.
- **Rainfall resolution.** Four points across the basin returned identical series, so this is one value for the whole basin.

## Flow model

GR4J with potential evaporation from temperature (Oudin), fitted on 2007 only.

| Test | Result |
|---|---|
| Fit on 2007, normal and log flow (KGE) | 0.65 and 0.86 |
| Two-month blocks held out (KGE) | 0.51 and 0.80 |
| Mean flow 2002-2012 against measured 1993-2002 | 68.4 and 73.2 m3/s |
| Flow exceeded 95% of the time, against a published 6.31 | 5.55 m3/s |

It is good for seasons and low flow and poor for single floods. It runs too low in July (by a factor of 2.6) and October (2.0), so a corrected series scales each month to the measured 1993-2002 mean. The two series bracket the answer; use both.

## Rules

- Permen LH 12/2025 (4 September 2025) replaces the textile limits of P.16/2019. For more than 1,000 m3 a day: COD 115, BOD 35, TSS 30 mg/L. These are for a factory treating its own water. A shared plant's limit is a flow-weighted mix of its members' limits, so 115 is the strict end.
- River COD classes II, III and IV: 25, 40 and 80 mg/L (PP 22/2021, taken from a secondary page).

## Still missing

- Flow of each factory, and the hourly inflow pattern. The first may be in Adiana et al. 2018, whose site did not open.
- Influent COD. Only effluent values were readable.
- Repair cost. Only a vendor's 2018 figures exist: Rp 10-15 million per m3/day to build, Rp 5,000-6,000 per m3 to run.
- Dyeing orders. They will be generated and labelled as assumed.
- The plant's present condition.
