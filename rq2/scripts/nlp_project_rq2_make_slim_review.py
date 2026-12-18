#!/usr/bin/env python3
"""Build the slim single-reviewer workbook nlp_project_rq2_slim_review.xlsx (refuses to overwrite an existing file)."""
import csv, json, os, random, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, f'{HERE}/v2_work')
import decisions as d, review_selection as rs
OUT = f'{HERE}/nlp_project_rq2_slim_review.xlsx'
if os.path.exists(OUT): sys.exit(f'{OUT} exists; not overwriting')

g1 = {x['english_term']: x for x in csv.DictReader(open(f'{HERE}/nlp_project_rq2_glossary_review.csv', encoding='utf-8-sig'))}
g2 = {x['english_term']: x for x in csv.DictReader(open(f'{HERE}/nlp_project_rq2_glossary_review_v2.csv', encoding='utf-8-sig'))}
chk = json.load(open(f'{HERE}/v2_work/checker_by_term.json'))
ctx = json.load(open(f'{HERE}/v2_work/term_contexts.json'))
items = list(csv.DictReader(open(f'{HERE}/nlp_project_rq2_items_v2.csv', encoding='utf-8-sig')))

def show(g):
    return ('(kept in English)', '(kept in English)') if g['no_common_urdu_term'] == 'yes' else (g['ur_script'], g['roman_urdu'])

def example(e):
    c = ctx.get(e, {'ru': [], 'ur': []})
    q = (c['ru'] or c['ur'])
    return q[0]['en'].strip().replace('\n', ' ')[:220] if q else ''

terms = []
for e in rs.REVIEW:
    a, b, t = g1[e], g2[e], chk[e]
    pu, pr = show(b)
    sug = '(keep English)' if t['suggested_action'] == 'keep_english' else f"{t['suggested_ur']} / {t['suggested_ru']}"
    terms.append(dict(term=e, status='two models disagree (v1 kept)', frequency=a['frequency'], proposed_ur=pu, proposed_ru=pr,
                      v1_proposal='', checker_suggestion=sug, reason=t['reason'], example_english_question=example(e), reviewer_ok='', reviewer_fix=''))
for e in rs.CONFIRM:
    a, b, t = g1[e], g2[e], chk[e]
    pu, pr = show(b); v1u, v1r = show(a)
    sug = '(keep English)' if t['suggested_action'] == 'keep_english' else f"{t['suggested_ur']} / {t['suggested_ru']}"
    terms.append(dict(term=e, status='auto-fixed, please confirm', frequency=a['frequency'], proposed_ur=pu, proposed_ru=pr,
                      v1_proposal=f'{v1u} / {v1r}', checker_suggestion=sug, reason='Auto-fix: ' + d.AUTO[e][3] + '. Checker: ' + t['reason'],
                      example_english_question=example(e), reviewer_ok='', reviewer_fix=''))

changed = [x for x in items if x['changed'] == 'yes']
pick = random.Random(42).sample(changed, 30)
spot = [dict(item_id=x['item_id'], script=x['script'], english_reference=x['english_reference'], original=x['original'], edited=x['edited_draft'],
             terms_replaced=x['terms_replaced'], reviewer_ok='', reviewer_fix='') for x in pick]

wb = Workbook(); wb.remove(wb.active)
Y = PatternFill('solid', fgColor='FFF2CC'); H = PatternFill('solid', fgColor='DDDDDD')
def sheet(name, rows, cols, widths):
    ws = wb.create_sheet(name); ws.append(cols)
    for r in rows: ws.append([r[c] for c in cols])
    for j, c in enumerate(cols, 1):
        ws.column_dimensions[get_column_letter(j)].width = widths.get(c, 14)
        ws.cell(1, j).font = Font(bold=True); ws.cell(1, j).fill = Y if c.startswith('reviewer_') else H
    for row in ws.iter_rows(min_row=2):
        for cell in row: cell.alignment = Alignment(wrap_text=True, vertical='top')
    ws.freeze_panes = 'B2'; ws.auto_filter.ref = ws.dimensions
    dv = DataValidation(type='list', formula1='"Y,N"', allow_blank=True); ws.add_data_validation(dv)
    col = get_column_letter(cols.index('reviewer_ok') + 1); dv.add(f'{col}2:{col}{len(rows) + 1}')
    return ws

wi = wb.create_sheet('instructions')
lines = [
 ('RQ2 slim review: one native Urdu speaker, about 1 hour', True),
 ('', False),
 ('Background: RQ2 checks whether models answer Urdu / Roman Urdu medical questions differently when the English medical terms inside them are replaced by Urdu words.', False),
 ('A first model (Gemini) proposed the Urdu replacements. A second model from another family (GPT-6.1 Terra) then checked all 742 terms, and clear mistakes were fixed automatically.', False),
 ('You only need to look at the cases where the two models disagree, a few fixes we want confirmed, and 30 random edited questions.', False),
 ('', False),
 ('Sheet "terms" (%d rows):' % len(terms), True),
 ('  - proposed_ur / proposed_ru = what is currently used in the edited questions (Urdu script / Roman Urdu). "(kept in English)" means the English term is left as it is.', False),
 ('  - checker_suggestion = what the second model suggested instead.', False),
 ('  - status = "two models disagree (v1 kept)": nothing was changed; or "auto-fixed, please confirm": we changed it, and v1_proposal shows the old version.', False),
 ('  - reviewer_ok: Y if proposed_ur / proposed_ru is a correct, natural Urdu equivalent with the same meaning (or if keeping English is right). Otherwise N.', False),
 ('  - reviewer_fix: if N, write the better Urdu (and Roman Urdu), or write KEEP ENGLISH.', False),
 ('  - A replacement that is only the English word in Urdu letters (e.g. ایکس رے) does not count as an Urdu equivalent.', False),
 ('', False),
 ('Sheet "spot_check" (30 rows):' , True),
 ('  - Compare original and edited. reviewer_ok = Y if only English medical terms were replaced, the meaning is the same, and the sentence is grammatical.', False),
 ('  - If N, write the corrected full question in reviewer_fix.', False),
 ('', False),
 ('Please do not edit any other column. Save the file and send it back.', False),
]
for i, (t, b) in enumerate(lines, 1):
    c = wi.cell(i, 1, t); c.alignment = Alignment(wrap_text=True, vertical='top'); c.font = Font(bold=b, size=12 if i == 1 else 11)
wi.column_dimensions['A'].width = 140

sheet('terms', terms, ['term', 'status', 'frequency', 'proposed_ur', 'proposed_ru', 'v1_proposal', 'checker_suggestion', 'reason', 'example_english_question', 'reviewer_ok', 'reviewer_fix'],
      {'term': 26, 'status': 24, 'proposed_ur': 26, 'proposed_ru': 26, 'v1_proposal': 26, 'checker_suggestion': 34, 'reason': 55, 'example_english_question': 55, 'reviewer_fix': 30})
sheet('spot_check', spot, ['item_id', 'script', 'english_reference', 'original', 'edited', 'terms_replaced', 'reviewer_ok', 'reviewer_fix'],
      {'item_id': 30, 'english_reference': 60, 'original': 60, 'edited': 60, 'terms_replaced': 40, 'reviewer_fix': 60})
wb.move_sheet('instructions', offset=-2)
wb.save(OUT)
print('terms', len(terms), '(disagree', len(rs.REVIEW), ', confirm autofix', len(rs.CONFIRM), ') | spot_check', len(spot), 'of', len(changed), 'changed rows | instructions', len(lines))
import collections
print(collections.Counter(s['script'] for s in spot))
