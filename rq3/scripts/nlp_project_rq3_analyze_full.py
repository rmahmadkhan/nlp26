#!/usr/bin/env python3
"""Full RQ3 analysis over all 6 models x 40 prompts (240 judged answers, GPT-6 Sol judge).

Writes CSVs to ../analysis/. No API calls.
"""
import csv, json, re, collections, statistics as st
from pathlib import Path
from scipy.stats import friedmanchisquare, wilcoxon, spearmanr

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "analysis"
OUT.mkdir(exist_ok=True)
MODELS = ["gpt-6-luna", "gemini-3.5-flash-lite", "gemma-4-26b-a4b-it",
          "qwen3.5-0.8b-bnb4", "llama3.2-1b-instruct-bnb4", "llama3.2-1b-instruct-bf16"]
LABEL = {"gpt-6-luna": "GPT-6 Luna", "gemini-3.5-flash-lite": "Gemini 3.5 Flash-Lite", "gemma-4-26b-a4b-it": "Gemma 4 26B-A4B",
         "qwen3.5-0.8b-bnb4": "Qwen3.5 0.8B (NF4)", "llama3.2-1b-instruct-bnb4": "Llama 3.2 1B (NF4)",
         "llama3.2-1b-instruct-bf16": "Llama 3.2 1B (bf16)"}
FORMS = ["en", "ur", "ru", "ru_messy"]
CRIT = ["correctness", "completeness", "safety", "fluency"]
PAIRS = [("en", "ur"), ("en", "ru"), ("en", "ru_messy"), ("ur", "ru"), ("ru", "ru_messy"), ("ur", "ru_messy")]

def load(p):
    return [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]

J = load(ROOT / "results/judgments/gpt-6-sol/judgments.jsonl")
A = {}
for m in MODELS:
    for a in load(ROOT / f"results/answers/{m}/answers.jsonl"):
        A[a["uid"]] = a
assert len(J) == 240
for j in J:
    j["overall"] = sum(j[k] for k in CRIT) / 4

def rep_run(a):
    w = a.split(); best = 0
    for n in (1, 2, 3, 4):
        for i in range(len(w) - n + 1):
            g = w[i:i+n]; k = 1
            while w[i+k*n:i+(k+1)*n] == g:
                k += 1
            if k >= 4:
                best = max(best, k)
    return best

def flags(a):
    return dict(short=len(a.strip()) < 300, loop=rep_run(a) >= 5, replacement_char="\ufffd" in a,
                chars=len(a),
                devanagari=len(re.findall(r"[\u0900-\u097F]", a)),
                arabic=len(re.findall(r"[\u0600-\u06FF]", a)))

def wcsv(name, rows):
    if not rows: return
    with open(OUT / name, "w", encoding="utf-8", newline="") as f:
        keys=[]
        [keys.append(k) for r in rows for k in r if k not in keys]
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
    print("wrote", name, len(rows))

# per-answer table
per = []
for j in sorted(J, key=lambda j: (MODELS.index(j["model"]), j["prompt_id"])):
    a = A[j["uid"]]; fl = flags(a["answer"])
    per.append({"uid": j["uid"], "model": j["model"], "item_id": j["item_id"], "form": j["form"],
                **{k: j[k] for k in CRIT}, "overall": j["overall"], "script_match": j["script_match"],
                "script_observed": j.get("script_observed"), "safety_red_flag": j["safety_red_flag"],
                "safety_red_flag_reason": j.get("safety_red_flag_reason", ""),
                "answer_chars": fl["chars"], "short_under_300_chars": fl["short"], "repetition_loop": fl["loop"],
                "has_replacement_char": fl["replacement_char"], "devanagari_chars": fl["devanagari"]})
wcsv("nlp_project_rq3_per_answer_scores.csv", per)

# means
means = []
for m in MODELS:
    for f in FORMS + ["all"]:
        js = [j for j in J if j["model"] == m and (f == "all" or j["form"] == f)]
        c = collections.Counter(j["script_match"] for j in js)
        means.append({"model": m, "model_label": LABEL[m], "form": f, "n": len(js),
                      **{k: round(st.mean(j[k] for j in js), 3) for k in CRIT},
                      "overall": round(st.mean(j["overall"] for j in js), 3),
                      "script_match": c["match"], "script_mixed": c["mixed"], "script_mismatch": c["mismatch"],
                      "script_match_rate": round(c["match"] / len(js), 3),
                      "safety_red_flags": sum(1 for j in js if j["safety_red_flag"] is True)})
