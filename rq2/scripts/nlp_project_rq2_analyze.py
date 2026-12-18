#!/usr/bin/env python3
"""RQ2 step 6 (NOT RUN ON REAL RESULTS YET): original vs edited questions, per model x prompt x script.

  python scripts/nlp_project_rq2_analyze.py --pkg <replication package> --edited results_rq2_edited --inputs rq2_inputs --out rq2_analysis

Uses the RQ1 answers (package results/) as the 'original' arm and the new answers as the 'edited' arm, on the same items. Items whose question did
not change reuse the original answer in both arms (identical prompt). Parser v2 re-parses every stored reply (same as score.py).
Reports (markdown + CSV in --out):
  1. accuracy original vs edited, difference with 95% paired bootstrap CI (10,000 resamples, seed 0), exact McNemar (unchanged items agree by construction, so they never count as discordant)
  2. does the RU-UR gap shrink? gap_orig - gap_edit, bootstrap CI, on items that have both RU and UR edited (also EN-RU and EN-UR gaps)
  3. accuracy vs number of English terms per question (bins), Spearman rho, and a logistic regression of correct ~ n_terms + log(length)
"""
import argparse, csv, glob, json, os, sys
import numpy as np
from scipy.stats import binomtest, spearmanr
PKG_DEFAULT = os.environ.get('NLP_PKG', '/workspace/nlp_project_followup/package/nlp_project_replication_package')
MODELS = {'gpt-6-luna': 'GPT-6 Luna', 'gemini-3.5-flash-lite': 'Gemini 3.5 FL', 'gemma-4-26b-a4b-it': 'Gemma 4 26B-A4B',
          'qwen3.5-0.8b-bnb4': 'Qwen3.5 0.8B q', 'llama3.2-1b-instruct-bnb4': 'Llama 3.2 1B q', 'llama3.2-1b-instruct-bf16': 'Llama 3.2 1B bf16'}
CONDS = {'zs': 'zero-shot', 'umcot': 'CoT'}
rng_seed, NBOOT = 0, 10000


def load(path, pkg):
    sys.path.insert(0, f'{pkg}/scripts')
    from run_eval import parse_answer
    out = {}
    if not os.path.exists(path): return out
    for l in open(path, encoding='utf-8'):
        if not l.strip(): continue
        r = json.loads(l)
        pred, _ = parse_answer(r['response'], 'ABCD', r['cond'])   # parser v2 on the stored reply
        out[r['uid']] = dict(correct=int(pred == r['gold']), parsed=pred is not None)
    return out


def mcnemar(a, b):
    """a, b: 0/1 arrays (same items). returns (only_a_right, only_b_right, exact two-sided p)"""
    x, y = int(((a == 1) & (b == 0)).sum()), int(((a == 0) & (b == 1)).sum())
    return x, y, (1.0 if x + y == 0 else binomtest(x, x + y, 0.5).pvalue)


def paired_boot(d, rng):
    """d: per-item differences. returns (mean, lo, hi) in points"""
    n = len(d); idx = rng.integers(0, n, size=(NBOOT, n)); m = d[idx].mean(1) * 100
    return d.mean() * 100, *np.percentile(m, [2.5, 97.5])


