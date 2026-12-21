"""DEAD END DE-11, kept for the record. Energy budget of the second half (draft 3, old DTAT Section 7.5), redone for CKDT's self-levelling collapse (CKDT 49.6).

Released: weight of the crust times the average drop. Needed: slip, plus lifting today's dry land.
Reads by path: ../Cascading Keel Decoupling Theory (CKDT)/scripts/ckdt/flood.py and v2's ETOPO 2022 and
Hasterok data. Output: results/dead_ends/energy_budget_draft3_log.txt. Run: python scripts/dead_ends/energy_budget_draft3.py
"""
import os
import sys

import numpy as np
import shapefile
from shapely import contains_xy
from shapely.geometry import shape

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
UP = os.path.dirname(ROOT)
sys.path.insert(0, os.path.join(UP, "Cascading Keel Decoupling Theory (CKDT)", "scripts"))
from ckdt import flood, selfwater  # noqa: E402

V2 = os.path.join(UP, "Noah's Pangea v2", "data")
G, RHO, RHO_M, RHO_W, H0 = 9.81, 2800.0, 3300.0, 1030.0, 35e3
AREA = 2.105e14             # m2, continental + transitional crust
MOVING = 1.7e14             # m2, non-craton crust (Section 7.5), an upper bound
HORNBLENDE = 0.10           # weight fraction in the converting layer (middle of CKDT's 5-20% window)
CRATON = 0.19               # craton share of Pangea (CKDT 49.4)
WATER, MEAN = 3.35e7, 200.0  # km3 released water; m mean pre-Flood height (CKDT 4.1)
out = []


def p(s=""):
    print(s)
    out.append(s)


def airy(h):
    """Energy per m2 of a floating crust column of height h above one at sea level (J/m2)."""
    root = RHO / (RHO_M - RHO) * h
    return RHO * G * h * (h / 2 + H0 + root / 2)


def today():
    """Bedrock heights (m) at equal-area points on today's continental + transitional crust; craton flag."""
    txt = open(os.path.join(V2, "etopo2022", "etopo2022_bed_stride15.ascii"), encoding="utf-8").read()
    z, rest = txt.split("z.z[720][1440]")[1].split("z.lat[720]")
    lat, lon = (np.array([float(v) for v in s.replace("\n", " ").split(",") if v.strip()]) for s in rest.split("z.lon[1440]"))
    z = np.array([[float(v) for v in r.split(",")[1:]] for r in z.strip().splitlines() if r.startswith("[")])
    n = 400_000
    k = np.arange(n) + 0.5
    plat = np.degrees(np.arcsin(1 - 2 * k / n))
    plon = (np.degrees(np.pi * (1 + 5 ** 0.5) * k) + 180) % 360 - 180
    i = np.clip(np.round((plat - lat[0]) / (lat[1] - lat[0])).astype(int), 0, 719)
    j = np.clip(np.round((plon - lon[0]) / (lon[1] - lon[0])).astype(int), 0, 1439)
    inside, crat = np.zeros(n, bool), np.zeros(n, bool)
    src = shapefile.Reader(os.path.join(V2, "hasterok_2022", "global_gprv"), encoding="utf-8", encodingErrors="replace")
    for rec, s in zip(src.records(), src.shapes()):
        r = rec.as_dict()
        if r["crust_type"] not in ("continental", "transitional"):
            continue
        g = shape(s.__geo_interface__)
        x0, y0, x1, y1 = g.bounds
        c = np.where((plon >= x0) & (plon <= x1) & (plat >= y0) & (plat <= y1))[0]
        c = c[contains_xy(g, plon[c], plat[c])]
        inside[c] = True
        if r["prov_type"] in ("craton", "shield"):
            crat[c] = True
    return z[i, j][inside], crat[inside], inside.mean()


h, crat, share = today()
dry = h > 0
p("TODAY (ETOPO 2022 bedrock on the Hasterok provinces)")
p(f"  crust covers {share:.1%} of the Earth (expected 41.3%); {1 - dry.mean():.1%} of it is below sea level (expected 33.3%)")
p(f"  mean height: all {h.mean():.0f} m; dry part {h[dry].mean():.0f} m; submerged part {h[~dry].mean():.0f} m; cratons and shields {h[crat].mean():.0f} m ({crat.mean():.1%} of the area)")

