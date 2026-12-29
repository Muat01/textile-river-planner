"""All comparisons. Plans are chosen on 2002-2007 river flow and scored on 2008-2012. Writes results/*.csv."""
from dataclasses import replace
from pathlib import Path
import numpy as np
import pandas as pd
import plant_model as pm
import dyehouse as dh

OUT = Path(__file__).resolve().parent / "results"
SEEDS = 20        # random futures used for scoring
TRAIN = 5         # random futures used for choosing a plan
BUDGETS = [5, 10, 15, 20, 25, 30, 35, 40, 50, 60]
ZERO = dict(restore=0.0, expand=0.0, storage=0.0, sites=0.0)
RANGES = dict(inflow=(10000, 20000), bypass_removal=(0.0, 0.4), cod_out=(115, 300), working=(0, 15000),
              basin_share=(0.2, 1.0), water_saving=(0.03, 0.25), load_follow=(0.0, 1.0), flexible=(0.0, 0.4),
              load_limited=(0.0, 1.0), sunday=(0.2, 1.0), noise=(0.05, 0.30), outage=(0.0, 0.10),
              cost_build=(10, 15), restore_ratio=(0.15, 1.0), cost_store=(0.7, 3.0), cost_run=(5000, 6000),
              cost_site=(100, 600), river_scale=(0.6, 1.4))


def rule_plan(budget, p):
    """Simple rule: repair up to the original design, then schedules, then new capacity."""
    u = p.unit_costs()
    r = min(max(pm.DESIGN - p.working, 0), budget / u["restore"]); left = budget - r * u["restore"]
    n = min(pm.SITES, np.floor(left / u["sites"] + 1e-9)); left -= n * u["sites"]
    e = min(pm.MAX_PLANT - max(pm.DESIGN, p.working), left / u["expand"])
    return dict(restore=r, expand=e, storage=0.0, sites=float(n))


def equal_split(budget, p):
    u = p.unit_costs(); q = budget / 4
    return dict(restore=min(max(pm.DESIGN - p.working, 0), q / u["restore"]), expand=q / u["expand"],
                storage=q / u["storage"], sites=float(min(pm.SITES, np.floor(q / u["sites"]))))


def stack(plans):
    return {k: np.array([q[k] for q in plans]) for k in ZERO}


def compare(p, train, test_river, budgets=BUDGETS):
    names, plans = ["nothing"], [ZERO]; bud = [0]
    for b in budgets:
        for nm, q in dict(best=pm.best_plan(b, p, train)[0], rule=rule_plan(b, p), equal_split=equal_split(b, p),
                          restore_only=pm.best_plan(b, p, train, ("restore",))[0],
                          expand_only=pm.best_plan(b, p, train, ("expand",))[0],
                          sites_only=pm.best_plan(b, p, train, ("sites",))[0],
                          restore_expand=pm.best_plan(b, p, train, ("restore", "expand"))[0]).items():
            names.append(nm); plans.append(q); bud.append(b)
    S = stack(plans); runs = []
    for s in range(SEEDS):
        r = pm.simulate(S, p, pm.make_inputs(test_river, p, 100 + s))
        runs.append(pd.DataFrame({k: r[k] for k in ("mean_added", "dry_added", "days_over_25", "tonnes_per_year", "spilled_share")}))
    a = np.stack([x.values for x in runs]); cols = runs[0].columns
    d = pd.DataFrame(a.mean(0), columns=cols)
    d["mean_added_low"], d["mean_added_high"] = np.percentile(a[:, :, 0], [2.5, 97.5], axis=0)
    d.insert(0, "strategy", names); d.insert(1, "budget_bn_rp", bud)
    for i, k in enumerate(ZERO):
        d.insert(2 + i, k, S[k].round(0))
    d["cost_bn_rp"] = pm.cost(S, p)
    return d


