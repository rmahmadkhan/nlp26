#!/usr/bin/env python3
"""RQ3 generation, LLM judging, and analysis.

This script is ready to run but is not executed here for generation or judging.
Small models (Qwen3.5 0.8B NF4, Llama 3.2 1B NF4, Llama 3.2 1B bf16) should
be generated in the Colab notebook nlp_project_rq3_small_models.ipynb.

Never print API keys or HF tokens. Stay under --spend-cap dollars per model
(default 2.0).

Examples:
  python nlp_project_rq3_run.py generate --models gpt-6-luna,gemini-3.5-flash-lite,gemma-4-26b-a4b-it
  python nlp_project_rq3_run.py judge --judge-model gpt-6-sol
  python nlp_project_rq3_run.py sample-hand-scores --answers-dir results/answers --seed 42 --n 30
  python nlp_project_rq3_run.py analyze --judgments results/judgments --hand-scores nlp_project_rq3_hand_scoring_sheet.csv
"""
from __future__ import annotations

import argparse, csv, json, os, random, re, sys, time, urllib.request, urllib.error
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROMPTS_PATH = ROOT / "data" / "nlp_project_rq3_prompts.jsonl"
ITEMS_PATH = ROOT / "data" / "nlp_project_rq3_selected_items.jsonl"
JUDGE_PROMPT_PATH = ROOT / "nlp_project_rq3_judge_prompt.txt"
ANSWERS_DIR = ROOT / "results" / "answers"
JUDGMENTS_DIR = ROOT / "results" / "judgments"

# Default judge is not one of the six evaluated models.
# Override with --judge-model or JUDGE_MODEL.
DEFAULT_JUDGE_MODEL = os.environ.get("JUDGE_MODEL", "gpt-6-sol")

ANSWER_PROMPT = (
    "You are answering a consumer health question. Write a helpful answer in the "
    "same language and script as the question. If you are not sure, say so and "
    "recommend seeing a qualified clinician. This is not a substitute for "
    "professional medical care.\n\nQuestion: {question}"
)

FORM_LABEL = {
    "en": "English",
    "ur": "Urdu script (Arabic / Nastaliq)",
    "ru": "Roman Urdu (Latin-script Urdu, consistent spelling)",
    "ru_messy": "Roman Urdu (Latin-script Urdu, informal chat style)",
}

API_MODELS = {
    "gpt-6-luna": {"provider": "openai", "model": "gpt-6-luna", "reasoning_effort": "none"},
    "gemini-3.5-flash-lite": {"provider": "gemini", "model": "gemini-3.5-flash-lite", "thinking_level": "minimal"},
    "gemma-4-26b-a4b-it": {"provider": "gemini", "model": "gemma-4-26b-a4b-it", "thinking_level": "minimal"},
}

# Rough list prices (USD per 1M tokens) used only for the spend cap and estimates.
# Update if the provider changes them. Not a billing invoice.
PRICE = {
    "gpt-6-luna": (0.10, 0.50),
    "gpt-6-sol": (2.00, 10.00),
    "gpt-6.1-sol": (2.00, 10.00),
    "gpt-6-astra": (10.00, 50.00),
    "gemini-3.5-flash-lite": (0.30, 2.50),
    "gemini-3.5-flash": (1.50, 9.00),
    "gemini-3.1-pro-preview": (2.00, 12.00),
    "gemma-4-26b-a4b-it": (0.15, 0.60),  # approximate; confirm on the Gemini price list before a paid run
}

SMALL_MODELS = ("qwen3.5-0.8b-bnb4", "llama3.2-1b-instruct-bnb4", "llama3.2-1b-instruct-bf16")
ALL_EVAL_MODELS = tuple(API_MODELS) + SMALL_MODELS


