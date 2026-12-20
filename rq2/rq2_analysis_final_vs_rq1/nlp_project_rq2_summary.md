# RQ2 summary: original vs edited questions

## Accuracy
| model | cond | script | n_items | n_changed | acc_original | acc_edited | diff | ci_lo | ci_hi | p_mcnemar |
|---|---|---|---|---|---|---|---|---|---|---|
| GPT-6 Luna | zero-shot | RU | 300 | 176 | 77.33 | 76.33 | -1.0 | -3.67 | 1.67 | 0.6476 |
| GPT-6 Luna | zero-shot | UR | 268 | 155 | 78.36 | 76.12 | -2.24 | -4.85 | 0.37 | 0.1796 |
| GPT-6 Luna | CoT | RU | 300 | 176 | 78.33 | 77.67 | -0.67 | -3.67 | 2.33 | 0.8238 |
| GPT-6 Luna | CoT | UR | 268 | 155 | 77.24 | 79.1 | 1.87 | -0.75 | 4.85 | 0.3018 |
| Gemini 3.5 FL | zero-shot | RU | 300 | 176 | 78.33 | 75.0 | -3.33 | -6.33 | -0.33 | 0.0525 |
| Gemini 3.5 FL | zero-shot | UR | 268 | 155 | 72.76 | 71.27 | -1.49 | -4.48 | 1.49 | 0.4807 |
| Gemini 3.5 FL | CoT | RU | 300 | 176 | 79.0 | 80.67 | 1.67 | -0.67 | 4.33 | 0.3018 |
| Gemini 3.5 FL | CoT | UR | 268 | 155 | 78.73 | 78.36 | -0.37 | -2.99 | 2.24 | 1.0 |
| Gemma 4 26B-A4B | zero-shot | RU | 300 | 176 | 65.33 | 67.67 | 2.33 | -0.33 | 5.33 | 0.1671 |
| Gemma 4 26B-A4B | zero-shot | UR | 268 | 155 | 53.73 | 55.6 | 1.87 | -1.49 | 5.6 | 0.4049 |
| Gemma 4 26B-A4B | CoT | RU | 300 | 176 | 67.33 | 67.33 | 0.0 | -3.33 | 3.33 | 1.0 |
| Gemma 4 26B-A4B | CoT | UR | 268 | 155 | 63.43 | 63.81 | 0.37 | -3.36 | 4.1 | 1.0 |
| Qwen3.5 0.8B q | zero-shot | RU | 300 | 176 | 35.67 | 35.67 | 0.0 | -3.33 | 3.33 | 1.0 |
| Qwen3.5 0.8B q | zero-shot | UR | 268 | 155 | 34.33 | 35.45 | 1.12 | -2.99 | 5.22 | 0.7201 |
| Qwen3.5 0.8B q | CoT | RU | 300 | 176 | 27.33 | 30.0 | 2.67 | -1.33 | 6.67 | 0.2559 |
| Qwen3.5 0.8B q | CoT | UR | 268 | 155 | 32.84 | 32.09 | -0.75 | -3.36 | 1.87 | 0.7905 |
| Llama 3.2 1B q | zero-shot | RU | 300 | 176 | 36.67 | 35.67 | -1.0 | -4.67 | 2.67 | 0.7111 |
| Llama 3.2 1B q | zero-shot | UR | 268 | 155 | 26.49 | 26.49 | 0.0 | -3.36 | 3.36 | 1.0 |
| Llama 3.2 1B q | CoT | RU | 300 | 176 | 29.33 | 30.0 | 0.67 | -2.33 | 3.67 | 0.8318 |
| Llama 3.2 1B q | CoT | UR | 268 | 155 | 20.9 | 23.88 | 2.99 | -0.75 | 6.72 | 0.1849 |
| Llama 3.2 1B bf16 | zero-shot | RU | 300 | 176 | 28.33 | 28.0 | -0.33 | -4.0 | 3.33 | 1.0 |
| Llama 3.2 1B bf16 | zero-shot | UR | 268 | 155 | 22.01 | 22.76 | 0.75 | -1.87 | 3.36 | 0.7744 |
| Llama 3.2 1B bf16 | CoT | RU | 300 | 176 | 33.0 | 31.0 | -2.0 | -6.0 | 2.0 | 0.405 |
| Llama 3.2 1B bf16 | CoT | UR | 268 | 155 | 17.91 | 19.03 | 1.12 | -2.61 | 4.85 | 0.69 |

