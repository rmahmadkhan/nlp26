#!/usr/bin/env python3
"""RQ2 cross-model check (14 Dec 2026): an OpenAI model (different family from the Gemini proposer) checks every glossary term.
Appends raw responses to raw/nlp_project_rq2_crosscheck_glossary_raw.jsonl (never overwrites; resumes by skipping finished batches).
  python scripts/nlp_project_rq2_crosscheck_glossary.py [--batch 25] [--max-cost 0.30]
"""
import argparse, csv, json, os, sys, time, datetime as dt, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = 'gpt-6.1-terra'; PRICE_IN, PRICE_OUT = 1.00, 5.00   # USD per 1M tokens, standard, list price Dec 2026
RAW = f'{HERE}/raw/nlp_project_rq2_crosscheck_glossary_raw.jsonl'

SYSTEM = """You are an expert bilingual medical linguist (English, Urdu script, Roman Urdu) checking a glossary for a research study.
The study asks whether LLMs answer Urdu / Roman Urdu medical MCQs differently when the English medical terms inside them are replaced by Urdu equivalents.
For each English medical term a first model either (a) proposed an Urdu-script and a Roman-Urdu replacement, or (b) kept the term in English ("no common Urdu term").

For each term decide whether the first model's decision is right:
- For a REPLACED term: the replacement is acceptable only if it is a correct, commonly understood Urdu equivalent with the SAME medical meaning, and it is really Urdu (not just the English word transliterated into Urdu script, e.g. کینسر for cancer, ایکس رے for X-ray). Problems: wrong meaning (e.g. influenza -> زکام, which is the common cold; hemoptysis -> خون کی الٹی, which is vomiting blood), a replacement that is still English, an unnatural or bookish term that ordinary Urdu speakers would not understand, or a Roman-Urdu form that does not match the Urdu script.
- For a KEPT term: keeping English is right if there is no correct, commonly understood Urdu equivalent. It is wrong if a correct, commonly understood Urdu equivalent exists.
Use the example questions to see how the term is used.

Return for every term:
- verdict: "agree" if the first model's decision (and its replacement, if any) is acceptable, else "disagree".
- suggested_action: "keep_proposal" (agree with a replacement), "keep_english" (the term should stay in English), or "use_replacement" (use the suggested replacement).
- suggested_ur, suggested_ru: the better Urdu-script and Roman-Urdu replacement (empty if keep_english).
- confidence: "high", "medium" or "low".
- reason: one short English sentence."""

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["terms"], "properties": {"terms": {"type": "array", "items": {
  "type": "object", "additionalProperties": False,
  "required": ["english_term", "verdict", "suggested_action", "suggested_ur", "suggested_ru", "confidence", "reason"],
  "properties": {"english_term": {"type": "string"}, "verdict": {"type": "string", "enum": ["agree", "disagree"]},
    "suggested_action": {"type": "string", "enum": ["keep_proposal", "keep_english", "use_replacement"]},
    "suggested_ur": {"type": "string"}, "suggested_ru": {"type": "string"},
    "confidence": {"type": "string", "enum": ["high", "medium", "low"]}, "reason": {"type": "string"}}}}}}


