"""Draw the DTAT illustration set into images/ (PNG + SVG, numbered 01-09).

Numbers come from 'Differential Terrane Accretion Theory (DTAT).md' (section cited in each figure) and results/*.txt.
Schematic panels are not to scale. Older figures: scripts/dead_ends/draw_images_old.py.
Run from the repo root: python scripts/draw_images.py
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch, Polygon, FancyBboxPatch

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "images")
os.makedirs(OUT, exist_ok=True)

LAND, SEA, KEEL, CRUST, SLIP, MANTLE, INK = "#c9a66b", "#5b8fb9", "#6f5a86", "#b9b4a8", "#d9693b", "#e9dfd0", "#222222"
GOOD, BAD, WARN = "#3b7d4f", "#b03a2e", "#c8902c"


def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=130, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def title(fig, t, sub=None, ysub=0.905):
    fig.suptitle(t, fontsize=17, fontweight="bold", color=INK, y=1.0)
    if sub:
        fig.text(0.5, ysub, sub, ha="center", fontsize=11, color="#555555")


def blank(ax, xl, yl):
    ax.set_xlim(*xl)
    ax.set_ylim(*yl)
    ax.axis("off")


def arrow(ax, p, q, color=INK, lw=2.2, style="-|>"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=16, lw=lw, color=color))


# ---------------------------------------------------------------- 01
def fig01():
    fig, axs = plt.subplots(3, 1, figsize=(13, 10.4))
    title(fig, "01  The core idea: crust drawn from the margins piles up into the mountains",
          "Cross-section, not to scale. The sliding crust has the same area in all three panels. Sections 1, 6.3 and 9.5.", ysub=0.95)
    fig.subplots_adjust(top=0.88, hspace=0.22, bottom=0.03)

    def scene(ax, xs, tops, bots, sea, head):
        area = sum((x1 - x0) * (t0 - b0 + t1 - b1) / 2 for x0, x1, t0, t1, b0, b1 in zip(xs, xs[1:], tops, tops[1:], bots, bots[1:]))
        assert abs(area - 18) < 0.3, area          # keep the crust drawn constant
        blank(ax, (0, 14), (-1.2, 5.4))
        ax.set_title(head, fontsize=13, loc="left")
        ax.add_patch(Rectangle((0, 1.7), 14, sea - 1.7, fc="#b9d3e6", ec="none"))
        ax.add_patch(Rectangle((0, -1.2), 14, 2.9, fc=MANTLE, ec="none"))
        ax.add_patch(Polygon([[11.5, 1.3], [13.8, 1.3], [13.4, -1.0], [11.9, -1.0]], fc=KEEL, ec=INK, lw=1.2))
        ax.text(12.65, 0.1, "keel\n(fixed)", ha="center", va="center", color="white", fontsize=11)
        ax.add_patch(Rectangle((11.5, 1.3), 2.3, 2.0, fc="#c2b39a", ec=INK, lw=1.6))
        ax.text(12.65, 2.3, "craton", ha="center", va="center", fontsize=11)
        ax.add_patch(Polygon(list(zip(xs, tops)) + list(zip(xs, bots))[::-1], fc=LAND, ec=INK, lw=1.6))
        ax.plot(xs, [b - 0.06 for b in bots], color=SLIP, lw=4, solid_capstyle="butt")
        ax.plot([0, xs[0]], [sea, sea], color=SEA, lw=2.2)
        ax.text(0.15, sea + 0.1, "sea", fontsize=11, color="#2f5d84")

    scene(axs[0], [2.5, 11.5], [3.3, 3.3], [1.3, 1.3], 3.75, "Day 150: CKDT has lowered the land; all of it is under water")
    axs[0].text(7, 2.3, "crust, even thickness", ha="center", va="center", fontsize=11)
    axs[0].text(7, 0.75, "weak layer at the base of the crust", ha="center", fontsize=11, color="#a34a22")
    scene(axs[1], [2.5, 6.0, 8.9, 10.4, 11.5], [2.75, 3.3, 3.3, 3.95, 3.5], [1.75, 1.3, 1.3, 0.75, 1.1], 3.6,
          "Second half: the crust slides toward the craton; one edge stretches, the other piles up")
    arrow(axs[1], (6.1, 2.15), (8.9, 2.15), color=SLIP, lw=3)
    axs[1].text(7.5, 2.45, "slides", ha="center", fontsize=11)
    axs[1].text(3.7, 0.75, "stretches", ha="center", fontsize=11)
    axs[1].text(10.4, 0.1, "piles up", ha="center", fontsize=11)
    scene(axs[2], [2.5, 6.4, 9.1, 10.2, 11.5], [2.35, 3.3, 3.4, 4.8, 3.6], [1.85, 1.35, 1.3, 0.6, 1.05], 3.05,
          "Day 371: mountains, dry land, and margins that stay under water")
    axs[2].text(3.3, 3.45, "thin margin:\nstays submerged", ha="center", fontsize=11)
    axs[2].text(7.6, 3.65, "dry land", ha="center", fontsize=11)
    axs[2].text(9.6, 4.7, "mountains", ha="right", fontsize=11)
    axs[2].text(10.3, 0.1, "deep root", ha="center", fontsize=11)
    axs[2].text(4.6, 0.35, "Deeper margins hold more water, which gives about half to\ntwo-thirds of the fall in the sea. The rest is unexplained.", ha="center", fontsize=11)
    save(fig, "01_core_idea")


# ---------------------------------------------------------------- 02
def fig02():
    fig, (a, b) = plt.subplots(1, 2, figsize=(14, 5.8), gridspec_kw={"width_ratios": [1, 1.15]})
    title(fig, "02  The fragments are real provinces, and a third of the crust stays under water today",
          "Hasterok et al. (2022) provinces; ETOPO 2022 bedrock (v2 Phases 2 and 5). Sections 4 and 6.1.")
    fig.subplots_adjust(top=0.80, wspace=0.25)
    names = ["Continental\n(647 provinces)", "Transitional\n(136 provinces)"]
    area = [1.73, 0.38]
    bars = a.bar(names, area, color=[LAND, SEA], ec=INK)
    a.set_ylabel("Area (10$^8$ km$^2$)")
    a.set_ylim(0, 2.1)
    for r, v in zip(bars, area):
        a.text(r.get_x() + r.get_width() / 2, v + 0.04, f"{v:.2f}", ha="center", fontsize=12)
    a.set_title("Fragment layer: 2.10×10$^8$ km$^2$ (41.3% of the Earth)", fontsize=11)
    a.spines[["top", "right"]].set_visible(False)
    cats = ["Continental", "Transitional", "Together"]
    below = [20.2, 92.6, 33.3]
    b.bar([-0.27, 0.73, 2.0], below, 0.27, color=SEA, ec=INK, label="below sea level")
    b.bar([0, 1], [9.6, 69.3], 0.27, color="#3f6f94", ec=INK, label="below −200 m")
    b.bar([0.27, 1.27], [3.2, 49.5], 0.27, color="#27496a", ec=INK, label="below −1,000 m")
    for xp, v in [(0, 9.6), (1, 69.3), (0.27, 3.2), (1.27, 49.5)]:
        b.text(xp, v + 1.5, f"{v}%", ha="center", fontsize=10)
    for i, (xp, v) in enumerate(zip([-0.27, 0.73, 2.0], below)):
        b.text(xp, v + 1.5, f"{v}%", ha="center", fontsize=11, fontweight="bold" if i == 2 else None)
    b.set_xticks(range(3))
    b.set_xticklabels(cats)
    b.set_ylim(0, 112)
    b.set_ylabel("Share of area (%)")
    b.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.0, 0.98))
    b.set_title("Submerged today: 33.3% = 7.0×10$^7$ km$^2$", fontsize=11)
    b.spines[["top", "right"]].set_visible(False)
    save(fig, "02_fragments_and_submergence")


# ---------------------------------------------------------------- 03
def fig03():
    fig, axs = plt.subplots(1, 2, figsize=(15, 6.6), sharey=True)
    title(fig, "03  Energy: today's mountains fit the budget only if everything that moves is very weak",
          "Section 7.5, results/energy_budget_log.txt. No energy losses are allowed for, so every verdict is a best case.", ysub=0.92)
    fig.subplots_adjust(top=0.78, left=0.24, right=0.98, wspace=0.06, bottom=0.2)
    rows = [("Slip 0.1 MPa, crust 1 MPa", 0.1, 1), ("Slip 0.2 MPa, crust 5 MPa", 0.2, 5), ("Slip 0.4 MPa, crust 10 MPa", 0.4, 10)]
    for ax, (name, lo, hi) in zip(axs, [("Rock 14% denser", 2.6, 2.7), ("Rock 10% denser", 3.9, 4.4)]):
        ax.axvspan(0, lo, color="#dcebdf", zorder=0)
        ax.axvspan(lo, hi, color="#a9cdb3", zorder=0)
        for i, (_, t, c) in enumerate(rows):
            x = 0
            for v, col in ((2.03, LAND), (5.1 * t, SLIP), (0.17 * c, "#8a8378")):
                ax.barh(i, v, left=x, color=col, ec="white", height=0.5)
                x += v
            ax.text(x + 0.08, i, f"{x:.1f}  " + ("fits" if x < lo else "borderline" if x <= hi + 0.05 else "too much"), va="center", fontsize=12)
        ax.barh(3, 3.86, color=LAND, ec="white", height=0.5)
        ax.barh(3, 0.48, left=3.86, color=LAND, ec="white", height=0.5, hatch="//")
        ax.text(4.42, 3, "3.9-4.3  " + ("too much" if hi < 3.86 else "almost nothing left"), va="center", fontsize=12)
        ax.set_title(f"{name}: {lo}-{hi} left after melting", fontsize=13)
        ax.set_xlim(0, 7.6)
        ax.set_ylim(3.6, -0.6)
        ax.tick_params(axis="y", length=0)
        ax.set_xlabel("Energy (10$^{25}$ J)", fontsize=12)
        ax.spines[["top", "right"]].set_visible(False)
    axs[0].set_yticks(range(4))
    axs[0].set_yticklabels([r[0] for r in rows] + ["Stricter check: relief from crust\nthickness, before any friction"], fontsize=12)
    fig.legend([Rectangle((0, 0), 1, 1, fc=c) for c in (LAND, SLIP, "#8a8378", "#dcebdf")],
               ["raising today's relief", "sliding 300 km", "bending and breaking crust", "energy the sinking leaves"],
               loc="lower center", ncol=4, frameon=False, fontsize=11.5)
    save(fig, "03_energy_budget")


# ---------------------------------------------------------------- 04
def fig04():
    fig, axs = plt.subplots(3, 1, figsize=(13, 10.4))
    title(fig, "04  The mechanism: crust slips at the Moho over fixed keels and accretes against a craton",
          "Cross-section, not to scale. The sliding crust has the same area in all three panels, and no gap opens. Sections 8 and 9.5.", ysub=0.95)
    fig.subplots_adjust(top=0.88, hspace=0.22, bottom=0.07)
    heads = ["Day 150: submerged crust lies over keel A and up to the craton", "During: it shears off at the Moho and slides; the keels stay put",
             "By Day 224: the leading edge piles up and rises; the trailing edge has thinned and stays submerged"]
    # (left, right, height, label) of each piece; areas add up to 7.74 in every panel
    pieces = [[(0, 8.6, 0.9, "crust")], [(0, 3.2, 0.7, "stretching"), (3.2, 7.0, 0.9, "sliding"), (7.0, 8.6, 1.3, "piling up")],
              [(0, 4.4, 0.5, "trailing edge, stretched thin"), (4.4, 6.6, 0.9, "crust"), (6.6, 8.6, 1.5, "accreted,\nthickened")]]
    for ax, head, ps, sea in zip(axs, heads, pieces, (1.35, 1.2, 0.85)):
        blank(ax, (-0.1, 12.1), (-0.1, 3.5))
        ax.set_title(head, fontsize=13, loc="left")
        ax.add_patch(Rectangle((0, 0), 12, 1.12, fc=MANTLE, ec=INK, lw=0.8))
        for x0, x1, n in [(0.6, 3.6, "keel A"), (8.6, 11.8, "keel B")]:
            ax.add_patch(Polygon([[x0, 1.12], [x1, 1.12], [x1 - 0.3, 0.0], [x0 + 0.3, 0.0]], fc=KEEL, ec=INK, lw=1.2))
            ax.text((x0 + x1) / 2, 0.45, n + " (fixed)", ha="center", color="white", fontsize=11)
        ax.add_patch(Rectangle((0, 1.12), 12, sea, fc="#cfe0ee", ec="none"))
        ax.add_patch(Rectangle((0, 1.0), 8.6, 0.12, fc=SLIP, ec="none"))
        ax.add_patch(Rectangle((8.6, 1.12), 3.2, 0.9, fc="#c2b39a", ec=INK, lw=1.4))
        ax.text(10.2, 1.57, "craton (stays on keel B)", ha="center", va="center", fontsize=11)
        for x0, x1, h, lab in ps:
            ax.add_patch(Rectangle((x0, 1.12), x1 - x0, h, fc=CRUST, ec=INK, lw=1.4))
            ax.text((x0 + x1) / 2, 1.12 + h / 2, lab, ha="center", va="center", fontsize=11)
    arrow(axs[1], (3.7, 2.65), (6.6, 2.65), color=SLIP)
    axs[1].text(7.3, 2.75, "sliding heat stays in the slip layer, about 35 km down;\nbreaking the crust adds some heat higher up", fontsize=10.5, va="center")
    axs[2].add_patch(Polygon([[6.6, 2.62], [7.6, 3.18], [8.6, 2.62]], fc="#a9814a", ec=INK, lw=1.4))
    axs[2].text(2.2, 1.8, "sea", ha="center", va="center", fontsize=11, color="#2f5d84")
    axs[0].text(4.3, 2.25, "sea", ha="center", va="center", fontsize=11, color="#2f5d84")
    fig.legend([Rectangle((0, 0), 1, 1, fc=c) for c in (KEEL, SLIP, CRUST)], ["keel (stays put)", "slip layer at the Moho", "crust (moves)"],
               loc="lower center", ncol=3, frameon=False, fontsize=11.5)
    save(fig, "04_fixed_keel_crust_slip")


# ---------------------------------------------------------------- 05
def fig05():
    fig, ax = plt.subplots(figsize=(11.5, 6.8))
    title(fig, "05  Slip-zone heating depends on stress, distance and zone thickness, not on speed",
          "ΔT = τ·d / (ρc·h), ρc = 2.7×10$^6$ J/m$^3$/K; no latent heat or conduction; hand arithmetic. Section 8.2. The energy budget allows at most about 0.46 MPa (7.5).")
    fig.subplots_adjust(top=0.86)
    d = [i * 50 for i in range(0, 22)]
    cases = [(0.2, 3, "#3b7d4f", "0.2 MPa, 3 km zone"), (0.2, 1, "#8ab17d", "0.2 MPa, 1 km zone"),
             (1.0, 3, "#c8902c", "1 MPa, 3 km zone (more than the energy allows)"), (1.0, 1, "#b03a2e", "1 MPa, 1 km zone (more than the energy allows)")]
    for tau, h, c, lab in cases:
        ax.plot(d, [tau * 1e6 * x * 1e3 / (2.7e6 * h * 1e3) for x in d], color=c, lw=2.6, label=lab, ls="--" if tau == 1 else "-")
    ax.axvspan(80, 270, color="#cfe6d5", alpha=0.5, zorder=0)
    ax.text(175, 385, "average slide\n80-270 km", va="top", ha="center", fontsize=9.5, color=GOOD)
    ax.axvspan(850, 1000, color="#f6e6c4", alpha=0.7, zorder=0)
    ax.text(925, 260, "Tibet needs\n850-1,000 km", va="top", ha="center", fontsize=10)
    ax.set_xlim(0, 1050)
    ax.set_ylim(0, 400)
    ax.set_xlabel("Distance slid over the fixed keel (km)")
    ax.set_ylabel("Temperature rise of the slip zone (K)")
    ax.legend(frameon=False, loc="upper left", bbox_to_anchor=(0.30, 0.98), fontsize=11)
    ax.spines[["top", "right"]].set_visible(False)
    save(fig, "05_slip_zone_heating")


# ---------------------------------------------------------------- 06
def fig06():
    fig, (a, b) = plt.subplots(1, 2, figsize=(14, 6))
    title(fig, "06  Cratons still sit near their keels, which allows slides of a few hundred km, not thousands",
          "Test T1, two lithosphere models. Section 8.5. The test cannot tell a short slide from no slide.", ysub=0.92)
    fig.subplots_adjust(top=0.80, wspace=0.25)
    for i, (n, obs, nul, lo, hi) in enumerate([("Afonso et al. 2019", 67, 36, 28, 44), ("LITHO1.0", 70, 42, 34, 50)]):
        a.bar(i - 0.2, obs, 0.36, color=KEEL)
        a.bar(i + 0.2, nul, 0.36, color="#c9c4bb", yerr=[[nul - lo], [hi - nul]], capsize=6)
        a.text(i - 0.2, obs + 1.5, f"{obs}%", ha="center", fontsize=13)
        a.text(i + 0.2, hi + 1.5, f"{nul}%", ha="center", fontsize=13)
    a.set_xticks([0, 1])
    a.set_xticklabels(["Afonso et al. 2019", "LITHO1.0"], fontsize=12)
    a.set_ylim(0, 100)
    a.set_ylabel("Craton area on lithosphere of 150 km or more (%)", fontsize=11)
    a.legend([Rectangle((0, 0), 1, 1, fc=KEEL), Rectangle((0, 0), 1, 1, fc="#c9c4bb")],
             ["today", "same shapes dropped at random on continents"], frameon=False, loc="upper left", fontsize=11)
    x, y = [0, 250, 400, 650, 950], [67, 62, 56, 48, 40]
    b.axhspan(28, 44, color="#e6e2da")
    b.text(20, 30, "random range", fontsize=11, color="#555")
    b.plot(x, y, "o-", color=KEEL, lw=2.6, ms=8)
    for u, v in zip(x, y):
        b.text(u + 15, v + 2, f"{v}%", fontsize=12)
    b.set_xlim(-20, 1100)
    b.set_ylim(0, 100)
    b.set_xlabel("Distance the outlines are moved from where they are (km, middle of band)", fontsize=11)
    b.set_title("The match fades to random by about 1,000 km (Afonso)", fontsize=12)
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
    save(fig, "06_registration_test")


# ---------------------------------------------------------------- 07
def fig07():
    fig, (a, b) = plt.subplots(1, 2, figsize=(15, 6.4), gridspec_kw={"width_ratios": [1.05, 1]})
    title(fig, "07  What is left open: the last of the sea-level fall, and a weak enough slip layer",
          "Left: Section 7.6, results/crust_balance_log.txt. Right: Section 8.1.", ysub=0.92)
    fig.subplots_adjust(top=0.80, wspace=0.28)
    for i, (n, own, back, left, need) in enumerate([("Rock 14% denser", 158, 60, 24, 242), ("Rock 10% denser", 140, 58, 106, 303)]):
        a.bar(i, own, 0.8, color=SEA)
        a.bar(i, back, 0.8, bottom=own, color="#9cc4e0")
        a.bar(i, left, 0.8, bottom=own + back, color="white", ec=BAD, hatch="//", lw=1.5)
        a.text(i, own + back / 2, f"{back} m: released water\ngoes back into the ground", ha="center", va="center", fontsize=11)
        a.text(i, own / 2, f"{own} m\nmargins deepen\nand take in water", ha="center", va="center", fontsize=12, color="white")
        a.text(i, own + back + left / 2, f"{left} m: no source shown", ha="center", va="center", fontsize=11, bbox=dict(fc="white", ec="none", pad=1))
        a.text(i, own + back + left + 6, f"{need} m needed", ha="center", fontsize=12)
    a.set_xticks([0, 1])
    a.set_xticklabels(["Rock 14% denser", "Rock 10% denser"], fontsize=12)
    a.set_xlim(-0.5, 1.5)
    a.set_ylim(0, 345)
    a.set_ylabel("Fall of the sea against average land (m)", fontsize=11)
    a.set_title("Getting from a covered world to today's sea level", fontsize=12)

    h = [1, 10, 100, 1000, 3000]
    v = [3e5 / (n * 86400) for n in (74, 221)]
    lo, hi = [0.11e6 * x / v[0] for x in h], [0.46e6 * x / v[1] for x in h]
    b.fill_between(h, 1e2, lo, color="#cfe6d5", lw=0)
    b.fill_between(h, lo, hi, color="#e7f2ea", lw=0)
    b.plot(h, lo, color=GOOD, lw=2.4)
    b.plot(h, hi, color=GOOD, lw=2.4, ls="--")
    b.text(1.3, 3e8, "loosest limit: 0.46 MPa, 221 days", fontsize=10.5, va="bottom", rotation=14, rotation_mode="anchor")
    b.text(8, 3e6, "tightest limit: 0.11 MPa, 74 days", fontsize=10.5, va="top", rotation=14, rotation_mode="anchor")
    b.text(150, 1e5, "runny enough", fontsize=12, ha="center")
    b.axhline(1e16, color=BAD, lw=2.4)
    b.text(1.2, 1.8e16, "lowest figure found for weak solid crust\n(an upper bound, Tibet; CKDT DE-18)", fontsize=10.5, va="bottom")
    b.set_xscale("log")
    b.set_yscale("log")
    b.set_xlim(1, 3000)
    b.set_ylim(1e3, 1e18)
    b.set_xlabel("Thickness of the slip layer (m)", fontsize=11)
    b.set_ylabel("Stiffness of the layer (viscosity, Pa s)", fontsize=11)
    b.set_title("Sliding 300 km in time: creeping rock is too stiff", fontsize=12)
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
    save(fig, "07_what_accretion_leaves_open")


# ---------------------------------------------------------------- 08
def fig08():
    fig, ax = plt.subplots(figsize=(14, 8.4))
    title(fig, "08  CKDT sinks the land, DTAT rebuilds it: what each supplies, and what is open",
          "Sections 12 and 13. Green: computed or measured. Amber: candidate or partly shown. Red: open.", ysub=0.94)
    fig.subplots_adjust(top=0.9)
    blank(ax, (0, 14), (0, 8.2))
    G_, A_, R_ = "#d6ead9", "#f6e6c4", "#f3d7d3"

    def box(x, y, w, h, text, c, fs=11):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.04,rounding_size=0.15", fc=c, ec=INK, lw=1.2))
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)

    ax.text(3.0, 7.55, "CKDT (first half: sinking)", ha="center", fontsize=14, fontweight="bold", color=KEEL)
    ax.text(11.0, 7.55, "DTAT (second half: accretion)", ha="center", fontsize=14, fontweight="bold", color=SLIP)
    rows = [("Land under water:\nthe layer at the base of the crust shrinks", R_, "The same crust, rearranged: margins lack\n6.1-7.5, high ground has 2.4-2.9 extra (10$^8$ km$^3$)", G_, "covered land"),
            ("Energy: 2.6-4.4 left after melting\n(10$^{25}$ J)", A_, "Needs 2.0 for today's relief (3.9-4.3 on a stricter\ncheck), plus friction and breaking the crust", A_, "energy"),
            ("Water: 54-144 m over average land", A_, "Sea falls 140-158 m as margins deepen, 39-60 m\nas water returns to rock; 24-125 m still to find", A_, "water"),
            ("Melt from the hornblende reaction", A_, "Slip layer: must resist with less than\n0.11-0.46 MPa", A_, "weak layer")]
    for k, (l, lc, r, rc, m) in enumerate(rows):
        y = 6.2 - 1.3 * k
        box(0.4, y, 5.2, 1.0, l, lc)
        box(8.4, y, 5.2, 1.0, r, rc)
        arrow(ax, (5.7, y + 0.5), (8.3, y + 0.5), color=KEEL, lw=2.4)
        ax.text(7.0, y + 0.65, m, ha="center", fontsize=10.5)
    box(0.4, 0.3, 13.2, 1.5, "Five open problems\nWeakness (D1)  ·  Level: the last 24-125 m of sea-level fall (D15)\n"
        "Paths: Asia's own margins are too small to supply Tibet (D5)\nTiming: energy released early, spent late (D10)  ·  Floating: can the mantle yield in time? (D4)", R_)
    save(fig, "08_dtat_ckdt_interface_and_open_problems")


# ---------------------------------------------------------------- 09
def fig09():
    fig, (a, b) = plt.subplots(1, 2, figsize=(15, 6.6), gridspec_kw={"width_ratios": [1, 1.25]})
    title(fig, "09  Crust missing from the margins is more than the high ground needs, but not in Asia",
          "Section 9.5, results/crust_balance_log.txt. Undeformed thickness read from today's land at 0-100 m. Bars: CRUST1.0. Circles: Afonso et al. 2019.", ysub=0.92)
    fig.subplots_adjust(top=0.80, wspace=0.42)
    vals = [("Missing under water", 7.5, SEA), ("Extra, all thick crust", 6.3, "#dcc7a0"), ("Extra, ground above 1 km", 2.4, LAND), ("Extra, ground above 2 km", 1.4, "#a9814a")]
    for i, (n, v, c) in enumerate(vals):
        a.barh(i, v, color=c, height=0.6)
        w = (6.1, 7.5, 2.9, 1.5)[i]
        a.plot(w, i, "o", mfc="white", mec=INK, ms=9)
        a.text(max(v, w) + 0.25, i, f"{min(v, w)}-{max(v, w)}", va="center", fontsize=12)
    a.set_yticks(range(4))
    a.set_yticklabels([v[0] for v in vals], fontsize=12)
    a.set_ylim(3.6, -0.6)
    a.set_xlim(0, 9)
    a.set_xlabel("Crust (10$^8$ km$^3$)", fontsize=12)
    a.set_title("Whole Earth", fontsize=13)
    reg = [("Asia", .41, 1.39), ("South America", .58, .35), ("Africa", .37, .24), ("North America", 1.49, .21), ("India and Middle East", .14, .14),
           ("Europe", .51, .03), ("Antarctica", 1.04, .03), ("Southeast Asia", .89, .01), ("Australia", .70, 0), ("Zealandia", 1.24, 0)]
    afonso = [(.27, 1.61), (.48, .31), (.32, .37), (1.24, .29), (.12, .20), (.44, .04), (.80, .07), (.69, .03), (.60, 0), (1.04, 0)]
    for i, (n, m, e) in enumerate(reg):
        b.barh(i - 0.2, m, color=SEA, height=0.36)
        b.barh(i + 0.2, e, color=LAND, height=0.36)
        b.plot(afonso[i], [i - 0.2, i + 0.2], "o", mfc="white", mec=INK, ms=7, ls="none", clip_on=False)
    b.text(1.68, 0.1, "3 to 6 times what\nits margins lost", va="center", fontsize=11)
    b.set_yticks(range(len(reg)))
    b.set_yticklabels([r[0] for r in reg], fontsize=12)
    b.set_ylim(len(reg) - 0.4, -0.6)
    b.set_xlim(0, 2.3)
    b.set_xlabel("Crust (10$^8$ km$^3$)", fontsize=12)
    b.set_title("By region", fontsize=13)
    b.legend([Rectangle((0, 0), 1, 1, fc=SEA), Rectangle((0, 0), 1, 1, fc=LAND)], ["missing under water", "extra above 1 km"], frameon=False, loc="lower right", fontsize=11.5)
    for ax in (a, b):
        ax.spines[["top", "right"]].set_visible(False)
    save(fig, "09_crust_balance")


figs = {n: globals()["fig" + n] for n in ("01", "02", "03", "04", "05", "06", "07", "08", "09")}
for n in sys.argv[1:] or figs:      # e.g. "python scripts/draw_images.py 03 07" draws only those two
    figs[n]()
print("done")
