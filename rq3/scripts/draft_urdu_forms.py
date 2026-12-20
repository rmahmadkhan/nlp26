#!/usr/bin/env python3
"""Draft Urdu-script, Roman Urdu, and messy Roman Urdu forms with Gemini 3.5 Flash.

Does not print API keys. Writes usage totals to logs/ without secret values.
Stay well under a $2 cap.
"""
from __future__ import annotations

import json, os, sys, time, urllib.request, urllib.error
from pathlib import Path

ROOT = Path("/workspace/nlp_project_followup/rq3_open_ended")
ITEMS = ROOT / "data/nlp_project_rq3_selected_items.jsonl"
OUT = ROOT / "data/nlp_project_rq3_gemini_drafts.jsonl"
LOG = ROOT / "logs/nlp_project_rq3_gemini_translation_usage.json"
MODEL = "gemini-3.5-flash"
# Standard Google AI Studio list price as of late 2026 (input / output per 1M tokens).
PRICE_IN = 1.50
PRICE_OUT = 9.00
SPEND_CAP = 2.00
TEMPERATURE = 0.3
MAX_OUTPUT = 2048

PROMPT = """You are helping a research team write equivalent forms of consumer health questions for a Pakistani audience.

Given ONE English question, write three equivalent questions:

1. urdu_script: Natural Pakistani Urdu in Arabic/Nastaliq script (not Devanagari, not Hindi). Keep the meaning identical. Do not add or drop facts, doses, drug names, or conditions. Keep recognizable drug names (Tylenol, metformin, warfarin, Toradol, amoxicillin, penicillin, hepatitis B, dengue). You may also write a common Urdu form of a condition (for example دل کا دورہ, شوگر, بخار) next to or instead of a calque, as a native speaker would. Formal enough to be clear, not poetic or archaic.

2. roman_urdu: The same meaning in consistent, readable Pakistani Roman Urdu (Latin letters). Use stable spellings (for example yeh, hai, ki, ke, mein, ka, kya, agar, ho, lena). Do not make this messy. Drug names stay in Latin letters.

3. messy_roman_urdu: How people actually type in Pakistani WhatsApp or SMS chats. It must stay the SAME question (same drug, same situation, same meaning) but look hurried and informal. It MUST use at least three of these five traits, and you must list exactly which ones you used in messy_traits:
   - inconsistent_spellings: the same word or similar function words spelled more than one way, or a clearly sloppy spelling
   - dropped_vowels: words like kya->kya/kia is fine, but also forms like "ky", "h", "hn", "kha li", "acha", shortened vowels
   - sms_abbreviations: plz, btao, kia, kya, ap, ur, msg, u, r, n (for and), w/ , etc.
   - run_on_text: little or no punctuation, clauses stuck together
   - casual_english_words: mixed-in English chat words (plz, tablet, fever, sugar, allergy, medicine, safe, baby) as people actually do

Rules:
- Do not invent a different question.
- Do not mention this prompt, the study, or any project name.
- Do not add medical advice; only rewrite the question.
- Return ONLY compact JSON with keys: urdu_script, roman_urdu, messy_roman_urdu, messy_traits (array of the trait ids used), notes (short, if anything was awkward).

English question:
{question}
"""


def load_items():
    items = []
    for line in ITEMS.read_text(encoding="utf-8").splitlines():
        if line.strip():
            items.append(json.loads(line))
    return items


def call_gemini(api_key: str, prompt: str):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
    body = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": TEMPERATURE,
            "maxOutputTokens": MAX_OUTPUT,
            "responseMimeType": "application/json",
        },
    }
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("x-goog-api-key", api_key)
    req.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(req, timeout=90) as resp:
            raw = resp.read().decode("utf-8")
            status = resp.status
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")[:800]
        # Do not include headers that might have keys
        return None, e.code, {"http_error": True, "status": e.code, "body_excerpt": err_body}
    d = json.loads(raw)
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


