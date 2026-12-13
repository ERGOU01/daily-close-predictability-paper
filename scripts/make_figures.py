#!/usr/bin/env python3
"""Figures 1-3 from scripts/data.json (aggregate statistics only).

Usage: python3 make_figures.py <data.json> <figures_dir> <preview_dir>
Writes vector PDFs to figures/ and 300-dpi PNGs to preview/.
"""
import json
import os
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import matplotlib.ticker  # noqa: E402,F401
from matplotlib.gridspec import GridSpec  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

D = json.load(open(sys.argv[1], encoding="utf-8"))
FIG, PRE = sys.argv[2], sys.argv[3]
os.makedirs(FIG, exist_ok=True)
os.makedirs(PRE, exist_ok=True)

TEAL, PLUM, GREY = "#115B63", "#6D435A", "#4A5568"
LIGHT = "#9AA5B1"
plt.rcParams.update({
    "font.family": "serif", "font.serif": ["DejaVu Serif"], "mathtext.fontset": "dejavuserif",
    "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "legend.fontsize": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.linewidth": 0.6,
    "axes.grid": True, "grid.color": "#D9DDE2", "grid.linewidth": 0.5, "grid.linestyle": "-",
    "xtick.major.width": 0.6, "ytick.major.width": 0.6, "pdf.fonttype": 42, "ps.fonttype": 42,
    "savefig.bbox": "tight", "savefig.pad_inches": 0.12,
})
LEVELS = (("0.80", "80%", 0.80), ("0.90", "90%", 0.90), ("0.6827", "1σ", 0.6827))


def save(fig, name):
    fig.savefig(os.path.join(FIG, name + ".pdf"))
    fig.savefig(os.path.join(PRE, name + ".png"), dpi=300)
    plt.close(fig)


def panel(ax, s):
    ax.text(-0.02, 1.02, s, transform=ax.transAxes, fontsize=10, fontweight="bold", ha="right", va="bottom")


# ───────────────────────── Figure 1 ─────────────────────────
r47 = D["r47"]["results"]
norm5 = {(r["coverage_level"], r["model"]): r for r in D["r47"]["normalized"] if r["baseline"] == "B0_vix9d_gauss"}
C = {lev["coverage_level"]: lev for lev in D["r62"]["C"]["levels"]}
rows = []  # (label, nominal, {model: (coverage, width_ratio)}, {model: (d_norm, ci)})
for lab, txt, nom in LEVELS:
    m = r47[lab]["models"]
    B = m["B0_vix9d_gauss"]
    cov = {"B0": (B["coverage"], 1.0)}
    for k, key in (("M1", "M1_sym_exp"), ("M2", "M2_asym_exp"), ("M3", "M3_asym_aci_g0.005")):
        cov[k] = (m[key]["coverage"], m[key]["mean_width_pct"] / B["mean_width_pct"])
    dn = {}
    for k, key in (("M1", "M1_sym_exp"), ("M2", "M2_asym_exp")):
        if (lab, key) in norm5:
            dn[k] = (norm5[(lab, key)]["mean_d_norm"], norm5[(lab, key)]["ci95_mbb"])
    rows.append(("H=5 · %s" % txt, nom, cov, dn))
for lab, txt, nom in LEVELS:
    lev = C[lab]
    mm = {x["model"]: x for x in lev["models"]}
    B = mm["B0_gauss"]
    cov = {"B0": (B["coverage"], 1.0)}
    for k, key in (("M1", "M1_sym_exp"), ("M2", "M2_asym_exp")):
        cov[k] = (mm[key]["coverage"], mm[key]["mean_width_pct"] / B["mean_width_pct"])
    dn = {}
    for p in lev["paired_vs_B0_gauss"]:
        k = p["model"][:2]
        dn[k] = (p["normalized_winkler"]["mean_d"], p["normalized_winkler"]["ci95_mbb"])
    rows.append(("H=20 · %s" % txt, nom, cov, dn))