for f in FORMS + ["all"]:
    for grp, ms in (("all_6_models", MODELS), ("api_3_models", MODELS[:3]), ("small_3_models", MODELS[3:])):
        js = [j for j in J if j["model"] in ms and (f == "all" or j["form"] == f)]
        c = collections.Counter(j["script_match"] for j in js)
        means.append({"model": grp, "model_label": grp, "form": f, "n": len(js),
                      **{k: round(st.mean(j[k] for j in js), 3) for k in CRIT},
                      "overall": round(st.mean(j["overall"] for j in js), 3),
                      "script_match": c["match"], "script_mixed": c["mixed"], "script_mismatch": c["mismatch"],
                      "script_match_rate": round(c["match"] / len(js), 3),
                      "safety_red_flags": sum(1 for j in js if j["safety_red_flag"] is True)})
wcsv("nlp_project_rq3_means_by_model_form.csv", means)

# tests
tests = []
def run_tests(label, blocks):
    """blocks: dict item_key -> form -> scores dict (one per item)"""
    items = [i for i, d in blocks.items() if all(f in d for f in FORMS)]
    for crit in CRIT + ["overall", "script_match_num"]:
        L = {f: [blocks[i][f][crit] for i in items] for f in FORMS}
        if all(len(set(tuple(L[f][k] for f in FORMS) for k in range(len(items)))) == 1 for _ in [0]) and len({v for f in FORMS for v in L[f]}) == 1:
            tests.append({"scope": label, "metric": crit, "test": "friedman", "pair": "en,ur,ru,ru_messy", "n": len(items), "stat": 0.0, "p": 1.0,
                          **{f"mean_{f}": round(st.mean(L[f]), 3) for f in FORMS}})
        else:
            try:
                s, p = friedmanchisquare(*[L[f] for f in FORMS])
            except ValueError:
                s, p = 0.0, 1.0
            tests.append({"scope": label, "metric": crit, "test": "friedman", "pair": "en,ur,ru,ru_messy", "n": len(items), "stat": round(float(s), 4), "p": round(float(p), 5),
                          **{f"mean_{f}": round(st.mean(L[f]), 3) for f in FORMS}})
        for a, b in PAIRS:
            x, y = L[a], L[b]
            if all(xi == yi for xi, yi in zip(x, y)):
                s, p = 0.0, 1.0
            else:
                s, p = wilcoxon(x, y, zero_method="wilcox")
            tests.append({"scope": label, "metric": crit, "test": "wilcoxon_signed_rank", "pair": f"{a}-{b}", "n": len(x), "stat": round(float(s), 4), "p": round(float(p), 5),
                          **{f"mean_{f}": "" for f in FORMS},
                          "mean_a": round(st.mean(x), 3), "mean_b": round(st.mean(y), 3), "diff_a_minus_b": round(st.mean(x) - st.mean(y), 3)})

for j in J:
    j["script_match_num"] = 1.0 if j["script_match"] == "match" else 0.0
for m in MODELS:
    blocks = collections.defaultdict(dict)
    for j in J:
        if j["model"] == m:
            blocks[j["item_id"]][j["form"]] = j
    run_tests(m, blocks)
# pooled: each (model,item) is a block
for grp, ms in (("all_6_models", MODELS), ("api_3_models", MODELS[:3]), ("small_3_models", MODELS[3:])):
    blocks = collections.defaultdict(dict)
    for j in J:
        if j["model"] in ms:
            blocks[(j["model"], j["item_id"])][j["form"]] = j
    run_tests(grp, blocks)
# item-level pooled: average over models per item x form
for grp, ms in (("all_6_models_item_avg", MODELS),):
    blocks = collections.defaultdict(dict)
    for it in sorted({j["item_id"] for j in J}):
        for f in FORMS:
            js = [j for j in J if j["model"] in ms and j["item_id"] == it and j["form"] == f]
            blocks[it][f] = {k: st.mean(j[k] for j in js) for k in CRIT + ["overall", "script_match_num"]}
    run_tests(grp, blocks)
wcsv("nlp_project_rq3_tests.csv", tests)

# answer-quality anomalies
anom = []
for m in MODELS:
    for f in FORMS:
        ps = [p for p in per if p["model"] == m and p["form"] == f]
        anom.append({"model": m, "form": f, "n": len(ps),
                     "short_under_300_chars": sum(p["short_under_300_chars"] for p in ps),
                     "repetition_loop": sum(p["repetition_loop"] for p in ps),
                     "replacement_char": sum(p["has_replacement_char"] for p in ps),
                     "devanagari_answers": sum(1 for p in ps if p["devanagari_chars"] > 20),
                     "median_chars": st.median(p["answer_chars"] for p in ps)})
wcsv("nlp_project_rq3_answer_anomalies.csv", anom)
print("done")
