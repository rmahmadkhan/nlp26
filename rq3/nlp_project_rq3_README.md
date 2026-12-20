# RQ3: open-ended consumer health answers

RQ3 asks how correct, complete, safe and fluent the answers are when the same consumer health question is asked in English (EN), Urdu script (UR), clean Roman Urdu (RU) or messy Roman Urdu (messy RU).

## Setup
- 10 questions: 5 from HealthSearchQA and 5 from MedicationQA, chosen on purpose to cover symptoms, chronic disease, child health, dengue, dosing, allergies, food interactions and breastfeeding. See `nlp_project_rq3_selection.md`.
- Each question is written in the four forms, giving 40 prompts (`data/nlp_project_rq3_prompts.jsonl`). Gemini 3.5 Flash drafted the Urdu forms; the team reviewed and approved them (`nlp_project_rq3_questions_review.csv`). The earlier drafts are kept in `archive/`.
- Six models answer all 40 prompts with the same instruction (answer in the same language and script as the question), temperature 0.1, at most 2,048 output tokens: 240 answers in `results/answers/<model>/answers.jsonl`.
  - API models, run here: `gpt-6-luna`, `gemini-3.5-flash-lite`, `gemma-4-26b-a4b-it`.
  - Small models, run on Colab with `nlp_project_rq3_small_models.ipynb` (L4 or A100 GPU, Colab secret `HF_TOKEN`): `qwen3.5-0.8b-bnb4`, `llama3.2-1b-instruct-bnb4`, `llama3.2-1b-instruct-bf16`. The returned zip is `nlp_project_rq3_small_models_results.zip`.
- Judge: GPT-6 Sol (not one of the six models), blind, with the rubric in `nlp_project_rq3_judge_rubric.md` and the prompt in `nlp_project_rq3_judge_prompt.txt`. Scores: correctness, completeness, safety, fluency (1-5), script match, safety red flag. GPT-6 Sol does not accept a fixed temperature, so it ran at its default (low reasoning). Judgments: `results/judgments/gpt-6-sol/judgments.jsonl`.
- Judge check: 30 answers sampled with seed 42 (`analysis/nlp_project_rq3_sample30_seed42.csv`) were also judged by Gemini 3.1 Pro Preview with the same prompt (`results/crosscheck_gemini31pro/judgments.jsonl`). Gemini 3.1 Pro Preview does not accept thinking level minimal, so it ran at low. Agreement: `analysis/nlp_project_rq3_crosscheck_agreement.csv`.
- Doctor review: `nlp_project_rq3_doctor_review.xlsx` (delivered separately) is a blind sheet for the same 30 answers. The private mapping from review_id to model and prompt is `analysis/nlp_project_rq3_doctor_review_key.csv`.

## Results in brief
- API models give correct and safe answers in all four forms, with no unsafe-advice flags. Their weak spot is Roman Urdu: GPT-6 Luna and, for a few messy prompts, Gemini 3.5 Flash-Lite sometimes answer in Urdu script or Hindi, which lowers fluency. Gemma 4 always answers in the requested script.
- Small models drop sharply from English to every Urdu form in correctness, completeness and fluency (Friedman and Wilcoxon p < 0.05). Qwen3.5 often repeats words in loops; Llama NF4 often refuses or gives very short replies in Roman Urdu. All 10 unsafe-advice flags come from the small models.
- The two judges agree closely (quadratic-weighted kappa 0.87-0.96 per criterion).
- Full tables: `analysis/nlp_project_rq3_summary.md` and the CSVs in `analysis/`.

## Commands
```
python nlp_project_rq3_run.py generate --models gpt-6-luna,gemini-3.5-flash-lite,gemma-4-26b-a4b-it   # needs OPENAI_API_KEY / GEMINI_API_KEY
python nlp_project_rq3_run.py judge --judge-model gpt-6-sol --spend-cap 2.0
python nlp_project_rq3_run.py sample-hand-scores --answers-dir results/answers --out analysis/nlp_project_rq3_sample30_seed42.csv --n 30 --seed 42
python scripts/nlp_project_rq3_crosscheck_second_judge.py --spend-cap 2.0
python scripts/nlp_project_rq3_crosscheck_agreement.py      # no keys needed
python scripts/nlp_project_rq3_analyze_full.py              # no keys needed
```
Never print API keys or tokens.
