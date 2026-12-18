#!/usr/bin/env python3
"""RQ2 step 2c: third, targeted pass. The glossary pass often returned the English word itself or its Urdu-script transliteration (cancer ->
'کینسر', surgery -> 'سرجری') and called that 'common'. Those are loanwords, not Urdu equivalents. For terms whose proposal is only a transliteration
and whose level was common/understood, ask whether a NATIVE (Urdu/Arabic/Persian-origin) term exists. Raw output: raw/gemini_glossary_native_pass_raw.jsonl."""
import csv, json, os, re, sys, time, hashlib, datetime as dt
import requests
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.environ.get('NLP_PKG', '/workspace/nlp_project_followup/package/nlp_project_replication_package')
RAW = f'{HERE}/raw/gemini_glossary_native_pass_raw.jsonl'
MODEL, PRICE_IN, PRICE_OUT, BATCH = 'gemini-3.5-flash', 1.50, 9.00, 40
SYS = """Each English medical term below is used in Urdu as a loanword: the Urdu-script transliteration is shown. Decide whether there is ALSO a native Urdu term
(of Urdu, Arabic or Persian origin, NOT a transliteration of the English word) with exactly the same meaning that Pakistani speakers use or readily understand.
Examples: cancer -> سرطان (sartan), surgery -> جراحی (jarrahi), kidney -> گردہ (gurda), blood pressure -> خون کا دباؤ (khoon ka dabao), oxygen -> none (aakseejan is the usual word).
Give it in Urdu script (ur) and plain Roman Urdu (ru), and a level: common (everyday), understood (standard but more formal), or none (no native term, or only an obscure/bookish/invented one,
or a broader/different concept). Never give a transliteration of the English word as the answer; use level none instead. Return JSON only."""
SCHEMA = {"type": "OBJECT", "properties": {"terms": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
    "en": {"type": "STRING"}, "ur": {"type": "STRING"}, "ru": {"type": "STRING"}, "level": {"type": "STRING", "enum": ["common", "understood", "none"]}},
    "required": ["en", "ur", "ru", "level"]}}}, "required": ["terms"]}
AR = r'\u0600-\u06FF'
cost_of = lambda u: ((u or {}).get('promptTokenCount', 0) * PRICE_IN + ((u or {}).get('candidatesTokenCount', 0) + (u or {}).get('thoughtsTokenCount', 0)) * PRICE_OUT) / 1e6


def main():
    first = {r['english_term']: r for r in csv.DictReader(open(f'{HERE}/raw/glossary_pass1_snapshot.csv', encoding='utf-8-sig'))}
    p2 = {}
    for l in open(f'{HERE}/raw/gemini_glossary_pass_raw.jsonl', encoding='utf-8'):
        r = json.loads(l)
        for t in (r['parsed'] or {}).get('terms', []): p2[re.sub(r'\s+', ' ', t['en'].strip().lower())] = t
    todo = [(en, t) for en, t in p2.items() if en in first and t['level'] in ('common', 'understood') and t['ru'].strip().lower() == en]
    done, spent = set(), 0.0
    if os.path.exists(RAW):
        for l in open(RAW, encoding='utf-8'):
            r = json.loads(l); spent += cost_of(r.get('usage'))
            if r.get('ok'): done |= set(r['terms_requested'])
    todo = [x for x in todo if x[0] not in done]
    print(len(todo), 'loanword terms to ask; spent', spent, flush=True)
    for k in range(0, len(todo), BATCH):
        chunk = todo[k:k + BATCH]
        prompt = SYS + '\n\nTerms:\n' + '\n'.join(f'{i}. {en}  (loanword: {t["ur"]})' for i, (en, t) in enumerate(chunk))
        body = {'contents': [{'role': 'user', 'parts': [{'text': prompt}]}], 'generationConfig': {'temperature': 0.1, 'maxOutputTokens': 8192,
                'responseMimeType': 'application/json', 'responseSchema': SCHEMA, 'thinkingConfig': {'thinkingLevel': 'low'}}}
        for attempt in range(6):
            r = requests.post(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent', json=body, timeout=180,
                              headers={'x-goog-api-key': os.environ['GEMINI_API_KEY'], 'Content-Type': 'application/json'})
            if r.status_code == 200: break
            if r.status_code in (400, 401, 403, 404): print('non-retryable', r.status_code); sys.exit(1)
            time.sleep(min(5 * 2 ** attempt, 60))
        d = r.json(); cand = d['candidates'][0]
        text = ''.join(p.get('text', '') for p in cand['content']['parts'] if not p.get('thought'))
        try: parsed, ok = json.loads(text), True
        except Exception: parsed, ok = None, False
        rec = dict(ts=dt.datetime.now(dt.timezone.utc).isoformat(), model=MODEL, model_version=d.get('modelVersion'), terms_requested=[en for en, _ in chunk],
                   prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(), prompt=prompt, finish_reason=cand.get('finishReason'), text=text, parsed=parsed, ok=ok, usage=d.get('usageMetadata'))
        open(RAW, 'a', encoding='utf-8').write(json.dumps(rec, ensure_ascii=False) + '\n')
        spent += cost_of(rec['usage']); print(f'batch {k // BATCH + 1} ok={ok} spent ${spent:.3f}', flush=True)
        if spent > 0.3: print('!! cost guard'); break


if __name__ == '__main__':
    main()