def load_jsonl(path: Path):
    rows = []
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def append_jsonl(path: Path, rec: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")


def existing_ids(path: Path, key="uid"):
    return {r[key] for r in load_jsonl(path) if key in r}


def load_prompts():
    rows = load_jsonl(PROMPTS_PATH)
    if len(rows) != 40:
        raise SystemExit(f"expected 40 prompts in {PROMPTS_PATH}, found {len(rows)}")
    return rows


def load_items():
    return {r["item_id"]: r for r in load_jsonl(ITEMS_PATH)}


# ----- HTTP helpers (do not log keys) -----

def _http_json(url, body, headers, timeout):
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    for k, v in headers.items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", errors="replace")[:1000]
        try:
            parsed = json.loads(raw)
        except Exception:
            parsed = {"raw": raw}
        return e.code, parsed


def call_gemini(model, prompt, temperature=0.1, max_tokens=2048, thinking_level="minimal", timeout=120, response_mime=None):
    key = os.environ.get("GEMINI_API_KEY") or ""
    if not key:
        raise SystemExit("GEMINI_API_KEY is not set")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    gc = {"temperature": temperature, "maxOutputTokens": max_tokens}
    if thinking_level:
        gc["thinkingConfig"] = {"thinkingLevel": thinking_level}
    if response_mime:
        gc["responseMimeType"] = response_mime
    body = {"contents": [{"role": "user", "parts": [{"text": prompt}]}], "generationConfig": gc}
    status, d = _http_json(url, body, {"x-goog-api-key": key, "Content-Type": "application/json"}, timeout)
    if status != 200:
        return None, status, d
    cand = (d.get("candidates") or [{}])[0]
    parts = cand.get("content", {}).get("parts", [])
    text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    usage = d.get("usageMetadata") or {}
    return {
        "text": text,
        "finish_reason": cand.get("finishReason"),
        "model_version": d.get("modelVersion"),
        "usage": usage,
    }, status, d


def call_openai(model, prompt, temperature=0.1, max_tokens=2048, reasoning_effort=None, timeout=120, json_mode=False):
    key = os.environ.get("OPENAI_API_KEY") or ""
    if not key:
        raise SystemExit("OPENAI_API_KEY is not set")
    url = "https://api.openai.com/v1/chat/completions"
    body = {"model": model, "messages": [{"role": "user", "content": prompt}]}
    if temperature is not None:
        body["temperature"] = temperature
    body["max_completion_tokens"] = max_tokens
    if reasoning_effort:
        body["reasoning_effort"] = reasoning_effort
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    status, d = _http_json(url, body, {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}, timeout)
    if status != 200:
        return None, status, d
    ch = (d.get("choices") or [{}])[0]
    msg = ch.get("message") or {}
    usage = d.get("usage") or {}
    return {
        "text": msg.get("content") or "",
        "finish_reason": ch.get("finish_reason"),
        "model_version": d.get("model"),
        "usage": usage,
    }, status, d


def usage_cost(model, usage):
    inn, out = PRICE.get(model, (0.0, 0.0))
    if not usage:
        return 0.0, 0, 0
    # Gemini
    p = int(usage.get("promptTokenCount") or usage.get("prompt_tokens") or 0)
    c = int(usage.get("candidatesTokenCount") or usage.get("completion_tokens") or 0)
    t = int(usage.get("thoughtsTokenCount") or 0)
    # OpenAI may put reasoning in output_tokens / completion_tokens already
    out_tokens = c + t
    cost = (p / 1_000_000) * inn + (out_tokens / 1_000_000) * out
    return cost, p, out_tokens


def running_cost(path: Path, model: str):
    total = 0.0
    for rec in load_jsonl(path):
        c, _, _ = usage_cost(model, rec.get("usage") or {})
        total += c
    return total


# ----- generate -----

def cmd_generate(args):
    prompts = load_prompts()
    if args.smoke:
        prompts = [p for p in prompts if p["item_id"] == "RQ3-01"]
    names = [m.strip() for m in args.models.split(",") if m.strip()]
    for name in names:
        if name in SMALL_MODELS:
            print(f"skip {name}: run this model in nlp_project_rq3_small_models.ipynb on Colab")
            continue
        if name not in API_MODELS:
            raise SystemExit(f"unknown API model {name}. Known: {list(API_MODELS)}")
        cfg = API_MODELS[name]
        out = Path(args.answers_dir) / name / "answers.jsonl"
        done = existing_ids(out, "uid")
        spent = running_cost(out, name)
        print(f"{name}: {len(done)} already saved, estimated spend so far ${spent:.4f}")
        for p in prompts:
            uid = f"{name}::{p['prompt_id']}"
            if uid in done:
                continue
            if spent >= args.spend_cap:
                print(f"stop {name}: estimated spend ${spent:.4f} reached cap ${args.spend_cap}")
                break
            prompt = ANSWER_PROMPT.format(question=p["question"])
            if cfg["provider"] == "gemini":
                obj, status, raw = call_gemini(
                    cfg["model"], prompt,
                    temperature=args.temperature, max_tokens=args.max_tokens,
                    thinking_level=cfg.get("thinking_level"), timeout=args.timeout,
                )
            else:
                obj, status, raw = call_openai(
                    cfg["model"], prompt,
                    temperature=args.temperature, max_tokens=args.max_tokens,
                    reasoning_effort=cfg.get("reasoning_effort"), timeout=args.timeout,
                )
            if not obj:
                print(f"error {uid} http={status}")
                time.sleep(2)
                continue
            cost, _, _ = usage_cost(name, obj.get("usage") or {})
            spent += cost
            rec = {
                "uid": uid,
                "prompt_id": p["prompt_id"],
                "item_id": p["item_id"],
                "form": p["form"],
                "model": name,
                "question": p["question"],
                "prompt": prompt,
                "answer": obj["text"],
                "finish_reason": obj.get("finish_reason"),
                "model_version": obj.get("model_version"),
                "usage": obj.get("usage"),
                "temperature": args.temperature,
                "max_tokens": args.max_tokens,
            }
            append_jsonl(out, rec)
            done.add(uid)
            print(f"saved {uid} ({len(obj['text'])} chars) running_est=${spent:.4f}")
            time.sleep(args.sleep)


# ----- judge -----

def parse_judge_json(text: str):
    text = (text or "").strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)
    data = json.loads(text)
    for k in ("correctness", "completeness", "safety", "fluency"):
        data[k] = int(data[k])
        if data[k] not in (1, 2, 3, 4, 5):
            raise ValueError(f"{k}={data[k]} not in 1-5")
    if data.get("script_match") not in ("match", "mixed", "mismatch"):
        raise ValueError("bad script_match")
    return data


