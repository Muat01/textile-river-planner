import sys
from dataclasses import replace
from pathlib import Path
import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import plant_model as pm
import dyehouse as dh
import experiments as ex

P = pm.Params()
QUIET = replace(P, noise=0.0, outage=0.0, sunday=1.0)
Z = ex.ZERO


@pytest.fixture(scope="module")
def inp():
    return pm.make_inputs(pm.load_river(end="2003"), P, 1)


def test_water_balance(inp):
    S = ex.stack([Z, dict(restore=5000, expand=2000, storage=10000, sites=12)])
    assert pm.simulate(S, P, inp)["balance_error"].max() < 1e-9


def test_everything_treated_gives_legal_load():
    i = pm.make_inputs(pm.load_river(end="2002"), QUIET, 0)
    r = pm.simulate({**Z, "expand": 40000}, QUIET, i)
    assert r["tonnes_per_year"][0] == pytest.approx(QUIET.inflow * 115 * 365.25 / 1e6, rel=1e-3)


def test_no_plant_matches_2014_effluent():
    q = replace(QUIET, working=0.0, basin=0.0)
    i = pm.make_inputs(pm.load_river(end="2002"), q, 0)
    r = pm.simulate(Z, q, i)
    assert r["tonnes_per_year"][0] == pytest.approx(17851 * 1440 * 365.25 / 1e6, rel=1e-6)


def test_more_of_any_lever_never_hurts(inp):
    base = pm.simulate({**Z, "restore": 8000}, P, inp)["mean_added"][0]
    for k, v in dict(restore=9000, expand=1000, storage=20000).items():
        assert pm.simulate({**Z, "restore": 8000, k: v}, P, inp)["mean_added"][0] <= base + 1e-9


def test_lower_river_raises_harm(inp):
    q = replace(P, river_scale=0.5)
    assert pm.simulate(Z, q, pm.make_inputs(pm.load_river(end="2003"), q, 1))["mean_added"][0] > pm.simulate(Z, P, inp)["mean_added"][0]


def test_plans_stay_inside_budget():
    for b in (5, 20, 60):
        assert pm.cost(pm.candidate_plans(b, P), P).max() <= b + 1e-6
        for f in (ex.rule_plan, ex.equal_split):
            assert pm.cost(f(b, P), P) <= b + 1e-6


def test_best_plan_beats_single_levers(inp):
    b = pm.best_plan(20, P, inp)[1]
    for k in ("restore", "expand", "storage", "sites"):
        assert b <= pm.best_plan(20, P, inp, (k,))[1] * 1.002


def test_foresight_bound_is_a_bound():
    river = pm.load_river(end="2002"); i = pm.make_inputs(river, P, 3)
    plan = dict(restore=7000.0, expand=0.0, storage=0.0, sites=0.0)
    lp = pm.solve_lp(pm.cost(plan, P), 0, P, i)
    # score the simulated plan with the programme's own dilution water
    big = {**i, "river": i["river"]}
    assert lp["value"] <= pm.simulate(plan, P, big)["mean_added"][0] * 1.02
    timed = pm.solve_lp(20, 24, P, i, True); fixed = pm.solve_lp(20, 24, P, i)
    assert timed["value"] <= fixed["value"] + 1e-9


def test_costs_by_hand():
    a = 0.08 / (1 - 1.08 ** -15)
    assert P.unit_costs()["expand"] == pytest.approx(12.5e6 * a / 1e9 + 5500 * 365 / 1e9)


def test_dyehouse_keeps_every_order_and_lateness():
    o = dh.generate_orders(slack_days=2, seed=4); s0 = dh.due_date_schedule(o); s1 = dh.improve(o, s0, 1500)
    assert sorted(sum(s1, [])) == list(range(60))
    (w0, l0), (w1, l1) = dh.evaluate(s0, o), dh.evaluate(s1, o)
    assert w1 <= w0 and l1 <= l0 + 1e-9


def test_dyehouse_cleaning_rule():
    o = dict(shade=np.array([0, 2, 0]), colour=np.array([1, 200, 1]), hours=np.ones(3), due=np.full(3, 99.0), machines=1)
    plain = 3 * 119 * 0.5
    assert dh.evaluate([[0, 2, 1]], o)[0] == pytest.approx(plain + 1 * 4)
    assert dh.evaluate([[1, 0, 2]], o)[0] == pytest.approx(plain + 3 * 4)