def threshold(p, test_river):
    """Harm avoided per billion rupiah by the schedule programme and by 1,000 m3/day of repair, against working capacity."""
    u = p.unit_costs(); rows = []
    inputs = [pm.make_inputs(test_river, p, 100 + s) for s in range(SEEDS)]
    for w in np.arange(0, 20001, 1000):
        q = replace(p, working=float(w))
        S = stack([ZERO, {**ZERO, "sites": 24.0}, {**ZERO, "restore": 1000.0}, {**ZERO, "storage": 20000.0}])
        m = np.mean([pm.simulate(S, q, i)["mean_added"] for i in inputs], axis=0)
        rows.append((w, m[0], m[1], (m[0] - m[1]) / (24 * u["sites"]), (m[0] - m[2]) / (1000 * u["restore"]),
                     (m[0] - m[2]) / (1000 * u["expand"]), (m[0] - m[3]) / (20000 * u["storage"])))
    return pd.DataFrame(rows, columns=["working_m3_day", "added_none", "added_with_schedules", "per_bn_schedules", "per_bn_repair", "per_bn_new_capacity", "per_bn_storage"])


def draws(n=300, seed=7):
    rng = np.random.default_rng(seed); k = list(RANGES)
    u = (np.argsort(rng.random((len(k), n)), axis=1) + rng.random((len(k), n))) / n      # Latin hypercube
    X = {c: RANGES[c][0] + u[i] * (RANGES[c][1] - RANGES[c][0]) for i, c in enumerate(k)}
    return pd.DataFrame(X)


def wide_test(n=300, budgets=(10, 20, 30, 40)):
    X = draws(n); river = pm.load_river(start="2005", end="2007"); tr = pm.load_river(start="2008"); rows = []
    for i, x in X.iterrows():
        p = pm.Params(**x.to_dict(), cod_in=1443 / (1 - x.bypass_removal))      # keep the 2014 measurement fixed
        a, b = pm.make_inputs(river, p, 1000 + i), pm.make_inputs(tr, p, 5000 + i)
        for B in budgets:
            best, _ = pm.best_plan(B, p, a)
            cand = dict(nothing=ZERO, best=best, rule=rule_plan(B, p), sites=pm.best_plan(B, p, a, ("sites",))[0],
                        expand=pm.best_plan(B, p, a, ("expand",))[0], no_sites=pm.best_plan(B, p, a, ("restore", "expand", "storage"))[0])
            r = pm.simulate(stack(list(cand.values())), p, b)["mean_added"]
            rows.append(dict(draw=i, budget=B, **{"plan_" + k: v for k, v in best.items()}, **dict(zip(["h_" + c for c in cand], r)), **x.to_dict()))
    return pd.DataFrame(rows)


def cases(p):
    """One assumption at a time at two budgets."""
    alt = [("base", {})]
    for w in (0, 8000, 15000): alt.append((f"working capacity today {w}", dict(working=float(w))))
    alt += [("schedules save 6%", dict(water_saving=.06)), ("schedules save 20%", dict(water_saving=.20)),
            ("repair costs as much as new", dict(restore_ratio=1.0)), ("repair costs 15% of new", dict(restore_ratio=.15)),
            ("capacity set by flow only", dict(load_limited=0.)), ("capacity set by load only", dict(load_limited=1.)),
            ("programme 600 m Rp per factory", dict(cost_site=600.)), ("programme 100 m Rp per factory", dict(cost_site=100.)),
            ("basin 20% usable", dict(basin_share=.2)), ("inflow 10,000", dict(inflow=10000.)), ("plant down 10% of days", dict(outage=.10)),
            ("river 40% lower", dict(river_scale=.6))]
    rows = []
    for nm, kw in alt + [("river without monthly correction", None)]:
        col = "near_plant_m3s" if kw is None else "near_plant_scaled_m3s"
        q = replace(p, **(kw or {}))
        a = [pm.make_inputs(pm.load_river(col, end="2007"), q, s) for s in range(TRAIN)]; tests = [pm.make_inputs(pm.load_river(col, start="2008"), q, 100 + s) for s in range(SEEDS)]
        for B in (20, 40):
            best, _ = pm.best_plan(B, q, a)
            S = stack([ZERO, best, rule_plan(B, q)]); m = np.mean([pm.simulate(S, q, t)["mean_added"] for t in tests], axis=0)
            rows.append(dict(case=nm, budget=B, **{k: round(v) for k, v in best.items()}, nothing=m[0], best=m[1], rule=m[2]))
    return pd.DataFrame(rows)