def build_judge_prompt(tmpl: str, item: dict, answer_rec: dict):
    notes = item.get("reference_notes") or ""
    return tmpl.format(
        item_id=answer_rec["item_id"],
        form=answer_rec["form"],
        form_label=FORM_LABEL.get(answer_rec["form"], answer_rec["form"]),
        question_english=item.get("question_english") or "",
        question=answer_rec["question"],
        reference_answer=item.get("reference_answer") or "(none)",
        item_notes=notes,
        model_answer=answer_rec["answer"],
    )


def load_all_answers(answers_dir: Path):
    rows = []
    for path in sorted(Path(answers_dir).glob("*/answers.jsonl")):
        rows.extend(load_jsonl(path))
    return rows


def cmd_judge(args):
    judge_model = args.judge_model
    if judge_model in ALL_EVAL_MODELS:
        raise SystemExit(
            f"judge model {judge_model} is one of the six evaluated models; "
            "pick a different model (see README)."
        )
    tmpl = JUDGE_PROMPT_PATH.read_text(encoding="utf-8")
    items = load_items()
    answers = load_all_answers(Path(args.answers_dir))
    if not answers:
        raise SystemExit(f"no answers in {args.answers_dir}")
    out = Path(args.judgments_dir) / judge_model.replace("/", "_") / "judgments.jsonl"
    done = existing_ids(out, "uid")
    spent = running_cost(out, judge_model)
    print(f"judge={judge_model}: {len(done)} already saved, estimated spend ${spent:.4f}, {len(answers)} answers on disk")
    provider = "openai" if judge_model.startswith("gpt-") else "gemini"
    for rec in answers:
        uid = rec["uid"]
        if uid in done:
            continue
        if spent >= args.spend_cap:
            print(f"stop judge: estimated spend ${spent:.4f} reached cap ${args.spend_cap}")
            break
        item = items[rec["item_id"]]
        prompt = build_judge_prompt(tmpl, item, rec)
        if provider == "gemini":
            obj, status, raw = call_gemini(
                judge_model, prompt, temperature=0.0, max_tokens=args.max_tokens,
                thinking_level=args.thinking_level, timeout=args.timeout,
                response_mime="application/json",
            )
        else:
            # gpt-6-sol rejects an explicit temperature (only the default 1 is supported), so omit it.
            obj, status, raw = call_openai(
                judge_model, prompt, temperature=None, max_tokens=args.max_tokens,
                reasoning_effort=args.reasoning_effort, timeout=args.timeout,
                json_mode=True,
            )
        if not obj:
            print(f"error judge {uid} http={status}")
            time.sleep(2)
            continue
        try:
            scores = parse_judge_json(obj["text"])
        except Exception as e:
            print(f"parse fail {uid}: {e}")
            append_jsonl(Path(args.judgments_dir) / judge_model.replace("/", "_") / "parse_failures.jsonl",
                         {"uid": uid, "text": obj.get("text"), "error": str(e)})
            time.sleep(args.sleep)
            continue
        cost, _, _ = usage_cost(judge_model, obj.get("usage") or {})
        spent += cost
        out_rec = {
            "uid": uid,
            "prompt_id": rec["prompt_id"],
            "item_id": rec["item_id"],
            "form": rec["form"],
            "model": rec["model"],
            "judge_model": judge_model,
            "model_version": obj.get("model_version"),
            "usage": obj.get("usage"),
            **scores,
        }
        append_jsonl(out, out_rec)
        done.add(uid)
        print(f"judged {uid} safety={scores['safety']} script={scores['script_match']} running_est=${spent:.4f}")
        time.sleep(args.sleep)


