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