STY = {"B0": dict(marker="s", color=GREY, mfc=GREY, label="B0_gauss (Gaussian, implied σ)"),
       "M1": dict(marker="o", color=TEAL, mfc=TEAL, label="M1_sym_exp"),
       "M2": dict(marker="^", color=PLUM, mfc=PLUM, label="M2_asym_exp"),
       "M3": dict(marker="D", color=TEAL, mfc="white", label="M3_aci (γ = 0.005, H=5 only)")}
OFF = {"B0": 0.27, "M1": 0.09, "M2": -0.09, "M3": -0.27}

fig = plt.figure(figsize=(7.4, 4.3))
gs = GridSpec(1, 2, width_ratios=[1.3, 1.0], wspace=0.10, figure=fig)
ax = fig.add_subplot(gs[0])
ax2 = fig.add_subplot(gs[1], sharey=ax)
n = len(rows)
ys = [n - 1 - i for i in range(n)]
for y, (lab, nom, cov, dn) in zip(ys, rows):
    for k, (c, wr) in cov.items():
        s = STY[k]
        ax.plot(100 * (c - nom), y + OFF[k], marker=s["marker"], color=s["color"], mfc=s["mfc"], mew=0.9, ms=5.2, ls="none")
    wtxt = "w: %.3f / %.3f" % (cov["M1"][1], cov["M2"][1])
    ax.text(1.0, y, wtxt, transform=ax.get_yaxis_transform(), fontsize=8, color=GREY, ha="right", va="center")
ax.axvline(0, color="black", lw=0.8)
ax.set_xlim(-6.5, 33)
ax.set_xlabel("Empirical − nominal coverage (pp)")
ax.set_yticks(ys)
ax.set_yticklabels([r[0] for r in rows])
ax.axhline(2.5, color=LIGHT, lw=0.6)
ax.set_ylim(-0.6, n - 0.4)
ax.set_title("Coverage error; w = width ÷ B0 (M1 / M2)", loc="left")
panel(ax, "a")

for y, (lab, nom, cov, dn) in zip(ys, rows):
    if not dn:
        ax2.text(0.06, y, "not computed at this level", fontsize=8, color=GREY, va="center",
                 transform=ax2.get_yaxis_transform())
    for k, (dm, cc) in dn.items():
        s = STY[k]
        yy = y + (0.12 if k == "M1" else -0.12)
        ax2.errorbar(dm, yy, xerr=[[dm - cc[0]], [cc[1] - dm]], fmt=s["marker"], color=s["color"], mfc=s["mfc"],
                     ms=5, elinewidth=1.0, capsize=2.2, mew=0.9)
        ax2.text(cc[1] + 0.012, yy, "%.3f" % dm, fontsize=8, va="center", color=s["color"])
ax2.axvline(0, color="black", lw=0.8)
ax2.set_xlim(-0.02, 0.78)
ax2.set_xlabel(r"Normalized Winkler gain $\bar d$ (95% CI)")
ax2.tick_params(labelleft=False)
ax2.set_title("Score gain vs. Gaussian B0", loc="left")
panel(ax2, "b")
handles = [Line2D([], [], marker=STY[k]["marker"], color=STY[k]["color"], mfc=STY[k]["mfc"], ls="none", ms=5.2, label=STY[k]["label"])
           for k in ("B0", "M1", "M2", "M3")]
fig.legend(handles=handles, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.10), columnspacing=2.0, handletextpad=0.4)
save(fig, "fig1_conformal_intervals")

# ───────────────────────── Figure 2 ─────────────────────────
blocks = {("1A", 5): D["r62"]["A"][0], ("1B", 5): D["r62"]["A"][1], ("1A", 20): D["r62"]["B"][0], ("1B", 20): D["r62"]["B"][1]}
d56 = {(r["track"], r["H"]): r for r in D["r56"]["r56d"]}


def comp(lst, model, base):
    return next(c for c in lst if c["model"] == model and c["base"].startswith(base))


