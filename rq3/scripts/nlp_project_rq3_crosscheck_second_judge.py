#!/usr/bin/env python3
"""Second-judge cross-check: Gemini 3.1 Pro Preview judges the 30 sampled RQ3 answers (seed 42)
with the exact same blind judge prompt and rubric as GPT-6 Sol.

Gemini 3.1 Pro Preview does not accept thinking level "minimal", so it runs at "low".
Never prints API keys. Resumable: already-saved uids are skipped. Stops at --spend-cap.
"""
import argparse, csv, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import nlp_project_rq3_run as R

JUDGE = "gemini-3.1-pro-preview"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", default=str(ROOT / "analysis" / "nlp_project_rq3_sample30_seed42.csv"))
    ap.add_argument("--out", default=str(ROOT / "results" / "crosscheck_gemini31pro" / "judgments.jsonl"))
    ap.add_argument("--spend-cap", type=float, default=2.0)
    ap.add_argument("--thinking-level", default="low")
    ap.add_argument("--max-tokens", type=int, default=8192)
    args = ap.parse_args()

    sample = list(csv.DictReader(open(args.sample, encoding="utf-8-sig")))
    answers = {a["uid"]: a for a in R.load_all_answers(R.ANSWERS_DIR)}
    items = R.load_items()
    tmpl = R.JUDGE_PROMPT_PATH.read_text(encoding="utf-8")
    out = Path(args.out)
    done = R.existing_ids(out, "uid")
    spent = R.running_cost(out, JUDGE)
    print(f"{JUDGE}: {len(done)} already saved, est spend ${spent:.4f}")
    for row in sample:
        uid = f"{row['model']}::{row['prompt_id']}"
        if uid in done:
            continue
        if spent >= args.spend_cap:
            print(f"stop: est spend ${spent:.4f} reached cap ${args.spend_cap}")
            break
        rec = answers[uid]
        prompt = R.build_judge_prompt(tmpl, items[rec["item_id"]], rec)
        obj = None
        for attempt in range(4):
            obj, status, raw = R.call_gemini(JUDGE, prompt, temperature=0.0, max_tokens=args.max_tokens,
                                             thinking_level=args.thinking_level, timeout=300,
                                             response_mime="application/json")
            if obj:
                break
            print(f"error {uid} http={status} attempt={attempt+1}")
            time.sleep(5 * (attempt + 1))
        if not obj:
            continue
        cost, _, _ = R.usage_cost(JUDGE, obj.get("usage") or {})
        spent += cost
        try:
            scores = R.parse_judge_json(obj["text"])
        except Exception as e:
            print(f"parse fail {uid}: {e}")
            R.append_jsonl(out.parent / "parse_failures.jsonl", {"uid": uid, "text": obj.get("text"), "error": str(e), "usage": obj.get("usage")})
            continue
        R.append_jsonl(out, {
            "sample_id": int(row["sample_id"]), "uid": uid, "prompt_id": rec["prompt_id"], "item_id": rec["item_id"],
            "form": rec["form"], "model": rec["model"], "judge_model": JUDGE, "model_version": obj.get("model_version"),
            "thinking_level": args.thinking_level, "temperature": 0.0, "finish_reason": obj.get("finish_reason"),
            "usage": obj.get("usage"), **scores,
        })
        done.add(uid)
        print(f"judged {row['sample_id']} {uid} safety={scores['safety']} script={scores['script_match']} running_est=${spent:.4f}")
        time.sleep(0.5)

if __name__ == "__main__":
    main()
