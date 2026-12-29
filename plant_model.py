"""Shared textile wastewater plant on the upper Citarum: simulator, plan search and linear programme.

Four levers share one yearly budget:
  restore  bring existing but failing treatment capacity back to the legal limit (m3/day)
  expand   build new treatment capacity (m3/day)
  storage  add holding volume (m3)
  sites    number of factories that join a dyeing-schedule programme

Time runs in 6-hour blocks. The harm measure is the COD that the plant adds to the river,
in mg/L averaged over time, so a kilogram counts for more when the river is low.
Values marked ASSUMED have no public source; experiments.py tests them over wide ranges.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
from pathlib import Path
import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent / "data"
SITES = 24          # factories connected in 2016 (Adiana et al. 2018)
DESIGN = 15120.0    # m3/day, 175 L/s design average (Adiana et al. 2018)
MAX_PLANT = 30240.0 # m3/day, 350 L/s planned after revitalisation (same source)
BLOCKS = 4


@dataclass(frozen=True)
class Params:
    inflow: float = 17851.0      # m3/day, 2016 total (published)
    cod_in: float = 1800.0       # mg/L, ASSUMED so that cod_in*(1-bypass_removal) is about the 1,443 measured in 2014
    bypass_removal: float = 0.20 # ASSUMED share of COD removed from water the plant cannot treat properly
    cod_out: float = 115.0       # mg/L, legal limit for more than 1,000 m3/day (Permen LH 12/2025)
    working: float = 4000.0      # m3/day treated properly today: operator's long-run figure (press); true state unknown
    basin: float = 15000.0       # m3 existing equalisation basin (press)
    basin_share: float = 0.7     # ASSUMED usable share of that basin
    water_saving: float = 0.15   # ASSUMED wastewater cut at a joined factory (18-21% fresh water published elsewhere)
    load_follow: float = 0.5     # ASSUMED share of the water cut that also removes COD
    flexible: float = 0.20       # ASSUMED share of a joined factory's flow that can move within the week
    load_limited: float = 0.5    # ASSUMED 0 = capacity set by flow, 1 = capacity set by COD load
    sunday: float = 0.5          # ASSUMED Sunday flow relative to a working day
    noise: float = 0.15          # ASSUMED week-to-week variation of inflow
    outage: float = 0.03         # ASSUMED share of days with the plant down
    cost_build: float = 12.5     # million Rp per m3/day (vendor range 10-15, 2018)
    restore_ratio: float = 0.40  # ASSUMED restoration cost relative to new capacity
    cost_store: float = 1.5      # ASSUMED million Rp per m3 of storage
    cost_run: float = 5500.0     # Rp per m3 treated (vendor range 5,000-6,000, 2018)
    cost_site: float = 250.0     # ASSUMED million Rp per joined factory and year
    rate: float = 0.08           # ASSUMED interest rate
    years: float = 15.0          # ASSUMED asset life
    river_scale: float = 1.0     # multiplies river flow

    @property
    def annuity(self):
        return self.rate / (1 - (1 + self.rate) ** -self.years)

    def unit_costs(self):
        """Yearly cost in billion Rp per unit: restore, expand (m3/day), storage (m3), site."""
        run = self.cost_run * 365 / 1e9
        a = self.annuity / 1000
        return dict(restore=self.cost_build * self.restore_ratio * a + run,
                    expand=self.cost_build * a + run,
                    storage=self.cost_store * (a + 0.02 / 1000),
                    sites=self.cost_site / 1000)


def load_river(column="near_plant_scaled_m3s", start=None, end=None):
    q = pd.read_csv(DATA / "river_flow_reconstructed_2002_2012.csv", index_col=0, parse_dates=True)[column]
    return q.loc[start:end]


def make_inputs(river, p: Params, seed=0):
    """Random inflow and outages for each 6-hour block, plus river volume per block (m3)."""
    rng = np.random.default_rng(seed)
    days = len(river)
    hour = np.array([0.8, 1.1, 1.1, 1.0])                 # ASSUMED daily pattern
    week = np.where(river.index.dayofweek.values == 6, p.sunday, 1.0)
    prof = (week[:, None] * hour[None, :]).ravel()
    prof /= prof.mean()
    nw = days // 7 + 2
    z = np.zeros(nw)
    for i in range(1, nw):
        z[i] = 0.6 * z[i - 1] + 0.8 * rng.standard_normal()
    level = np.exp(p.noise * z - p.noise ** 2 / 2)[np.arange(days) // 7]
    up = np.ones(days)
    if p.outage > 0:
        d = 0
        while True:                                       # outages last 3 days on average
            d += int(rng.geometric(p.outage / (3 * (1 - p.outage))))
            if d >= days:
                break
            k = int(rng.geometric(1 / 3))
            up[d:d + k] = 0
            d += k
    rep = lambda x: np.repeat(x, BLOCKS)
    return dict(prof=prof, level=rep(level), up=rep(up), river=rep(river.values * p.river_scale * 86400 / BLOCKS),
                month=rep(river.index.month.values), days=days)


def plan_effects(plan, p: Params):
    """What a set of plans (arrays) does to flow, strength, flexibility, capacity and storage."""
    share = np.asarray(plan["sites"], float) / SITES
    cut = p.water_saving * share
    vol = 1 - cut
    cod = p.cod_in * (1 - p.load_follow * cut) / vol
    cap = (p.working + np.asarray(plan["restore"], float) + np.asarray(plan["expand"], float)) * (p.cod_in / cod) ** p.load_limited
    store = p.basin * p.basin_share + np.asarray(plan["storage"], float)
    return vol, cod, p.flexible * share, cap / BLOCKS, store


def simulate(plan, p: Params, inp, detail=False):
    """Run many plans at once. The operator has no forecast: treat all it can, store the rest, spill when full."""
    vol, cod, flex, cap, store = [np.atleast_1d(np.asarray(v, float)) for v in np.broadcast_arrays(*plan_effects(plan, p))]
    base = p.inflow / BLOCKS
    T = len(inp["prof"])
    b = np.zeros(len(vol))
    added = np.empty((T, len(vol))); kg = np.empty((T, len(vol)))
    spilled = np.zeros(len(vol)); arrived = np.zeros(len(vol)); treated = np.zeros(len(vol))
    for t in range(T):
        inflow = base * vol * inp["level"][t] * ((1 - flex) * inp["prof"][t] + flex)
        b = b + inflow
        x = np.minimum(cap * inp["up"][t], b)
        b = b - x
        over = np.maximum(b - store, 0.0)
        b = b - over
        load = (x * p.cod_out + over * cod * (1 - p.bypass_removal)) / 1000.0
        kg[t] = load
        added[t] = load * 1000.0 / (inp["river"][t] + x + over)
        spilled += over; arrived += inflow; treated += x
    daily = added.reshape(-1, BLOCKS, len(vol)).mean(axis=1)
    dry = np.isin(inp["month"][::BLOCKS], [7, 8, 9, 10])
    yrs = inp["days"] / 365.25
    out = dict(mean_added=added.mean(axis=0), dry_added=daily[dry].mean(axis=0), days_over_25=(daily > 25).sum(axis=0) / yrs,
               tonnes_per_year=kg.sum(axis=0) / 1000 / yrs, spilled_share=spilled / arrived)
    out["balance_error"] = np.abs(arrived - spilled - treated - b) / arrived
    if detail:
        out["daily"] = daily
    return out


def cost(plan, p: Params):
    u = p.unit_costs()
    return sum(np.asarray(plan[k], float) * u[k] for k in u)


def candidate_plans(budget, p: Params, levers=("restore", "expand", "storage", "sites")):
    """Plans that spend the budget: a grid over sites, storage and the restore/expand split."""
    u = p.unit_costs()
    room_r = max(DESIGN - p.working, 0.0)
    room_e = max(MAX_PLANT - max(DESIGN, p.working), 0.0)
    rows = []
    for n in (range(0, SITES + 1, 2) if "sites" in levers else [0]):
        left = budget - n * u["sites"]
        if left < -1e-9:
            break
        for s in ([0, 2000, 5000, 10000, 20000, 40000, 80000] if "storage" in levers else [0]):
            l2 = left - s * u["storage"]
            if l2 < -1e-9:
                break
            most = min(room_r, l2 / u["restore"]) if "restore" in levers else 0.0
            for f in ([0, .25, .5, .75, 1.0] if most > 0 else [0]):
                r = f * most
                e = min(room_e, max(l2 - r * u["restore"], 0) / u["expand"]) if "expand" in levers else 0.0
                rows.append((r, e, s, n))
    return {k: np.array(v, float) for k, v in zip(("restore", "expand", "storage", "sites"), zip(*rows))}


def pick(plans, i):
    return {k: float(v[i]) for k, v in plans.items()}


def best_plan(budget, p: Params, inp, levers=("restore", "expand", "storage", "sites")):
    plans = candidate_plans(budget, p, levers)
    inps = inp if isinstance(inp, list) else [inp]          # average over several random scenarios
    r = np.mean([simulate(plans, p, i)["mean_added"] for i in inps], axis=0)
    # among plans within 0.1% of the best, take the cheapest
    c = cost(plans, p)
    ok = np.where(r <= r.min() * 1.001 + 1e-9)[0]
    i = ok[np.argmin(c[ok])]
    return pick(plans, i), float(r[i])


def solve_lp(budget, sites, p: Params, inp, river_timing=False):
    """Linear programme for a fixed number of joined factories, with full knowledge of the river and inflow.

    It may hold water back for a better day, and with river_timing=True joined factories may also move
    their flexible flow freely within each week. Its value is therefore a bound that no real operator can beat.
    """
    from scipy.optimize import linprog
    from scipy.sparse import coo_matrix
    vol, cod, flex, _, _ = [float(v) for v in plan_effects(dict(sites=sites, restore=0, expand=0, storage=0), p)]
    u = p.unit_costs()
    left = budget - sites * u["sites"]
    if left < 0:
        return None
    T = len(inp["prof"])
    k = (p.cod_in / cod) ** p.load_limited / BLOCKS
    a_all = p.inflow / BLOCKS * vol * inp["level"]
    fixed = a_all * ((1 - flex) * inp["prof"] + (0 if river_timing else flex))
    w = 1000.0 / (inp["river"] + p.inflow / BLOCKS) / T   # same dilution water for every plan keeps this linear
    cx, co = p.cod_out / 1000, cod * (1 - p.bypass_removal) / 1000
    nx, nb, no, nm = 0, T, 2 * T, 3 * T
    nv = 3 * T + (T if river_timing else 0)
    iR, iE, iS = nv, nv + 1, nv + 2
    nv += 3
    c = np.zeros(nv)
    c[nx:nx + T] = w * cx; c[no:no + T] = w * co
    t = np.arange(T)
    # balance: x + o + b_t - b_{t-1} - m_t = fixed inflow
    r = [t, t, t, t[1:]]; cc = [nx + t, no + t, nb + t, nb + t[:-1]]; v = [np.ones(T), np.ones(T), np.ones(T), -np.ones(T - 1)]
    beq = fixed.copy(); neq = T
    if river_timing:
        r.append(t); cc.append(nm + t); v.append(-np.ones(T))
        wk = t // (7 * BLOCKS)
        r.append(T + wk); cc.append(nm + t); v.append(np.ones(T))
        beq = np.concatenate([beq, np.bincount(wk, weights=a_all * flex)]); neq += wk.max() + 1
    Aeq = coo_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(cc))), shape=(neq, nv)).tocsr()
    # x <= capacity, b <= storage, budget
    up = inp["up"]
    r = [t, t, t, T + t, T + t, [2 * T] * 3]
    cc = [nx + t, np.full(T, iR), np.full(T, iE), nb + t, np.full(T, iS), [iR, iE, iS]]
    v = [np.ones(T), -k * up, -k * up, np.ones(T), -np.ones(T), [u["restore"], u["expand"], u["storage"]]]
    Aub = coo_matrix((np.concatenate(v), (np.concatenate(r), np.concatenate(cc))), shape=(2 * T + 1, nv)).tocsr()
    bub = np.concatenate([k * up * p.working, np.full(T, p.basin * p.basin_share), [left]])
    ub = np.full(nv, np.inf)
    if river_timing:
        ub[nm:nm + T] = a_all * flex * 3 if flex > 0 else 0
    ub[iR] = max(DESIGN - p.working, 0); ub[iE] = max(MAX_PLANT - max(DESIGN, p.working), 0)
    res = linprog(c, A_ub=Aub, b_ub=bub, A_eq=Aeq, b_eq=beq, bounds=np.c_[np.zeros(nv), ub], method="highs")
    if res.status != 0:
        raise RuntimeError(res.message)
    return dict(value=res.fun, restore=res.x[iR], expand=res.x[iE], storage=res.x[iS], sites=float(sites))
