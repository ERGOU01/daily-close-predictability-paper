#!/usr/bin/env python3
"""Generate booktabs LaTeX tables from scripts/data.json (aggregate statistics only).

Usage: python3 -B make_tables.py <data.json> <tables_dir>
Display rule: probabilities, scores and differences to 4 decimal places; detection years to 2.
The full double-precision values are in the research JSON files named in each caption.
"""
import json
import os
import sys

D = json.load(open(sys.argv[1], encoding="utf-8"))
OUT = sys.argv[2]
os.makedirs(OUT, exist_ok=True)


def f4(x):
    if x is None:
        return "--"
    s = "%.4f" % x
    return "$-$" + s[1:] if s.startswith("-") else s


def f2(x):
    return "--" if x is None else "%.2f" % x


def ci(c):
    return "[%s, %s]" % (f4(c[0]), f4(c[1]))


def pct(x):
    return "%.2f" % (100 * x)


def esc(s):
    return s.replace("_", r"\_")


def write(name, lines):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


LEVEL = {"0.80": "80\\%", "0.90": "90\\%", "0.6827": "$1\\sigma$"}

# ───────── Table 1: data and design ─────────
I = D["inputs"]
r47w, cw = D["r47"]["windows"], D["r62"]["C"]["windows"]
tr = {(t["track"], t["H"]): t["eval"] for t in D["r56"]["tracks"]}
rows_in = [
    ("S\\&P 500 index (SPX)", "Cboe daily close", I["r56_spx"]),
    ("VIX (30-day implied vol.)", "Cboe daily close", I["r56_vix"]),
    ("VIX9D (9-day implied vol.)", "Cboe daily close", I["r56_vix9d"]),
    ("VIX3M (3-month implied vol.)", "Cboe daily close", I["r56_vix3m"]),
    ("VX futures, 30-day interpolated", "Cboe settlements", I["r56_term"]),
    ("DFII10 (10y TIPS real yield)", "FRED", I["r57_DFII10"]),
    ("DTWEXBGS (broad USD index)", "FRED", I["r57_DTWEXBGS"]),
    ("T10YIE (10y breakeven)", "FRED", I["r57_T10YIE"]),
    ("THREEFYTP10 (10y term premium)", "FRED", I["r57_THREEFYTP10"]),
    ("GLD adjusted close", "Tiingo (licensed)", I["r57_GLD"]),
]
L = [r"\begin{table}[t]", r"\centering", r"\caption{Data sources and non-overlapping evaluation designs.}", r"\label{tab:data}",
     r"\footnotesize", r"\begin{tabular}{@{}llrll@{}}", r"\toprule",
     r"\multicolumn{5}{@{}l}{\textit{Panel A. Input series (rows after calendar alignment)}}\\",
     r"Series & Source & Rows & First & Last \\", r"\midrule"]
for a, b, x in rows_in:
    L.append("%s & %s & %d & %s & %s \\\\" % (a, b, x["rows"], x["first"], x["last"]))
L += [r"\midrule", r"\multicolumn{5}{@{}l}{\textit{Panel B. Evaluation designs (step $=H$ trading days, no overlap)}}\\",
      r"Design & Burn-in & OOS $n$ & First origin & Last end \\", r"\midrule"]
L.append("Exp.\\ I, $H=5$ (SPX, VIX9D) & %d windows & %d & %s & %s \\\\" % (
    r47w["warmup"]["n"], r47w["oos"]["n"], r47w["oos"]["first_start"], r47w["oos"]["last_end"]))
L.append("Exp.\\ I, $H=20$ (SPX, VIX) & %d windows & %d & %s & %s \\\\" % (
    cw["warmup"], cw["oos_n"], cw["oos_first_start"], cw["oos_last_end"]))
for (k, h, lab) in (("1A", 5, "Exp.\\ II, 1A, $H=5$ (IV30)"), ("1B", 5, "Exp.\\ II, 1B, $H=5$ (IV9)"),
                    ("1A", 20, "Exp.\\ II, 1A, $H=20$ (IV30)"), ("1B", 20, "Exp.\\ II, 1B, $H=20$ (IV30)")):
    e = tr[(k, h)]
    burn = "from 1995" if k == "1A" else "504 days"
    L.append("%s & %s & %d & %s & %s \\\\" % (lab, burn, e["n"], e["first_origin"], e["last_target_end"]))
