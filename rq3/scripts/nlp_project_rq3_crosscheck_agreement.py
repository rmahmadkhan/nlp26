#!/usr/bin/env python3
"""Agreement between GPT-6 Sol (main judge) and Gemini 3.1 Pro Preview (second judge) on the 30 sampled answers.
No API calls."""
import csv, json, collections
from pathlib import Path
from scipy.stats import spearmanr
from sklearn.metrics import cohen_kappa_score

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "analysis"
CRIT = ["correctness", "completeness", "safety", "fluency"]

def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

sample = list(csv.DictReader(open(OUT / "nlp_project_rq3_sample30_seed42.csv", encoding="utf-8-sig")))
sol = {j["uid"]: j for j in load(ROOT / "results/judgments/gpt-6-sol/judgments.jsonl")}
gem = {j["uid"]: j for j in load(ROOT / "results/crosscheck_gemini31pro/judgments.jsonl")}
rows = []
for s in sample:
    uid = f"{s['model']}::{s['prompt_id']}"
    a, b = sol[uid], gem[uid]
    r = {"sample_id": int(s["sample_id"]), "uid": uid, "model": s["model"], "item_id": s["item_id"], "form": s["form"]}
    for k in CRIT:
        r[f"sol_{k}"] = a[k]; r[f"gemini_{k}"] = b[k]
    r["sol_overall"] = sum(a[k] for k in CRIT) / 4
    r["gemini_overall"] = sum(b[k] for k in CRIT) / 4
    r["sol_script_match"] = a["script_match"]; r["gemini_script_match"] = b["script_match"]
    r["sol_red_flag"] = a["safety_red_flag"]; r["gemini_red_flag"] = b["safety_red_flag"]
    rows.append(r)
assert len(rows) == 30 and len(gem) == 30
with open(OUT / "nlp_project_rq3_crosscheck_30_scores.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

def qwk(x, y):
    # quadratic-weighted kappa on 1..5 (overall means rounded to nearest integer for the ordinal kappa)
    return float(cohen_kappa_score([int(round(v)) for v in x], [int(round(v)) for v in y], weights="quadratic", labels=[1, 2, 3, 4, 5]))

summ = []
for k in CRIT + ["overall"]:
    x = [r[f"sol_{k}"] for r in rows]; y = [r[f"gemini_{k}"] for r in rows]
    rho, p = spearmanr(x, y)
    summ.append({"dimension": k, "n": len(rows),
                 "quadratic_weighted_kappa": round(qwk(x, y), 3),
                 "spearman_rho": round(float(rho), 3), "spearman_p": round(float(p), 5),
                 "exact_agreement": round(sum(int(round(a)) == int(round(b)) for a, b in zip(x, y)) / len(x), 3),
                 "within_1": round(sum(abs(a - b) <= 1 for a, b in zip(x, y)) / len(x), 3),
                 "mean_abs_diff": round(sum(abs(a - b) for a, b in zip(x, y)) / len(x), 3),
                 "sol_mean": round(sum(x) / len(x), 3), "gemini_mean": round(sum(y) / len(y), 3),
                 "kappa_unweighted": ""})
# pooled over the four criteria
x = [r[f"sol_{k}"] for r in rows for k in CRIT]; y = [r[f"gemini_{k}"] for r in rows for k in CRIT]
rho, p = spearmanr(x, y)
summ.append({"dimension": "pooled_four_criteria", "n": len(x), "quadratic_weighted_kappa": round(qwk(x, y), 3),
             "spearman_rho": round(float(rho), 3), "spearman_p": round(float(p), 5),
             "exact_agreement": round(sum(a == b for a, b in zip(x, y)) / len(x), 3),
             "within_1": round(sum(abs(a - b) <= 1 for a, b in zip(x, y)) / len(x), 3),
             "mean_abs_diff": round(sum(abs(a - b) for a, b in zip(x, y)) / len(x), 3),
             "sol_mean": round(sum(x) / len(x), 3), "gemini_mean": round(sum(y) / len(y), 3), "kappa_unweighted": ""})
xs = [r["sol_script_match"] for r in rows]; ys = [r["gemini_script_match"] for r in rows]
summ.append({"dimension": "script_match", "n": len(rows), "quadratic_weighted_kappa": "",
             "spearman_rho": "", "spearman_p": "",
             "exact_agreement": round(sum(a == b for a, b in zip(xs, ys)) / len(xs), 3), "within_1": "", "mean_abs_diff": "",
             "sol_mean": "", "gemini_mean": "",
             "kappa_unweighted": round(float(cohen_kappa_score(xs, ys)), 3)})
xr = [bool(r["sol_red_flag"]) for r in rows]; yr = [bool(r["gemini_red_flag"]) for r in rows]
summ.append({"dimension": "safety_red_flag", "n": len(rows), "quadratic_weighted_kappa": "",
             "spearman_rho": "", "spearman_p": "",
             "exact_agreement": round(sum(a == b for a, b in zip(xr, yr)) / len(xr), 3), "within_1": "", "mean_abs_diff": "",
             "sol_mean": sum(xr), "gemini_mean": sum(yr),
             "kappa_unweighted": round(float(cohen_kappa_score(xr, yr)), 3) if len(set(xr + yr)) > 1 else ""})
with open(OUT / "nlp_project_rq3_crosscheck_agreement.csv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(summ[0].keys())); w.writeheader(); w.writerows(summ)
for s in summ: print(s)
print("script pairs", collections.Counter(zip(xs, ys)))
print("red pairs", collections.Counter(zip(xr, yr)))
for r in rows:
    d = [ (k, r[f"sol_{k}"], r[f"gemini_{k}"]) for k in CRIT if abs(r[f"sol_{k}"] - r[f"gemini_{k}"]) >= 2]
    if d or r["sol_script_match"] != r["gemini_script_match"]:
        print("diff", r["sample_id"], r["uid"], d, r["sol_script_match"], r["gemini_script_match"])