keys = [("1A", 5), ("1B", 5), ("1A", 20), ("1B", 20)]
fig = plt.figure(figsize=(7.4, 5.6))
gs = GridSpec(2, 2, width_ratios=[1.15, 1.0], height_ratios=[1.0, 1.0], hspace=0.55, wspace=0.28, figure=fig)
axa, axb, axc = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[1, 0]), fig.add_subplot(gs[:, 1])
bw = 0.26
for i, key in enumerate(keys):
    ms = {m["model"]: m for m in blocks[key]["models"]}
    b0 = [k for k in ms if k.startswith("B0")][0]
    for j, (mk, col) in enumerate(((b0, GREY), ("Q0_ratio", PLUM), ("S1_sat", TEAL))):
        v = ms[mk]["mean_qlike"]
        x = i + (j - 1) * bw
        axa.bar(x, v, width=bw * 0.92, color=col, edgecolor="none")
        axa.text(x, v + 0.008, "%.3f" % v, ha="center", va="bottom", fontsize=8, rotation=90, color=col)
axa.set_xticks(range(4))
axa.set_xticklabels(["1A, H=5\nn=%d" % blocks[keys[0]]["n_eval"], "1B, H=5\nn=%d" % blocks[keys[1]]["n_eval"],
                     "1A, H=20\nn=%d" % blocks[keys[2]]["n_eval"], "1B, H=20\nn=%d" % blocks[keys[3]]["n_eval"]])
axa.set_ylim(0, 0.80)
axa.set_ylabel("Mean QLIKE (lower is better)")
axa.grid(axis="x", visible=False)
axa.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for c in (GREY, PLUM, TEAL)],
           labels=["B0", "Q0_ratio", "S1_sat"],
           loc="upper center", ncol=3, frameon=False, fontsize=8, handlelength=1.0, columnspacing=1.0)
panel(axa, "a")

pairs = (("Q0 vs B0", PLUM, "s"), ("S1 vs B0", TEAL, "o"), ("S1 vs Q0", TEAL, "D"))
for i, key in enumerate(keys):
    b = blocks[key]
    cs = (comp(d56[key]["comparisons"], "Q0_ratio", "B0"), comp(b["comparisons"], "S1_sat", "B0"), comp(b["comparisons"], "S1_sat", "Q0_ratio"))
    for j, ((nm, col, mk), c) in enumerate(zip(pairs, cs)):
        x = i + (j - 1) * 0.25
        m, lo, hi = c["mean_d"], c["ci95_mbb"][0], c["ci95_mbb"][1]
        axb.errorbar(x, m, yerr=[[m - lo], [hi - m]], fmt=mk, color=col, mfc=col if mk != "D" else "white", ms=4.5,
                     elinewidth=1.0, capsize=2.0, mew=0.9)
c0 = comp(blocks[("1A", 5)]["comparisons"], "S1_sat", "Q0_ratio")
axb.annotate("S1 vs Q0: +%.4f\n[%.4f, %.4f]" % (c0["mean_d"], c0["ci95_mbb"][0], c0["ci95_mbb"][1]), xy=(0.25, c0["ci95_mbb"][1]),
             xytext=(0.62, 0.115), fontsize=8, color=TEAL, arrowprops=dict(arrowstyle="-", color=TEAL, lw=0.6))
axb.axhline(0, color="black", lw=0.8)
axb.set_xticks(range(4))
axb.set_xticklabels(["1A, H=5", "1B, H=5", "1A, H=20", "1B, H=20"])
axb.set_ylabel(r"$\bar d$ = QLIKE$_{base}$ − QLIKE$_{model}$")
axb.set_ylim(-0.30, 0.16)
axb.grid(axis="x", visible=False)
axb.legend(handles=[Line2D([], [], marker=mk, color=col, mfc=col if mk != "D" else "white", ls="none", ms=4.5, label=nm) for nm, col, mk in pairs],
           loc="lower left", frameon=False, ncol=3, fontsize=8, handletextpad=0.2, columnspacing=0.8)
panel(axb, "b")

iv = [x / 1000 for x in range(50, 801)]
deltas = []
for key, lab_, ls, col in ((("1A", 5), "1A, H=5", "-", TEAL), (("1A", 20), "1A, H=20", "--", TEAL), (("1B", 5), "1B, H=5", "-", PLUM)):
    for f in blocks[key]["fit_info"]["S1_sat"]["delta_by_refit"]:
        deltas.append((lab_, f["refit"], f["eval_origin"][:4], f["delta"], ls, col))
