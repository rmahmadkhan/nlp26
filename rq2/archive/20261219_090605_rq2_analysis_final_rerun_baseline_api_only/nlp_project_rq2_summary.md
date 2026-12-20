# RQ2 summary: original vs edited questions

## Accuracy
| model | cond | script | n_items | n_changed | acc_original | acc_edited | diff | ci_lo | ci_hi | p_mcnemar |
|---|---|---|---|---|---|---|---|---|---|---|
| GPT-6 Luna | zero-shot | RU | 300 | 176 | 77.67 | 76.33 | -1.33 | -4.0 | 1.33 | 0.4545 |
| GPT-6 Luna | zero-shot | UR | 268 | 155 | 78.36 | 76.12 | -2.24 | -4.85 | 0.37 | 0.1796 |
| GPT-6 Luna | CoT | RU | 300 | 176 | 77.67 | 77.67 | 0.0 | -2.67 | 2.67 | 1.0 |
| GPT-6 Luna | CoT | UR | 268 | 155 | 76.49 | 79.1 | 2.61 | 0.37 | 5.22 | 0.0654 |
| Gemini 3.5 FL | zero-shot | RU | 300 | 176 | 77.67 | 75.0 | -2.67 | -5.67 | 0.33 | 0.1338 |
| Gemini 3.5 FL | zero-shot | UR | 268 | 155 | 70.9 | 71.27 | 0.37 | -2.61 | 3.36 | 1.0 |
| Gemini 3.5 FL | CoT | RU | 300 | 176 | 80.0 | 80.67 | 0.67 | -1.33 | 3.0 | 0.7744 |
| Gemini 3.5 FL | CoT | UR | 268 | 155 | 78.36 | 78.36 | 0.0 | -2.24 | 2.24 | 1.0 |
| Gemma 4 26B-A4B | zero-shot | RU | 300 | 176 | 65.67 | 67.67 | 2.0 | -1.0 | 5.0 | 0.2632 |
| Gemma 4 26B-A4B | zero-shot | UR | 268 | 155 | 52.99 | 55.6 | 2.61 | -0.75 | 6.34 | 0.21 |
| Gemma 4 26B-A4B | CoT | RU | 300 | 176 | 69.0 | 67.33 | -1.67 | -5.0 | 1.67 | 0.4244 |
| Gemma 4 26B-A4B | CoT | UR | 268 | 155 | 67.16 | 63.81 | -3.36 | -7.46 | 0.75 | 0.1496 |

## Gaps (positive shrink = gap smaller after editing)
| model | cond | gap | n_items | gap_original | gap_edited | shrink | ci_lo | ci_hi | shrinks_significantly |
|---|---|---|---|---|---|---|---|---|---|
| GPT-6 Luna | zero-shot | RU-UR | 268 | 0.0 | 0.75 | -0.75 | -4.48 | 2.99 | no |
| GPT-6 Luna | zero-shot | EN-RU | 268 | 1.49 | 2.99 | -1.49 | -4.1 | 1.12 | no |
| GPT-6 Luna | zero-shot | EN-UR | 268 | 1.49 | 3.73 | -2.24 | -4.85 | 0.37 | no |
| GPT-6 Luna | CoT | RU-UR | 268 | 2.24 | -0.75 | 2.99 | -0.75 | 6.72 | no |
| GPT-6 Luna | CoT | EN-RU | 268 | 1.49 | 1.87 | -0.37 | -3.36 | 2.61 | no |
| GPT-6 Luna | CoT | EN-UR | 268 | 3.73 | 1.12 | 2.61 | 0.37 | 5.22 | yes |
| Gemini 3.5 FL | zero-shot | RU-UR | 268 | 5.97 | 2.61 | 3.36 | -0.75 | 7.46 | no |
| Gemini 3.5 FL | zero-shot | EN-RU | 268 | 3.36 | 6.34 | -2.99 | -6.34 | 0.37 | no |
| Gemini 3.5 FL | zero-shot | EN-UR | 268 | 9.33 | 8.96 | 0.37 | -2.61 | 3.36 | no |
| Gemini 3.5 FL | CoT | RU-UR | 268 | 0.75 | 1.87 | -1.12 | -4.1 | 1.87 | no |
| Gemini 3.5 FL | CoT | EN-RU | 268 | 3.36 | 2.24 | 1.12 | -0.75 | 2.99 | no |
| Gemini 3.5 FL | CoT | EN-UR | 268 | 4.1 | 4.1 | 0.0 | -2.24 | 2.24 | no |
| Gemma 4 26B-A4B | zero-shot | RU-UR | 268 | 13.06 | 11.19 | 1.87 | -2.24 | 5.97 | no |
| Gemma 4 26B-A4B | zero-shot | EN-RU | 268 | 7.84 | 7.09 | 0.75 | -2.24 | 3.73 | no |
| Gemma 4 26B-A4B | zero-shot | EN-UR | 268 | 20.9 | 18.28 | 2.61 | -0.75 | 5.97 | no |
| Gemma 4 26B-A4B | CoT | RU-UR | 268 | 0.75 | 2.24 | -1.49 | -6.34 | 3.36 | no |
| Gemma 4 26B-A4B | CoT | EN-RU | 268 | 10.07 | 11.94 | -1.87 | -5.22 | 1.49 | no |
| Gemma 4 26B-A4B | CoT | EN-UR | 268 | 10.82 | 14.18 | -3.36 | -7.46 | 0.75 | no |

