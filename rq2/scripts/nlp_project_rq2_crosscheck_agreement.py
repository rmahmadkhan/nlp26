#!/usr/bin/env python3
"""RQ2 agreement check (14 Dec 2026): gpt-6.1-terra checks grammar around each replaced term (gender/number agreement of ka/ki/ke etc.)
in the v2 edited drafts of rows flagged check_agreement_after_replacement. Only short snippets (original => edited, +-3 words) are sent.
Appends raw responses to raw/nlp_project_rq2_crosscheck_agreement_raw.jsonl (never overwrites; resumes).
  python scripts/nlp_project_rq2_crosscheck_agreement.py [--items nlp_project_rq2_items_review_v2.csv] [--batch 45] [--max-cost 0.06]
"""
import argparse, csv, json, os, time, difflib, datetime as dt, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL = 'gpt-6.1-terra'; PRICE_IN, PRICE_OUT = 1.00, 5.00
RAW = f'{HERE}/raw/nlp_project_rq2_crosscheck_agreement_raw.jsonl'

SYSTEM = """You check Urdu grammar. In Roman Urdu (RU) and Urdu-script (UR) medical exam questions, English medical terms were replaced by Urdu equivalents.
The replacement can break agreement: the particle after it (ka/ki/ke, ko, wala/wali/wale; کا/کی/کے, والا/والی/والے), a verb (hai/hain, hota/hoti, tha/thi), or an
adjective must agree with the gender and number of the NEW Urdu word, and the phrase must stay grammatical. Also flag a replacement that does not fit the slot
(e.g. duplicated words, wrong word form).
Each entry shows snippets "original => edited" around the changed words. Judge ONLY the edited side.
For each entry return: verdict "ok" or "problem"; fix: if problem, the corrected EDITED snippet (same snippet, minimal change); else "";
confidence "high"/"medium"/"low"; reason: a few English words. Return one result per id."""

SCHEMA = {"type": "object", "additionalProperties": False, "required": ["rows"], "properties": {"rows": {"type": "array", "items": {
  "type": "object", "additionalProperties": False, "required": ["id", "verdict", "fix", "confidence", "reason"],
  "properties": {"id": {"type": "string"}, "verdict": {"type": "string", "enum": ["ok", "problem"]}, "fix": {"type": "string"},
    "confidence": {"type": "string", "enum": ["high", "medium", "low"]}, "reason": {"type": "string"}}}}}}


def call(payload, tries=4):
    body = json.dumps(payload).encode(); err = None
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


def snippets(orig, edited, w=3):
    a, b = orig.split(), edited.split()
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag != 'equal':
            out.append({'orig': ' '.join(a[max(0, i1 - w):i2 + w]), 'edit': ' '.join(b[max(0, j1 - w):j2 + w]), 'j1': max(0, j1 - w), 'j2': j2 + w})
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--items', default='nlp_project_rq2_items_review_v2.csv')
    ap.add_argument('--batch', type=int, default=45); ap.add_argument('--max-cost', type=float, default=0.06); ap.add_argument('--effort', default='low')
    ap.add_argument('--limit', type=int, default=0); a = ap.parse_args()
    rows = [x for x in csv.DictReader(open(f'{HERE}/{a.items}', encoding='utf-8-sig')) if 'check_agreement' in x['flags']]
    entries = []
    for x in rows:
        sn = snippets(x['original'], x['edited_draft'])
        entries.append({'id': f"{x['item_id']}|{x['script']}", 'script': x['script'], 'changed': x['changed'],
                        'snippets': [f"{s['orig']} => {s['edit']}" for s in sn] or ['(no change)']})
    batches = [entries[i:i + a.batch] for i in range(0, len(entries), a.batch)]
    done, spent = set(), 0.0
    if os.path.exists(RAW):
        for l in open(RAW, encoding='utf-8'):
            r = json.loads(l); spent += r.get('cost_usd', 0)
            if r.get('ok'): done.add((r['items_file'], r['batch']))
    todo = [i for i in range(len(batches)) if (a.items, i) not in done]
    if a.limit: todo = todo[:a.limit]
    print(f'flagged rows {len(entries)}; batches {len(batches)}, todo {len(todo)}, spent so far ${spent:.4f}')

    def run(i):
        payload = {'model': MODEL, 'reasoning_effort': a.effort, 'messages': [{'role': 'system', 'content': SYSTEM},
                   {'role': 'user', 'content': json.dumps(batches[i], ensure_ascii=False)}],
                   'response_format': {'type': 'json_schema', 'json_schema': {'name': 'agreement_check', 'strict': True, 'schema': SCHEMA}}}
        resp, err = call(payload)
        rec = {'items_file': a.items, 'batch': i, 'ids': [e['id'] for e in batches[i]], 'model': MODEL, 'reasoning_effort': a.effort,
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

    with ThreadPoolExecutor(4) as ex:
        for rec in ex.map(run, todo):
            with open(RAW, 'a', encoding='utf-8') as f: f.write(json.dumps(rec, ensure_ascii=False) + '\n')
            spent += rec.get('cost_usd', 0)
            print(f"batch {rec['batch']} ok={rec['ok']} ${rec.get('cost_usd',0):.4f} total ${spent:.4f} {rec.get('error','')}", flush=True)
            if spent > a.max_cost: print('cost cap reached'); break

if __name__ == '__main__':
    main()