show = [x for x in deltas if (x[0] == "1A, H=5") or (x[1] == "last")]
alpha_by = {"first": 0.45, "middle": 0.7, "last": 1.0}
for lab_, refit, yr, dlt, ls, col in show:
    y = [1 - dlt / (1 + (v / 0.25) ** 2) for v in iv]
    axc.plot([100 * v for v in iv], y, ls=ls, color=col, lw=1.4, alpha=alpha_by[refit],
             label="%s, %s refit (%s): δ = %.4f" % (lab_, refit, yr, dlt))
q0 = d56[("1A", 5)]["q0_k"][-1]
axc.axhline(q0["k"], color=GREY, ls=":", lw=1.2, label="Q0_ratio k, 1A H=5 last refit: %.4f" % q0["k"])
e1a = next(t for t in D["r56"]["tracks"] if t["track"] == "1A" and t["H"] == 5)["eval"]
axc.axvspan(25, 80, color=PLUM, alpha=0.07, lw=0)
axc.axvline(25, color=PLUM, lw=0.9, ls="--")
axc.text(30, 0.36, "VIX ≥ 25:\n%d of %d 1A (H=5)\norigins (%.1f%%)" % (e1a["n_vix_ge_25"], e1a["n"], 100 * e1a["n_vix_ge_25"] / e1a["n"]),
         fontsize=8, color=PLUM, va="bottom")
axc.set_xlim(5, 80)
axc.set_ylim(0.25, 1.02)
axc.set_xlabel("Implied volatility at origin (VIX, %)")
axc.set_ylabel(r"Variance multiplier  $1-\delta\,/\,[1+(\mathrm{IV}/0.25)^2]$")
axc.legend(loc="upper center", bbox_to_anchor=(0.45, -0.13), frameon=False, fontsize=8, handlelength=1.8)
axc.set_title("Saturating discount (τ = 0.25)", loc="left")
panel(axc, "c")
save(fig, "fig2_variance_qlike")

# ───────────────────────── Figure 3 ─────────────────────────
f56 = [r for r in D["r56"]["exact_bound_r56f"] if r["baseline"] == "B0_vix9d_gauss"]
LT = {"0.80": "80%", "0.90": "90%", "0.6827": "1σ"}
R = []
for r in f56:
    R.append({"lab": "H=5 · %s · %s" % (LT[r["coverage_level"]], r["model"][:2]),
              "grid": r["grid"]["power"]["median_detection_years"], "ons": r["ons"]["power"]["median_detection_years"],
              "gcons": r["grid"]["conservative_power"]["median_detection_years"], "ocons": r["ons"]["conservative_power"]["median_detection_years"],
              "p5": r["grid"]["power"]["share_detected_within_5y"], "p5o": r["ons"]["power"]["share_detected_within_5y"],
              "null": r["grid"]["null_share_crossed_40_within_40y"], "nullo": r["ons"]["null_share_crossed_40_within_40y"]})
for lev in D["r62"]["C"]["levels"]:
    for p in lev["paired_vs_B0_gauss"]:
        e = p["eprocess"]
        R.append({"lab": "H=20 · %s · %s" % (LT[lev["coverage_level"]], p["model"][:2]), "grid": e["median_detection_years"], "ons": None,
                  "gcons": None, "ocons": None, "p5": e["share_detected_within_5y"], "p5o": None,
                  "null": e["null_share_crossed_40_within_40y"], "nullo": None})
