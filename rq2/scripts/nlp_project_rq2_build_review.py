#!/usr/bin/env python3
"""RQ2 step 3: turn the raw Gemini output into (a) a term glossary and (b) edited-question drafts, and write the review sheets.

Edited questions are built MECHANICALLY from the glossary: every detected English term form is replaced by the glossary's Urdu term
(Urdu script in UR questions, Roman Urdu in RU questions) and nothing else in the question is touched. So a term is reviewed once
(glossary sheet) and then applied identically everywhere.

  python scripts/nlp_project_rq2_build_review.py                                  # first build from the raw model output
  python scripts/nlp_project_rq2_build_review.py --glossary-reviewed nlp_project_rq2_glossary_review.csv   # rebuild after the team fixes the glossary
Outputs (in the parent folder): nlp_project_rq2_glossary_review.csv, nlp_project_rq2_items_review.csv, nlp_project_rq2_review.xlsx
Existing outputs are archived to archive/ (timestamped), never overwritten.
"""
import argparse, csv, json, os, re, shutil, datetime as dt
from collections import Counter, defaultdict

PKG = os.environ.get('NLP_PKG', '/workspace/nlp_project_followup/package/nlp_project_replication_package')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AR = r'\u0600-\u06FF\u0750-\u077F\uFB50-\uFDFF\uFE70-\uFEFF'
PARTICLES_RU = set('ka ki ke ko ne se mein me par per tak wala wali wale hai hain ho hota hoti hote tha thi the'.split())
PARTICLES_UR = set('کا کی کے کو نے سے میں پر تک والا والی والے ہے ہیں ہو ہوتا ہوتی ہوتے تھا تھی تھے'.split())


def latin(s): return bool(re.search('[A-Za-z]', s))
def norm(w): return re.sub(r'[^a-z0-9]', '', w.lower())
def same_word(a, b):
    """'mitochondria' ~ 'mitochondrion', 'x-ray' ~ 'xray', 'cancers' ~ 'cancer': a Roman-Urdu 'replacement' that is only the English word again."""
    a, b = norm(a), norm(b)
    if not a or not b: return False
    n = min(len(a), len(b)); k = max(4, n - 3)
    return a == b or (n >= 4 and a[:k] == b[:k])
def arabic(s): return bool(re.search(f'[{AR}]', s))


def load():
    sel = list(csv.DictReader(open(f'{HERE}/rq2_selected_items.csv', encoding='utf-8')))
    by = {j['uid']: j for j in map(json.loads, open(f'{PKG}/share/nlp_project_sample366.jsonl', encoding='utf-8'))}
    raw = {}
    for l in open(f'{HERE}/raw/gemini_raw.jsonl', encoding='utf-8'):
        r = json.loads(l)
        if r.get('ok'):
            raw[(r['script'], tuple(r['uids']))] = r       # last ok record wins
    return sel, by, raw