def bound(p, train, budgets=(10, 20, 30, 40)):
    """How far is the no-forecast operator from a planner who knows river and inflow in advance?"""
    rows = []
    for B in budgets:
        v = pm.best_plan(B, p, train)[1]
        L = [pm.solve_lp(B, n, p, train) for n in (0, 6, 12, 18, 24)]; L = min([x for x in L if x], key=lambda x: x["value"])
        M = [pm.solve_lp(B, n, p, train, True) for n in (0, 6, 12, 18, 24)]; M = min([x for x in M if x], key=lambda x: x["value"])
        rows.append(dict(budget=B, simulator=v, lp=L["value"], lp_sites=L["sites"], lp_restore=L["restore"], lp_expand=L["expand"], lp_storage=L["storage"],
                         lp_timed=M["value"], timed_sites=M["sites"], timed_restore=M["restore"], timed_expand=M["expand"], timed_storage=M["storage"]))
    return pd.DataFrame(rows)


def break_even(p, test_river):
    """Water cut at which the schedule programme avoids as much harm per rupiah as repair or new capacity."""
    rows = []; inputs = [pm.make_inputs(test_river, p, 100 + s) for s in range(5)]
    grid = np.arange(0, 0.41, 0.01)
    for w in (0, 4000, 8000, 12000, 15000):
        for c in (100.0, 250.0, 600.0):
            q = replace(p, working=float(w), cost_site=c); u = q.unit_costs()
            S = stack([ZERO, {**ZERO, "restore": 1000.0}])
            m = np.mean([pm.simulate(S, q, i)["mean_added"] for i in inputs], axis=0)
            rep, new = (m[0] - m[1]) / (1000 * u["restore"]), (m[0] - m[1]) / (1000 * u["expand"])
            g = np.array([m[0] - np.mean([pm.simulate({**ZERO, "sites": 24.0}, replace(q, water_saving=v), i)["mean_added"][0] for i in inputs]) for v in grid]) / (24 * u["sites"])
            f = lambda target: float(np.interp(target, g, grid)) if g.max() >= target else np.nan
            rows.append((w, c, f(rep) if w < pm.DESIGN - 1000 else np.nan, f(new)))
    return pd.DataFrame(rows, columns=["working_m3_day", "programme_m_rp_per_factory", "saving_to_match_repair", "saving_to_match_new_capacity"])


def dyehouse_table(n=30):
    rows = []
    for s in (0.5, 1, 2, 3, 6):
        x = np.array([dh.saving(s, k) for k in range(n)])
        rows.append((s, x[:, 0].mean(), *np.percentile(x[:, 0], [2.5, 97.5]), x[:, 1].mean(), x[:, 2].mean()))
    return pd.DataFrame(rows, columns=["slack_days", "saving", "low", "high", "late_before_h", "late_after_h"])


def main():
    OUT.mkdir(exist_ok=True); p = pm.Params()
    train = [pm.make_inputs(pm.load_river(end="2007"), p, s) for s in range(TRAIN)]; test = pm.load_river(start="2008")
    jobs = dict(budgets=lambda: compare(p, train, test), threshold=lambda: threshold(p, test), cases=lambda: cases(p),
                bound=lambda: bound(p, train[1]), dyehouse=lambda: dyehouse_table(), break_even=lambda: break_even(p, test), wide_test=lambda: wide_test())
    for k, f in jobs.items():
        f().to_csv(OUT / f"{k}.csv", index=False); print("saved", k, flush=True)


if __name__ == "__main__":
    main()