p = D["r57"]["precheck"]
# r57 "first_window"/"last_window" are window ORIGINS (direction_model.py:116, y = 1[P_{i+20} > P_i]).
# The last origin 2026-08-10 resolves 20 NYSE sessions later, on 2026-09-08 (2026-09-07 Labor Day closed);
# counted read-only on the SPX session dates in the repository's market.json on 2026-12-14.
GOLD_LAST_END = "2026-09-08"
L.append("Exp.\\ III, gold $H=20$ (GLD, FRED) & 10 years & %d & %s & %s \\\\" % (p["n_windows"], p["first_window"], GOLD_LAST_END))
L += [r"\bottomrule", r"\end{tabular}",
      r"\par\smallskip\parbox{\linewidth}{\scriptsize Notes: Experiment~II trains on overlapping daily samples with $s+H\le t$ (expanding window) and refits at every non-overlapping evaluation origin. Track 1B starts once all features exist (%s) and uses 504 trading days of burn-in. GLD enters only through in-memory feature construction; no GLD prices or returns are reproduced anywhere in this paper. Sources: \texttt{research/r47}, \texttt{r56}, \texttt{r57}, \texttt{r62} result files.}" % D["r56"]["track_1b_first_all_features_day"],
      r"\end{table}"]
write("tab1_data.tex", L)

# ───────── Table 2: intervals ─────────
norm5 = {(r["coverage_level"], r["model"]): r for r in D["r47"]["normalized"] if r["baseline"] == "B0_vix9d_gauss"}
L = [r"\begin{table}[t]", r"\centering",
     r"\caption{Experiment I: out-of-sample interval calibration against the Gaussian implied-volatility benchmark.}",
     r"\label{tab:intervals}", r"\scriptsize", r"\setlength{\tabcolsep}{3.2pt}",
     r"\begin{tabular}{@{}llrrrrrrlrl@{}}", r"\toprule",
     r"Level & Model & Cov. & Miss$_L$ & Miss$_R$ & Width & Winkler & $\Delta W$ (\%) & $\bar d$ [95\% CI], raw & $\bar d_{\mathrm{norm}}$ & [95\% CI] \\",
     r"\midrule", r"\multicolumn{11}{@{}l}{\textit{Panel A. $H=5$ trading days, SPX with VIX9D, $n=701$}}\\"]
for lab, blk in D["r47"]["results"].items():
    m = blk["models"]
    B = m["B0_vix9d_gauss"]
    for k, name in (("B0_vix9d_gauss", "B0\\_gauss"), ("M1_sym_exp", "M1\\_sym\\_exp"), ("M2_asym_exp", "M2\\_asym\\_exp"),
                    ("M3_asym_aci_g0.005", "M3\\_aci ($\\gamma{=}0.005$)")):
        x = m[k]
        pd_ = x.get("paired_d_vs_B0_vix9d_gauss")
        nr = norm5.get((lab, k))
        L.append("%s & %s & %s & %s & %s & %s & %s & %s & %s & %s & %s \\\\" % (
            LEVEL[lab] if k == "B0_vix9d_gauss" else "", name, f4(x["coverage"]), f4(x["left_violation_rate"]),
            f4(x["right_violation_rate"]), f4(x["mean_width_pct"] / B["mean_width_pct"]), f4(x["mean_winkler"]),
            "--" if k == "B0_vix9d_gauss" else pct(1 - x["mean_winkler"] / B["mean_winkler"]),
            "--" if not pd_ else "%s %s" % (f4(pd_["mean_d"]), ci(pd_["ci95_mbb"])),
            f4(nr["mean_d_norm"]) if nr else "--", ci(nr["ci95_mbb"]) if nr else "--"))
    if lab != "0.6827":
        L.append(r"\addlinespace[2pt]")