def extract(sel, by, raw):
    """-> dict[(script, uid)] = list of {en, ur, ru, forms(valid), n, flags}"""
    out, probs = {}, []
    for (script, uids), r in raw.items():
        got = {x.get('i'): x for x in r['parsed']['items']}
        for i, uid in enumerate(uids):
            text = by[uid][f'question_{script}']
            terms = {}
            if i not in got:
                probs.append((script, uid, 'item missing in model output')); out[(script, uid)] = None; continue
            en_tok = [w for w in re.findall(r'[a-z0-9]+', by[uid]['question_en'].lower())]
            def english_looking(f):   # RU only: a term form must share a word stem with the English reference (else it is just Roman Urdu)
                ws = re.findall(r'[a-z0-9]+', f.lower())
                if ''.join(ws) and ''.join(ws) in ''.join(en_tok): return True
                return any(w in en_tok or (len(w) >= 4 and any(len(e) >= 4 and (e.startswith(w[:4]) or w.startswith(e[:4])) for e in en_tok)) for w in ws)
            for t in got[i].get('terms', []):
                en = re.sub(r'\s+', ' ', t.get('en', '').strip().lower())
                if not en: continue
                forms, flags = [], []
                for f in t.get('f', []):
                    f = f.strip()
                    if not f: continue
                    if script == 'ru' and not english_looking(f):
                        flags.append(f'dropped_not_english:{f}'); continue
                    if f in text: forms.append(f)
                    else:
                        m = re.search(re.escape(f), text, re.I)
                        if m: forms.append(m.group(0))
                        else: flags.append(f'form_not_found:{f}')
                ur, ru, n = t.get('ur', '').strip(), t.get('ru', '').strip(), bool(t.get('n'))
                if not n:  # sanity: a "replacement" must be a real, different, correctly-scripted string
                    if not ur or not ru: n = True; flags.append('empty_replacement')
                    elif latin(ur) or not arabic(ur): n = True; flags.append('ur_not_urdu_script')
                    elif arabic(ru) or not latin(ru): n = True; flags.append('ru_not_roman')
                    elif same_word(ru, en) or any(same_word(ru, f) for f in forms): n = True; flags.append('replacement_same_as_english')
                if not forms:
                    probs.append((script, uid, f'term {en!r} dropped: no valid form {flags}')); continue
                if en in terms:
                    terms[en]['forms'] = sorted(set(terms[en]['forms']) | set(forms)); terms[en]['flags'] += flags
                else:
                    terms[en] = dict(en=en, ur=ur, ru=ru, forms=sorted(set(forms)), n=n, flags=flags)
            out[(script, uid)] = list(terms.values())
    return out, probs


def build_glossary(ext):
    votes = defaultdict(lambda: dict(rep=Counter(), keep=0, calls=0, items=set(), occ_forms=Counter(), ex=None))
    for (script, uid), terms in ext.items():
        for t in terms or []:
            g = votes[t['en']]
            g['calls'] += 1; g['items'].add((script, uid)); g['ex'] = g['ex'] or uid
            for f in t['forms']: g['occ_forms'][f] += 1
            if t['n']: g['keep'] += 1
            else: g['rep'][(t['ur'], t['ru'])] += 1
    gl = {}
    for en, g in votes.items():
        nrep = sum(g['rep'].values())
        no_common = nrep == 0 or g['keep'] > nrep
        (ur, ru), alts = ('', ''), []
        if g['rep']:
            ranked = g['rep'].most_common()
            (ur, ru), _ = ranked[0]
            alts = [f'{a} / {b} ({c}x)' for (a, b), c in ranked[1:]]
        gl[en] = dict(english_term=en, ur_script='' if no_common else ur, roman_urdu='' if no_common else ru,
                      no_common_urdu_term=no_common, kept_as=g['occ_forms'].most_common(1)[0][0] if g['occ_forms'] else en, all_forms=sorted(g['occ_forms']),
                      model_votes_replace=nrep, model_votes_keep=g['keep'],
                      n_items=len(g['items']), n_items_ru=sum(1 for s, _ in g['items'] if s == 'ru'), n_items_ur=sum(1 for s, _ in g['items'] if s == 'ur'),
                      alt_proposals='; '.join(alts), model_disagreement=bool(alts) or (g['keep'] > 0 and nrep > 0),
                      example_item=g['ex'], proposed_ur_all=ur, proposed_ru_all=ru)
    return gl


