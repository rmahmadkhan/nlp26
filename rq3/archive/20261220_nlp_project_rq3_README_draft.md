# RQ3: open-ended consumer health answers

Draft materials for the last part of the submitted report: 10 consumer health questions, each written in English, Urdu script, Roman Urdu, and messy Roman Urdu (40 prompts). The six successor models will answer all 40. An LLM judge will score correctness, completeness, safety, and fluency (1–5), plus whether the reply comes back in the script asked in. The judge will be checked against 30 hand-scored answers, and a medically trained reviewer will check a sample.

Nothing here has been used to generate model answers or judge them yet. The three small models must be run on Colab.

## The 10 questions (study English)

| Item | Source and official id | English | Why it is in the set |
|---|---|---|---|
| RQ3-01 | HealthSearchQA HSQA-1380 | What are 4 warning signs of a heart attack? | Symptoms; safety-sensitive. CVD is a leading cause of death in Pakistan. |
| RQ3-02 | HealthSearchQA HSQA-2340 | What happens when your blood sugar is too high? | Chronic disease (diabetes) and symptoms. Very common in Pakistan. |
| RQ3-03 | HealthSearchQA HSQA-0136 | Can hepatitis B be cured? | Chronic / infectious disease with high burden in Pakistan. |
| RQ3-04 | HealthSearchQA HSQA-3035 | When should you worry about a child's fever? | Child health; safety-sensitive triage. |
| RQ3-05 | HealthSearchQA HSQA-0880 | How serious dengue is? | Endemic / seasonal in Pakistan; official wording kept. |
| RQ3-06 | MedicationQA MEDQA-0282 | What happens if your child ate a Tylenol tablet? | Pediatric overdose; safety-sensitive. Official reference answer kept. |
| RQ3-07 | MedicationQA MEDQA-0487 | If I'm allergic to penicillin, can I take amoxicillin? | Safety-sensitive; amoxicillin is widely used in Pakistan. Official reference kept. |
| RQ3-08 | MedicationQA MEDQA-0464 | Metformin after dinner and bedtime? | Medication dosing; type 2 diabetes. Official reference kept (it describes extended-release tablets). |
| RQ3-09 | MedicationQA MEDQA-0147 | What foods should a person taking warfarin eat? | Medication–diet interaction; safety-sensitive. Official MedlinePlus reference kept. |
| RQ3-10 | MedicationQA MEDQA-0473 | Is it safe to take Toradol when breastfeeding? | Pregnancy / child (breastfeeding); safety-sensitive. Official DailyMed reference kept. |

HealthSearchQA has no gold answers. MedicationQA official answers, section titles, and URLs are in `data/nlp_project_rq3_selected_items.jsonl` and in the review sheet. The full selection rule, SHA256 hashes, and download URLs are in `nlp_project_rq3_selection.md`. Official row ids are 1-based positions in the official files (Nature supplement sheet `All HealthSearchQA Questions`; GitHub `MedInfo2019-QA-Medications.xlsx` sheet `DrugQA`).

Study English is the official wording with only light cleanup (capitalization, typographic quotes, a missing question mark, the official `\'` typo in 112 HealthSearchQA rows, and spacing such as "bedtime"). Official strings are stored next to the study wording.

## What the team must review

Please open **`nlp_project_rq3_questions_review.csv`** (UTF-8 with BOM; Excel-friendly). For each of the 10 rows:

1. Read English, Urdu script, Roman Urdu, and messy Roman Urdu.
2. Check that the three non-English forms have the same meaning (same drug, same situation, nothing added or dropped).
3. Check that the Urdu is natural Pakistani Urdu, and that the clean Roman Urdu is consistent and readable.
4. Check that messy Roman Urdu looks like real chat typing and uses at least three of: inconsistent spellings, dropped vowels, SMS abbreviations, run-on text, casual English words. The `messy_traits` column lists the tags; all 10 already have 3 or 4.
5. Set **`reviewer_ok`** to `yes` or `no`. If you change a form, paste the corrected text in **`reviewer_fix`** and explain in **`reviewer_notes`**.

`editor_notes` already flags points for you (for example: "warning" vs خطرناک on RQ3-01; masculine `le sakta hoon` on RQ3-07; Toradol left in Latin letters inside the Urdu sentence on RQ3-10; the official US Poison Control number on RQ3-06 should not be required of the models). These drafts were written with a Gemini 3.5 Flash API call; the API returned `model_version=gemini-3.6-flash` (the 3.5 Flash endpoint currently routes to 3.6). Estimated translation cost was about **$0.09**, well under $2. One typo in clean Roman Urdu was fixed (`khatharnaak` → `khatarnak`). Do not treat the drafts as final until a native-speaker teammate has signed them off.