def estimate(usage_list):
    inn = sum(int(u.get("promptTokenCount") or 0) for u in usage_list)
    # include thinking/output
    out = 0
    for u in usage_list:
        out += int(u.get("candidatesTokenCount") or 0)
        out += int(u.get("thoughtsTokenCount") or 0)
        # some APIs put total - prompt
    cost = (inn / 1_000_000) * PRICE_IN + (out / 1_000_000) * PRICE_OUT
    return inn, out, cost


def parse_json_text(text: str):
    text = text.strip()
    if text.startswith("```"):
        text = text.strip("`")
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()
    return json.loads(text)


def main():
    key = os.environ.get("GEMINI_API_KEY") or ""
    if not key:
        print("GEMINI_API_KEY is not set", file=sys.stderr)
        sys.exit(2)
    items = load_items()
    existing = {}
    if OUT.exists():
        for line in OUT.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rec = json.loads(line)
                existing[rec["item_id"]] = rec

    usage_list = []
    if LOG.exists():
        try:
            prev = json.loads(LOG.read_text(encoding="utf-8"))
            usage_list.extend(prev.get("calls", []))
        except Exception:
            pass

    rows = list(existing.values())
    for it in items:
        if it["item_id"] in existing:
            print(f"skip {it['item_id']} (already drafted)")
            continue
        inn, out, cost = estimate(usage_list)
        if cost >= SPEND_CAP:
            print(f"stop: estimated spend {cost:.4f} >= cap {SPEND_CAP}", file=sys.stderr)
            break
        prompt = PROMPT.format(question=it["question_english"])
        print(f"calling {MODEL} for {it['item_id']} ...")
        out_obj, status, raw = call_gemini(key, prompt)
        if not out_obj:
            print(f"error {it['item_id']} status={status}")
            # keep going? stop on error to avoid loops
            raise SystemExit(f"Gemini call failed for {it['item_id']} status={status}")
        usage = out_obj.get("usage") or {}
        usage_list.append(usage)
        inn, out_tok, cost = estimate(usage_list)
        print(f"  finish={out_obj.get('finish_reason')} model_version={out_obj.get('model_version')} running_est=${cost:.4f}")
        try:
            draft = parse_json_text(out_obj["text"])
        except Exception as e:
            (ROOT / "logs" / f"{it['item_id']}_raw.txt").write_text(out_obj["text"], encoding="utf-8")
            raise SystemExit(f"JSON parse failed for {it['item_id']}: {e}")
        rec = {
            "item_id": it["item_id"],
            "question_english": it["question_english"],
            "model": MODEL,
            "model_version": out_obj.get("model_version"),
            "urdu_script": draft.get("urdu_script", "").strip(),
            "roman_urdu": draft.get("roman_urdu", "").strip(),
            "messy_roman_urdu": draft.get("messy_roman_urdu", "").strip(),
            "messy_traits": draft.get("messy_traits") or [],
            "model_notes": draft.get("notes", ""),
        }
        rows.append(rec)
        # rewrite full file in item order later
        existing[it["item_id"]] = rec
        # persist incrementally
        with OUT.open("w", encoding="utf-8") as f:
            for it2 in items:
                if it2["item_id"] in existing:
                    f.write(json.dumps(existing[it2["item_id"]], ensure_ascii=False) + "\n")
        LOG.write_text(json.dumps({
            "model": MODEL,
            "price_in_per_m": PRICE_IN,
            "price_out_per_m": PRICE_OUT,
            "prompt_tokens": inn,
            "output_plus_thinking_tokens": out_tok,
            "estimated_usd": round(cost, 6),
            "calls": usage_list,
        }, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(1.0)

    inn, out_tok, cost = estimate(usage_list)
    print(f"done. estimated spend ${cost:.4f} ({inn} in + {out_tok} out/thinking tokens)")


if __name__ == "__main__":
    main()