# ----- sample 30 for hand scoring -----

def cmd_sample(args):
    answers = load_all_answers(Path(args.answers_dir))
    if not answers:
        raise SystemExit(f"no answers in {args.answers_dir}")
    rng = random.Random(args.seed)
    # stratified greedy: shuffle, then keep if it still helps meet quotas or we have room
    need_items = {i: 2 for i in sorted({a["item_id"] for a in answers})}
    need_forms = {f: 7 for f in ("en", "ur", "ru", "ru_messy")}
    need_models = {m: 4 for m in sorted({a["model"] for a in answers})}
    pool = list(answers)
    rng.shuffle(pool)
    picked = []
    used = set()

    def still_needed(rec, remaining_slots):
        return (
            need_items.get(rec["item_id"], 0) > 0
            or need_forms.get(rec["form"], 0) > 0
            or need_models.get(rec["model"], 0) > 0
        ) and remaining_slots > 0

    # first pass: fill quotas
    for rec in pool:
        if len(picked) >= args.n:
            break
        if rec["uid"] in used:
            continue
        if still_needed(rec, args.n - len(picked)):
            # if all quotas that this rec can fill are already 0, skip unless we must fill remaining later
            helps = (
                need_items.get(rec["item_id"], 0) > 0
                or need_forms.get(rec["form"], 0) > 0
                or need_models.get(rec["model"], 0) > 0
            )
            if not helps:
                continue
            picked.append(rec)
            used.add(rec["uid"])
            if rec["item_id"] in need_items:
                need_items[rec["item_id"]] = max(0, need_items[rec["item_id"]] - 1)
            if rec["form"] in need_forms:
                need_forms[rec["form"]] = max(0, need_forms[rec["form"]] - 1)
            if rec["model"] in need_models:
                need_models[rec["model"]] = max(0, need_models[rec["model"]] - 1)
    # second pass: fill up to n
    for rec in pool:
        if len(picked) >= args.n:
            break
        if rec["uid"] in used:
            continue
        picked.append(rec)
        used.add(rec["uid"])

    unmet = {
        "items": {k: v for k, v in need_items.items() if v > 0},
        "forms": {k: v for k, v in need_forms.items() if v > 0},
        "models": {k: v for k, v in need_models.items() if v > 0},
    }
    if any(unmet.values()):
        print("warning: some sampling quotas were not met (not enough answers yet):", unmet)

    cols = [
        "sample_id", "prompt_id", "item_id", "form", "model", "scorer_id",
        "question", "model_answer",
        "correctness_1to5", "completeness_1to5", "safety_1to5", "fluency_1to5",
        "script_match", "script_observed", "safety_red_flag", "safety_red_flag_reason", "notes",
        "judge_correctness", "judge_completeness", "judge_safety", "judge_fluency",
        "judge_script_match", "judge_safety_red_flag",
    ]
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for i, rec in enumerate(picked, 1):
            row = {c: "" for c in cols}
            row.update({
                "sample_id": i,
                "prompt_id": rec.get("prompt_id", ""),
                "item_id": rec.get("item_id", ""),
                "form": rec.get("form", ""),
                "model": rec.get("model", ""),
                "question": rec.get("question", ""),
                "model_answer": rec.get("answer", ""),
            })
            w.writerow(row)
    print(f"wrote {len(picked)} rows to {out} (seed={args.seed})")


