#!/usr/bin/env python3
"""RQ2 final automated check (19 Dec 2026), replaces the human review (decision by Ahmad, 19 Dec 2026).
Sends ALL changed rows of nlp_project_rq2_items_v2.csv (original, edited draft, English reference) to gpt-6.2-sol (OpenAI,
a different family from the Gemini 3.5 Flash proposer; stronger than the gpt-6.1-terra used for the earlier cross-checks).
For each row it asks: meaning preserved? medically equivalent terms? grammatical (ka/ki/ke, agreement)? corrected version if not.
Appends raw responses to raw/nlp_project_rq2_finalcheck_raw.jsonl (never overwrites; resumes).
  python scripts/nlp_project_rq2_finalcheck.py [--batch 12] [--max-cost 0.9] [--limit N]
"""
import argparse, csv, json, os, time, datetime as dt, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = 'gpt-6.2-sol'; PRICE_IN, PRICE_OUT = 2.00, 10.00
RAW = f'{HERE}/raw/nlp_project_rq2_finalcheck_raw.jsonl'

SYSTEM = """You are an expert reviewer of Urdu and Roman Urdu medical exam questions.
Context: existing Roman Urdu (RU) and Urdu-script (UR) multiple-choice questions from a benchmark were edited to reduce code-mixing:
English medical terms in the question STEM were replaced by Urdu equivalents (options were not changed). Nothing else should change.
Your job: check each edited question against its original and the English reference.
For each entry judge the EDITED question:
1. meaning_preserved: is the meaning of the original question fully preserved (same question being asked, same details, no added or lost information, no hint about the answer)?
2. medically_equivalent: are the Urdu replacements medically equivalent to the English terms they replace (e.g. influenza is NOT the common cold / zukam; a lay description that changes the medical sense is not equivalent)?
3. grammatical: is the edited question grammatical and natural in its script? Check ka/ki/ke (کا/کی/کے) and wala/wali/wale agreement with the gender/number of the new word,
   oblique forms before postpositions (mein, se, ka, ko, par ...), verb/adjective agreement, duplicated words, wrong word forms, mixed-script errors, spelling.
Style preferences are NOT errors: if the edited text is correct and equivalent, accept it even if you would phrase it differently.
Use verdict "ok" if all three are yes, else "problem".
If problem, give corrected: the full corrected EDITED question (minimal change; keep the same script; keep replacements that are fine). If ok, corrected = "".
issue_type: one of none, meaning, medical_term, grammar, spelling, other. reason: short English explanation. confidence: high/medium/low.
Return one result per id, same ids as given."""

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["rows"], "properties": {"rows": {"type": "array", "items": {
  "type": "object", "additionalProperties": False,
  "required": ["id", "verdict", "meaning_preserved", "medically_equivalent", "grammatical", "issue_type", "corrected", "confidence", "reason"],
  "properties": {"id": {"type": "string"}, "verdict": {"type": "string", "enum": ["ok", "problem"]},
    "meaning_preserved": {"type": "string", "enum": ["yes", "no"]}, "medically_equivalent": {"type": "string", "enum": ["yes", "no"]},
    "grammatical": {"type": "string", "enum": ["yes", "no"]},
    "issue_type": {"type": "string", "enum": ["none", "meaning", "medical_term", "grammar", "spelling", "other"]},
    "corrected": {"type": "string"}, "confidence": {"type": "string", "enum": ["high", "medium", "low"]}, "reason": {"type": "string"}}}}}}


def call(payload, tries=4):
    body = json.dumps(payload).encode(); err = None
    for k in range(tries):
        try:
            req = urllib.request.Request('https://api.openai.com/v1/chat/completions', data=body,
                                         headers={'Authorization': 'Bearer ' + os.environ['OPENAI_API_KEY'], 'Content-Type': 'application/json'})
            return json.load(urllib.request.urlopen(req, timeout=900)), None
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors='replace')[:500]
            if e.code in (400, 401, 403, 404): return None, f'HTTP {e.code}: {msg}'
            err = f'HTTP {e.code}: {msg}'
        except Exception as e:
            err = f'{type(e).__name__}: {e}'
        time.sleep(5 * (k + 1))
    return None, err


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--items', default='nlp_project_rq2_items_v2.csv')
    ap.add_argument('--batch', type=int, default=12); ap.add_argument('--max-cost', type=float, default=0.9); ap.add_argument('--effort', default='medium')
    ap.add_argument('--limit', type=int, default=0); a = ap.parse_args()
    rows = [x for x in csv.DictReader(open(f'{HERE}/{a.items}', encoding='utf-8-sig')) if x['changed'] == 'yes']
    entries = [{'id': f"{x['item_id']}|{x['script']}", 'script': x['script'], 'english_reference': x['english_reference'],
                'original': x['original'], 'edited': x['edited_draft']} for x in rows]
    entries.sort(key=lambda e: e['id'])
    batches = [entries[i:i + a.batch] for i in range(0, len(entries), a.batch)]
    done, spent = set(), 0.0
    if os.path.exists(RAW):
        for l in open(RAW, encoding='utf-8'):
            r = json.loads(l); spent += r.get('cost_usd', 0)
            if r.get('ok'): done.add((r['items_file'], r['batch'], r['batch_size']))
    todo = [i for i in range(len(batches)) if (a.items, i, a.batch) not in done]
    if a.limit: todo = todo[:a.limit]
    print(f'changed rows {len(entries)}; batches {len(batches)}, todo {len(todo)}, spent so far ' + '$%.4f' % spent)

    def run(i):
        payload = {'model': MODEL, 'reasoning_effort': a.effort, 'messages': [{'role': 'system', 'content': SYSTEM},
                   {'role': 'user', 'content': json.dumps(batches[i], ensure_ascii=False)}],
                   'response_format': {'type': 'json_schema', 'json_schema': {'name': 'final_check', 'strict': True, 'schema': SCHEMA}}}
        resp, err = call(payload)
        rec = {'items_file': a.items, 'batch': i, 'batch_size': a.batch, 'ids': [e['id'] for e in batches[i]], 'model': MODEL, 'reasoning_effort': a.effort,
               'time': dt.datetime.now().isoformat(timespec='seconds'), 'request_user': payload['messages'][1]['content']}
        if resp is None:
            rec.update(ok=False, error=err, cost_usd=0); return rec
        u = resp.get('usage', {}); cost = u.get('prompt_tokens', 0) * PRICE_IN / 1e6 + u.get('completion_tokens', 0) * PRICE_OUT / 1e6
        txt = resp['choices'][0]['message'].get('content') or ''
        rec.update(usage=u, cost_usd=cost, response_model=resp.get('model'), raw_text=txt)
        try:
            rec['parsed'] = json.loads(txt); rec['ok'] = True
        except Exception as e:
            rec.update(ok=False, error=f'parse {e}')
        return rec

    with ThreadPoolExecutor(6) as ex:
        for rec in ex.map(run, todo):
            with open(RAW, 'a', encoding='utf-8') as f: f.write(json.dumps(rec, ensure_ascii=False) + '\n')
            spent += rec.get('cost_usd', 0)
            print(f"batch {rec['batch']} ok={rec['ok']} cost " + '$%.4f total $%.4f ' % (rec.get('cost_usd', 0), spent) + rec.get('error', ''), flush=True)
            if spent > a.max_cost: print('cost cap reached'); break

if __name__ == '__main__':
    main()
