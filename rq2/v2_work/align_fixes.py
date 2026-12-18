import json, csv, difflib, re, sys
sys.path.insert(0, 'scripts')
from nlp_project_rq2_crosscheck_agreement import snippets

it = {(x['item_id'], x['script']): x for x in csv.DictReader(open('nlp_project_rq2_items_review_v2.csv', encoding='utf-8-sig'))}
res = {}
for l in open('raw/nlp_project_rq2_crosscheck_agreement_raw.jsonl'):
    r = json.loads(l)
    if r['ok']:
        for t in r['parsed']['rows']: res[t['id']] = t

def toks(s): return [(m.group(0), m.start(), m.end()) for m in re.finditer(r'\S+', s)]

def align_piece(text, piece):
    """Find where piece best matches in text; return (start_char, end_char, ratio, changed_words) or None."""
    T = toks(text); P = piece.split()
    if not P: return None
    best = None
    n = len(P)
    for L in range(max(1, n - 3), n + 4):
        for i in range(0, len(T) - L + 1):
            seg = [t[0] for t in T[i:i + L]]
            ratio = difflib.SequenceMatcher(None, seg, P, autojunk=False).ratio()
            if best is None or ratio > best[0]: best = (ratio, i, L)
    if best is None: return None
    ratio, i, L = best
    return T[i][1], T[i + L - 1][2], ratio

out = []
for f, t in res.items():
    if t['verdict'] != 'problem': continue
    k = tuple(f.split('|')); x = it[k]; text = x['edited_draft']
    pieces = [p.strip() for p in re.split(r'[;؛]', t['fix']) if p.strip()]
    props = []
    for p in pieces:
        a = align_piece(text, p)
        if a is None: continue
        s, e, ratio = a
        seg = text[s:e]
        # word-level diff inside segment
        sw, pw = seg.split(), p.split()
        sm = difflib.SequenceMatcher(None, sw, pw, autojunk=False)
        changes = [(tag, ' '.join(sw[i1:i2]), ' '.join(pw[j1:j2])) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != 'equal']
        props.append(dict(piece=p, seg=seg, ratio=round(ratio, 2), changes=changes, s=s, e=e))
    out.append(dict(id=f, conf=t['confidence'], reason=t['reason'], props=props, text=text))
json.dump(out, open('v2_work/agreement_aligned.json', 'w'), ensure_ascii=False, indent=0)
for o in out:
    print('\n##', o['id'], o['conf'], '|', o['reason'])
    for p in o['props']:
        print('   seg:', p['seg'], '|| piece:', p['piece'], '| r', p['ratio'], '| chg:', p['changes'])