p("\nCHECK ON THE OLD 'NET OF WATER' STEP, per m2 for a 0.5 km drop")
d = 500.0
p(f"  crust weight times drop: {RHO * G * H0 * d:.2e} J; water that fills the gap: about {RHO_W * G * d * d / 2:.1e} J")
p(f"  the old step took off {RHO_W * G * H0 * d:.2e} J, as if 35 km of water filled a 0.5 km gap")

p("\nRELEASED (crust weight x average drop x area), 1e25 J")
rel = {}
for gain in (0.14, 0.10):
    slope, base, _, sea = flood.self_levelling(gain, WATER, 2850.0)
    b = base * 1e3 * gain / (1 + gain)
    drop = b + slope * MEAN
    low = drop - CRATON * (b + slope * max(sea, 0) / 2)      # cold cratons, half the final sea level high, stay put
    rel[gain] = (RHO * G * H0 * low * AREA, RHO * G * H0 * drop * AREA)
    after = MEAN - drop
    melt = selfwater.melting_cost(HORNBLENDE) * 1000.0 * selfwater.RHO_START * (1 + gain) / gain    # J/m2 per m of drop
    tax = melt / (RHO * G * H0)
    net = [v * (1 - tax) / 1e25 for v in rel[gain]]
    p(f"  rock {gain:.0%} denser: average drop {drop:.0f} m, all land sinks {rel[gain][1] / 1e25:.1f}; cold cratons stay put {rel[gain][0] / 1e25:.1f}")
    p(f"     melting in the layer (CKDT 49.2) takes {tax:.0%}; left for DTAT: {net[0]:.1f}-{net[1]:.1f}")
    lift = sea - after
    x = RHO * G * H0 * lift * AREA * dry.mean() / 1e25
    p(f"     bare re-emergence: lift {dry.mean():.0%} of the area by {lift:.0f} m on average: {x / 2:.1f} to {x:.1f}")
    t = h[dry]
    lo = 0.5 * RHO * G * np.mean((t - after) * (H0 + t - after)) * AREA * dry.mean() / 1e25
    hi = np.mean(airy(t) - airy(after)) * AREA * dry.mean() / 1e25
    p(f"     today's heights: lift by {t.mean() - after:.0f} m on average: {lo:.1f} (rigid keel, squeezed sideways) to {hi:.1f} (floating)")
    w = h[~dry]                                          # crust that stays down and ends at today's depth
    full = np.mean(np.clip(after - w, 0, None)) * RHO * G * H0 * AREA * (~dry).mean() / 1e25
    k = (RHO - RHO_W) * G
    thin = np.mean(k * -w * (H0 + w / 2 + (RHO - RHO_W) / (RHO_M - RHO) * w / 2)) * AREA * (~dry).mean() / 1e25
    p(f"     candidate extra: submerged third ends at today's depth: {thin:.1f} (thinned, floating, from sea level) to {full:.1f} (full weight)")
    e0, e1 = net
    p(f"     TOTALS with slip: left for DTAT {e0:.1f}-{e1:.1f}; bare re-emergence {x / 2 + 1.02:.1f}-{x + 5.1:.1f}; today's heights {lo + 1.02:.1f}-{hi + 5.1:.1f}; with the candidate extra {e0 + min(thin, full):.1f}-{e1 + max(thin, full):.1f}")
    p(f"     highest slip stress that bare re-emergence can afford over 300 km: {(e0 - x) * 1e25 / (3e5 * MOVING) / 1e6:.2f} MPa")

p("\nNEEDED FOR SLIP of 300 km over the non-craton crust, 1e25 J")
for tau in (0.2e6, 1e6):
    p(f"  at {tau / 1e6:g} MPa: {tau * 3e5 * MOVING / 1e25:.1f}")

p("\nSLIP LAYER: highest viscosity that slides 300 km in time (stress = viscosity x speed / thickness)")
for days in (74, 221):
    v = 3e5 / (days * 86400)
    p(f"  {days} days ({v:.3f} m/s), 1 km layer: {1e6 * 1e3 / v:.0e} Pa s at 1 MPa, {0.2e6 * 1e3 / v:.0e} at 0.2 MPa")
open(os.path.join(ROOT, "results", "dead_ends", "energy_budget_draft3_log.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
