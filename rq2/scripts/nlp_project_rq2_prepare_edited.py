#!/usr/bin/env python3
"""RQ2 step 4: turn the REVIEWED items sheet into the model inputs.

  python scripts/nlp_project_rq2_prepare_edited.py --items nlp_project_rq2_items_review.csv [--accept-all-drafts] --out rq2_inputs

Final edited question per row: reviewer_fix if given; else edited_draft if reviewer_ok is yes; rows with reviewer_ok = no and no fix are excluded.
(--accept-all-drafts treats every blank reviewer_ok as yes: for a DRY RUN on unreviewed drafts only, never for the reported results.)
Writes out/items_edited_ru.jsonl and out/items_edited_ur.jsonl (only rows whose question changed; same fields as share/nlp_project_sample366.jsonl,
so run_eval.py / run_local_hf.py read them unchanged), out/items_original_{ru,ur}.jsonl (the same changed items with their ORIGINAL questions: optional same-setup control), out/rq2_item_meta.csv (every row incl. unchanged: n terms, changed) and
nlp_project_rq2_inputs.zip (what the Colab notebook needs).
"""
import argparse, csv, json, os, shutil, zipfile
PKG = os.environ.get('NLP_PKG', '/workspace/nlp_project_followup/package/nlp_project_replication_package')
YES = {'y', 'yes', 'ok', '1', 'true', 'x'}
NO = {'n', 'no', '0', 'false'}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--items', required=True)
    ap.add_argument('--out', default='rq2_inputs')
    ap.add_argument('--accept-all-drafts', action='store_true')
    ap.add_argument('--zip', default=None)
    a = ap.parse_args()
    by = {j['uid']: j for j in map(json.loads, open(f'{PKG}/share/nlp_project_sample366.jsonl', encoding='utf-8'))}
    os.makedirs(a.out, exist_ok=True)
    meta, outs, origs, excluded = [], {'ru': [], 'ur': []}, {'ru': [], 'ur': []}, []
    for r in csv.DictReader(open(a.items, encoding='utf-8-sig')):
        s = r['script'].lower(); uid = r['item_id']
        fix, ok = (r.get('reviewer_fix') or '').strip(), (r.get('reviewer_ok') or '').strip().lower()
        if r['changed'] == 'no':
            final, status = r['original'], 'unchanged'
        elif fix:
            final, status = fix, 'fixed'
        elif ok in YES or (a.accept_all_drafts and ok == ''):
            final, status = r['edited_draft'], 'accepted' if ok in YES else 'draft_unreviewed'
        else:
            final, status = None, 'excluded_' + ('rejected' if ok in NO else 'not_reviewed'); excluded.append((uid, s, status))
        meta.append(dict(item_id=uid, script=s, n_english_terms=r['n_english_terms'], n_distinct_terms=r['n_distinct_terms'], n_replaced=r['n_replaced'],
                         changed='yes' if status in ('fixed', 'accepted', 'draft_unreviewed') else 'no', status=status, question_original=r['original'], question_final=final or ''))
        if status in ('fixed', 'accepted', 'draft_unreviewed'):
            it = dict(by[uid]); it[f'question_{s}_original'] = it[f'question_{s}']; it[f'question_{s}'] = final
            it['rq2_n_english_terms'] = int(r['n_english_terms']); it['rq2_status'] = status
            outs[s].append(it); origs[s].append(dict(by[uid], rq2_status='original_control'))
    for s, rows in outs.items():
        with open(f'{a.out}/items_edited_{s}.jsonl', 'w', encoding='utf-8') as f:
            for it in sorted(rows, key=lambda x: x['uid']): f.write(json.dumps(it, ensure_ascii=False) + '\n')
    for s, rows in origs.items():   # optional control: the SAME changed items with their ORIGINAL questions (run again in the same setup)
        with open(f'{a.out}/items_original_{s}.jsonl', 'w', encoding='utf-8') as f:
            for it in sorted(rows, key=lambda x: x['uid']): f.write(json.dumps(it, ensure_ascii=False) + '\n')
    with open(f'{a.out}/rq2_item_meta.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, fieldnames=list(meta[0])); w.writeheader(); w.writerows(meta)
    zp = a.zip or os.path.join(os.path.dirname(os.path.abspath(a.out)), 'nlp_project_rq2_inputs.zip')
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
        for fn in ('items_edited_ru.jsonl', 'items_edited_ur.jsonl', 'items_original_ru.jsonl', 'items_original_ur.jsonl', 'rq2_item_meta.csv'):
            z.write(f'{a.out}/{fn}', f'rq2_inputs/{fn}')
    print(f'rows {len(meta)} | to run: RU {len(outs["ru"])}, UR {len(outs["ur"])} | excluded {len(excluded)} | zip {zp}')


if __name__ == '__main__':
    main()
