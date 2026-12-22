"""Is the crust missing from the margins the extra crust in the belts? (DTAT Section 9.5)

Checks: matter, place, slide distance, energy, level, time to float. The undeformed thickness is NOT set to the average, because
then missing and extra crust would match by definition. It is read from today's low land instead.
Output: results/crust_balance_log.txt. Run from the repo root: python scripts/crust_balance.py
"""
import os

import numpy as np

from crust_points import G, KM2, RHO, RHO_M, RHO_W, ROOT, WET, points, relief_cost, thickness

FRONT = 83_400.0            # km of collision-zone boundary (Section 9.3)
out = []


def p(s=""):
    print(s)
    out.append(s)


d = points()
h, typ, cont = d["h"], d["type"], d["continent"]
T2 = thickness(d["lat"], d["lon"])
AREA = len(h) * KM2 * 1e6   # m2
wet, craton = h < 0, np.isin(typ, ["craton", "shield"])
level = np.where(wet, h * WET, h)       # height with the weight of the water allowed for

p("1. MATTER (1e8 km3). Missing = thinner than the reference, below sea level. Extra = thicker than the reference.")
refs = {"low land, 0-100 m": (h > 0) & (h < 100), "low land, 0-610 m": (h > 0) & (h < 610), "cratons above water": craton & ~wet}
for name, T in T2.items():
    p(f"  {name}: mean thickness {T.mean():.1f} km; above water {T[~wet].mean():.1f}; submerged {T[wet].mean():.1f}")
    for r, m in refs.items():
        H = T[m].mean()
        x = (T - H) * KM2 / 1e8
        p(f"     reference {r}: {H:.1f} km. Missing, submerged {-x[wet & (x < 0)].sum():.1f}; missing, all {-x[x < 0].sum():.1f}; "
          f"extra, all {x[x > 0].sum():.1f}; extra above 1 km {x[(h > 1000) & (x > 0)].sum():.1f}; extra above 2 km {x[(h > 2000) & (x > 0)].sum():.1f}; "
          f"continents would have grown by {H / T.mean() - 1:.0%}")

p("\n2. WHERE (reference = low land 0-100 m), 1e8 km3: missing under water, extra above 1 km, ratio")
for c in sorted(set(cont)):
    m = cont == c
    if m.sum() * KM2 < 2e6:
        continue
    s = []
    for T in T2.values():
        x = (T - T[refs["low land, 0-100 m"]].mean()) * KM2 / 1e8
        a, b = -x[m & wet & (x < 0)].sum(), x[m & (h > 1000) & (x > 0)].sum()
        s.append(f"{a:.2f} / {b:.2f} = {a / b if b > 0.005 else float('inf'):.1f}")
    p(f"  {c:22s} " + "   ".join(s))

p("\n3. HOW FAR")
tib = (d["lat"] > 26) & (d["lat"] < 40) & (d["lon"] > 72) & (d["lon"] < 105) & (h > 3000)
for name, T in T2.items():
    H = T[refs["low land, 0-100 m"]].mean()
    x = (T - H) * KM2
    a1, a2 = x[(h > 1000) & (x > 0)].sum() / H, x[x > 0].sum() / H
    t = x[tib].sum() / H
    p(f"  {name}: ground above 1 km used up {a1:.2e} km2 = {a1 / FRONT:.0f} km along {FRONT:,.0f} km of front; all extra crust {a2:.2e} km2 = {a2 / FRONT:.0f} km")
    p(f"     Tibet and Himalaya above 3 km: {tib.sum() * KM2:.2e} km2, {T[tib].mean():.0f} km thick, used up {t:.2e} km2 = {t / 2500:.0f} km along a 2,500 km front")