L += [r"\midrule", r"\multicolumn{11}{@{}l}{\textit{Panel B. $H=20$ trading days, SPX with VIX, $n=364$}}\\"]
for lev in D["r62"]["C"]["levels"]:
    mm = {x["model"]: x for x in lev["models"]}
    pp = {p["model"]: p for p in lev["paired_vs_B0_gauss"]}
    B = mm["B0_gauss"]
    for k, name in (("B0_gauss", "B0\\_gauss"), ("M1_sym_exp", "M1\\_sym\\_exp"), ("M2_asym_exp", "M2\\_asym\\_exp")):
        x = mm[k]
        p_ = pp.get(k)
        L.append("%s & %s & %s & %s & %s & %s & %s & %s & %s & %s & %s \\\\" % (
            LEVEL[lev["coverage_level"]] if k == "B0_gauss" else "", name, f4(x["coverage"]), f4(x["left_violation_rate"]),
            f4(x["right_violation_rate"]), f4(x["mean_width_pct"] / B["mean_width_pct"]), f4(x["mean_winkler"]),
            "--" if k == "B0_gauss" else pct(1 - x["mean_winkler"] / B["mean_winkler"]),
            "--" if not p_ else "%s %s" % (f4(p_["raw_winkler"]["mean_d"]), ci(p_["raw_winkler"]["ci95_mbb"])),
            f4(p_["normalized_winkler"]["mean_d"]) if p_ else "--", ci(p_["normalized_winkler"]["ci95_mbb"]) if p_ else "--"))
    if lev["coverage_level"] != "0.6827":
        L.append(r"\addlinespace[2pt]")
L += [r"\bottomrule", r"\end{tabular}",
      r"\par\smallskip\parbox{\linewidth}{\scriptsize Notes: Width is the mean interval width relative to the Gaussian benchmark at the same level; $\Delta W = 1 - \overline{W}_{\text{model}}/\overline{W}_{\text{B0}}$. Paired differences $d_t = W_{\mathrm{B0},t} - W_{\text{model},t}$ ($>0$ favours the model); 95\% intervals are non-circular moving-block bootstrap percentiles (block 12 at $H=5$, 8 at $H=20$; 2{,}000 replications). Normalized Winkler divides by $\sigma_t$; at $H=5$ it was computed (round 47b) for M1/M2 at 80\% and 90\% only. M3 is the adaptive conformal variant on a rolling 100-window calibration set; the rolling-window (\_emp) ablations are in Appendix~\ref{app:robust}; the remaining ACI step sizes ($\gamma=0.01$, 0.02) are in the replication files.}",
      r"\end{table}"]
write("tab2_intervals.tex", L)

# ───────── Table 3: variance ─────────
blocks = {("1A", 5): D["r62"]["A"][0], ("1B", 5): D["r62"]["A"][1], ("1A", 20): D["r62"]["B"][0], ("1B", 20): D["r62"]["B"][1]}
d56 = {(r["track"], r["H"]): r for r in D["r56"]["r56d"]}


def comp(lst, model, base_prefix):
    for c in lst:
        if c["model"] == model and c["base"].startswith(base_prefix):
            return c
    return None


L = [r"\begin{table}[t]", r"\centering", r"\caption{Experiment II: QLIKE losses of the implied-variance benchmark, the constant discount and the saturating discount.}",
     r"\label{tab:variance}", r"\footnotesize", r"\setlength{\tabcolsep}{4pt}",
     r"\begin{tabular}{@{}lrrrrlll@{}}", r"\toprule",
     r" & & \multicolumn{3}{c}{Mean QLIKE} & \multicolumn{3}{c}{Paired difference $\bar d$ [95\% CI], $d=\mathrm{QLIKE}_{\text{base}}-\mathrm{QLIKE}_{\text{model}}$} \\",
     r"\cmidrule(lr){3-5}\cmidrule(l){6-8}",
     r"Track & $n$ & B0 & Q0\_ratio & S1\_sat & Q0 vs B0 & S1 vs B0 & S1 vs Q0 \\", r"\midrule"]
for key in (("1A", 5), ("1B", 5), ("1A", 20), ("1B", 20)):
    b = blocks[key]
    ms = {m["model"]: m for m in b["models"]}
    b0 = [k for k in ms if k.startswith("B0")][0]
    q0b0 = comp(d56[key]["comparisons"], "Q0_ratio", "B0")
    s1b0 = comp(b["comparisons"], "S1_sat", "B0")
    s1q0 = comp(b["comparisons"], "S1_sat", "Q0_ratio")
    L.append("%s, $H=%d$ & %d & %s & %s & %s & %s & %s & %s \\\\" % (
        key[0], key[1], b["n_eval"], f4(ms[b0]["mean_qlike"]), f4(ms["Q0_ratio"]["mean_qlike"]), f4(ms["S1_sat"]["mean_qlike"]),
        f4(q0b0["mean_d"]), f4(s1b0["mean_d"]), f4(s1q0["mean_d"])))
    L.append(" & & & & & %s & %s & %s \\\\" % (ci(q0b0["ci95_mbb"]), ci(s1b0["ci95_mbb"]), ci(s1q0["ci95_mbb"])))
    if key != ("1B", 20):
        L.append(r"\addlinespace[2pt]")
