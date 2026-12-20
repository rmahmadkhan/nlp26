# NLP project RQ2 (code-mixing): drafts for team review

Status: **drafts only.** No model has been evaluated on the edited questions. Gemini 3.5 Flash (not Flash-Lite, which is one of the six evaluated models)
proposed the terms and Urdu replacements; the team must review them before anything is run.

## What is here
| file | what |
|---|---|
| `rq2_selected_items.csv` | the 300 chosen items (tier, which sides are drafted) |
| `rq2_selection_rule.md` | the selection rule and why |
| `nlp_project_rq2_glossary_review.csv` | **review this first**: one row per English term (742 terms): proposed Urdu script + Roman Urdu, frequency, level, `no_common_urdu_term` |
| `nlp_project_rq2_items_review.csv` | **review second**: 568 rows (300 RU + 268 UR): `original`, `edited_draft`, terms replaced/kept, counts, flags |
| `nlp_project_rq2_review.xlsx` | the same two sheets as one Excel file (UTF-8, wrapped text, filters, review columns in yellow) |
| `raw/` | every raw model output (prompts, JSON, token usage), the 4 early smoke tests, and the build log of dropped terms |
| `scripts/` | all code (below) |
| `nlp_project_rq2_small_models.ipynb` | Colab notebook for the 3 small models (prepared, not run) |

CSV files have a UTF-8 BOM so Excel shows Urdu correctly. Fill the yellow `reviewer_*` columns.

## How the drafts were made
1. `scripts/nlp_project_rq2_select.py`: choose items (seed 42).
2. `scripts/nlp_project_rq2_draft_terms.py`: Gemini 3.5 Flash (temperature 0.1, thinking low, JSON schema output, 4 questions per call) lists the English medical terms in each RU / UR question (exact text forms) with an Urdu proposal or "no common Urdu term". 142 calls.
3. The per-question pass was very conservative (it kept English for 77% of terms, even blood pressure), so `scripts/nlp_project_rq2_glossary_second_pass.py` asks once per **term** for the best Urdu rendering and a level (common / understood / rare), and `scripts/nlp_project_rq2_glossary_native_pass.py` asks whether a native (non-English-origin) term exists when the proposal was only a transliteration (cancer -> سرطان, surgery -> جراحی).
4. `scripts/nlp_project_rq2_build_review.py`: builds the glossary and the edited drafts **mechanically**: each detected term form is replaced by the glossary entry and nothing else in the question changes, so a term is replaced identically everywhere. A term is replaced in the drafts only if the level is common/understood; otherwise English is kept and recorded (`no_common_urdu_term = yes`, with `urdu_term_level` rare or loanword_only).

## Review workflow (important order)
1. **Glossary** (`nlp_project_rq2_glossary_review.csv`). For each row: `reviewer_ok` = Y/N; if the Urdu is wrong give `reviewer_fix_ur` and `reviewer_fix_roman`; if the term should stay English put Y in `reviewer_no_common`. Check `no_common_urdu_term = yes` rows only if you know a common Urdu word (the 66 `loanword_only` rows are the likeliest candidates). Rows with `replacement_contains_english_word = yes` or `model_disagreement = yes` need a closer look.
2. Rebuild the drafts from the reviewed glossary: `python scripts/nlp_project_rq2_build_review.py --glossary-reviewed nlp_project_rq2_glossary_review_REVIEWED.csv` (old sheets are archived to `archive/`, never overwritten). This makes the item drafts consistent with the team's decisions.
3. **Items** (`nlp_project_rq2_items_review.csv`): only rows with `review_needed = yes` (362). Check that only the terms changed and the sentence is still grammatical (particles ka/ki/ke after a replaced term: flag `check_agreement_after_replacement`) and the meaning is unchanged. `reviewer_ok` = Y, or put the full corrected question in `reviewer_fix`. Rows with `changed = no` (206) have nothing to edit.
4. `python scripts/nlp_project_rq2_prepare_edited.py --items <reviewed items csv> --out rq2_inputs` writes the model inputs (changed questions only, plus the original-question control) and `nlp_project_rq2_inputs.zip`. Unreviewed rows are excluded unless `--accept-all-drafts` (dry runs only).

