"""The numbers in the paper and the README must match the saved results."""
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
TEX = (ROOT / "paper/paper.tex").read_text(encoding="utf-8")
README = (ROOT / "README.md").read_text(encoding="utf-8")
B = pd.read_csv(ROOT / "results/budgets.csv")
W = pd.read_csv(ROOT / "results/wide_test.csv")


def row(strategy, budget):
    return B[(B.strategy == strategy) & (B.budget_bn_rp == budget)].iloc[0]


@pytest.mark.parametrize("b", [0, 10, 20, 30, 40, 60])
def test_table_in_paper(b):
    r = row("nothing" if b == 0 else "best", b)
    cod = f"{r.mean_added:.1f} ({r.mean_added_low:.1f}--{r.mean_added_high:.1f})"
    days = f"{r.days_over_25:.0f}" if r.days_over_25 >= 1 else f"{r.days_over_25:.1f}"
    line = f"{b} & {r.restore:,.0f} & {r.expand:,.0f} & {r.storage:,.0f} & {r.sites:.0f} & {cod} & {r.dry_added:.1f} & {days}\\\\"
    assert line in TEX


@pytest.mark.parametrize("b", [0, 10, 20, 30, 40])
def test_table_in_readme(b):
    r = row("nothing" if b == 0 else "best", b)
    line = next(l for l in README.replace("*", "").splitlines() if l.startswith(f"| {b} |"))
    assert line.endswith(f"| {r.mean_added:.1f} | {r.days_over_25:.0f} |")


def test_other_strategies():
    assert f"{row('expand_only', 20).mean_added:.1f}" == "7.3" and f"{row('equal_split', 20).mean_added:.1f}" == "8.0"
    z = row("nothing", 0).mean_added
    assert round(100 * (1 - row("sites_only", 20).mean_added / z)) == 10
    assert round(100 * (1 - row("best", 20).mean_added / z)) == 48 and round(100 * (1 - row("best", 40).mean_added / z)) == 85


def test_break_even():
    e = pd.read_csv(ROOT / "results/break_even.csv").set_index(["working_m3_day", "programme_m_rp_per_factory"]).round(2)
    assert e.loc[(4000, 250)].tolist() == [0.21, 0.16] and e.loc[(12000, 250)].tolist() == [0.17, 0.13]
    assert e.loc[(4000, 100)].tolist() == [0.09, 0.07]


def test_wide_test():
    n = W.groupby("budget")[["plan_restore", "plan_sites"]].agg(lambda x: round(100 * (x > 0.5).mean()))
    assert W.draw.nunique() == 300
    assert n.plan_restore.loc[[10, 20, 40]].tolist() == [93, 93, 82] and n.plan_sites.loc[[10, 20, 40]].tolist() == [36, 50, 81]
    q = ((W.h_rule - W.h_best) / W.h_nothing).groupby(W.budget).quantile([0.5, 0.9, 1]).unstack() * 100
    assert q[0.5].max() < 2.5 and 8 <= q[0.9].min() and q[0.9].max() <= 10 and round(q[1.0].max()) == 29


def test_bound_and_dyehouse():
    b = pd.read_csv(ROOT / "results/bound.csv")
    gain, timing = 1 - b.lp / b.simulator, 1 - b.lp_timed / b.lp
    assert 0.04 <= gain.min() and gain.max() < 0.08 and 0 <= timing.min() and timing.max() < 0.07
    d = pd.read_csv(ROOT / "results/dyehouse.csv").set_index("slack_days").saving
    assert round(100 * d[3]) == 6 and d[0.5] < 0.01


def test_river_numbers():
    q = pd.read_csv(ROOT / "data/river_flow_reconstructed_2002_2012.csv", index_col=0, parse_dates=True)
    c = pd.read_csv(ROOT / "data/plant_effluent_2014.csv").effluent_cod_mg_l.mean(); w = 0.20661
    assert round(c) == 1443
    s = q.near_plant_scaled_m3s; a = w * c / (s + w)
    assert int(a[s.index.month.isin([8, 9])].median()) == 34 and round(a[s.index.month.isin([3, 4])].median()) == 5
    assert round((w * 115 / (s + w)).max()) == 10
    assert round(q.nanjung_m3s.mean(), 1) == 68.4 and round(np.percentile(q.nanjung_m3s, 5), 2) == 5.55


def test_gauge_tables():
    g = pd.read_csv(ROOT / "data/river_flow_daily_2007.csv", index_col=0, parse_dates=True)
    printed = [43.6, 134, 76.6, 176, 76.5, 40.1, 15.2, 7.42, 5.35, 30.8, 88.4, 134]
    assert np.allclose(g.nanjung_m3s.groupby(g.index.month).mean(), printed, rtol=0.005)
    assert round(g.dayeuhkolot_m3s.sum() * 86.4 / 1035) == 5633