L += [r"\bottomrule", r"\end{tabular}",
      r"\par\smallskip\parbox{\linewidth}{\scriptsize Notes: B0 is the raw implied variance ($\mathrm{IV}^2$; VIX9D for 1B at $H=5$, VIX otherwise). Q0\_ratio $=k\,\mathrm{IV}^2$ with $k$ re-estimated on each expanding training window; S1\_sat $=\mathrm{IV}^2\{1-\delta/[1+(\mathrm{IV}/0.25)^2]\}$. Bootstrap blocks 12 ($H=5$) and 8 ($H=20$), 2{,}000 replications. Q0 vs B0 from round 56d; the other columns from round 62. Untruncated differences; versions truncated at $\pm2$ are in the result files.}",
      r"\end{table}"]
write("tab3_variance.tex", L)

# ───────── Table 4: gold ─────────
NAMES = {"V0_v2_baseline": "V0 registered F-direction v2", "V1_sign": "V1 sign constraints", "V2_ew_h504": "V2 forgetting, half-life 504",
         "V2_ew_h504_sign": "V2 half-life 504 + signs", "V2_ew_h1260": "V2 forgetting, half-life 1260", "V2_ew_h1260_sign": "V2 half-life 1260 + signs",
         "V3_regime": "V3 correlation-regime weights", "V3_regime_sign": "V3 regime + signs", "V4_vol_ridge_l0.1": "V4 vol-scaled ridge, $\\lambda=0.1$",
         "V4_vol_ridge_l1.0": "V4 vol-scaled ridge, $\\lambda=1$", "V4_vol_ridge_l5.0": "V4 vol-scaled ridge, $\\lambda=5$", "V5_rate_decomp": "V5 rate decomposition (penalized)"}
L = [r"\begin{table}[t]", r"\centering", r"\caption{Experiment III: 20-day gold direction, registered model and eleven structural variants (133 non-overlapping windows; origins 2016-02-08 to 2026-08-10, last window ending 2026-09-08).}",
     r"\label{tab:gold}", r"\footnotesize", r"\setlength{\tabcolsep}{4pt}",
     r"\begin{tabular}{@{}lrlrrrl@{}}", r"\toprule",
     r"Variant & BSS & [95\% CI] & Brier & LogSS & Calls & $\Delta$BSS vs V0 [95\% CI] \\", r"\midrule"]
for r in D["r57"]["results"]:
    calls = "%d" % r["n_called"] + ("" if r["hit_called"] is None else " (%s)" % f4(r["hit_called"]))
    L.append("%s & %s & %s & %s & %s & %s & %s \\\\" % (
        NAMES.get(r["variant"], esc(r["variant"])), f4(r["bss"]), ci(r["bss_ci95_mbb"]), f4(r["brier_model"]), f4(r["logss"]), calls,
        "--" if r["variant"] == "V0_v2_baseline" else "%s %s" % (f4(r["delta_bss_vs_v0"]), ci(r["delta_ci95_mbb"]))))
L += [r"\bottomrule", r"\end{tabular}",
      r"\par\smallskip\parbox{\linewidth}{\scriptsize Notes: BSS $=1-\mathrm{Brier}_{\text{model}}/\mathrm{Brier}_{\text{clim}}$ with the expanding-window up-rate as climatology (Brier$_{\text{clim}}=%s$ for every variant). $\Delta\mathrm{BSS}=\mathrm{BSS}_{\text{variant}}-\mathrm{BSS}_{\mathrm{V0}}$. Calls are windows with $p\ge0.60$ or $p\le0.40$, hit rate in parentheses. Moving-block bootstrap over windows, block 8, 2{,}000 replications. The registered v2 backtest file reports BSS %s with its own bootstrap interval %s (block 6, 10{,}000 replications). No variant met the pre-written trigger for a forward e-process. The entry $-$0.0000 for V4 with $\lambda=5$ denotes a negative value smaller than 0.00005 in magnitude, specifically $%s\times10^{-5}$.}" % (
          f4(D["r57"]["results"][0]["brier_clim"]), f4(D["fv2"]["metrics"]["bss"]), ci(D["fv2"]["bootstrap"]["bss_ci"]),
          "%.2f" % (1e5 * next(r["delta_bss_vs_v0"] for r in D["r57"]["results"] if r["variant"] == "V4_vol_ridge_l5.0"))),
      r"\end{table}"]
