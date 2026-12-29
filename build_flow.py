"""Fit the rainfall-runoff model to 2007 and rebuild daily river flow for 2002-2012. Takes about a minute."""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import differential_evolution
import flow_model as fm

DATA = Path(__file__).resolve().parent / "data"
# mean flow by month at Nanjung, 1993-2002 (Forum Geografi, journals.ums.ac.id/fg/article/download/2357/1621, Table 1)
CLIMATE = np.array([80.6, 112.9, 119.9, 131.8, 86.0, 48.5, 69.6, 24.0, 21.7, 43.0, 72.1, 68.2])
AREA_SHARE = 1035 / 1675      # catchment at the plant over catchment at Nanjung; flow ASSUMED proportional


def fit(rain, pet, seen, mask, seed=1):
    """Match both normal and log flow in 2007; 2005-2006 only warm the model up."""
    p, e = rain["2005":"2007"].values, pet["2005":"2007"].values
    skip = len(p) - 365; target = seen.values / fm.MM_TO_M3S

    def loss(x):
        q = fm.gr4j(p, e, np.exp(x[0]), x[1], np.exp(x[2]), x[3])[skip:][mask] + 1e-3
        o = target[mask]
        return -(fm.kge(o, q) + fm.kge(np.log(o), np.log(q))) / 2 if np.isfinite(q).all() else 9.0

    box = [(np.log(50), np.log(3000)), (-8, 5), (np.log(5), np.log(500)), (0.5, 6)]
    x = differential_evolution(loss, box, popsize=8, maxiter=35, seed=seed, tol=1e-4).x
    return np.exp(x[0]), x[1], np.exp(x[2]), x[3]


def main():
    w = pd.read_csv(DATA / "nasa_power_daily.csv", index_col=0, parse_dates=True)
    seen = pd.read_csv(DATA / "river_flow_daily_2007.csv", index_col=0, parse_dates=True)["nanjung_m3s"]
    pet = pd.Series(fm.oudin_pet(w.index, w.T2M), w.index)
    run = lambda x, a="2001", b="2012": pd.Series(fm.gr4j(w.PRECTOTCORR[a:b].values, pet[a:b].values, *x), w.loc[a:b].index) * fm.MM_TO_M3S
    x = fit(w.PRECTOTCORR, pet, seen, np.ones(365, bool)); q = run(x)
    month = seen.index.month.values; held = pd.Series(np.nan, seen.index)
    for b in range(6):
        out = np.isin(month, [2 * b + 1, 2 * b + 2])
        held[out] = run(fit(w.PRECTOTCORR, pet, seen, ~out, seed=2), "2005", "2007")["2007"].values[out]
    k = lambda s: (round(fm.kge(seen.values, s.values), 2), round(fm.kge(np.log(seen.values), np.log(s.values)), 2))
    print("parameters", np.round(x, 2), "fit", k(q["2007"]), "held out", k(held))
    q = q["2002":]; by = q.groupby(q.index.month).mean().values
    d = pd.DataFrame({"nanjung_m3s": q, "near_plant_m3s": q * AREA_SHARE})
    d["near_plant_scaled_m3s"] = d.near_plant_m3s * (CLIMATE / by)[d.index.month - 1]
    print("mean", round(q.mean(), 1), "measured 1993-2002", round(CLIMATE.mean(), 1), "exceeded 95% of days", round(np.percentile(q, 5), 2))
    return d.round(3).rename_axis("date")


if __name__ == "__main__":
    main().to_csv(DATA / "river_flow_reconstructed_2002_2012.csv")