def overlay_pass2(gl):
    """Glossary-level passes after the per-question pass (raw/gemini_glossary_pass_raw.jsonl, raw/gemini_glossary_native_pass_raw.jsonl).
    Terms the per-question pass kept in English get a best Urdu rendering + level. common/understood -> used in the drafts. rare -> stays English
    (attempt shown for reference). If the rendering is only a transliteration of the English word (loanword), a native-term pass is applied; if it finds none
    the term stays English (urdu_term_level = loanword_only)."""
    for g in gl.values(): g.update(proposal_source='question_pass', urdu_term_level='', ref_ur='', ref_ru='')
    def recs(name):
        pth = f'{HERE}/raw/{name}'
        if os.path.exists(pth):
            for l in open(pth, encoding='utf-8'):
                r = json.loads(l)
                if r.get('ok'):
                    for t in r['parsed']['terms']: yield re.sub(r'\s+', ' ', t['en'].strip().lower()), t
    def valid_pair(en, g, ur, ru):
        return bool(ur and ru and arabic(ur) and not latin(ur) and latin(ru) and not arabic(ru) and not same_word(ru, en) and not any(same_word(ru, f) for f in g['all_forms']))
    loan = {}
    for en, t in recs('gemini_glossary_pass_raw.jsonl'):
        g = gl.get(en)
        if g is None or not g['no_common_urdu_term'] or g['proposal_source'] == 'glossary_pass': continue
        ur, ru, lv = t['ur'].strip(), t['ru'].strip(), t['level']
        g['proposal_source'] = 'glossary_pass'
        if valid_pair(en, g, ur, ru):
            g['urdu_term_level'] = lv
            if lv in ('common', 'understood'): g['ur_script'], g['roman_urdu'], g['no_common_urdu_term'] = ur, ru, False
            else: g['ref_ur'], g['ref_ru'] = ur, ru
        elif same_word(ru, en) or any(same_word(ru, f) for f in g['all_forms']):   # the 'Urdu' term is just the English word / its transliteration
            g['urdu_term_level'] = 'loanword_only' if lv in ('common', 'understood') else 'rare'; loan[en] = ur
        else:
            g['urdu_term_level'] = 'invalid_proposal'
    for en, t in recs('gemini_glossary_native_pass_raw.jsonl'):
        g = gl.get(en)
        if g is None or en not in loan or not g['no_common_urdu_term']: continue
        ur, ru, lv = t['ur'].strip(), t['ru'].strip(), t['level']
        if lv in ('common', 'understood') and valid_pair(en, g, ur, ru) and ur != loan[en]:
            g['ur_script'], g['roman_urdu'], g['no_common_urdu_term'] = ur, ru, False
            g['urdu_term_level'] = 'native_' + lv; g['proposal_source'] = 'native_pass'
    for g in gl.values():
        if g['proposal_source'] == 'question_pass' and not g['no_common_urdu_term']: g['urdu_term_level'] = 'question_pass'


def apply_reviewed(gl, path):
    """Overlay the team's glossary review: reviewer_ok=N + reviewer_fix_* (or reviewer_no_common=Y) change the term."""
    n = 0
    for r in csv.DictReader(open(path, encoding='utf-8-sig')):
        en = r['english_term']
        if en not in gl: continue
        g = gl[en]; ok = (r.get('reviewer_ok') or '').strip().upper()
        fu, fr = (r.get('reviewer_fix_ur') or '').strip(), (r.get('reviewer_fix_roman') or '').strip()
        keep = (r.get('reviewer_no_common') or '').strip().upper() == 'Y'
        if keep:
            g['no_common_urdu_term'] = True; g['ur_script'] = g['roman_urdu'] = ''; n += 1
        elif fu or fr:
            if fu: g['ur_script'] = fu
            if fr: g['roman_urdu'] = fr
            g['no_common_urdu_term'] = not (g['ur_script'] and g['roman_urdu']); n += 1
        g['reviewed'] = ok or ('FIX' if (fu or fr or keep) else '')
    print(f'applied {n} reviewer glossary changes from {path}')


def form_regex(f):
    if arabic(f): return rf'(?<![{AR}]){re.escape(f)}(?![{AR}])'
    return rf'(?<![A-Za-z]){re.escape(f)}(?![A-Za-z])'