write("tab4_gold.tex", L)

# ───────── Table 5: e-process ─────────
BL = {"B0_vix9d_gauss": "gauss", "B0_vix9d_365": "365-day"}
L = [r"\begin{table}[t]", r"\centering", r"\caption{Forward detection horizons of exact-bound e-processes on paired normalized Winkler differences (threshold $E_t\ge 40$, i.e.\ $\alpha=0.025$; 5{,}000 simulated paths; 40-year cap).}",
     r"\label{tab:eprocess}", r"\scriptsize", r"\setlength{\tabcolsep}{3.5pt}",
     r"\begin{tabular}{@{}lllrrrrrrrrr@{}}", r"\toprule",
     r" & & & & & \multicolumn{4}{c}{$\lambda$-grid mixture} & \multicolumn{3}{c}{Predictable ONS} \\",
     r"\cmidrule(lr){6-9}\cmidrule(l){10-12}",
     r"Level & Model & Base & $\bar d$ & med.\ $c_t$ & Null & Median & $P(\le5\text{y})$ & Cons. & Null & Median & Cons. \\", r"\midrule",
     r"\multicolumn{12}{@{}l}{\textit{Panel A. $H=5$, 50 windows per year, block 12}}\\"]
for r in D["r56"]["exact_bound_r56f"]:
    g, o = r["grid"], r["ons"]
    L.append("%s & %s & %s & %s & %s & %s & %s & %s & %s & %s & %s & %s \\\\" % (
        LEVEL[r["coverage_level"]], esc(r["model"]).replace("\\_sym\\_exp", "").replace("\\_asym\\_exp", ""), BL[r["baseline"]], f4(r["mean_d"]), f4(r["c_t_median"]),
        f4(g["null_share_crossed_40_within_40y"]), f2(g["power"]["median_detection_years"]), f4(g["power"]["share_detected_within_5y"]),
        f2(g["conservative_power"]["median_detection_years"]),
        f4(o["null_share_crossed_40_within_40y"]), f2(o["power"]["median_detection_years"]),
        "$>40$" if o["conservative_power"]["median_detection_years"] is None else f2(o["conservative_power"]["median_detection_years"])))
L += [r"\midrule", r"\multicolumn{12}{@{}l}{\textit{Panel B. $H=20$, 12.6 windows per year, block 8 (grid mixture only)}}\\"]
for lev in D["r62"]["C"]["levels"]:
    for p_ in lev["paired_vs_B0_gauss"]:
        e = p_["eprocess"]
        L.append("%s & %s & gauss & %s & %s & %s & %s & %s & -- & -- & -- & -- \\\\" % (
            LEVEL[lev["coverage_level"]], p_["model"].split("_")[0], f4(p_["normalized_winkler"]["mean_d"]), f4(e["c_t_normalized_median"]),
            f4(e["null_share_crossed_40_within_40y"]), f2(e["median_detection_years"]), f4(e["share_detected_within_5y"])))
L += [r"\bottomrule", r"\end{tabular}",
      r"\par\smallskip\parbox{\linewidth}{\scriptsize Notes: $x_t=d_t/c_t$ without truncation, where $c_t$ is the exact per-window bound of Proposition~\ref{prop:bound}. ``Null'' is the share of Rademacher sign-flipped null paths that cross 40 within 40 years; detection years are reported only when it is at most 0.025. ``Cons.'' shifts $d$ down by the gap between its mean and the lower 95\% bootstrap bound before resampling. $>40$: median not reached within 40 years. Conservative horizons were not computed at $H=20$. Sources: round 56f (Panel A), round 62 (Panel B).}",
      r"\end{table}"]
write("tab5_eprocess.tex", L)

