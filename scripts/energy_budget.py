"""Energy budget of the second half (DTAT Section 7.5): what CKDT's sinking leaves, against what moving crust sideways costs.

Reads CKDT's model by path (../Cascading Keel Decoupling Theory (CKDT)/scripts/ckdt). Output: results/energy_budget_log.txt.
Run from the repo root: python scripts/energy_budget.py. The draft 3 version, which counted the belts' crust as made from
nothing, is scripts/dead_ends/energy_budget_draft3.py (DE-11).
"""
import os
import sys

from crust_points import G, KM2, RHO, ROOT, UP, points, relief_cost

sys.path.insert(0, os.path.join(UP, "Cascading Keel Decoupling Theory (CKDT)", "scripts"))
from ckdt import flood, selfwater  # noqa: E402

AREA, H0 = 2.105e14, 35e3    # m2 of continental + transitional crust; m of crust
MOVING, SLIDE = 1.7e14, 3e5  # m2 of non-craton crust (upper bound); m
HORNBLENDE = 0.10            # weight fraction in the converting layer (middle of CKDT's 5-20%)
CRATON = 0.19                # craton share of Pangea (CKDT 49.4)
WATER, MEAN = 3.35e7, 200.0  # km3 released water; m mean pre-Flood height (CKDT 4.1)
CRUST = 0.17                 # 1e25 J per MPa of average crust strength (scripts/crust_balance.py, part 4)
out = []


def p(s=""):
    print(s)
    out.append(s)


relief = relief_cost(points()["h"]).sum() * KM2 * 1e6 / 1e25
slip = SLIDE * MOVING * 1e6 / 1e25
p("NEEDED, 1e25 J")
p(f"  today's relief, by moving crust sideways: {relief:.2f}")
p(f"  slip over {SLIDE / 1e3:.0f} km: {slip:.1f} for each MPa of slip-layer resistance ({slip * 0.2:.1f} at 0.2 MPa)")
p(f"  bending and breaking the crust: {CRUST} for each MPa of average crust strength")
p("\nAVAILABLE, 1e25 J")
for gain in (0.14, 0.10):
    slope, base, _, sea = flood.self_levelling(gain, WATER, 2850.0)
    b = base * 1e3 * gain / (1 + gain)
    drop = b + slope * MEAN
    low = drop - CRATON * (b + slope * max(sea, 0) / 2)      # cold cratons, half the final sea level high, stay put
    tax = selfwater.melting_cost(HORNBLENDE) * 1000.0 * selfwater.RHO_START * (1 + gain) / gain / (RHO * G * H0)
    rel = [RHO * G * H0 * x * AREA / 1e25 for x in (low, drop)]
    net = [x * (1 - tax) for x in rel]
    p(f"  rock {gain:.0%} denser: average drop {drop:.0f} m, water over average land {sea - MEAN + drop:.0f} m; released {rel[0]:.1f}-{rel[1]:.1f}; melting takes {tax:.0%}; left {net[0]:.1f}-{net[1]:.1f}")
    p(f"     after today's relief {net[0] - relief:.1f}-{net[1] - relief:.1f} is left for friction and strength together")
    p(f"     slip layer alone could resist with {(net[0] - relief) / slip:.2f}-{(net[1] - relief) / slip:.2f} MPa; crust alone could average {(net[0] - relief) / CRUST:.0f}-{(net[1] - relief) / CRUST:.0f} MPa")
    p(f"     with the slip layer at 0.1 MPa the crust could average {(net[0] - relief - slip * .1) / CRUST:.1f}-{(net[1] - relief - slip * .1) / CRUST:.1f} MPa")
open(os.path.join(ROOT, "results", "energy_budget_log.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