## Gaps (positive shrink = gap smaller after editing)
| model | cond | gap | n_items | gap_original | gap_edited | shrink | ci_lo | ci_hi | shrinks_significantly |
|---|---|---|---|---|---|---|---|---|---|
| GPT-6 Luna | zero-shot | RU-UR | 268 | -0.37 | 0.75 | -1.12 | -5.6 | 2.99 | no |
| GPT-6 Luna | zero-shot | EN-RU | 268 | 1.87 | 2.99 | -1.12 | -4.1 | 1.87 | no |
| GPT-6 Luna | zero-shot | EN-UR | 268 | 1.49 | 3.73 | -2.24 | -4.86 | 0.37 | no |
| GPT-6 Luna | CoT | RU-UR | 268 | 1.87 | -0.75 | 2.61 | -1.13 | 6.72 | no |
| GPT-6 Luna | CoT | EN-RU | 268 | 1.12 | 1.87 | -0.75 | -3.73 | 2.24 | no |
| GPT-6 Luna | CoT | EN-UR | 268 | 2.99 | 1.12 | 1.87 | -0.75 | 4.85 | no |
| Gemini 3.5 FL | zero-shot | RU-UR | 268 | 4.85 | 2.61 | 2.24 | -2.24 | 6.72 | no |
| Gemini 3.5 FL | zero-shot | EN-RU | 268 | 2.61 | 6.34 | -3.73 | -7.09 | -0.37 | gap grows |
| Gemini 3.5 FL | zero-shot | EN-UR | 268 | 7.46 | 8.96 | -1.49 | -4.48 | 1.49 | no |
| Gemini 3.5 FL | CoT | RU-UR | 268 | 0.0 | 1.87 | -1.87 | -5.97 | 1.87 | no |
| Gemini 3.5 FL | CoT | EN-RU | 268 | 3.73 | 2.24 | 1.49 | -0.75 | 3.73 | no |
| Gemini 3.5 FL | CoT | EN-UR | 268 | 3.73 | 4.1 | -0.37 | -2.99 | 2.24 | no |
| Gemma 4 26B-A4B | zero-shot | RU-UR | 268 | 11.19 | 11.19 | 0.0 | -4.1 | 4.48 | no |
| Gemma 4 26B-A4B | zero-shot | EN-RU | 268 | 8.96 | 7.09 | 1.87 | -1.12 | 4.85 | no |
| Gemma 4 26B-A4B | zero-shot | EN-UR | 268 | 20.15 | 18.28 | 1.87 | -1.49 | 5.22 | no |
| Gemma 4 26B-A4B | CoT | RU-UR | 268 | 2.24 | 2.24 | 0.0 | -4.85 | 4.85 | no |
| Gemma 4 26B-A4B | CoT | EN-RU | 268 | 12.31 | 11.94 | 0.37 | -2.61 | 3.73 | no |
| Gemma 4 26B-A4B | CoT | EN-UR | 268 | 14.55 | 14.18 | 0.37 | -3.36 | 4.1 | no |
| Qwen3.5 0.8B q | zero-shot | RU-UR | 268 | 2.99 | 1.49 | 1.49 | -4.1 | 7.46 | no |
| Qwen3.5 0.8B q | zero-shot | EN-RU | 268 | 4.48 | 4.85 | -0.37 | -4.1 | 3.36 | no |
| Qwen3.5 0.8B q | zero-shot | EN-UR | 268 | 7.46 | 6.34 | 1.12 | -2.99 | 5.22 | no |
| Qwen3.5 0.8B q | CoT | RU-UR | 268 | -5.6 | -2.61 | -2.99 | -7.84 | 1.87 | no |
| Qwen3.5 0.8B q | CoT | EN-RU | 268 | 7.84 | 5.6 | 2.24 | -2.24 | 6.34 | no |
| Qwen3.5 0.8B q | CoT | EN-UR | 268 | 2.24 | 2.99 | -0.75 | -3.36 | 1.87 | no |
| Llama 3.2 1B q | zero-shot | RU-UR | 268 | 10.82 | 10.82 | 0.0 | -4.85 | 5.22 | no |
| Llama 3.2 1B q | zero-shot | EN-RU | 268 | -0.75 | -0.75 | 0.0 | -3.36 | 3.73 | no |
| Llama 3.2 1B q | zero-shot | EN-UR | 268 | 10.07 | 10.07 | 0.0 | -3.36 | 3.36 | no |
| Llama 3.2 1B q | CoT | RU-UR | 268 | 10.45 | 8.58 | 1.87 | -2.61 | 6.72 | no |
| Llama 3.2 1B q | CoT | EN-RU | 268 | 0.37 | -0.75 | 1.12 | -1.87 | 4.1 | no |
| Llama 3.2 1B q | CoT | EN-UR | 268 | 10.82 | 7.84 | 2.99 | -0.75 | 6.73 | no |
| Llama 3.2 1B bf16 | zero-shot | RU-UR | 268 | 7.09 | 5.6 | 1.49 | -2.99 | 5.97 | no |
| Llama 3.2 1B bf16 | zero-shot | EN-RU | 268 | 8.58 | 9.33 | -0.75 | -4.85 | 3.36 | no |
| Llama 3.2 1B bf16 | zero-shot | EN-UR | 268 | 15.67 | 14.93 | 0.75 | -1.87 | 3.36 | no |
| Llama 3.2 1B bf16 | CoT | RU-UR | 268 | 14.93 | 12.69 | 2.24 | -2.61 | 7.46 | no |
| Llama 3.2 1B bf16 | CoT | EN-RU | 268 | -10.45 | -9.33 | -1.12 | -5.22 | 2.99 | no |
| Llama 3.2 1B bf16 | CoT | EN-UR | 268 | 4.48 | 3.36 | 1.12 | -2.61 | 4.85 | no |