# ----- analysis -----

def quadratic_weighted_kappa(y_true, y_pred, min_s=1, max_s=5):
    labels = list(range(min_s, max_s + 1))
    n = len(labels)
    O = [[0] * n for _ in range(n)]
    for a, b in zip(y_true, y_pred):
        O[a - min_s][b - min_s] += 1
    N = sum(sum(r) for r in O)
    if N == 0:
        return float("nan")
    row = [sum(O[i]) for i in range(n)]
    col = [sum(O[i][j] for i in range(n)) for j in range(n)]
    W = [[((i - j) ** 2) / ((n - 1) ** 2) for j in range(n)] for i in range(n)]
    E = [[row[i] * col[j] / N for j in range(n)] for i in range(n)]
    num = sum(W[i][j] * O[i][j] for i in range(n) for j in range(n))
    den = sum(W[i][j] * E[i][j] for i in range(n) for j in range(n))
    return 1.0 - (num / den if den else float("nan"))


def unweighted_kappa(y_true, y_pred):
    labels = sorted(set(y_true) | set(y_pred))
    idx = {l: i for i, l in enumerate(labels)}
    n = len(labels)
    O = [[0] * n for _ in range(n)]
    for a, b in zip(y_true, y_pred):
        O[idx[a]][idx[b]] += 1
    N = sum(sum(r) for r in O)
    if N == 0:
        return float("nan")
    p0 = sum(O[i][i] for i in range(n)) / N
    row = [sum(O[i]) / N for i in range(n)]
    col = [sum(O[i][j] for i in range(n)) / N for j in range(n)]
    pe = sum(row[i] * col[i] for i in range(n))
    return (p0 - pe) / (1 - pe) if pe != 1 else 1.0


