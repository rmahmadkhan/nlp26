#!/usr/bin/env python3
"""RQ2 step 2: ask Gemini 3.5 Flash (NOT Flash-Lite, which is an evaluated model) to find the English medical terms in each
selected Roman Urdu / Urdu-script question and propose Urdu replacements. Structured JSON output, low temperature,
batches of BATCH items per call. Every raw API response is appended to raw/gemini_raw.jsonl (resumable, never overwritten).
The API key is read from the GEMINI_API_KEY environment variable and is never printed or stored.

  python scripts/nlp_project_rq2_draft_terms.py --limit-batches 1     # smoke test
  python scripts/nlp_project_rq2_draft_terms.py                       # all
"""
import argparse, csv, json, os, sys, time, hashlib, datetime as dt
import requests

PKG = os.environ.get('NLP_PKG', '/workspace/nlp_project_followup/package/nlp_project_replication_package')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(HERE, 'raw', 'gemini_raw.jsonl')
MODEL = 'gemini-3.5-flash'
PRICE_IN, PRICE_OUT = 1.50, 9.00           # USD per 1M tokens (paid tier; output includes thinking)
BATCH = 4

SYSTEM = """You help build a study of code-mixing in Urdu medical questions. You get medical multiple-choice question STEMS (not the options),
each with its English original (reference only) and the same question written in {script_name}. Many {script_name} questions keep
English medical terms{ur_note}.

For every item list the English medical terms that appear in the {script_name} question. An English medical term is a word or fixed phrase
of English origin that names a disease, symptom, sign, anatomy, drug or drug class, test, procedure, treatment, clinical role or setting,
or a biomedical concept (e.g. blood pressure, insulin, X-ray, outpatient, hormone). Do NOT list: ordinary {script_name} words, general
English words that are not medical (e.g. 'case', 'following'), numbers, units (mg, mm Hg), proper names, and trial or study acronyms
(e.g. TONE). Do list medical abbreviations (e.g. CSF, ECG, MRI).

For each term give:
- en: lowercase singular English term (dictionary form), e.g. 'blood pressure'.
- ur: a replacement in Urdu script in dictionary form. ru: the same replacement in Roman Urdu, spelled in the plain style used in Pakistan
  (e.g. 'khoon ka dabao').
- f (forms): the exact substrings of the {script_name} question that express this term, copied character for character (plural or case-marked
  forms and each different spelling that occurs). Do not include neighbouring particles.
- n (no_urdu): true if there is NO common Urdu term that an ordinary Pakistani speaker or doctor would use and understand; in that case
  leave ur and ru as empty strings. Use Urdu, Arabic or Persian words that are in everyday or standard clinical use (e.g. dil, gurda, bukhar,
  khoon, haddi, dawa, sar dard). The replacement must mean exactly the same thing at the same level of detail: never swap a specific term for a
  broader or lay term (do not turn 'acute myeloid leukemia' into 'blood cancer'), and never invent literal coinages or bookish words. If the
  English term (or its transliteration) is what doctors in Pakistan usually say (drug names, specialised test, procedure or disease
  names, eponyms, abbreviations), set n true. Body parts, common symptoms, everyday disease names (cancer, diabetes, fever, kidney failure) and
  general medical concepts usually do have an Urdu term, so propose it. When unsure that the Urdu term means exactly the same (a common cold is not influenza), set n true.

If an item has no English medical term return an empty list for it. Return JSON only."""

SCHEMA = {"type": "OBJECT", "properties": {"items": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
    "i": {"type": "INTEGER"},
    "terms": {"type": "ARRAY", "items": {"type": "OBJECT", "properties": {
        "en": {"type": "STRING"}, "ur": {"type": "STRING"}, "ru": {"type": "STRING"},
        "f": {"type": "ARRAY", "items": {"type": "STRING"}}, "n": {"type": "BOOLEAN"}},
        "required": ["en", "ur", "ru", "f", "n"]}}},
    "required": ["i", "terms"]}}}, "required": ["items"]}


def load_selection():
    sel = list(csv.DictReader(open(os.path.join(HERE, 'rq2_selected_items.csv'), encoding='utf-8')))
    by = {j['uid']: j for j in map(json.loads, open(f'{PKG}/share/nlp_project_sample366.jsonl'))}
    return sel, by


