#!/usr/bin/env python3
"""RQ2 step 1: choose the ~300 items for the code-mixing study (seed 42). Writes selection + a rule description.

Rule (documented in rq2_selection_rule.md):
  A. pre-screen 'has English terms': the Roman Urdu question shares >=1 content word (>=4 letters, not a common English
     function word) with the English question, OR the Urdu-script question contains Latin letters.
  B. Tier 1 = pre-screen hit AND Urdu question complete in the release  -> all of them (RU and UR sides).
  C. Tier 2 = pre-screen hit AND Urdu question truncated in the release -> random fill up to 300 total (seed 42),
     RU side only; the UR side is not drafted (an edited truncated question would not be comparable).
"""
import json, re, csv, os, random
PKG = os.environ.get('NLP_PKG', '/workspace/nlp_project_followup/package/nlp_project_replication_package')
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TARGET, SEED = 300, 42
STOP = set("this that with from which have been were what when will your their there than then them they also only most more some such into over under after before about while where each other these those both does done made make many much used uses using case type form main male very high rate level three four five time year years week days".split())
tok = lambda s: re.findall(r"[A-Za-z]+", s.lower())

items = [json.loads(l) for l in open(f'{PKG}/share/nlp_project_sample366.jsonl')]
for it in items:
    en = {t for t in tok(it['question_en']) if len(t) >= 4 and t not in STOP}
    it['_ru_hits'] = [t for t in tok(it['question_ru']) if t in en]
    it['_ur_latin'] = bool(re.search('[A-Za-z]', it['question_ur']))
    it['_hit'] = bool(it['_ru_hits']) or it['_ur_latin']
t1 = [i for i in items if i['_hit'] and not i['ur_question_truncated_in_original']]
t2 = [i for i in items if i['_hit'] and i['ur_question_truncated_in_original']]
rng = random.Random(SEED)
fill = max(0, TARGET - len(t1))
t2s = rng.sample(sorted(t2, key=lambda i: i['uid']), min(fill, len(t2)))
sel = sorted(t1 + t2s, key=lambda i: i['uid'])
t2set = {i['uid'] for i in t2s}
rows = []
for it in sel:
    rows.append(dict(uid=it['uid'], source=it['source'], tier=2 if it['uid'] in t2set else 1,
                     ur_truncated=it['ur_question_truncated_in_original'],
                     sides='RU' if it['uid'] in t2set else 'RU+UR', prescreen_ru_hits=len(it['_ru_hits']), prescreen_ur_latin=it['_ur_latin']))
with open(f'{OUT}/rq2_selected_items.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(f'sample {len(items)}; pre-screen hit {sum(i["_hit"] for i in items)}; tier1 {len(t1)}; tier2 pool {len(t2)}; tier2 chosen {len(t2s)}; total {len(sel)}')
print('no-hit items excluded:', sum(not i['_hit'] for i in items))
from collections import Counter
print(Counter(r['source'] for r in rows))
