#!/usr/bin/env python3
"""Read-only extraction of aggregate statistics from the market-view research outputs.

Usage: python3 -B extract_data.py <repo> <out.json>

Only summary statistics, sample sizes, dates and model parameters are copied. No price or
return series of any kind is read or written (the research JSON files themselves store none;
GLD appears only as row counts, first/last dates and sha256 digests).
"""
import json
import os
import sys

repo, out = sys.argv[1], sys.argv[2]


def J(p):
    with open(os.path.join(repo, p), encoding="utf-8") as f:
        return json.load(f)


e47 = J("research/r47/out/exp2_conformal_5d.json")
b47 = J("research/r47/out/exp2b_quickcheck.json")
h56 = J("research/r56/out/har_iv.json")
b56 = J("research/r56/out/har_iv_b.json")
d56 = J("research/r56/out/har_iv_d.json")
e56 = J("research/r56/out/har_iv_e.json")
f56 = J("research/r56/out/har_iv_f.json")
g57 = J("research/r57/out/gold_struct.json")
v62 = J("research/r62/out/vol_calib.json")
fv2 = J("results/F-direction-backtest-v2.json")["specs"]["gold"]

inputs = {}
for k in ("spx", "vix9d", "vix"):
    c = e47["inputs"][k]["cleaned"]
    inputs["r47_" + k] = {"rows": c["rows"], "first": c["first"], "last": c["last"]}
for k in ("spx", "vix", "vix3m", "vix9d"):
    c = h56["inputs"][k]["cleaned"]
    inputs["r56_" + k] = {"rows": c["rows"], "first": c["first"], "last": c["last"]}
t = h56["inputs"]["term_csv"]
inputs["r56_term"] = {"rows": t["interp_rows_used"], "first": t["first_interp"], "last": t["last_interp"]}
for k, x in g57["inputs"].items():
    inputs["r57_" + k] = {"rows": x.get("rows_used", x.get("rows")), "first": x["first"], "last": x["last"]}

# 2020 crash windows: v_hat / v of the free-elasticity log models (round 56b, track 1B H=5)
crash = []
for w in b56["results"][2]["mse_diagnostic"]["per_model"]["M1_har_vix_log"]["top_squared_error_windows"]:
    crash.append({k: w[k] for k in w if k in ("start", "window_start", "origin", "vhat_over_v")})

data = {
    "inputs": inputs,
    "r47": {
        "windows": e47["windows"],
        "results": e47["results"],
        "eprocess_r47_clipped": e47["eprocess"],
        "normalized": b47["normalized"]["rows"],
        "null_check": b47["eprocess_null_check"]["rows"],
        "stress": b47["stress"]["levels"],
    },
    "r56": {
        "tracks": [{"track": r["track"], "H": r["H"], "eval": r["eval"]} for r in h56["results"]],
        "track_1b_first_all_features_day": h56["track_1b_first_all_features_day"],
        "r56d": [{"track": r["track"], "H": r["H"], "iv": r["iv"], "n": r["n"], "model_stats": r["model_stats"],
                  "comparisons": r["comparisons"],
                  "q0_k": [{"refit": c["refit"], "eval_origin": c["eval_origin"], "k": c["k_glm"]}
                           for c in r["fit_info"]["Q0_ratio"]["coefficients"]]} for r in d56["results"]],
        "crash_windows_1B_H5": crash,
        "fixed_bound_r56d": d56["eprocess"],
        "truncation_r56e": [{"object": o["object"], "truncation_bias": o.get("truncation_bias"),
                             "c_sensitivity": o.get("c_sensitivity")} for o in e56["objects"]],
        "exact_bound_r56f": f56["results"],
    },
    "r62": {
        "A": v62["blocks"]["A_5d_variance"],
        "B": v62["blocks"]["B_20d_variance"],
        "C": v62["blocks"]["C_20d_conformal"],
        "D": v62["blocks"]["D_facts"],
    },
    "r57": {"results": g57["results"], "precheck": g57["precheck"]["v0_reproduction"], "window_vix": g57["window_vix"]},
    "fv2": {"metrics": fv2["metrics"], "bootstrap": fv2["bootstrap"], "by_decade": fv2["by_decade"],
            "first_window": fv2["first_window"], "last_window": fv2["last_window"]},
}
with open(out, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=1, ensure_ascii=False)
print("wrote", out, os.path.getsize(out), "bytes")