def apply_item(text, script, terms, gl):
    """replace every form of every term that has a glossary replacement; count all occurrences (replaced or kept)."""
    spans, kept_forms = [], []
    forms = []   # (form, en)
    for t in terms:
        for f in t['forms']: forms.append((f, t['en']))
    forms.sort(key=lambda x: -len(x[0]))
    taken = [False] * (len(text) + 1)
    occ = []     # (start, end, en, form)
    for f, en in forms:
        for m in re.finditer(form_regex(f), text):
            if any(taken[m.start():m.end()]): continue
            for k in range(m.start(), m.end()): taken[k] = True
            occ.append((m.start(), m.end(), en, f))
    occ.sort()
    out, pos, rep, keep = [], 0, [], []
    for s, e, en, f in occ:
        g = gl[en]; out.append(text[pos:s])
        new = g['ur_script'] if script == 'ur' else g['roman_urdu']
        if g['no_common_urdu_term'] or not new:
            out.append(text[s:e]); keep.append((en, f))
        else:
            if script == 'ru' and f[:1].isupper() and (s == 0 or text[s - 1] in '.?!\n ') and new[:1].isalpha() and (s == 0 or text[:s].strip() == ''):
                new = new[:1].upper() + new[1:]
            out.append(new); rep.append((en, f, new))
        pos = e
    out.append(text[pos:])
    return ''.join(out), occ, rep, keep


def next_token(text, end):
    m = re.match(r'\s*(\S+)', text[end:]); return m.group(1) if m else ''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--glossary-reviewed', default=None)
    ap.add_argument('--tag', default='', help='suffix for output file names (e.g. _test)')
    a = ap.parse_args()
    sel, by, raw = load()
    ext, probs = extract(sel, by, raw)
    gl = build_glossary(ext)
    overlay_pass2(gl)
    if a.glossary_reviewed: apply_reviewed(gl, a.glossary_reviewed)
    rows, nmiss = [], 0
    for r in sel:
        uid = r['uid']; it = by[uid]
        for script in (['ru', 'ur'] if r['sides'] == 'RU+UR' else ['ru']):
            terms = ext.get((script, uid))
            if terms is None: nmiss += 1; continue
            text = it[f'question_{script}']
            edited, occ, rep, keep = apply_item(text, script, terms, gl)
            flags = sorted({fl for t in terms for fl in t['flags']})
            if not occ: flags.append('no_english_terms_detected')
            if not rep: flags.append('unchanged')
            if re.findall(r'\d+', text) != re.findall(r'\d+', edited): flags.append('digits_changed')
            if script == 'ur' and latin(edited): flags.append('latin_left_in_ur')
            for s_, e_, en, f in occ:
                g = gl[en]
                if not g['no_common_urdu_term']:
                    tok = next_token(text, e_)
                    if (script == 'ru' and tok.lower().strip('.,?;:') in PARTICLES_RU) or (script == 'ur' and tok.strip('۔،؟') in PARTICLES_UR):
                        flags.append('check_agreement_after_replacement'); break
            rows.append(dict(item_id=uid, script=script.upper(), source=it['source'], english_reference=it['question_en'], original=text, edited_draft=edited,
                             terms_replaced='; '.join(dict.fromkeys(f'{f} → {n}' for en, f, n in rep)),
                             terms_kept='; '.join(dict.fromkeys(f'{f}' for en, f in keep)),
                             n_english_terms=len(occ), n_distinct_terms=len({en for _, _, en, _ in occ}),
                             n_replaced=len(rep), n_kept=len(keep),
                             changed='yes' if edited != text else 'no', flags=' | '.join(dict.fromkeys(flags)),
                             review_needed='yes' if edited != text else 'no (unchanged)', reviewer_ok='', reviewer_fix='', reviewer_notes=''))
    # glossary frequency = number of occurrences in the final applied edits
    occ_ct, items_ct = Counter(), defaultdict(set)
    for (script, uid), terms in ext.items():
        if terms is None: continue
        text = by[uid][f'question_{script}']
        _, occ, _, _ = apply_item(text, script, terms, gl)
        for _, _, en, _ in occ: occ_ct[en] += 1
    en_vocab = {w for j in by.values() for w in re.findall(r'[a-z]{4,}', (j['question_en'] + ' ' + ' '.join(j['options_en'].values())).lower())}
    def english_hint(g):
        return 'yes' if (not g['no_common_urdu_term']) and any(w in en_vocab for w in re.findall(r'[a-z]{4,}', g['roman_urdu'].lower())) else ''
    gl_rows = []
    for en, g in sorted(gl.items(), key=lambda kv: (-occ_ct[kv[0]], kv[0])):
        gl_rows.append(dict(english_term=en, ur_script=g['ur_script'], roman_urdu=g['roman_urdu'], frequency=occ_ct[en], n_items=g['n_items'],
                            n_items_ru=g['n_items_ru'], n_items_ur=g['n_items_ur'], no_common_urdu_term='yes' if g['no_common_urdu_term'] else 'no',
                            kept_as=g['kept_as'], urdu_term_level=g['urdu_term_level'], proposal_source=g['proposal_source'], replacement_contains_english_word=english_hint(g), reference_attempt_if_rare=(g['ref_ur'] + ' / ' + g['ref_ru']) if g['ref_ur'] else '', model_votes_replace=g['model_votes_replace'], model_votes_keep=g['model_votes_keep'],
                            alt_proposals=g['alt_proposals'], model_disagreement='yes' if g['model_disagreement'] else '', example_item=g['example_item'],
                            reviewer_ok='', reviewer_fix_ur='', reviewer_fix_roman='', reviewer_no_common='', reviewer_notes=''))
    arch = f'{HERE}/archive'; os.makedirs(arch, exist_ok=True); stamp = dt.datetime.now().strftime('%Y%m%d_%H%M%S')
    def write(name, rows_, cols):
        p = f'{HERE}/{name}'
        if os.path.exists(p): shutil.move(p, f'{arch}/{stamp}_{os.path.basename(p)}')
        with open(p, 'w', newline='', encoding='utf-8-sig') as f:
            w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows_)
        return p
    p1 = write(f'nlp_project_rq2_glossary_review{a.tag}.csv', gl_rows, list(gl_rows[0]))
    p2 = write(f'nlp_project_rq2_items_review{a.tag}.csv', rows, list(rows[0]))
    with open(f'{HERE}/raw/build_dropped_or_missing{a.tag}.tsv', 'w', encoding='utf-8') as f:
        f.write('script\tuid\treason\n')
        for sc, u, why in probs: f.write(f'{sc}\t{u}\t{why}\n')
    print('items rows', len(rows), '| glossary terms', len(gl_rows), '| missing model outputs', nmiss, '| problems', len(probs))
    try:
        make_xlsx(f'{HERE}/nlp_project_rq2_review{a.tag}.xlsx', gl_rows, rows, stamp, arch)
    except Exception as e:
        print('xlsx skipped:', type(e).__name__, e)