def build_jobs(sel, by):
    jobs = []
    for script in ('ru', 'ur'):
        rows = [r for r in sel if script == 'ru' or r['sides'] == 'RU+UR']
        for k in range(0, len(rows), BATCH):
            chunk = rows[k:k + BATCH]
            jobs.append(dict(script=script, uids=[r['uid'] for r in chunk]))
    return jobs


def make_prompt(job, by):
    script = job['script']
    name = 'Roman Urdu' if script == 'ru' else 'Urdu script'
    note = ' in Latin letters' if script == 'ru' else ', either in Latin letters or transliterated into Urdu script'
    parts = []
    for i, uid in enumerate(job['uids']):
        it = by[uid]
        parts.append(f"### item {i}\nEnglish original (reference): {it['question_en']}\n{name} question: {it['question_' + script]}")
    return SYSTEM.format(script_name=name, ur_note=note) + '\n\n' + '\n\n'.join(parts)


def call(prompt, temperature=0.1, thinking='minimal', max_tokens=8192):
    body = {'contents': [{'role': 'user', 'parts': [{'text': prompt}]}],
            'generationConfig': {'temperature': temperature, 'maxOutputTokens': max_tokens,
                                 'responseMimeType': 'application/json', 'responseSchema': SCHEMA,
                                 'thinkingConfig': {'thinkingLevel': thinking}}}
    r = requests.post(f'https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent', json=body, timeout=180,
                      headers={'x-goog-api-key': os.environ['GEMINI_API_KEY'], 'Content-Type': 'application/json'})
    return r.status_code, r.json() if r.headers.get('content-type', '').startswith('application/json') else {'raw': r.text[:300]}


def cost_of(u):
    u = u or {}
    return (u.get('promptTokenCount', 0) * PRICE_IN + (u.get('candidatesTokenCount', 0) + u.get('thoughtsTokenCount', 0)) * PRICE_OUT) / 1e6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit-batches', type=int, default=None)
    ap.add_argument('--max-cost-usd', type=float, default=1.20)
    ap.add_argument('--thinking', default='low')
    args = ap.parse_args()
    sel, by = load_selection()
    jobs = build_jobs(sel, by)
    os.makedirs(os.path.dirname(RAW), exist_ok=True)
    done, spent = set(), 0.0
    if os.path.exists(RAW):
        for l in open(RAW, encoding='utf-8'):
            r = json.loads(l)
            if r.get('ok'):
                done.add((r['script'], tuple(r['uids'])))
            spent += cost_of(r.get('usage'))
    print(f'{len(jobs)} batches, {len(done)} done, spent so far ${spent:.3f}', flush=True)
    n = 0
    for job in jobs:
        key = (job['script'], tuple(job['uids']))
        if key in done:
            continue
        if args.limit_batches is not None and n >= args.limit_batches:
            break
        if spent >= args.max_cost_usd:
            print('!! cost cap reached', flush=True); break
        prompt = make_prompt(job, by)
        for attempt in range(6):
            code, d = call(prompt, thinking=args.thinking)
            if code == 200:
                break
            if code in (400, 401, 403, 404):
                print('non-retryable HTTP', code, json.dumps(d)[:300]); sys.exit(1)
            time.sleep(min(5 * 2 ** attempt, 60))
        else:
            print('!! batch failed after retries', job['script'], job['uids'][:1]); continue
        cand = (d.get('candidates') or [{}])[0]
        text = ''.join(p.get('text', '') for p in cand.get('content', {}).get('parts', []) if not p.get('thought'))
        usage = d.get('usageMetadata')
        ok = False
        try:
            parsed = json.loads(text); ok = isinstance(parsed.get('items'), list)
        except Exception:
            parsed = None
        rec = dict(ts=dt.datetime.now(dt.timezone.utc).isoformat(), model=MODEL, model_version=d.get('modelVersion'), script=job['script'],
                   uids=job['uids'], prompt_sha256=hashlib.sha256(prompt.encode()).hexdigest(), prompt=prompt, temperature=0.1,
                   thinking_level=args.thinking, finish_reason=cand.get('finishReason'), text=text, parsed=parsed, ok=ok, usage=usage)
        with open(RAW, 'a', encoding='utf-8') as f:
            f.write(json.dumps(rec, ensure_ascii=False) + '\n')
        spent += cost_of(usage); n += 1
        print(f'{n} {job["script"]} {job["uids"][0][:24]} ok={ok} fin={cand.get("finishReason")} cost so far ${spent:.3f}', flush=True)
    print(f'done; spent ${spent:.3f}')


if __name__ == '__main__':
    main()