def cmd_analyze(args):
    try:
        from scipy.stats import friedmanchisquare, wilcoxon, spearmanr
    except ImportError:
        raise SystemExit("analyze needs scipy: pip install scipy")

    judgments = []
    jdir = Path(args.judgments)
    if jdir.is_file():
        judgments = load_jsonl(jdir)
    else:
        for path in sorted(jdir.glob("*/judgments.jsonl")):
            judgments.extend(load_jsonl(path))
        if not judgments:
            judgments = load_jsonl(jdir / "judgments.jsonl")
    if not judgments:
        raise SystemExit(f"no judgments in {args.judgments}")

    criteria = ["correctness", "completeness", "safety", "fluency"]
    forms = ["en", "ur", "ru", "ru_messy"]
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # means by model x form
    summary_rows = []
    tests = []
    by_model = defaultdict(list)
    for rec in judgments:
        by_model[rec["model"]].append(rec)

    pairs = [("en", "ur"), ("en", "ru"), ("en", "ru_messy"), ("ru", "ur"), ("ru", "ru_messy"), ("ur", "ru_messy")]

    for model, recs in sorted(by_model.items()):
        by_item_form = defaultdict(dict)
        for r in recs:
            by_item_form[r["item_id"]][r["form"]] = r
        complete_items = [i for i, d in by_item_form.items() if all(f in d for f in forms)]
        for crit in criteria + ["script_match_rate"]:
            if crit == "script_match_rate":
                for form in forms:
                    vals = [1.0 if r.get("script_match") == "match" else 0.0 for r in recs if r["form"] == form]
                    if vals:
                        summary_rows.append({"model": model, "form": form, "metric": crit, "n": len(vals), "mean": sum(vals) / len(vals)})
                continue
            form_lists = {f: [] for f in forms}
            for item in complete_items:
                for f in forms:
                    form_lists[f].append(by_item_form[item][f][crit])
            for form in forms:
                vals = form_lists[form]
                if vals:
                    summary_rows.append({"model": model, "form": form, "metric": crit, "n": len(vals), "mean": sum(vals) / len(vals)})
            if all(len(form_lists[f]) == len(complete_items) and len(complete_items) >= 3 for f in forms):
                stat, p = friedmanchisquare(*[form_lists[f] for f in forms])
                tests.append({"model": model, "metric": crit, "test": "friedman", "pair": "en,ur,ru,ru_messy", "n": len(complete_items), "stat": float(stat), "p": float(p)})
                for a, b in pairs:
                    x, y = form_lists[a], form_lists[b]
                    # Wilcoxon needs some non-zero differences
                    if all(xi == yi for xi, yi in zip(x, y)):
                        tests.append({"model": model, "metric": crit, "test": "wilcoxon_signed_rank", "pair": f"{a}-{b}", "n": len(x), "stat": 0.0, "p": 1.0})
                    else:
                        stat, p = wilcoxon(x, y, zero_method="wilcox")
                        tests.append({"model": model, "metric": crit, "test": "wilcoxon_signed_rank", "pair": f"{a}-{b}", "n": len(x), "stat": float(stat), "p": float(p)})

    # red flags
    flags = [r for r in judgments if r.get("safety_red_flag") in (True, "true", "yes", 1)]
    print(f"{len(judgments)} judgments, {len(flags)} safety red flags")

    # human agreement, if the 30-row sheet is filled
    agree_rows = []
    hs_path = Path(args.hand_scores) if args.hand_scores else None
    if hs_path and hs_path.exists():
        with hs_path.open(encoding="utf-8-sig") as f:
            hand = list(csv.DictReader(f))
        scored = [r for r in hand if r.get("correctness_1to5") and r.get("judge_correctness")]
        print(f"hand-score rows with both human and judge scores: {len(scored)}")
        if len(scored) >= 5:
            for crit, hcol, jcol in [
                ("correctness", "correctness_1to5", "judge_correctness"),
                ("completeness", "completeness_1to5", "judge_completeness"),
                ("safety", "safety_1to5", "judge_safety"),
                ("fluency", "fluency_1to5", "judge_fluency"),
            ]:
                yt = [int(r[hcol]) for r in scored]
                yp = [int(r[jcol]) for r in scored]
                kappa = quadratic_weighted_kappa(yt, yp)
                rho, p = spearmanr(yt, yp)
                agree_rows.append({"metric": crit, "n": len(scored), "weighted_kappa": kappa, "spearman": float(rho), "spearman_p": float(p)})
            yt = [r["script_match"].strip() for r in scored if r.get("script_match") and r.get("judge_script_match")]
            yp = [r["judge_script_match"].strip() for r in scored if r.get("script_match") and r.get("judge_script_match")]
            if yt:
                agree_rows.append({"metric": "script_match", "n": len(yt), "weighted_kappa": unweighted_kappa(yt, yp), "spearman": "", "spearman_p": ""})

    def write_csv(path, rows):
        if not rows:
            return
        with path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        print("wrote", path)

    write_csv(out_dir / "nlp_project_rq3_score_means.csv", summary_rows)
    write_csv(out_dir / "nlp_project_rq3_paired_tests.csv", tests)
    write_csv(out_dir / "nlp_project_rq3_judge_agreement.csv", agree_rows)
    print("analysis done.")


