import json, csv, difflib, re
out = json.load(open('v2_work/agreement_aligned.json'))
it = {(x['item_id'], x['script']): x for x in csv.DictReader(open('nlp_project_rq2_items_review_v2.csv', encoding='utf-8-sig'))}
PART = {'ka','ki','ke','wala','wali','wale','walay','کا','کی','کے','والا','والی','والے'}
POST = {'mein','main','se','par','per','ko','tak','ke','ki','ka','ne', 'میں','سے','پر','کو','تک','کے','کی','کا','نے', 'ke liye','کے لیے'}
GEN = {'uska':'uski','uske':'uski','uska':'uski'}

def clean(w): return w.strip('.,;:?!()"\'۔،؟')

def classify(text, p):
    """Return list of (char_start, char_end, old, new, kind) for safe changes in this aligned piece, plus notes."""
    s, e = p['s'], p['e']
    seg = text[s:e]
    sw = [(m.group(0), s + m.start(), s + m.end()) for m in re.finditer(r'\S+', seg)]
    pw = p['piece'].split()
    sm = difflib.SequenceMatcher(None, [w[0] for w in sw], pw, autojunk=False)
    res, unsafe = [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal': continue
        old = ' '.join(w[0] for w in sw[i1:i2]); new = ' '.join(pw[j1:j2])
        nxt = clean(sw[i2][0]).lower() if i2 < len(sw) else (clean(text[sw[-1][2]:].split()[0]).lower() if text[sw[-1][2]:].split() else '')
        prv = clean(sw[i1-1][0]).lower() if i1 > 0 else ''
        oc, nc = clean(old), clean(new)
        kind = None
        if tag == 'replace' and i2 - i1 == j2 - j1 == 1:
            if oc.lower() in PART and nc.lower() in PART: kind = 'particle'
            elif nc.lower() == oc.lower() + 'e' or nc == oc + 'ے' or (oc.endswith('a') and nc == oc[:-1] + 'e') or (oc.endswith('ہ') and nc == oc[:-1] + 'ے') or (oc.endswith('ا') and nc == oc[:-1] + 'ے'):
                if nxt in POST or nxt in PART or prv in PART or prv in {'ke','کے'}: kind = 'oblique'
        if kind is None:
            unsafe.append((tag, old, new)); continue
        # keep punctuation attached to old word
        o_tok = sw[i1][0]
        prefix = o_tok[:len(o_tok) - len(o_tok.lstrip('(\"'))]
        suffix = o_tok[len(o_tok.rstrip('.,;:?!()\"۔،؟')):]
        newfull = prefix + clean(new) + suffix if not new[:1] in '(\"' else new
        res.append((sw[i1][1], sw[i2-1][2], o_tok, newfull, kind))
    return res, unsafe

rows_log, summary = [], []
for o in out:
    k = tuple(o['id'].split('|')); text = it[k]['edited_draft']
    edits, unsafe_all = {}, []
    for p in o['props']:
        if p['ratio'] < 0.6: unsafe_all.append(('lowalign', p['seg'], p['piece'])); continue
        safe, unsafe = classify(text, p)
        unsafe_all += unsafe
        for s, e, old, new, kind in safe: edits[(s, e)] = (old, new, kind)
    new_text = text
    for (s, e), (old, new, kind) in sorted(edits.items(), reverse=True):
        new_text = new_text[:s] + new + new_text[e:]
    summary.append(dict(id=o['id'], n_safe=len(edits), n_unsafe=len(unsafe_all), edits=[(v[0], v[1], v[2]) for v in edits.values()], unsafe=unsafe_all,
                        before=text, after=new_text, conf=o['conf'], reason=o['reason']))
json.dump(summary, open('v2_work/agreement_fix_candidates.json', 'w'), ensure_ascii=False, indent=0)
for s in summary:
    print(s['id'], '| safe:', s['edits'], '| other:', s['unsafe'])
