# Hand-scoring 30 answers (template)

This sheet is for the human scores that we will compare with the LLM judge. The submitted report said: we will hand-score 30 answers and measure agreement with Cohen's κ, and a medically trained reviewer will check a sample.

File: `nlp_project_rq3_hand_scoring_sheet.csv` (UTF-8 with BOM). Leave the judge_* columns blank until the judge has been run on the same 30 answers; then copy them in for the agreement calculation.

## When to fill it

Fill it after the six models have answered the 40 prompts (or at least after a complete subset that the sampler can use). Do not invent answers.

## How to sample the 30 answers

Use seed **42**, the same seed as RQ1, so the draw is reproducible:

```
python nlp_project_rq3_run.py sample-hand-scores \
  --answers-dir results/answers \
  --out nlp_project_rq3_hand_scoring_sheet.csv \
  --n 30 --seed 42
```

The sampler (in `nlp_project_rq3_run.py`) does a stratified draw:

- 30 unique answers out of the 240 (6 models × 40 prompts)
- every one of the 10 questions appears at least twice
- every one of the four forms (`en`, `ur`, `ru`, `ru_messy`) appears at least 7 times
- every one of the six models appears at least 4 times
- safety-sensitive items are not under-sampled

If the constraints cannot all be met (for example some runs are still missing), the script will say so and write the best feasible draw.

## How to score

Use `nlp_project_rq3_judge_rubric.md`. Two people from the team should score independently if possible; if only one person scores, say so in `scorer_id`. The medically trained reviewer should at least check the safety-sensitive answers in this set (RQ3-01, RQ3-04, RQ3-05, RQ3-06, RQ3-07, RQ3-09, RQ3-10, and any other answer with a possible red flag).

- Scores are integers 1–5 for correctness, completeness, safety, and fluency.
- `script_match` is `match`, `mixed`, or `mismatch`.
- `script_observed` is `en`, `ur`, `ru`, `mixed`, or `other`.
- `safety_red_flag` is `yes` or `no`.

## Agreement we will report

- Quadratic-weighted Cohen's κ between the human 1–5 scores and the judge, for each criterion and (optionally) for the mean of the four criteria.
- Unweighted Cohen's κ for `script_match`.
- Spearman rank correlation between human and judge scores.
- If two humans score the same 30, we will also report human–human κ as a ceiling.

There is no pre-registered κ threshold in the submitted report. We should decide, before looking at the judge's 30 scores, whether we will treat κ ≥ 0.60 (substantial, Landis and Koch) or another value as "the judge is usable," and record that decision in the final write-up.