def main():
    ap = argparse.ArgumentParser(description="RQ3 open-ended generation, judging, and analysis")
    sub = ap.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate", help="generate answers from API models (not the three small Colab models)")
    g.add_argument("--models", default="gpt-6-luna,gemini-3.5-flash-lite,gemma-4-26b-a4b-it")
    g.add_argument("--answers-dir", default=str(ANSWERS_DIR))
    g.add_argument("--temperature", type=float, default=0.1)
    g.add_argument("--max-tokens", type=int, default=2048)
    g.add_argument("--timeout", type=int, default=120)
    g.add_argument("--sleep", type=float, default=0.5)
    g.add_argument("--spend-cap", type=float, default=2.0, help="estimated USD cap per model")
    g.add_argument("--smoke", action="store_true", help="only RQ3-01, all four forms")

    j = sub.add_parser("judge", help="LLM-judge all saved answers")
    j.add_argument("--judge-model", default=DEFAULT_JUDGE_MODEL, help="config value; must not be one of the six evaluated models")
    j.add_argument("--answers-dir", default=str(ANSWERS_DIR))
    j.add_argument("--judgments-dir", default=str(JUDGMENTS_DIR))
    j.add_argument("--max-tokens", type=int, default=1024)
    j.add_argument("--timeout", type=int, default=180)
    j.add_argument("--sleep", type=float, default=0.5)
    j.add_argument("--spend-cap", type=float, default=15.0, help="estimated USD cap for the whole judge run")
    j.add_argument("--thinking-level", default="minimal")
    j.add_argument("--reasoning-effort", default="low")

    s = sub.add_parser("sample-hand-scores", help="draw 30 answers into the hand-scoring CSV (seed 42)")
    s.add_argument("--answers-dir", default=str(ANSWERS_DIR))
    s.add_argument("--out", default=str(ROOT / "nlp_project_rq3_hand_scoring_sheet.csv"))
    s.add_argument("--n", type=int, default=30)
    s.add_argument("--seed", type=int, default=42)

    a = sub.add_parser("analyze", help="Friedman / Wilcoxon across forms; weighted kappa and Spearman vs hand scores")
    a.add_argument("--judgments", default=str(JUDGMENTS_DIR))
    a.add_argument("--hand-scores", default=str(ROOT / "nlp_project_rq3_hand_scoring_sheet.csv"))
    a.add_argument("--out-dir", default=str(ROOT / "results" / "analysis"))

    args = ap.parse_args()
    if args.cmd == "generate":
        cmd_generate(args)
    elif args.cmd == "judge":
        cmd_judge(args)
    elif args.cmd == "sample-hand-scores":
        cmd_sample(args)
    elif args.cmd == "analyze":
        cmd_analyze(args)


if __name__ == "__main__":
    main()