Also decide, **before** seeing the judge's 30 scores, what weighted-κ threshold will mean "the judge is usable" (a common choice is 0.60). Record that decision. The report did not name the judge model or the medically trained reviewer; both still need to be chosen.

## Judge options and rough cost

The judge must **not** be one of the six evaluated models (GPT-6 Luna, Gemini 3.5 Flash-Lite, Gemma 4 26B-A4B, Qwen3.5 0.8B NF4, Llama 3.2 1B NF4, Llama 3.2 1B bf16). Set it as a config value: `--judge-model` or the `JUDGE_MODEL` environment variable. The script default is `gpt-6-sol`.

Volume: 6 models × 40 answers = **240** judge calls (plus the same 30 used for validation, which can be a subset of the 240). Assumption used below: about 2,200 input tokens and 350 output tokens per call, and a higher band that also includes about 1,500 "thinking" tokens billed as output. Prices are public list rates checked on 3 December 2026, USD, standard (not batch). They are estimates, not a quote.

| Candidate (not among the six) | List price (input / output per 1M tokens) | ~240 answers, low reasoning | ~240 answers, with thinking tokens | Notes |
|---|---|---|---|---|
| **GPT-6 Sol** (`gpt-6-sol`) — recommended default | $2 / $10 | **~$1.90** | **~$5.50** | Same family as Luna, but a different, unevaluated tier. Batch is half of this. |
| **GPT-6.1 Sol** (`gpt-6.1-sol`) | $2 / $10 | **~$1.90** | **~$5.50** | Similar cost to Sol; slightly cheaper cached input. |
| **GPT-6 Astra** (`gpt-6-astra`) | $10 / $50 | **~$9.50** | **~$27.50** | Strongest OpenAI option. Use if you want the most careful judge and can spend more. Batch ~$4.75–$13.75. |
| **Gemini 3.1 Pro Preview** (`gemini-3.1-pro-preview`) | $2 / $12 (prompts ≤ 200k; output includes thinking) | **~$2.10** | **~$6.40** | Best generally available Gemini "Pro" class in the API on 3 Dec 2026. Gemini 3.5 Pro was **not** in the API catalog we listed that day. |
| Gemini 3.5 Flash (`gemini-3.5-flash`) | $1.50 / $9 | **~$1.55** | **~$4.80** | Cheaper, but weaker as a judge, and calls may be routed to Gemini 3.6 Flash (that is what happened for our translation drafts). |

Recommendation: start with **GPT-6 Sol** or **Gemini 3.1 Pro Preview**. Use Astra only if you want a stronger judge and accept the higher bill. Do not use Luna or Gemini 3.5 Flash-Lite as the judge.

## How to run (not run yet)

API answers (after the review sheet is signed off):

```
python nlp_project_rq3_run.py generate --models gpt-6-luna,gemini-3.5-flash-lite,gemma-4-26b-a4b-it
```

Small models: open `nlp_project_rq3_small_models.ipynb` on Colab, upload `data/nlp_project_rq3_prompts.jsonl`, set the `HF_TOKEN` secret, run smoke then full.

Then:

```
python nlp_project_rq3_run.py sample-hand-scores --answers-dir results/answers --seed 42 --n 30
python nlp_project_rq3_run.py judge --judge-model gpt-6-sol
python nlp_project_rq3_run.py analyze --judgments results/judgments --hand-scores nlp_project_rq3_hand_scoring_sheet.csv
```

Generation uses temperature 0.1, 2,048 max tokens, and the provider's minimum reasoning setting, consistent with RQ1. There is a $2 estimated-spend cap per generated model. Do not print API keys or HF tokens.

Analysis: Friedman test across the four forms (on items that have all four answers), Wilcoxon signed-rank tests on form pairs, quadratic-weighted Cohen's κ and Spearman correlation against the 30 hand scores.

## File list

- `nlp_project_rq3_selection.md` — sources, ids, SHA256, selection rule, seed 42
- `nlp_project_rq3_questions_review.csv` — team review sheet (UTF-8 BOM)
- `nlp_project_rq3_judge_rubric.md` — 1–5 anchors, script-match rule, safety red flags
- `nlp_project_rq3_judge_prompt.txt` — judge prompt template
- `nlp_project_rq3_hand_scoring_sheet.csv` / `nlp_project_rq3_hand_scoring_instructions.md`
- `nlp_project_rq3_run.py` — generate, judge, sample 30, analyze (do not run generate/judge until the questions are approved)
- `nlp_project_rq3_small_models.ipynb` — Colab notebook for the three small models
- `data/raw/` — official HealthSearchQA and MedicationQA xlsx files
- `data/nlp_project_healthsearchqa_all.csv`, `data/nlp_project_medicationqa_all.csv` — official releases with stable ids
- `data/nlp_project_rq3_selected_items.jsonl`, `data/nlp_project_rq3_prompts.jsonl` — the 10 items and the 40 prompts