p("\n4. ENERGY of moving crust sideways from one even layer into today's thick and thin parts, floating, 1e25 J")
rel = relief_cost(h)
p(f"  from today's heights: {rel.mean() * AREA / 1e25:.2f} (thick parts {rel[h > level.mean()].sum() * KM2 * 1e6 / 1e25:.2f}, thin parts {rel[h <= level.mean()].sum() * KM2 * 1e6 / 1e25:.2f})")
for name, T in T2.items():
    k = RHO * G * (1 - RHO / RHO_M)
    e = k * np.var(T * 1e3) / 2 * AREA / 1e25
    p(f"  from {name} thickness, no water: {e:.2f} (upper check; includes thickness differences that do not show as height)")
p("  Every column costs energy, thin ones too. So stretching the margins does not pay for the belts.")
for name, T in T2.items():
    s = np.abs(np.log(T / T.mean())).mean() * T.mean() * 1e3 * AREA * 1e6 / 1e25
    p(f"  bending and breaking the crust itself, {name}: {s:.2f} for each MPa of average crust strength")

p("\n5. LEVEL. Moving floating crust sideways cannot change this average.")
p(f"  today's average level, water weight allowed for: {level.mean():+.0f} m against today's sea")
p("  at the height of the Flood all land is under water, so the average is below 0")
e = level - level.mean()                # relief with the water taken away, average 0 (m)
SEA = (5.101e14 - AREA) / AREA          # area not covered by continental or transitional crust, per unit of crust
RETURNED = (("groundwater only", 2.26e7), ("all released water, low", 2.8e7), ("all released water, middle", 3.35e7),
            ("all released water, high", 3.9e7))    # km3 that goes back into the rock (CKDT Section 35)


def final_sea(s0, back=0.0):
    """Sea level (m above the average crust level) once every column floats with today's relief.
    back = water (km3) no longer in the sea. Heights here carry the factor WET, so the water does too."""
    lo, hi = -900.0, s0
    for _ in range(60):
        s1 = (lo + hi) / 2
        if SEA * (s1 - s0) + np.maximum(s1 - e, 0).mean() - s0 + WET * back * 1e9 / AREA > 0:
            hi = s1
        else:
            lo = s1
    return s1


for g, depth in ((14, 54), (10, 144)):  # m of water over average land at the height of the Flood (CKDT 49.6, results/energy_budget_log.txt)
    s0 = depth * WET                    # sea against the average level, before the crust moves
    s1 = final_sea(s0)                  # same water before and after
    need = s0 + level.mean()
    up = np.where(e > s1, e - s1, (e - s1) / WET)
    p(f"  CKDT rock {g}% denser: sea starts {s0:.0f} m above the average level and must end {level.mean():.0f} m below it, a fall of {need:.0f} m")
    p(f"     the deepened margins take in water: sea falls {s0 - s1:.0f} m by itself ({(s0 - s1) / need:.0%}); left over {need - s0 + s1:.0f} m")
    p(f"     dry share of the crust {np.mean(e > s1):.0%} (today {np.mean(~wet):.0%}); cratons and shields average {up[craton].mean():.0f} m, {np.mean(up[craton] > 0):.0%} dry (today {h[craton].mean():.0f} m, {np.mean(~wet[craton]):.0%}); highest sampled ground {up.max():.0f} m (today {h.max():.0f})")
    for name, back in RETURNED:
        s2 = final_sea(s0, back)
        p(f"     if water goes back into the rock ({name}, {back:.2e} km3): sea falls {s1 - s2:.0f} m more; left over {need - s0 + s2:.0f} m; dry share {np.mean(e > s2):.0%}")
p("\n6. TIME TO FLOAT, a 1,000 km wide load: stiffest mantle that lets it settle (time = 4 pi x viscosity / (density x g x width))")
for name, sec in (("221 days", 221 * 86400), ("4,370 years", 4370 * 3.156e7)):
    p(f"  {name}: {sec * RHO_M * G * 1e6 / (4 * np.pi):.0e} Pa s")
open(os.path.join(ROOT, "results", "crust_balance_log.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