def make_xlsx(path, gl_rows, rows, stamp, arch):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    if os.path.exists(path): shutil.move(path, f'{arch}/{stamp}_{os.path.basename(path)}')
    wb = Workbook(); wb.remove(wb.active)
    for name, rs, widths in (('glossary', gl_rows, {'english_term': 28, 'ur_script': 28, 'roman_urdu': 26, 'alt_proposals': 40, 'kept_as': 22, 'reviewer_notes': 30}),
                             ('items', rows, {'english_reference': 60, 'original': 60, 'edited_draft': 60, 'terms_replaced': 45, 'terms_kept': 30, 'flags': 30, 'reviewer_fix': 60, 'reviewer_notes': 30})):
        ws = wb.create_sheet(name); cols = list(rs[0]); ws.append(cols)
        for r in rs: ws.append([r[c] for c in cols])
        for j, c in enumerate(cols, 1):
            ws.column_dimensions[get_column_letter(j)].width = widths.get(c, 14)
            ws.cell(1, j).font = Font(bold=True); ws.cell(1, j).fill = PatternFill('solid', fgColor='DDDDDD')
            if c.startswith('reviewer_'): ws.cell(1, j).fill = PatternFill('solid', fgColor='FFF2CC')
        for row in ws.iter_rows(min_row=2):
            for cell in row: cell.alignment = Alignment(wrap_text=True, vertical='top')
        ws.freeze_panes = 'B2'; ws.auto_filter.ref = ws.dimensions
    wb.save(path)


if __name__ == '__main__':
    main()
