#!/usr/bin/env python3
"""RQ2 step 2b: second, glossary-level pass. The first (per-question) pass was very conservative: it kept English for ~77% of the
distinct terms, including 'blood pressure'. Here Gemini 3.5 Flash is asked once per TERM (not per question) for the most natural Urdu
rendering and a level: common / understood / rare. The build script replaces a term in the drafts only for common or understood; the
rest stay English and are recorded. Raw output: raw/gemini_glossary_pass_raw.jsonl (appended, resumable). Key from env GEMINI_API_KEY (never printed).
"""
import csv, json, os, sys, time, hashlib, datetime as dt
import requests
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.environ.get('NLP_PKG', '/workspace/nlp_project_followup/package/nlp_project_replication_package')
RAW = f'{HERE}/raw/gemini_glossary_pass_raw.jsonl'
MODEL, PRICE_IN, PRICE_OUT, BATCH = 'gemini-3.5-flash', 1.50, 9.00, 40
SYS = """You are helping build a study of English medical terms inside Urdu medical questions. For each English medical term below, give the most
natural Urdu rendering used in Pakistan, in Urdu script (ur) and in plain Roman Urdu (ru, e.g. 'khoon ka dabao'), and a level:
- common: ordinary Urdu speakers or doctors would say this and be understood (e.g. blood pressure -> khoon ka dabao, surgery -> jarrahi, kidney -> gurda, fever -> bukhar).
- understood: a standard Urdu term used in textbooks, news or formal speech that educated speakers understand, but less used in everyday talk.
- rare: only an obscure, bookish or invented coinage exists, or the English word/transliteration is what people normally use (typical for drug names, specialised tests, rare diseases, abbreviations, eponyms).
The rendering must mean exactly the same thing at the same level of detail (do not give a broader or different condition). The ur string must be Urdu script only, the ru string Latin letters only.
For level 'rare' still give your best attempt. Use the example sentence only to fix the sense of the term. Return JSON only."""
SCHEMA = {"type": "OBJECT", "properties": {"terms": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
    "en": {"type": "STRING"}, "ur": {"type": "STRING"}, "ru": {"type": "STRING"}, "level": {"type": "STRING", "enum": ["common", "understood", "rare"]}},
    "required": ["en", "ur", "ru", "level"]}}}, "required": ["terms"]}


def cost_of(u):
    u = u or {}
    return (u.get('promptTokenCount', 0) * PRICE_IN + (u.get('candidatesTokenCount', 0) + u.get('thoughtsTokenCount', 0)) * PRICE_OUT) / 1e6


def main():
    gl = list(csv.DictReader(open(f'{HERE}/raw/glossary_pass1_snapshot.csv', encoding='utf-8-sig')))
    todo = [g for g in gl if g['no_common_urdu_term'] == 'yes']
    by = {j['uid']: j for j in map(json.loads, open(f'{PKG}/share/nlp_project_sample366.jsonl', encoding='utf-8'))}
    done, spent = set(), 0.0
    if os.path.exists(RAW):
        for l in open(RAW, encoding='utf-8'):
            r = json.loads(l); spent += cost_of(r.get('usage'))
            if r.get('ok'): done |= {t for t in r['terms_requested']}
    todo = [g for g in todo if g['english_term'] not in done]
    print(len(todo), 'terms to ask;', f'spent so far ${spent:.3f}', flush=True)
    for k in range(0, len(todo), BATCH):
        chunk = todo[k:k + BATCH]
        lines = [f"{i}. {g['english_term']}   (example: {by[g['example_item']]['question_en'][:160]})" for i, g in enumerate(chunk)]
        prompt = SYS + '\n\nTerms:\n' + '\n'.join(lines)
        body = {'contents': [{'role': 'user', 'parts': [{'text': prompt}]}], 'generationConfig': {
            'temperature': 0.1, 'maxOutputTokens': 8192, 'responseMimeType': 'application/json', 'responseSchema': SCHEMA, 'thinkingConfig': {'thinkingLevel': 'low'}}}
        for attempt in range(6):
            r = requests.post(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent', json=body, timeout=180,
                              headers={'x-goog-api-key': os.environ['GEMINI_API_KEY'], 'Content-Type': 'application/json'})
            if r.status_code == 200: break
            if r.status_code in (400, 401, 403, 404): print('non-retryable', r.status_code); sys.exit(1)
            time.sleep(min(5 * 2 ** attempt, 60))
        d = r.json(); cand = d['candidates'][0]
        text = ''.join(p.get('text', '') for p in cand['content']['parts'] if not p.get('thought'))
        try: parsed = json.loads(text); ok = True
        except Exception: parsed, ok = None, False
        rec = dict(ts=dt.datetime.now(dt.timezone.utc).isoformat(), model=MODEL, model_version=d.get('modelVersion'), terms_requested=[g['english_term'] for g in chunk],
                   prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(), prompt=prompt, finish_reason=cand.get('finishReason'), text=text, parsed=parsed, ok=ok, usage=d.get('usageMetadata'))
        open(RAW, 'a', encoding='utf-8').write(json.dumps(rec, ensure_ascii=False) + '\n')
        spent += cost_of(rec['usage']); print(f'batch {k // BATCH + 1} ok={ok} spent ${spent:.3f}', flush=True)
        if spent > 0.5: print('!! cost guard'); break


if __name__ == '__main__':
    main()
