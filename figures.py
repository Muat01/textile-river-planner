"""Draw the two figures of the paper from data/ and results/ into docs/."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as md
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DOCS = ROOT / "docs"
plt.rcParams.update({"font.size": 8, "axes.labelsize": 9, "legend.fontsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False, "savefig.dpi": 300})


def letter(ax, s):
    ax.text(-0.17, 1.03, s, transform=ax.transAxes, fontsize=10, fontweight="bold")


def river():
    seen = pd.read_csv(ROOT / "data/river_flow_daily_2007.csv", index_col=0, parse_dates=True).nanjung_m3s
    q = pd.read_csv(ROOT / "data/river_flow_reconstructed_2002_2012.csv", index_col=0, parse_dates=True)
    cod = pd.read_csv(ROOT / "data/plant_effluent_2014.csv").effluent_cod_mg_l.mean()
    flow = 0.20661                                                         # m3/s sent by the factories in 2016
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.1, 3.1), layout="constrained")
    a.plot(seen.index, seen, color="#1f1f1f", lw=1.3, label="Measured")
    a.plot(q.loc["2007"].index, q.loc["2007"].nanjung_m3s, color="#2a78d6", lw=1.2, ls=(0, (4, 1.5)), label="Rebuilt from rainfall")
    a.set_yscale("log"); a.set_ylim(3, 900); a.set_yticks([5, 10, 20, 50, 100, 200, 500], ["5", "10", "20", "50", "100", "200", "500"]); a.minorticks_off()
    a.xaxis.set_major_locator(md.MonthLocator(bymonth=[1, 3, 5, 7, 9, 11])); a.xaxis.set_major_formatter(md.DateFormatter("%b"))
    a.set_ylabel("River flow at Nanjung (m³/s)"); a.set_xlabel("2007"); a.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncols=2)
    s = q.near_plant_scaled_m3s
    for c, col, dark, ls, mk in ((cod, "#d2603a", "#b5451f", "-", "o"), (115.0, "#1b7f5c", "#1b7f5c", "--", "s")):
        add = flow * c / (s + flow); t = add.groupby(add.index.month).quantile([0.1, 0.5, 0.9]).unstack()
        b.fill_between(t.index, t[0.1], t[0.9], color=col, alpha=0.22, lw=0); b.plot(t.index, t[0.5], ls=ls, marker=mk, ms=3.4, color=dark, lw=1.5)
    b.set_yscale("log"); b.set_ylim(0.1, 220); b.set_yticks([0.1, 1, 10, 100], ["0.1", "1", "10", "100"]); b.minorticks_off()
    b.axhline(25, color="#6B6B6B", lw=0.9, ls=":"); b.text(1, 28, "Class II river limit, 25", fontsize=7, color="#444444", va="bottom")
    b.text(1, 9.5, "All inflow leaves as\nmeasured in 2014", fontsize=7, color="#9c3a18", va="bottom")
    b.text(6.2, 0.2, "All inflow leaves at the\n2025 legal limit", fontsize=7, color="#14694b", va="center")
    b.set_xticks([1, 3, 5, 7, 9, 11], ["Jan", "Mar", "May", "Jul", "Sep", "Nov"]); b.set_ylabel("Added COD (mg/L)"); b.set_xlabel("Month")
    letter(a, "a"); letter(b, "b"); fig.savefig(DOCS / "river.png"); plt.close(fig)


def plans():
    d = pd.read_csv(ROOT / "results/budgets.csv"); t = pd.read_csv(ROOT / "results/threshold.csv")
    z = d[d.strategy == "nothing"].mean_added.iloc[0]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.1, 3.2), layout="constrained")
    for k, l, c, ls, m in (("best", "Best plan", "#0f6e4f", "-", "o"), ("expand_only", "New capacity only", "#2a78d6", "--", "s"),
                           ("equal_split", "Equal split", "#8a6d1d", "-.", "^"), ("sites_only", "Schedules only", "#b5451f", ":", "D")):
        g = d[d.strategy == k]; a.plot([0, *g.budget_bn_rp], [z, *g.mean_added], ls=ls, marker=m, ms=3.3, color=c, lw=1.3, label=l)
        if k == "best":
            a.fill_between(g.budget_bn_rp, g.mean_added_low, g.mean_added_high, color=c, alpha=0.18, lw=0)
    a.set_ylim(0, 13); a.set_xlabel("Yearly budget (billion Rp)"); a.set_ylabel("Added COD, yearly mean (mg/L)")
    a.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncols=2)
    x = t.working_m3_day / 1000; r = x <= 15
    b.axvspan(15.12, 20.5, color="#d9d9d9", alpha=0.45, lw=0); b.text(17.8, 0.313, "Repair\nfinished", fontsize=7, ha="center", va="top", color="#444444")
    b.plot(x[r], t.per_bn_repair[r], "-", color="#0f6e4f", lw=1.6); b.plot(x, t.per_bn_new_capacity, "--", color="#2a78d6", lw=1.4)
    b.plot(x, t.per_bn_schedules, ":", color="#b5451f", lw=1.8); b.plot(x, t.per_bn_storage, "-.", color="#6B6B6B", lw=1.2)
    for y, s, c, va in ((0.281, "Repair", "#0f6e4f", "bottom"), (0.211, "New capacity", "#1f5fae", "bottom"), (0.160, "Schedules", "#9c3a18", "top"), (0.009, "Storage", "#555555", "bottom")):
        b.text(0.3, y, s, fontsize=7, color=c, va=va)
    b.set_xlim(0, 20.5); b.set_ylim(0, 0.32); b.set_xticks([0, 5, 10, 15, 20]); b.set_xlabel("Capacity already working (1,000 m³/day)"); b.set_ylabel("COD avoided per billion Rp (mg/L)")
    letter(a, "a"); letter(b, "b"); fig.savefig(DOCS / "plans.png"); plt.close(fig)


if __name__ == "__main__":
    DOCS.mkdir(exist_ok=True); river(); plans()