def call(payload, tries=4):
    body = json.dumps(payload).encode()
    err = None
    for k in range(tries):
        try:
            req = urllib.request.Request('https://api.openai.com/v1/chat/completions', data=body,
                                         headers={'Authorization': 'Bearer ' + os.environ['OPENAI_API_KEY'], 'Content-Type': 'application/json'})
            return json.load(urllib.request.urlopen(req, timeout=300)), None
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors='replace')[:500]
            if e.code in (400, 401, 403, 404): return None, f'HTTP {e.code}: {msg}'
            err = f'HTTP {e.code}: {msg}'
        except Exception as e:
            err = f'{type(e).__name__}: {e}'
        time.sleep(5 * (k + 1))
    return None, err


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--batch', type=int, default=25); ap.add_argument('--max-cost', type=float, default=0.30)
    ap.add_argument('--effort', default='low'); ap.add_argument('--limit', type=int, default=0); a = ap.parse_args()
    gl = list(csv.DictReader(open(f'{HERE}/nlp_project_rq2_glossary_review.csv', encoding='utf-8-sig')))
    ctx = json.load(open(f'{HERE}/v2_work/term_contexts.json', encoding='utf-8'))
    items = []
    for g in gl:
        c = ctx.get(g['english_term'], {'ru': [], 'ur': []})
        ex = {}
        if c['ru']: ex['roman_urdu_question'] = c['ru'][0]['q'].strip(); ex['term_form_in_roman_urdu'] = c['ru'][0]['forms']
        if c['ur']: ex['urdu_question'] = c['ur'][0]['q'].strip(); ex['term_form_in_urdu'] = c['ur'][0]['forms']
        if c['ru'] or c['ur']: ex['english_question'] = (c['ru'] or c['ur'])[0]['en'].strip()
        d = {'english_term': g['english_term'], 'decision': 'KEPT in English' if g['no_common_urdu_term'] == 'yes' else 'REPLACED',
             'proposed_urdu_script': g['ur_script'], 'proposed_roman_urdu': g['roman_urdu'], 'examples': ex}
        if g['no_common_urdu_term'] == 'yes' and g['reference_attempt_if_rare']: d['first_model_rejected_attempt'] = g['reference_attempt_if_rare']
        items.append(d)
    batches = [items[i:i + a.batch] for i in range(0, len(items), a.batch)]
    done, spent = set(), 0.0
    if os.path.exists(RAW):
        for l in open(RAW, encoding='utf-8'):
            r = json.loads(l); spent += r.get('cost_usd', 0)
            if r.get('ok'): done.add(r['batch'])
    todo = [i for i in range(len(batches)) if i not in done]
    if a.limit: todo = todo[:a.limit]
    print(f'batches {len(batches)}, done {len(done)}, todo {len(todo)}, spent so far ${spent:.4f}')

    def run(i):
        payload = {'model': MODEL, 'reasoning_effort': a.effort, 'messages': [{'role': 'system', 'content': SYSTEM},
                   {'role': 'user', 'content': 'Check these terms and return one entry per term, same english_term spelling:\n' + json.dumps(batches[i], ensure_ascii=False)}],
                   'response_format': {'type': 'json_schema', 'json_schema': {'name': 'glossary_check', 'strict': True, 'schema': SCHEMA}}}
        t0 = time.time(); resp, err = call(payload)
        rec = {'batch': i, 'terms': [x['english_term'] for x in batches[i]], 'model': MODEL, 'reasoning_effort': a.effort,
               'time': dt.datetime.now().isoformat(timespec='seconds'), 'request_user': payload['messages'][1]['content'], 'seconds': round(time.time() - t0, 1)}
        if resp is None:
            rec.update(ok=False, error=err, cost_usd=0); return rec
        u = resp.get('usage', {}); cost = u.get('prompt_tokens', 0) * PRICE_IN / 1e6 + u.get('completion_tokens', 0) * PRICE_OUT / 1e6
        txt = resp['choices'][0]['message'].get('content') or ''
        rec.update(usage=u, cost_usd=cost, response_model=resp.get('model'), raw_text=txt, finish=resp['choices'][0].get('finish_reason'))
        try:
            rec['parsed'] = json.loads(txt); rec['ok'] = True
        except Exception as e:
            rec.update(ok=False, error=f'parse {e}')
        return rec

    with ThreadPoolExecutor(6) as ex:
        for rec in ex.map(run, todo):
            with open(RAW, 'a', encoding='utf-8') as f: f.write(json.dumps(rec, ensure_ascii=False) + '\n')
            spent += rec.get('cost_usd', 0)
            print(f"batch {rec['batch']} ok={rec['ok']} ${rec.get('cost_usd',0):.4f} total ${spent:.4f} {rec.get('error','')}", flush=True)
            if spent > a.max_cost: print('cost cap reached, stopping'); break

if __name__ == '__main__':
    main()