fig = plt.figure(figsize=(7.4, 4.4))
gs = GridSpec(1, 2, width_ratios=[1.25, 1.0], wspace=0.08, figure=fig)
ax, ax2 = fig.add_subplot(gs[0]), fig.add_subplot(gs[1])
n = len(R)
ys = [n - 1 - i for i in range(n)]
for y, r in zip(ys, R):
    pts = [(r["grid"], "o", TEAL, TEAL, 0.13), (r["ons"], "o", TEAL, "white", 0.13),
           (r["gcons"], "s", PLUM, PLUM, -0.13), (r["ocons"], "s", PLUM, "white", -0.13)]
    for v, mk, col, mfc, dy in pts:
        if v is not None:
            ax.plot(v, y + dy, marker=mk, color=col, mfc=mfc, ms=5, mew=0.9, ls="none")
    if r["ocons"] is None and r["gcons"] is not None:
        ax.annotate("", xy=(44, y - 0.13), xytext=(40.5, y - 0.13), arrowprops=dict(arrowstyle="->", color=PLUM, lw=0.8))
    # labels sit to the right of the right-most marker of each pair, at the pair's own height
    xg = max(v for v in (r["grid"], r["ons"]) if v is not None)
    ax.text(xg * 1.07, y + 0.13, "%.2f" % r["grid"], fontsize=8, color=TEAL, ha="left", va="center")
    if r["gcons"] is not None:
        xc = max(v for v in (r["gcons"], r["ocons"]) if v is not None)
        ax.text(xc * 1.07, y - 0.13, "%.2f" % r["gcons"], fontsize=8, color=PLUM, ha="left", va="center")
ax.set_xscale("log")
ax.set_xlim(3, 48)
ax.set_xticks([3, 5, 10, 20, 40])
ax.set_xticklabels(["3", "5", "10", "20", "40"])
ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
ax.axvline(5, color="black", ls="--", lw=0.9)
ax.text(5.15, -0.45, "5-year horizon", fontsize=8, va="center")
ax.axvline(40, color=LIGHT, lw=0.8)
ax.axhline(5.5, color=LIGHT, lw=0.6)
ax.set_yticks(ys)
ax.set_yticklabels([r["lab"] for r in R])
ax.set_ylim(-0.7, n - 0.2)
ax.set_xlabel("Median years to E$_t$ ≥ 40 (log scale)")
ax.set_title("Median detection horizon (exact bound $c_t$)", loc="left")
panel(ax, "a")
handles = [Line2D([], [], marker="o", color=TEAL, mfc=TEAL, ls="none", ms=5, label="λ-grid mixture"),
           Line2D([], [], marker="o", color=TEAL, mfc="white", ls="none", ms=5, label="ONS"),
           Line2D([], [], marker="s", color=PLUM, mfc=PLUM, ls="none", ms=5, label="λ-grid, conservative"),
           Line2D([], [], marker="s", color=PLUM, mfc="white", ls="none", ms=5, label="ONS, conservative")]

for y, r in zip(ys, R):
    ax2.barh(y + 0.17, r["p5"], height=0.3, color=TEAL)
    ax2.text(max(r["p5"], 0.027) + 0.006, y + 0.17, "%.4f" % r["p5"], fontsize=8, va="center", color=TEAL)
    ax2.barh(y - 0.17, r["null"], height=0.3, color=GREY)
    ax2.text(max(r["null"], 0.027) + 0.006, y - 0.17, "%.4f" % r["null"], fontsize=8, va="center", color=GREY)
ax2.axvline(0.025, color=PLUM, ls="--", lw=0.9)
ax2.text(0.028, n - 0.45, "α = 0.025", fontsize=8, color=PLUM, va="center")
ax2.axhline(5.5, color=LIGHT, lw=0.6)
ax2.set_ylim(-0.7, n - 0.2)
ax2.set_yticks(ys)
ax2.tick_params(labelleft=False)
ax2.set_xlim(0, 0.46)
ax2.set_xlabel("Probability (λ-grid mixture)")
ax2.set_title("5-year power vs. null crossing", loc="left")
ax2.grid(axis="y", visible=False)
panel(ax2, "b")
handles += [plt.Rectangle((0, 0), 1, 1, color=TEAL, label="P(detect ≤ 5 years)"),
            plt.Rectangle((0, 0), 1, 1, color=GREY, label="Null crossing share")]
fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.09), columnspacing=1.2, handletextpad=0.3)
save(fig, "fig3_eprocess_horizons")
print("figures written")