# ───────── Appendix tables ─────────
# A1: interval robustness (slices and VIX9D regimes)
st = D["r47"]["stress"]
L = [r"\begin{table}[t]", r"\centering", r"\caption{Robustness of Experiment I at $H=5$: sub-sample paired differences and stress regimes.}",
     r"\label{tab:a1}", r"\footnotesize", r"\setlength{\tabcolsep}{4pt}",
     r"\begin{tabular}{@{}llrrrrrr@{}}", r"\toprule",
     r" & & \multicolumn{3}{c}{Raw Winkler $\bar d$ vs B0\_gauss} & \multicolumn{2}{c}{Coverage by VIX9D at start} & Worst 50-window \\",
     r"\cmidrule(lr){3-5}\cmidrule(lr){6-7}",
     r"Level & Model & First half & Second half & Excl.\ 2020 & $\ge 25$ ($n=82$) & $<25$ ($n=619$) & coverage \\", r"\midrule"]
for lab, blk in D["r47"]["results"].items():
    for k in ("B0_vix9d_gauss", "M1_sym_exp", "M2_asym_exp", "M1_sym_emp", "M2_asym_emp"):
        x = blk["models"][k]
        sl = (x.get("paired_d_vs_B0_vix9d_gauss") or {}).get("slices")
        s = st.get(lab, {}).get(k)
        L.append("%s & %s & %s & %s & %s & %s & %s & %s \\\\" % (
            LEVEL[lab] if k == "B0_vix9d_gauss" else "", esc(k).replace("B0\\_vix9d\\_gauss", "B0\\_gauss"),
            f4(sl["first_half"]["mean_d"]) if sl else "--", f4(sl["second_half"]["mean_d"]) if sl else "--", f4(sl["ex_2020_starts"]["mean_d"]) if sl else "--",
            f4(s["subperiods"]["vix9d_ge_25"]["coverage"]) if s else "--", f4(s["subperiods"]["vix9d_lt_25"]["coverage"]) if s else "--",
            f4(x["rolling50_worst_coverage"])))
    if lab != "0.6827":
        L.append(r"\addlinespace[2pt]")
L += [r"\bottomrule", r"\end{tabular}",
      r"\par\smallskip\parbox{\linewidth}{\scriptsize Notes: halves split the 701 OOS windows by count (350/351); ``Excl.\ 2020'' drops the 51 windows starting in 2020. Regime coverage from round 47b (computed for the 80\% and 90\% levels). Benchmark for the worst 50-window coverage under independent Bernoulli coverage (5{,}000 simulations of 701 windows): 5th/50th/95th percentiles " + "/".join("%.2f" % st["0.80"]["bernoulli_benchmark_worst_rolling50"][q] for q in ("q05", "q50", "q95")) + r" at 80\% and " + "/".join("%.2f" % st["0.90"]["bernoulli_benchmark_worst_rolling50"][q] for q in ("q05", "q50", "q95")) + r" at 90\%.}",
      r"\end{table}"]
write("tabA1_interval_robust.tex", L)

# A2: variance regimes
L = [r"\begin{table}[t]", r"\centering", r"\caption{Experiment II by volatility regime: paired QLIKE differences when VIX at the origin is at least 25 and below 25.}",
     r"\label{tab:a2}", r"\footnotesize", r"\setlength{\tabcolsep}{4pt}",
     r"\begin{tabular}{@{}lllll@{}}", r"\toprule",
     r"Track & Comparison & VIX $\ge 25$: $\bar d$ [95\% CI] & VIX $<25$: $\bar d$ [95\% CI] & Excl.\ 2020 $\bar d$ \\", r"\midrule"]
for key in (("1A", 5), ("1B", 5), ("1A", 20), ("1B", 20)):
    b = blocks[key]
    rows = [("Q0 vs B0", comp(d56[key]["comparisons"], "Q0_ratio", "B0")), ("S1 vs B0", comp(b["comparisons"], "S1_sat", "B0")),
            ("S1 vs Q0", comp(b["comparisons"], "S1_sat", "Q0_ratio"))]
    for i, (nm, c) in enumerate(rows):
        s = c["slices"]
        L.append("%s & %s & %s %s & %s %s & %s \\\\" % (
            ("%s, $H=%d$ ($n_{\\ge25}=%d$)" % (key[0], key[1], s["vix_ge_25"]["n"])) if i == 0 else "", nm,
            f4(s["vix_ge_25"]["mean_d"]), ci(s["vix_ge_25"]["ci95_mbb"]), f4(s["vix_lt_25"]["mean_d"]), ci(s["vix_lt_25"]["ci95_mbb"]),
            f4(s["ex_2020_starts"]["mean_d"])))
    if key != ("1B", 20):
        L.append(r"\addlinespace[2pt]")