## Accuracy vs number of English terms
| model | cond | script | n_terms_bin | n_items | acc_original | acc_edited | diff | spearman_rho_orig | spearman_p | logit_coef_n_terms | logit_se |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GPT-6 Luna | zero-shot | RU | 0 | 13 | 84.62 | 84.62 | 0.0 |  |  |  |  |
| GPT-6 Luna | zero-shot | RU | 1 | 110 | 73.64 | 72.73 | -0.91 |  |  |  |  |
| GPT-6 Luna | zero-shot | RU | 2 | 89 | 83.15 | 77.53 | -5.62 |  |  |  |  |
| GPT-6 Luna | zero-shot | RU | 3-4 | 54 | 77.78 | 81.48 | 3.7 |  |  |  |  |
| GPT-6 Luna | zero-shot | RU | 5+ | 34 | 70.59 | 73.53 | 2.94 |  |  |  |  |
| GPT-6 Luna | zero-shot | RU | ALL | 300 |  |  |  | -0.008 | 0.893 | 0.0 | 0.061 |
| GPT-6 Luna | zero-shot | UR | 0 | 9 | 77.78 | 77.78 | 0.0 |  |  |  |  |
| GPT-6 Luna | zero-shot | UR | 1 | 93 | 68.82 | 66.67 | -2.15 |  |  |  |  |
| GPT-6 Luna | zero-shot | UR | 2 | 94 | 85.11 | 80.85 | -4.26 |  |  |  |  |
| GPT-6 Luna | zero-shot | UR | 3-4 | 57 | 85.96 | 85.96 | 0.0 |  |  |  |  |
| GPT-6 Luna | zero-shot | UR | 5+ | 15 | 66.67 | 66.67 | 0.0 |  |  |  |  |
| GPT-6 Luna | zero-shot | UR | ALL | 268 |  |  |  | 0.122 | 0.0457 | 0.056 | 0.147 |
| GPT-6 Luna | CoT | RU | 0 | 13 | 84.62 | 84.62 | 0.0 |  |  |  |  |
| GPT-6 Luna | CoT | RU | 1 | 110 | 78.18 | 77.27 | -0.91 |  |  |  |  |
| GPT-6 Luna | CoT | RU | 2 | 89 | 79.78 | 77.53 | -2.25 |  |  |  |  |
| GPT-6 Luna | CoT | RU | 3-4 | 54 | 77.78 | 81.48 | 3.7 |  |  |  |  |
| GPT-6 Luna | CoT | RU | 5+ | 34 | 73.53 | 70.59 | -2.94 |  |  |  |  |
| GPT-6 Luna | CoT | RU | ALL | 300 |  |  |  | -0.038 | 0.5154 | -0.002 | 0.061 |
| GPT-6 Luna | CoT | UR | 0 | 9 | 77.78 | 77.78 | 0.0 |  |  |  |  |
| GPT-6 Luna | CoT | UR | 1 | 93 | 67.74 | 72.04 | 4.3 |  |  |  |  |
| GPT-6 Luna | CoT | UR | 2 | 94 | 84.04 | 81.91 | -2.13 |  |  |  |  |
| GPT-6 Luna | CoT | UR | 3-4 | 57 | 84.21 | 87.72 | 3.51 |  |  |  |  |
| GPT-6 Luna | CoT | UR | 5+ | 15 | 66.67 | 73.33 | 6.67 |  |  |  |  |
| GPT-6 Luna | CoT | UR | ALL | 268 |  |  |  | 0.118 | 0.0543 | 0.097 | 0.142 |
| Gemini 3.5 FL | zero-shot | RU | 0 | 13 | 76.92 | 76.92 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | RU | 1 | 110 | 73.64 | 72.73 | -0.91 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | RU | 2 | 89 | 83.15 | 73.03 | -10.11 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | RU | 3-4 | 54 | 79.63 | 81.48 | 1.85 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | RU | 5+ | 34 | 79.41 | 76.47 | -2.94 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | RU | ALL | 300 |  |  |  | 0.057 | 0.3292 | -0.011 | 0.067 |
| Gemini 3.5 FL | zero-shot | UR | 0 | 9 | 66.67 | 66.67 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | UR | 1 | 93 | 68.82 | 65.59 | -3.23 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | UR | 2 | 94 | 77.66 | 75.53 | -2.13 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | UR | 3-4 | 57 | 80.7 | 78.95 | -1.75 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | UR | 5+ | 15 | 40.0 | 53.33 | 13.33 |  |  |  |  |
| Gemini 3.5 FL | zero-shot | UR | ALL | 268 |  |  |  | 0.021 | 0.7364 | -0.192 | 0.131 |
| Gemini 3.5 FL | CoT | RU | 0 | 13 | 76.92 | 76.92 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | CoT | RU | 1 | 110 | 78.18 | 78.18 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | CoT | RU | 2 | 89 | 82.02 | 83.15 | 1.12 |  |  |  |  |
| Gemini 3.5 FL | CoT | RU | 3-4 | 54 | 75.93 | 79.63 | 3.7 |  |  |  |  |
| Gemini 3.5 FL | CoT | RU | 5+ | 34 | 79.41 | 85.29 | 5.88 |  |  |  |  |
| Gemini 3.5 FL | CoT | RU | ALL | 300 |  |  |  | -0.001 | 0.9892 | -0.045 | 0.06 |
| Gemini 3.5 FL | CoT | UR | 0 | 9 | 88.89 | 88.89 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | CoT | UR | 1 | 93 | 73.12 | 73.12 | 0.0 |  |  |  |  |
| Gemini 3.5 FL | CoT | UR | 2 | 94 | 80.85 | 79.79 | -1.06 |  |  |  |  |
| Gemini 3.5 FL | CoT | UR | 3-4 | 57 | 87.72 | 85.96 | -1.75 |  |  |  |  |
| Gemini 3.5 FL | CoT | UR | 5+ | 15 | 60.0 | 66.67 | 6.67 |  |  |  |  |
| Gemini 3.5 FL | CoT | UR | ALL | 268 |  |  |  | 0.053 | 0.3872 | -0.007 | 0.141 |
| Gemma 4 26B-A4B | zero-shot | RU | 0 | 13 | 69.23 | 69.23 | 0.0 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | RU | 1 | 110 | 60.0 | 61.82 | 1.82 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | RU | 2 | 89 | 69.66 | 69.66 | 0.0 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | RU | 3-4 | 54 | 64.81 | 70.37 | 5.56 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | RU | 5+ | 34 | 70.59 | 76.47 | 5.88 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | RU | ALL | 300 |  |  |  | 0.055 | 0.344 | 0.066 | 0.065 |
| Gemma 4 26B-A4B | zero-shot | UR | 0 | 9 | 77.78 | 77.78 | 0.0 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | UR | 1 | 93 | 43.01 | 45.16 | 2.15 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | UR | 2 | 94 | 60.64 | 61.7 | 1.06 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | UR | 3-4 | 57 | 59.65 | 64.91 | 5.26 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | UR | 5+ | 15 | 40.0 | 33.33 | -6.67 |  |  |  |  |
| Gemma 4 26B-A4B | zero-shot | UR | ALL | 268 |  |  |  | 0.066 | 0.283 | -0.096 | 0.117 |
| Gemma 4 26B-A4B | CoT | RU | 0 | 13 | 61.54 | 61.54 | 0.0 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | RU | 1 | 110 | 60.0 | 62.73 | 2.73 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | RU | 2 | 89 | 71.91 | 68.54 | -3.37 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | RU | 3-4 | 54 | 66.67 | 72.22 | 5.56 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | RU | 5+ | 34 | 82.35 | 73.53 | -8.82 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | RU | ALL | 300 |  |  |  | 0.12 | 0.0372 | 0.008 | 0.064 |
| Gemma 4 26B-A4B | CoT | UR | 0 | 9 | 66.67 | 66.67 | 0.0 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | UR | 1 | 93 | 55.91 | 54.84 | -1.08 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | UR | 2 | 94 | 67.02 | 72.34 | 5.32 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | UR | 3-4 | 57 | 71.93 | 66.67 | -5.26 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | UR | 5+ | 15 | 53.33 | 53.33 | 0.0 |  |  |  |  |
| Gemma 4 26B-A4B | CoT | UR | ALL | 268 |  |  |  | 0.082 | 0.1786 | -0.05 | 0.123 |
| Qwen3.5 0.8B q | zero-shot | RU | 0 | 13 | 53.85 | 53.85 | 0.0 |  |  |  |  |
| Qwen3.5 0.8B q | zero-shot | RU | 1 | 110 | 32.73 | 31.82 | -0.91 |  |  |  |  |
| Qwen3.5 0.8B q | zero-shot | RU | 2 | 89 | 37.08 | 39.33 | 2.25 |  |  |  |  |
| Qwen3.5 0.8B q | zero-shot | RU | 3-4 | 54 | 44.44 | 40.74 | -3.7 |  |  |  |  |
| Qwen3.5 0.8B q | zero-shot | RU | 5+ | 34 | 20.59 | 23.53 | 2.94 |  |  |  |  |
| Qwen3.5 0.8B q | zero-shot | RU | ALL | 300 |  |  |  | -0.023 | 0.6888 | 0.032 | 0.055 |
| Qwen3.5 0.8B q | zero-shot | UR | 0 | 9 | 44.44 | 44.44 | 0.0 |  |  |  |  |
| Qwen3.5 0.8B q | zero-shot | UR | 1 | 93 | 30.11 | 26.88 | -3.23 |  |  |  |  |
| Qwen3.5 0.8B q | zero-shot | UR | 2 | 94 | 38.3 | 41.49 | 3.19 |  |  |  |  |
| Qwen3.5 0.8B q | zero-shot | UR | 3-4 | 57 | 40.35 | 47.37 | 7.02 |  |  |  |  |
| Qwen3.5 0.8B q | zero-shot | UR | 5+ | 15 | 6.67 | 0.0 | -6.67 |  |  |  |  |
| Qwen3.5 0.8B q | zero-shot | UR | ALL | 268 |  |  |  | 0.005 | 0.9392 | -0.059 | 0.124 |
| Qwen3.5 0.8B q | CoT | RU | 0 | 13 | 30.77 | 30.77 | 0.0 |  |  |  |  |
| Qwen3.5 0.8B q | CoT | RU | 1 | 110 | 31.82 | 30.91 | -0.91 |  |  |  |  |
| Qwen3.5 0.8B q | CoT | RU | 2 | 89 | 24.72 | 31.46 | 6.74 |  |  |  |  |
| Qwen3.5 0.8B q | CoT | RU | 3-4 | 54 | 24.07 | 22.22 | -1.85 |  |  |  |  |
| Qwen3.5 0.8B q | CoT | RU | 5+ | 34 | 23.53 | 35.29 | 11.76 |  |  |  |  |
| Qwen3.5 0.8B q | CoT | RU | ALL | 300 |  |  |  | -0.069 | 0.233 | -0.034 | 0.068 |
| Qwen3.5 0.8B q | CoT | UR | 0 | 9 | 33.33 | 33.33 | 0.0 |  |  |  |  |
| Qwen3.5 0.8B q | CoT | UR | 1 | 93 | 30.11 | 26.88 | -3.23 |  |  |  |  |
| Qwen3.5 0.8B q | CoT | UR | 2 | 94 | 34.04 | 37.23 | 3.19 |  |  |  |  |
| Qwen3.5 0.8B q | CoT | UR | 3-4 | 57 | 35.09 | 29.82 | -5.26 |  |  |  |  |
| Qwen3.5 0.8B q | CoT | UR | 5+ | 15 | 33.33 | 40.0 | 6.67 |  |  |  |  |
| Qwen3.5 0.8B q | CoT | UR | ALL | 268 |  |  |  | 0.04 | 0.5153 | 0.048 | 0.122 |
| Llama 3.2 1B q | zero-shot | RU | 0 | 13 | 0.0 | 0.0 | 0.0 |  |  |  |  |
| Llama 3.2 1B q | zero-shot | RU | 1 | 110 | 36.36 | 39.09 | 2.73 |  |  |  |  |
| Llama 3.2 1B q | zero-shot | RU | 2 | 89 | 38.2 | 35.96 | -2.25 |  |  |  |  |
| Llama 3.2 1B q | zero-shot | RU | 3-4 | 54 | 48.15 | 46.3 | -1.85 |  |  |  |  |
| Llama 3.2 1B q | zero-shot | RU | 5+ | 34 | 29.41 | 20.59 | -8.82 |  |  |  |  |
| Llama 3.2 1B q | zero-shot | RU | ALL | 300 |  |  |  | 0.079 | 0.1707 | 0.002 | 0.056 |
| Llama 3.2 1B q | zero-shot | UR | 0 | 9 | 11.11 | 11.11 | 0.0 |  |  |  |  |
| Llama 3.2 1B q | zero-shot | UR | 1 | 93 | 22.58 | 22.58 | 0.0 |  |  |  |  |
| Llama 3.2 1B q | zero-shot | UR | 2 | 94 | 27.66 | 30.85 | 3.19 |  |  |  |  |
| Llama 3.2 1B q | zero-shot | UR | 3-4 | 57 | 35.09 | 29.82 | -5.26 |  |  |  |  |
| Llama 3.2 1B q | zero-shot | UR | 5+ | 15 | 20.0 | 20.0 | 0.0 |  |  |  |  |
| Llama 3.2 1B q | zero-shot | UR | ALL | 268 |  |  |  | 0.085 | 0.1638 | 0.134 | 0.132 |
| Llama 3.2 1B q | CoT | RU | 0 | 13 | 7.69 | 7.69 | 0.0 |  |  |  |  |
| Llama 3.2 1B q | CoT | RU | 1 | 110 | 29.09 | 28.18 | -0.91 |  |  |  |  |
| Llama 3.2 1B q | CoT | RU | 2 | 89 | 32.58 | 33.71 | 1.12 |  |  |  |  |
| Llama 3.2 1B q | CoT | RU | 3-4 | 54 | 38.89 | 42.59 | 3.7 |  |  |  |  |
| Llama 3.2 1B q | CoT | RU | 5+ | 34 | 14.71 | 14.71 | 0.0 |  |  |  |  |
| Llama 3.2 1B q | CoT | RU | ALL | 300 |  |  |  | 0.023 | 0.6863 | -0.004 | 0.065 |
| Llama 3.2 1B q | CoT | UR | 0 | 9 | 11.11 | 11.11 | 0.0 |  |  |  |  |
| Llama 3.2 1B q | CoT | UR | 1 | 93 | 26.88 | 25.81 | -1.08 |  |  |  |  |
| Llama 3.2 1B q | CoT | UR | 2 | 94 | 15.96 | 18.09 | 2.13 |  |  |  |  |
| Llama 3.2 1B q | CoT | UR | 3-4 | 57 | 21.05 | 26.32 | 5.26 |  |  |  |  |
| Llama 3.2 1B q | CoT | UR | 5+ | 15 | 20.0 | 46.67 | 26.67 |  |  |  |  |
| Llama 3.2 1B q | CoT | UR | ALL | 268 |  |  |  | -0.062 | 0.3094 | -0.124 | 0.148 |
| Llama 3.2 1B bf16 | zero-shot | RU | 0 | 13 | 7.69 | 7.69 | 0.0 |  |  |  |  |
| Llama 3.2 1B bf16 | zero-shot | RU | 1 | 110 | 24.55 | 24.55 | 0.0 |  |  |  |  |
| Llama 3.2 1B bf16 | zero-shot | RU | 2 | 89 | 37.08 | 33.71 | -3.37 |  |  |  |  |
| Llama 3.2 1B bf16 | zero-shot | RU | 3-4 | 54 | 31.48 | 33.33 | 1.85 |  |  |  |  |
| Llama 3.2 1B bf16 | zero-shot | RU | 5+ | 34 | 20.59 | 23.53 | 2.94 |  |  |  |  |
| Llama 3.2 1B bf16 | zero-shot | RU | ALL | 300 |  |  |  | 0.06 | 0.3011 | 0.036 | 0.06 |
| Llama 3.2 1B bf16 | zero-shot | UR | 0 | 9 | 11.11 | 11.11 | 0.0 |  |  |  |  |
| Llama 3.2 1B bf16 | zero-shot | UR | 1 | 93 | 23.66 | 22.58 | -1.08 |  |  |  |  |
| Llama 3.2 1B bf16 | zero-shot | UR | 2 | 94 | 22.34 | 24.47 | 2.13 |  |  |  |  |
| Llama 3.2 1B bf16 | zero-shot | UR | 3-4 | 57 | 24.56 | 22.81 | -1.75 |  |  |  |  |
| Llama 3.2 1B bf16 | zero-shot | UR | 5+ | 15 | 6.67 | 20.0 | 13.33 |  |  |  |  |
| Llama 3.2 1B bf16 | zero-shot | UR | ALL | 268 |  |  |  | -0.011 | 0.8542 | -0.13 | 0.14 |
| Llama 3.2 1B bf16 | CoT | RU | 0 | 13 | 38.46 | 38.46 | 0.0 |  |  |  |  |
| Llama 3.2 1B bf16 | CoT | RU | 1 | 110 | 25.45 | 24.55 | -0.91 |  |  |  |  |
| Llama 3.2 1B bf16 | CoT | RU | 2 | 89 | 37.08 | 33.71 | -3.37 |  |  |  |  |
| Llama 3.2 1B bf16 | CoT | RU | 3-4 | 54 | 42.59 | 42.59 | 0.0 |  |  |  |  |
| Llama 3.2 1B bf16 | CoT | RU | 5+ | 34 | 29.41 | 23.53 | -5.88 |  |  |  |  |
| Llama 3.2 1B bf16 | CoT | RU | ALL | 300 |  |  |  | 0.079 | 0.1707 | -0.028 | 0.06 |
| Llama 3.2 1B bf16 | CoT | UR | 0 | 9 | 11.11 | 11.11 | 0.0 |  |  |  |  |
| Llama 3.2 1B bf16 | CoT | UR | 1 | 93 | 21.51 | 21.51 | 0.0 |  |  |  |  |
| Llama 3.2 1B bf16 | CoT | UR | 2 | 94 | 14.89 | 12.77 | -2.13 |  |  |  |  |
| Llama 3.2 1B bf16 | CoT | UR | 3-4 | 57 | 21.05 | 19.3 | -1.75 |  |  |  |  |
| Llama 3.2 1B bf16 | CoT | UR | 5+ | 15 | 6.67 | 46.67 | 40.0 |  |  |  |  |
| Llama 3.2 1B bf16 | CoT | UR | ALL | 268 |  |  |  | -0.038 | 0.5319 | -0.273 | 0.153 |
