"""One dyehouse, one week: how much wastewater does a better order sequence save?

All orders are GENERATED, not real. Water figures follow from two inputs:
  - 119 L of wastewater per kg of fabric (mean of 18 Bangladeshi factories, PLOS Sustain. Transform. 2023)
  - a cleaning fill of 8 L per kg of machine load (ASSUMED liquor ratio); none for the same shade,
    one fill when going darker, three when going lighter (ASSUMED)
"""
from __future__ import annotations
import numpy as np

SHADES = np.array([0, 1, 2])                 # light, medium, dark
SHADE_MIX = np.array([0.26, 0.27, 0.47])     # shares reported in the same survey
WATER_PER_KG = 119.0
FILL_PER_KG = 8.0


def generate_orders(n=60, machines=4, slack_days=3.0, colours=6, seed=0):
    rng = np.random.default_rng(seed)
    shade = rng.choice(SHADES, n, p=SHADE_MIX)
    colour = shade * 100 + rng.integers(0, colours, n)
    hours = np.array([5.0, 7.0, 9.0])[shade]                       # ASSUMED batch times
    release_rank = np.arange(n)
    typical = release_rank / n * hours.sum() / machines            # when the batch would run first-come first-served
    due = typical + hours + 24 * slack_days * rng.uniform(0.3, 1.7, n)
    return dict(shade=shade, colour=colour, hours=hours, due=due, machines=machines)


def evaluate(seqs, o, kg=500.0):
    """Wastewater (m3) and total lateness (h) of a list of machine sequences."""
    water = late = 0.0
    for s in seqs:
        t, prev = 0.0, None
        for j in s:
            fills = 0
            if prev is not None and o["colour"][prev] != o["colour"][j]:
                fills = 1 if o["shade"][j] >= o["shade"][prev] else 3
            t += fills * 0.5 + o["hours"][j]                       # ASSUMED half an hour per fill
            water += (WATER_PER_KG + fills * FILL_PER_KG) * kg / 1000
            late += max(0.0, t - o["due"][j])
            prev = j
    return water, late


def due_date_schedule(o):
    """Usual practice: next batch by due date on the first free machine."""
    seqs = [[] for _ in range(o["machines"])]; free = np.zeros(o["machines"])
    for j in np.argsort(o["due"]):
        m = int(np.argmin(free)); seqs[m].append(int(j)); free[m] += o["hours"][j] + 0.5
    return seqs


def improve(o, seqs, steps=6000, seed=0):
    """Simulated annealing on water, never ending with more lateness than the starting schedule."""
    rng = np.random.default_rng(seed)
    cur = [list(s) for s in seqs]; w, l0 = evaluate(cur, o); l = l0
    f = w + 5 * max(0, l - l0); best, bw = [list(s) for s in cur], w
    for i in range(steps):
        T = 8.0 * (1 - i / steps) + 0.05
        new = [list(s) for s in cur]
        a = rng.integers(len(new))
        if not new[a]:
            continue
        k = rng.integers(len(new[a])); j = new[a].pop(k)
        b = rng.integers(len(new)); new[b].insert(rng.integers(len(new[b]) + 1), j)
        w2, l2 = evaluate(new, o); f2 = w2 + 5 * max(0, l2 - l0)
        if f2 < f or rng.random() < np.exp((f - f2) / T):
            cur, f = new, f2
            if l2 <= l0 + 1e-9 and w2 < bw:
                best, bw = [list(s) for s in new], w2
    return best


def saving(slack_days, seed, **kw):
    o = generate_orders(slack_days=slack_days, seed=seed, **kw)
    s0 = due_date_schedule(o); s1 = improve(o, s0, seed=seed)
    w0, l0 = evaluate(s0, o); w1, l1 = evaluate(s1, o)
    return 1 - w1 / w0, l0, l1