L += [r"\bottomrule", r"\end{tabular}",
      r"\par\smallskip\parbox{\linewidth}{\scriptsize Notes: regime sub-sequences are kept in time order and bootstrapped with the same block length as the full sample.}",
      r"\end{table}"]
write("tabA2_variance_regime.tex", L)

# A3: fixed bound vs exact bound
tb = {o["object"]: o["truncation_bias"] for o in D["r56"]["truncation_r56e"]}
L = [r"\begin{table}[t]", r"\centering", r"\caption{Truncation diagnostics at $H=5$: fixed clipping bound $c=3$ (round 56d) against the exact bound $c_t$ (round 56f), $\lambda$-grid mixture, normalized Winkler, baseline B0\_gauss.}",
     r"\label{tab:a3}", r"\footnotesize", r"\setlength{\tabcolsep}{4pt}",
     r"\begin{tabular}{@{}llrrrrrr@{}}", r"\toprule",
     r" & & \multicolumn{4}{c}{Fixed $c=3$, clipped to $[-1,1]$} & \multicolumn{2}{c}{Exact $c_t$} \\", r"\cmidrule(lr){3-6}\cmidrule(l){7-8}",
     r"Level & Model & Share $d<-c$ & Clipped & Missed$\mid$clipped & Median yrs & Median yrs & Cons.\ yrs \\", r"\midrule"]
ex = {(r["coverage_level"], r["model"]): r for r in D["r56"]["exact_bound_r56f"] if r["baseline"] == "B0_vix9d_gauss"}
for o in D["r56"]["fixed_bound_r56d"]:
    if "Winkler" not in o["object"]:
        continue
    lab = "0.80" if "@0.80" in o["object"] else "0.90"
    mod = "M1_sym_exp" if "M1_sym_exp" in o["object"] else "M2_asym_exp"
    t = tb[o["object"]]
    e = ex[(lab, mod)]
    L.append("%s & %s & %s & %d & %s & %s & %s & %s \\\\" % (
        LEVEL[lab], esc(mod), f4(t["share_d_lt_minus_c"]), t["n_truncated_negative"],
        "--" if t["share_model_interval_missed_among_truncated_negative"] is None else f4(t["share_model_interval_missed_among_truncated_negative"]),
        f2(o["grid"]["median_detection_years"]), f2(e["grid"]["power"]["median_detection_years"]), f2(e["grid"]["conservative_power"]["median_detection_years"])))
L += [r"\bottomrule", r"\end{tabular}",
      r"\par\smallskip\parbox{\linewidth}{\scriptsize Notes: ``Clipped'' counts windows with $d_t<-3$; ``Missed$\mid$clipped'' is the share of those in which the candidate interval missed the realized return. Every clipped window is a miss of the narrower interval, so the fixed bound discards precisely the evidence against it; the 1.64--2.10-year horizons at 90\% are an artefact of that truncation.}",
      r"\end{table}"]
write("tabA3_truncation.tex", L)

# A4: null calibration of the round-47 clipped e-process (centered resampling)
L = [r"\begin{table}[t]", r"\centering", r"\caption{Null calibration of the original round-47 e-process (clipped at the 99\% quantile of $|d|$; resampling of $x-\bar x$).}",
     r"\label{tab:a4}", r"\footnotesize", r"\begin{tabular}{@{}lllr@{}}", r"\toprule",
     r"Level & Model & Score & Share crossing 40 within 40 years \\", r"\midrule"]
for r in D["r47"]["null_check"]:
    L.append("%s & %s & %s & %s \\\\" % (LEVEL[r["coverage_level"]], esc(r["model"]), esc(r["score"]), f4(r["share_crossed_40_within_40y"])))
L += [r"\bottomrule", r"\end{tabular}", r"\end{table}"]
write("tabA4_nullcheck.tex", L)
print("tables written:", sorted(os.listdir(OUT)))