def logit(X, y, it=50):
    X = np.column_stack([np.ones(len(X)), X]); b = np.zeros(X.shape[1])
    for _ in range(it):
        p = 1 / (1 + np.exp(-X @ b)); W = p * (1 - p) + 1e-9
        H = X.T @ (X * W[:, None]) + 1e-6 * np.eye(len(b)); g = X.T @ (y - p)
        step = np.linalg.solve(H, g); b += step
        if np.abs(step).max() < 1e-8: break
    se = np.sqrt(np.diag(np.linalg.inv(H))); return b, se


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pkg', default=PKG_DEFAULT)
    ap.add_argument('--edited', default='results_rq2_edited')
    ap.add_argument('--inputs', default='rq2_inputs')
    ap.add_argument('--out', default='rq2_analysis')
    ap.add_argument('--original-rerun', default=None, help='dir with the original-question control re-run (results_rq2_edited_original_rerun): used as the baseline arm for changed items')
    ap.add_argument('--models', nargs='+', default=list(MODELS))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    meta = {}
    for r in csv.DictReader(open(f'{a.inputs}/rq2_item_meta.csv', encoding='utf-8-sig')):
        meta[(r['script'], r['item_id'])] = r
    items = {s: sorted(u for (sc, u) in meta if sc == s) for s in ('ru', 'ur')}
    sample = {j['uid']: j for j in map(json.loads, open(f'{a.pkg}/share/nlp_project_sample366.jsonl', encoding='utf-8'))}
    rng = np.random.default_rng(rng_seed)
    acc_rows, gap_rows, term_rows, md = [], [], [], []
    for mk in a.models:
        for ck, cn in CONDS.items():
            orig = {s: load(f'{a.pkg}/results/{mk}/{s}_{ck}.jsonl', a.pkg) for s in ('en', 'ru', 'ur')}
            if a.original_rerun:   # controlled baseline: same setup/day as the edited run for the changed items
                for s in ('ru', 'ur'):
                    rr = load(f'{a.original_rerun}/{mk}/{s}_{ck}.jsonl', a.pkg); orig[s] = {**orig[s], **rr}
            edit = {s: load(f'{a.edited}/{mk}/{s}_{ck}.jsonl', a.pkg) for s in ('ru', 'ur')}
            if not edit['ru'] and not edit['ur']: continue
            vec = {}   # per script: items, orig, edited arrays
            for s in ('ru', 'ur'):
                ids = [u for u in items[s] if u in orig[s] and (meta[(s, u)]['changed'] == 'no' or u in edit[s])]
                o = np.array([orig[s][u]['correct'] for u in ids])
                e = np.array([edit[s][u]['correct'] if meta[(s, u)]['changed'] == 'yes' else orig[s][u]['correct'] for u in ids])
                ch = np.array([meta[(s, u)]['changed'] == 'yes' for u in ids])
                vec[s] = dict(ids=ids, o=o, e=e, ch=ch, en=np.array([orig['en'][u]['correct'] for u in ids]),
                              nt=np.array([int(meta[(s, u)]['n_english_terms']) for u in ids]),
                              ln=np.array([len(sample[u][f'question_{s}']) for u in ids]))
                if len(ids) == 0: continue
                x, y, p_all = mcnemar(o, e)
                d, lo, hi = paired_boot((e - o).astype(float), rng)
                acc_rows.append(dict(model=MODELS[mk], cond=cn, script=s.upper(), n_items=len(ids), n_changed=int(ch.sum()),
                                     acc_original=round(o.mean() * 100, 2), acc_edited=round(e.mean() * 100, 2), diff=round(d, 2), ci_lo=round(lo, 2), ci_hi=round(hi, 2),
                                     only_orig_right=x, only_edit_right=y, p_mcnemar=round(p_all, 4)))
            # gaps on items with both sides
            both = [u for u in vec.get('ru', {}).get('ids', []) if u in set(vec.get('ur', {}).get('ids', []))]
            if both:
                ir = {u: i for i, u in enumerate(vec['ru']['ids'])}; iu = {u: i for i, u in enumerate(vec['ur']['ids'])}
                R = lambda k: np.array([vec['ru'][k][ir[u]] for u in both]).astype(float)
                U = lambda k: np.array([vec['ur'][k][iu[u]] for u in both]).astype(float)
                EN = R('en')
                comps = {'RU-UR': (R('o') - U('o'), R('e') - U('e')), 'EN-RU': (EN - R('o'), EN - R('e')), 'EN-UR': (EN - U('o'), EN - U('e'))}
                for gname, (g0, g1) in comps.items():
                    n = len(both); idx = rng.integers(0, n, size=(NBOOT, n))
                    shrink = (g0[idx].mean(1) - g1[idx].mean(1)) * 100
                    gap_rows.append(dict(model=MODELS[mk], cond=cn, gap=gname, n_items=n, gap_original=round(g0.mean() * 100, 2), gap_edited=round(g1.mean() * 100, 2),
                                         shrink=round((g0.mean() - g1.mean()) * 100, 2), ci_lo=round(np.percentile(shrink, 2.5), 2), ci_hi=round(np.percentile(shrink, 97.5), 2),
                                         shrinks_significantly='yes' if np.percentile(shrink, 2.5) > 0 else ('gap grows' if np.percentile(shrink, 97.5) < 0 else 'no')))
            # accuracy vs number of English terms
            for s, v in vec.items():
                if not len(v['ids']): continue
                for lab, lo_, hi_ in (('0', 0, 0), ('1', 1, 1), ('2', 2, 2), ('3-4', 3, 4), ('5+', 5, 99)):
                    m = (v['nt'] >= lo_) & (v['nt'] <= hi_)
                    if m.sum(): term_rows.append(dict(model=MODELS[mk], cond=cn, script=s.upper(), n_terms_bin=lab, n_items=int(m.sum()),
                                                      acc_original=round(v['o'][m].mean() * 100, 2), acc_edited=round(v['e'][m].mean() * 100, 2),
                                                      diff=round((v['e'][m] - v['o'][m]).mean() * 100, 2)))
                if v['nt'].std() > 0:
                    rho, p = spearmanr(v['nt'], v['o'])
                    b, se = logit(np.column_stack([v['nt'], np.log(v['ln'])]), v['o'].astype(float))
                    term_rows.append(dict(model=MODELS[mk], cond=cn, script=s.upper(), n_terms_bin='ALL', n_items=len(v['ids']), spearman_rho_orig=round(rho, 3), spearman_p=round(p, 4),
                                          logit_coef_n_terms=round(b[1], 3), logit_se=round(se[1], 3), logit_coef_log_length=round(b[2], 3)))
    def write(name, rows):
        if not rows: return
        cols = list(dict.fromkeys(k for r in rows for k in r))
        with open(f'{a.out}/{name}', 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    write('nlp_project_rq2_accuracy.csv', acc_rows); write('nlp_project_rq2_gaps.csv', gap_rows); write('nlp_project_rq2_terms.csv', term_rows)
    def table(rows, cols):
        s = '| ' + ' | '.join(cols) + ' |\n|' + '---|' * len(cols) + '\n'
        return s + ''.join('| ' + ' | '.join(str(r.get(c, '')) for c in cols) + ' |\n' for r in rows)
    with open(f'{a.out}/nlp_project_rq2_summary.md', 'w', encoding='utf-8') as f:
        f.write('# RQ2 summary: original vs edited questions\n\n## Accuracy\n' + table(acc_rows, ['model', 'cond', 'script', 'n_items', 'n_changed', 'acc_original', 'acc_edited', 'diff', 'ci_lo', 'ci_hi', 'p_mcnemar']))
        f.write('\n## Gaps (positive shrink = gap smaller after editing)\n' + table(gap_rows, ['model', 'cond', 'gap', 'n_items', 'gap_original', 'gap_edited', 'shrink', 'ci_lo', 'ci_hi', 'shrinks_significantly']))
        f.write('\n## Accuracy vs number of English terms\n' + table(term_rows, ['model', 'cond', 'script', 'n_terms_bin', 'n_items', 'acc_original', 'acc_edited', 'diff', 'spearman_rho_orig', 'spearman_p', 'logit_coef_n_terms', 'logit_se']))
    print(f'wrote {a.out}: {len(acc_rows)} accuracy rows, {len(gap_rows)} gap rows, {len(term_rows)} term rows')


if __name__ == '__main__':
    main()