## Running (not done yet)
* API models: `python scripts/nlp_project_rq2_run_api.py --inputs rq2_inputs --outdir results_rq2_edited [--rerun-originals] [--smoke 5]` (reuses the package's `run_eval.py`, prompts, parser v2 and the exact RQ1 settings; needs `OPENAI_API_KEY` / `GEMINI_API_KEY`).
* Small models: open `nlp_project_rq2_small_models.ipynb` in Colab (L4/A100), upload `nlp_project_rq2_inputs.zip`, Run all. Needs the `HF_TOKEN` Colab secret. Download the results zip.
* Analysis: `python scripts/nlp_project_rq2_analyze.py --pkg <replication package> --edited results_rq2_edited --inputs rq2_inputs --out rq2_analysis [--original-rerun results_rq2_edited_original_rerun]`.
  Gives accuracy original vs edited (paired bootstrap CI, exact McNemar), whether the RU-UR (and EN-RU, EN-UR) gap shrinks (bootstrap CI), and accuracy by number of English terms (bins, Spearman, logistic regression with log question length as control).
  The analysis code was tested only on synthetic data made by perturbing the RQ1 answers (in /tmp, not part of this folder). It has never seen real RQ2 results.

## Design notes and caveats to put in the report
* Only the question **stem** is edited. Options are unchanged (they are the answer choices; changing them could change which option is correct). Many options still contain English or transliterated terms.
* Original arm = the RQ1 answers. Sampling at temperature 0.1 means the original and edited answers differ a little by chance even on identical text; `--rerun-originals` (API) / `RERUN_ORIGINALS` (notebook) re-asks the original wording of the changed items in the same setup and the analysis can use it as the baseline (`--original-rerun`). Recommended for the small models because bf16 and batch composition also move answers. Unchanged questions are not re-run (identical prompt).
* The UR side is drafted only for the 268 items whose released Urdu question is complete; the 32 tier-2 items are RU only (their Urdu question is cut off in the release, so an edited version is not comparable). RU-UR gap analysis uses the 268 items that have both sides.
* Term detection and "no common Urdu term" decisions come from one LLM (Gemini 3.5 Flash). It is from the same family as an evaluated model (Gemini 3.5 Flash-Lite): say so in the report. Known weak spots: lay terms that change the meaning (influenza -> زکام is the common cold; hemoptysis -> "khoon ki ulti" is vomiting blood), renderings that are still English loanwords (radiograph -> ایکس رے), and descriptive phrases ("hadi ka tootna" for fracture). The glossary review exists to catch these.
* Original data quirk: some released Urdu questions contain broken mixed-script words (e.g. "اینtagonist"); the edit keeps such text as is unless a term replacement covers it.
* No keys are stored anywhere in this folder.

## Update 14 Dec 2026: single reviewer + cross-model check (glossary v2)

Ahmad decided that only **one native speaker** reviews RQ2, in about 1 hour, instead of a full team review. RQ3 is on hold.

**Process**
1. **Cross-model check of the glossary.** `scripts/nlp_project_rq2_crosscheck_glossary.py` sent all 742 terms (412 replacements + 330 keeps) to **GPT-6.1 Terra** (`gpt-6.1-terra`, OpenAI, a different family from the Gemini proposer), 25 terms per call, with example questions. For each term it returned agree/disagree, a suggested action (keep proposal / keep English / use replacement), a suggested Urdu + Roman Urdu, a confidence and a reason. Raw output: `raw/nlp_project_rq2_crosscheck_glossary_raw.jsonl`. Full table: `nlp_project_rq2_crosscheck_glossary_results.csv`.
   Result: the checker **disagreed on 243 terms** (216 of the 412 replacements, 27 of the 330 keeps). Many disagreements are about style (a more colloquial wording) or about loanwords.
2. **Auto-fixes.** 70 clear errors were fixed: wrong meaning, malformed or misspelt Urdu, Roman Urdu that did not match the script, replacements that were still English where a real Urdu word exists, and one kept term with a common Urdu name. Each fix was checked by hand against the checker's suggestion; where the suggestion was worse or context-specific, our own correction was used (e.g. hypertension -> بلند فشار خون, inguinal -> جانگھ کا). Log: `nlp_project_rq2_v2_glossary_changelog.csv`.
   Examples: influenza زکام -> kept in English (زکام = common cold); hemoptysis خون کی الٹی -> کھانسی میں خون آنا; radiograph ایکس رے -> kept in English (ایکس رے is the English word); enzyme خمیرہ -> kept in English; neonate نوخیز بچہ -> نوزائیدہ بچہ; scaling دانتوں کی صفائی -> جلد پر چھلکے بننا (skin); master gland -> kept in English (it gave away the answer); "X کا کینسر" -> "X کا سرطان".
3. **Glossary v2 and rebuild.** The fixes were written as reviewer columns into `v2_work/nlp_project_rq2_glossary_v2_autofix_input.csv`, and the existing builder rebuilt everything with a new tag, so v1 was not touched:
   `python scripts/nlp_project_rq2_build_review.py --glossary-reviewed v2_work/nlp_project_rq2_glossary_v2_autofix_input.csv --tag _v2`
   Outputs: `nlp_project_rq2_glossary_review_v2.csv` (copy: `nlp_project_rq2_glossary_v2.csv`), `nlp_project_rq2_items_review_v2.csv`, `nlp_project_rq2_review_v2.xlsx`. v2 glossary: 404 replaced, 338 kept. v2 items: 352 changed rows (was 362).
4. **Agreement check.** `scripts/nlp_project_rq2_crosscheck_agreement.py` sent the 262 v2 rows flagged `check_agreement_after_replacement` (260 of them changed) to the same checker, as short snippets around each replacement. Raw: `raw/nlp_project_rq2_crosscheck_agreement_raw.jsonl`. The checker marked 161 rows as problems. Only clear grammar fixes were applied (ka/ki/ke and wala agreement, oblique forms before postpositions, plural/gender agreement, duplicated words), each checked by hand; rewrites and doubtful suggestions were not applied. 148 rows were fixed. Log: `nlp_project_rq2_v2_agreement_changelog.csv`; all verdicts: `nlp_project_rq2_crosscheck_agreement_results.csv`.
   Final edited items: **`nlp_project_rq2_items_v2.csv`** (edited_draft = after agreement fixes; edited_v2_mechanical = before). 351 rows changed (one row became identical to the original after its fix).
   Note: an OpenAI Batch job was started for 5 of the 6 agreement calls to save cost, but it stalled; it was cancelled and all 5 were re-run synchronously. The batch results could not be downloaded, but completed batch requests may still be billed (batch price is half).
5. **Slim review workbook: `nlp_project_rq2_slim_review.xlsx`** (built by `scripts/nlp_project_rq2_make_slim_review.py`).
   - `instructions`: plain-English instructions.
   - `terms`: 46 rows = 36 unresolved disagreements (chosen by frequency and substance; v1 kept meanwhile) + 10 non-obvious auto-fixes to confirm.
   - `spot_check`: 30 changed rows sampled with seed 42 from the 351 changed rows in `nlp_project_rq2_items_v2.csv`.
   The other 137 disagreements were not adopted and are not in the sheet (mostly style preferences or low-frequency terms); they are listed with `v2_status = disagree_not_adopted` in `nlp_project_rq2_crosscheck_glossary_results.csv`.

**After the reviewer returns the slim workbook:** apply `reviewer_fix` from the `terms` sheet to the glossary (same format as `--glossary-reviewed`, rebuild with a new tag), re-apply the agreement fixes, apply `reviewer_fix` from `spot_check` to those rows, then `nlp_project_rq2_prepare_edited.py`. No evaluation has been run.

**Limitations to mention in the report**
* The term proposer (Gemini 3.5 Flash) is from the same model family as one of the evaluated models (Gemini 3.5 Flash-Lite).
* The glossary and edits were reviewed by **one native speaker**, supported by an automatic cross-check with a model from another family (GPT-6.1 Terra). The single reviewer saw only the disagreements, selected auto-fixes and a 30-row spot check, not every term or row.

## Update 19 Dec 2026: RQ2 completed without a human reviewer

Ahmad decided on 19 Dec 2026 to finish RQ2 without a human reviewer, and to use one more automated check of all edited questions instead.

**Final automated check.** `scripts/nlp_project_rq2_finalcheck.py` sent all 351 changed rows of `nlp_project_rq2_items_v2.csv` (original vs edited question, with the English question as reference) to **GPT-6.2 Sol** (`gpt-6.2-sol`, OpenAI, a different family from the Gemini 3.5 Flash proposer), 12 rows per call. For each row it returned whether the meaning was preserved, whether the replaced terms were medically equivalent, whether the grammar was right (ka/ki/ke, agreement), and a corrected version. Raw output: `raw/nlp_project_rq2_finalcheck_raw.jsonl`. All verdicts: `nlp_project_rq2_finalcheck_results.csv`. The checker marked 263 of 351 rows as problems, but most flags were rewrites of wording inherited from the release or style preferences.

**Fixes.** Only clear, verifiable fixes were applied, each checked by hand: `scripts/nlp_project_rq2_apply_finalcheck.py`. Log: `nlp_project_rq2_finalcheck_changelog.csv` (124 fixes on 118 rows): 61 medical-term fixes, 48 grammar/agreement fixes, 10 duplicated words, 3 spelling, 2 options that had been changed by mistake (restored).
Examples: vital signs "buniadi alamat" -> "hayati alamat"; larynx "halaq" -> "hanjaray"; sperm "mani" -> kept "sperm"; herpes zoster "chambal" -> kept "herpes zoster"; "deewar deewar" -> "deewar"; "طبی آزمائش میں" -> "طبی آزمائشوں میں".

**Final items: `nlp_project_rq2_items_final.csv`.** 331 changed versions (176 Roman Urdu + 155 Urdu script). 20 rows became identical to the original because a wrong replacement was put back to the English term.

**Inputs.** Prepared with the unreviewed drafts accepted on purpose, because no human review was done:
```
python scripts/nlp_project_rq2_prepare_edited.py --items nlp_project_rq2_items_final.csv --accept-all-drafts --out rq2_inputs_final --zip nlp_project_rq2_inputs_final.zip
```
`--accept-all-drafts` was written for dry runs, but here it is an intentional decision: the drafts are the final versions after the automated checks. Rows are marked `draft_unreviewed` in `rq2_inputs_final/rq2_item_meta.csv`.

**Runs.**
```
python scripts/nlp_project_rq2_run_api.py --inputs rq2_inputs_final --outdir results_rq2_edited --rerun-originals
python scripts/nlp_project_rq2_analyze.py --pkg <replication package> --edited results_rq2_edited --inputs rq2_inputs_final --out rq2_analysis_final_rerun_baseline --original-rerun results_rq2_edited_original_rerun
python scripts/nlp_project_rq2_analyze.py --pkg <replication package> --edited results_rq2_edited --inputs rq2_inputs_final --out rq2_analysis_final_vs_rq1
```
Small models: `nlp_project_rq2_small_models_final.ipynb` (same code as the earlier notebook; only the description and the upload prompt now name the final inputs) with `nlp_project_rq2_inputs_final.zip`. Steps: `nlp_project_rq2_colab_steps.md`.

**Results (all six models, rerun control as baseline).** No difference between original and edited is significant (all exact McNemar p >= 0.065). Changes range from -3.36 to +2.61 points for the API models and from -1.67 to +2.67 points for the small models (all small-model p >= 0.268). The RU-UR gap does not change significantly for any model or prompt. The small models ran on Colab; the earlier API-only analysis is in `archive/`.

**Limitations added.** No human or medical reviewer checked the edits. The proposer (Gemini 3.5 Flash) is from the same family as Gemini 3.5 Flash-Lite. Only the question stem was edited; options are unchanged.