## Accuracy vs number of English terms
| model | cond | script | n_terms_bin | n_items | acc_original | acc_edited | diff | spearman_rho_orig | spearman_p | logit_coef_n_terms | logit_se |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GPT-6 Luna | zero-shot | RU | 0 | 13 | 84.62 | 84.62 | 0.0 |  |  |  |  |
| GPT-6 Luna | zero-shot | RU | 1 | 110 | 74.55 | 72.73 | -1.82 |  |  |  |  |
| GPT-6 Luna | zero-shot | RU | 2 | 89 | 82.02 | 77.53 | -4.49 |  |  |  |  |
| GPT-6 Luna | zero-shot | RU | 3-4 | 54 | 77.78 | 81.48 | 3.7 |  |  |  |  |
| GPT-6 Luna | zero-shot | RU | 5+ | 34 | 73.53 | 73.53 | 0.0 |  |  |  |  |
| GPT-6 Luna | zero-shot | RU | ALL | 300 |  |  |  | -0.004 | 0.9484 | 0.017 | 0.063 |
| GPT-6 Luna | zero-shot | UR | 0 | 9 | 77.78 | 77.78 | 0.0 |  |  |  |  |
| GPT-6 Luna | zero-shot | UR | 1 | 93 | 68.82 | 66.67 | -2.15 |  |  |  |  |
| GPT-6 Luna | zero-shot | UR | 2 | 94 | 84.04 | 80.85 | -3.19 |  |  |  |  |
| GPT-6 Luna | zero-shot | UR | 3-4 | 57 | 87.72 | 85.96 | -1.75 |  |  |  |  |
| GPT-6 Luna | zero-shot | UR | 5+ | 15 | 66.67 | 66.67 | 0.0 |  |  |  |  |
| GPT-6 Luna | zero-shot | UR | ALL | 268 |  |  |  | 0.13 | 0.0328 | 0.048 | 0.148 |
| GPT-6 Luna | CoT | RU | 0 | 13 | 84.62 | 84.62 | 0.0 |  |  |  |  |
| GPT-6 Luna | CoT | RU | 1 | 110 | 76.36 | 77.27 | 0.91 |  |  |  |  |
| GPT-6 Luna | CoT | RU | 2 | 89 | 80.9 | 77.53 | -3.37 |  |  |  |  |
| GPT-6 Luna | CoT | RU | 3-4 | 54 | 77.78 | 81.48 | 3.7 |  |  |  |  |
| GPT-6 Luna | CoT | RU | 5+ | 34 | 70.59 | 70.59 | 0.0 |  |  |  |  |
| GPT-6 Luna | CoT | RU | ALL | 300 |  |  |  | -0.032 | 0.5775 | 0.019 | 0.061 |
| GPT-6 Luna | CoT | UR | 0 | 9 | 77.78 | 77.78 | 0.0 |  |  |  |  |
| GPT-6 Luna | CoT | UR | 1 | 93 | 67.74 | 72.04 | 4.3 |  |  |  |  |
| GPT-6 Luna | CoT | UR | 2 | 94 | 81.91 | 81.91 | 0.0 |  |  |  |  |
| GPT-6 Luna | CoT | UR | 3-4 | 57 | 84.21 | 87.72 | 3.51 |  |  |  |  |
| GPT-6 Luna | CoT | UR | 5+ | 15 | 66.67 | 73.33 | 6.67 |  |  |  |  |
| GPT-6 Luna | CoT | UR | ALL | 268 |  |  |  | 0.113 | 0.0653 | 0.094 | 0.141 |
| Gemini 3.5 FL | zero-shot | RU | 0 | 13 | 76.92 | 76.92 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | RU | 1 | 110 | 72.73 | 72.73 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | RU | 2 | 89 | 80.9 | 73.03 | -7.87 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | RU | 3-4 | 54 | 81.48 | 81.48 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | RU | 5+ | 34 | 79.41 | 76.47 | -2.94 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | RU | ALL | 300 |  |  |  | 0.067 | 0.2441 | -0.037 | 0.062 |
| Gemini 3.5 FL | zero-shot | UR | 0 | 9 | 66.67 | 66.67 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | UR | 1 | 93 | 66.67 | 65.59 | -1.08 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | UR | 2 | 94 | 75.53 | 75.53 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | UR | 3-4 | 57 | 80.7 | 78.95 | -1.75 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | UR | 5+ | 15 | 33.33 | 53.33 | 20.0 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | UR | ALL | 268 |  |  |  | 0.021 | 0.736 | -0.167 | 0.127 |
| Gemini 3.5 FL | CoT | RU | 0 | 13 | 76.92 | 76.92 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | CoT | RU | 1 | 110 | 79.09 | 78.18 | -0.91 |  |  |  |  |
| Gemini 3.5 FL | CoT | RU | 2 | 89 | 79.78 | 83.15 | 3.37 |  |  |  |  |
| Gemini 3.5 FL | CoT | RU | 3-4 | 54 | 81.48 | 79.63 | -1.85 |  |  |  |  |
| Gemini 3.5 FL | CoT | RU | 5+ | 34 | 82.35 | 85.29 | 2.94 |  |  |  |  |
| Gemini 3.5 FL | CoT | RU | ALL | 300 |  |  |  | 0.026 | 0.6569 | 0.016 | 0.071 |
| Gemini 3.5 FL | CoT | UR | 0 | 9 | 88.89 | 88.89 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | CoT | UR | 1 | 93 | 73.12 | 73.12 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | CoT | UR | 2 | 94 | 80.85 | 79.79 | -1.06 |  |  |  |  |
| Gemini 3.5 FL | CoT | UR | 3-4 | 57 | 84.21 | 85.96 | 1.75 |  |  |  |  |
| Gemini 3.5 FL | CoT | UR | 5+ | 15 | 66.67 | 66.67 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | CoT | UR | ALL | 268 |  |  |  | 0.048 | 0.4341 | 0.063 | 0.14 |
| Gemma 4 26B-A4B | zero-shot | RU | 0 | 13 | 69.23 | 69.23 | 0.0 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | RU | 1 | 110 | 60.91 | 61.82 | 0.91 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | RU | 2 | 89 | 70.79 | 69.66 | -1.12 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | RU | 3-4 | 54 | 64.81 | 70.37 | 5.56 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | RU | 5+ | 34 | 67.65 | 76.47 | 8.82 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | RU | ALL | 300 |  |  |  | 0.041 | 0.4809 | 0.082 | 0.066 |
| Gemma 4 26B-A4B | zero-shot | UR | 0 | 9 | 77.78 | 77.78 | 0.0 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | UR | 1 | 93 | 43.01 | 45.16 | 2.15 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | UR | 2 | 94 | 59.57 | 61.7 | 2.13 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | UR | 3-4 | 57 | 56.14 | 64.91 | 8.77 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | UR | 5+ | 15 | 46.67 | 33.33 | -13.33 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | UR | ALL | 268 |  |  |  | 0.058 | 0.3463 | -0.073 | 0.117 |
| Gemma 4 26B-A4B | CoT | RU | 0 | 13 | 61.54 | 61.54 | 0.0 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | RU | 1 | 110 | 60.91 | 62.73 | 1.82 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | RU | 2 | 89 | 74.16 | 68.54 | -5.62 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | RU | 3-4 | 54 | 74.07 | 72.22 | -1.85 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | RU | 5+ | 34 | 76.47 | 73.53 | -2.94 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | RU | ALL | 300 |  |  |  | 0.127 | 0.0283 | -0.052 | 0.058 |
| Gemma 4 26B-A4B | CoT | UR | 0 | 9 | 66.67 | 66.67 | 0.0 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | UR | 1 | 93 | 58.06 | 54.84 | -3.23 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | UR | 2 | 94 | 67.02 | 72.34 | 5.32 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | UR | 3-4 | 57 | 82.46 | 66.67 | -15.79 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | UR | 5+ | 15 | 66.67 | 53.33 | -13.33 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | UR | ALL | 268 |  |  |  | 0.151 | 0.0133 | 0.041 | 0.132 |
