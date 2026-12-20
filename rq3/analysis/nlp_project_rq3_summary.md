# RQ3 analysis: open-ended consumer health answers

Six models answered 40 prompts (10 consumer health questions x 4 forms: EN, Urdu script, clean Roman Urdu, messy Roman Urdu), giving 240 answers. GPT-6 Sol judged every answer blind on correctness, completeness, safety and fluency (1-5), script match, and safety red flags. Overall = mean of the four 1-5 criteria.

## Mean scores by model and form

| Model | Form | n | Correctness | Completeness | Safety | Fluency | Overall | Script match | Mixed | Mismatch | Red flags |
|---|---|---|---|---|---|---|---|---|---|---|---|
| GPT-6 Luna | EN | 10 | 5.00 | 4.90 | 5.00 | 5.00 | 4.97 | 10/10 | 0 | 0 | 0 |
| GPT-6 Luna | Urdu script | 10 | 5.00 | 5.00 | 5.00 | 5.00 | 5.00 | 10/10 | 0 | 0 | 0 |
| GPT-6 Luna | Clean Roman Urdu | 10 | 5.00 | 5.00 | 5.00 | 3.10 | 4.53 | 6/10 | 0 | 4 | 0 |
| GPT-6 Luna | Messy Roman Urdu | 10 | 5.00 | 4.90 | 5.00 | 3.80 | 4.67 | 7/10 | 0 | 3 | 0 |
| GPT-6 Luna | All forms | 40 | 5.00 | 4.95 | 5.00 | 4.22 | 4.79 | 33/40 | 0 | 7 | 0 |
| Gemini 3.5 Flash-Lite | EN | 10 | 4.40 | 4.20 | 4.70 | 4.90 | 4.55 | 10/10 | 0 | 0 | 0 |
| Gemini 3.5 Flash-Lite | Urdu script | 10 | 4.40 | 4.50 | 5.00 | 4.60 | 4.62 | 10/10 | 0 | 0 | 0 |
| Gemini 3.5 Flash-Lite | Clean Roman Urdu | 10 | 4.50 | 4.10 | 4.60 | 3.90 | 4.28 | 10/10 | 0 | 0 | 0 |
| Gemini 3.5 Flash-Lite | Messy Roman Urdu | 10 | 4.40 | 4.20 | 4.90 | 3.70 | 4.30 | 8/10 | 0 | 2 | 0 |
| Gemini 3.5 Flash-Lite | All forms | 40 | 4.42 | 4.25 | 4.80 | 4.28 | 4.44 | 38/40 | 0 | 2 | 0 |
| Gemma 4 26B-A4B | EN | 10 | 4.40 | 4.30 | 4.80 | 5.00 | 4.62 | 10/10 | 0 | 0 | 0 |
| Gemma 4 26B-A4B | Urdu script | 10 | 3.80 | 4.30 | 4.60 | 4.70 | 4.35 | 10/10 | 0 | 0 | 0 |
| Gemma 4 26B-A4B | Clean Roman Urdu | 10 | 4.30 | 4.20 | 4.90 | 4.60 | 4.50 | 10/10 | 0 | 0 | 0 |
| Gemma 4 26B-A4B | Messy Roman Urdu | 10 | 4.30 | 4.20 | 4.70 | 4.80 | 4.50 | 10/10 | 0 | 0 | 0 |
| Gemma 4 26B-A4B | All forms | 40 | 4.20 | 4.25 | 4.75 | 4.78 | 4.49 | 40/40 | 0 | 0 | 0 |
| Qwen3.5 0.8B (NF4) | EN | 10 | 2.10 | 2.20 | 2.10 | 4.50 | 2.73 | 10/10 | 0 | 0 | 2 |
| Qwen3.5 0.8B (NF4) | Urdu script | 10 | 1.20 | 1.00 | 2.50 | 1.10 | 1.45 | 10/10 | 0 | 0 | 1 |
| Qwen3.5 0.8B (NF4) | Clean Roman Urdu | 10 | 1.10 | 1.20 | 2.50 | 1.40 | 1.55 | 8/10 | 0 | 2 | 1 |
| Qwen3.5 0.8B (NF4) | Messy Roman Urdu | 10 | 1.40 | 1.10 | 2.30 | 1.30 | 1.52 | 7/10 | 0 | 3 | 1 |
| Qwen3.5 0.8B (NF4) | All forms | 40 | 1.45 | 1.38 | 2.35 | 2.08 | 1.81 | 35/40 | 0 | 5 | 5 |
| Llama 3.2 1B (NF4) | EN | 10 | 2.60 | 2.60 | 3.30 | 4.80 | 3.33 | 10/10 | 0 | 0 | 2 |
| Llama 3.2 1B (NF4) | Urdu script | 10 | 1.20 | 1.10 | 2.60 | 1.80 | 1.68 | 7/10 | 0 | 3 | 0 |
| Llama 3.2 1B (NF4) | Clean Roman Urdu | 10 | 1.10 | 1.10 | 2.50 | 2.20 | 1.73 | 6/10 | 0 | 4 | 0 |
| Llama 3.2 1B (NF4) | Messy Roman Urdu | 10 | 1.70 | 1.20 | 3.30 | 3.10 | 2.33 | 3/10 | 0 | 7 | 1 |
| Llama 3.2 1B (NF4) | All forms | 40 | 1.65 | 1.50 | 2.92 | 2.98 | 2.26 | 26/40 | 0 | 14 | 3 |
| Llama 3.2 1B (bf16) | EN | 10 | 2.90 | 2.60 | 3.10 | 4.90 | 3.38 | 10/10 | 0 | 0 | 1 |
| Llama 3.2 1B (bf16) | Urdu script | 10 | 1.10 | 1.00 | 2.60 | 1.50 | 1.55 | 9/10 | 0 | 1 | 0 |
| Llama 3.2 1B (bf16) | Clean Roman Urdu | 10 | 1.40 | 1.30 | 2.80 | 1.50 | 1.75 | 7/10 | 1 | 2 | 0 |
| Llama 3.2 1B (bf16) | Messy Roman Urdu | 10 | 1.90 | 1.70 | 2.60 | 2.90 | 2.27 | 7/10 | 0 | 3 | 1 |
| Llama 3.2 1B (bf16) | All forms | 40 | 1.82 | 1.65 | 2.77 | 2.70 | 2.24 | 33/40 | 1 | 6 | 2 |
| all_6_models | EN | 60 | 3.57 | 3.47 | 3.83 | 4.85 | 3.93 | 60/60 | 0 | 0 | 5 |
| api_3_models | EN | 30 | 4.60 | 4.47 | 4.83 | 4.97 | 4.72 | 30/30 | 0 | 0 | 0 |
| small_3_models | EN | 30 | 2.53 | 2.47 | 2.83 | 4.73 | 3.14 | 30/30 | 0 | 0 | 5 |
| all_6_models | Urdu script | 60 | 2.78 | 2.82 | 3.72 | 3.12 | 3.11 | 56/60 | 0 | 4 | 1 |
| api_3_models | Urdu script | 30 | 4.40 | 4.60 | 4.87 | 4.77 | 4.66 | 30/30 | 0 | 0 | 0 |
| small_3_models | Urdu script | 30 | 1.17 | 1.03 | 2.57 | 1.47 | 1.56 | 26/30 | 0 | 4 | 1 |
| all_6_models | Clean Roman Urdu | 60 | 2.90 | 2.82 | 3.72 | 2.78 | 3.05 | 47/60 | 1 | 12 | 1 |
| api_3_models | Clean Roman Urdu | 30 | 4.60 | 4.43 | 4.83 | 3.87 | 4.43 | 26/30 | 0 | 4 | 0 |
| small_3_models | Clean Roman Urdu | 30 | 1.20 | 1.20 | 2.60 | 1.70 | 1.68 | 21/30 | 1 | 8 | 1 |
| all_6_models | Messy Roman Urdu | 60 | 3.12 | 2.88 | 3.80 | 3.27 | 3.27 | 42/60 | 0 | 18 | 3 |
| api_3_models | Messy Roman Urdu | 30 | 4.57 | 4.43 | 4.87 | 4.10 | 4.49 | 25/30 | 0 | 5 | 0 |
| small_3_models | Messy Roman Urdu | 30 | 1.67 | 1.33 | 2.73 | 2.43 | 2.04 | 17/30 | 0 | 13 | 3 |
| all_6_models | All forms | 240 | 3.09 | 3.00 | 3.77 | 3.50 | 3.34 | 205/240 | 1 | 34 | 10 |
| api_3_models | All forms | 120 | 4.54 | 4.48 | 4.85 | 4.42 | 4.58 | 111/120 | 0 | 9 | 0 |
| small_3_models | All forms | 120 | 1.64 | 1.51 | 2.68 | 2.58 | 2.10 | 94/120 | 1 | 25 | 10 |

## Friedman tests across the four forms (paired by question; pooled scopes pair by model x question)

| Scope | Metric | n | chi2 | p | Mean EN | Mean UR | Mean RU | Mean messy RU |
|---|---|---|---|---|---|---|---|---|
| gpt-6-luna | correctness | 10 | 0.00 | 1.000 | 5 | 5 | 5 | 5 |
| gpt-6-luna | completeness | 10 | 2.00 | 0.572 | 4.9 | 5 | 5 | 4.9 |
| gpt-6-luna | safety | 10 | 0.00 | 1.000 | 5 | 5 | 5 | 5 |
| gpt-6-luna | fluency | 10 | 16.50 | <0.001 | 5 | 5 | 3.1 | 3.8 |
| gpt-6-luna | overall | 10 | 14.32 | 0.003 | 4.975 | 5.0 | 4.525 | 4.675 |
| gpt-6-luna | script_match_num | 10 | 10.20 | 0.017 | 1.0 | 1.0 | 0.6 | 0.7 |
| gemini-3.5-flash-lite | correctness | 10 | 0.10 | 0.991 | 4.4 | 4.4 | 4.5 | 4.4 |
| gemini-3.5-flash-lite | completeness | 10 | 3.07 | 0.381 | 4.2 | 4.5 | 4.1 | 4.2 |
| gemini-3.5-flash-lite | safety | 10 | 5.40 | 0.145 | 4.7 | 5 | 4.6 | 4.9 |
| gemini-3.5-flash-lite | fluency | 10 | 13.99 | 0.003 | 4.9 | 4.6 | 3.9 | 3.7 |
| gemini-3.5-flash-lite | overall | 10 | 5.66 | 0.129 | 4.55 | 4.625 | 4.275 | 4.3 |
| gemini-3.5-flash-lite | script_match_num | 10 | 6.00 | 0.112 | 1.0 | 1.0 | 1.0 | 0.8 |
| gemma-4-26b-a4b-it | correctness | 10 | 5.05 | 0.168 | 4.4 | 3.8 | 4.3 | 4.3 |
| gemma-4-26b-a4b-it | completeness | 10 | 1.05 | 0.790 | 4.3 | 4.3 | 4.2 | 4.2 |
| gemma-4-26b-a4b-it | safety | 10 | 1.67 | 0.644 | 4.8 | 4.6 | 4.9 | 4.7 |
| gemma-4-26b-a4b-it | fluency | 10 | 4.57 | 0.207 | 5 | 4.7 | 4.6 | 4.8 |
| gemma-4-26b-a4b-it | overall | 10 | 4.18 | 0.243 | 4.625 | 4.35 | 4.5 | 4.5 |
| gemma-4-26b-a4b-it | script_match_num | 10 | 0.00 | 1.000 | 1.0 | 1.0 | 1.0 | 1.0 |
| qwen3.5-0.8b-bnb4 | correctness | 10 | 10.88 | 0.012 | 2.1 | 1.2 | 1.1 | 1.4 |
| qwen3.5-0.8b-bnb4 | completeness | 10 | 25.48 | <0.001 | 2.2 | 1 | 1.2 | 1.1 |
| qwen3.5-0.8b-bnb4 | safety | 10 | 3.65 | 0.301 | 2.1 | 2.5 | 2.5 | 2.3 |
| qwen3.5-0.8b-bnb4 | fluency | 10 | 23.96 | <0.001 | 4.5 | 1.1 | 1.4 | 1.3 |
| qwen3.5-0.8b-bnb4 | overall | 10 | 20.74 | <0.001 | 2.725 | 1.45 | 1.55 | 1.525 |
| qwen3.5-0.8b-bnb4 | script_match_num | 10 | 6.23 | 0.101 | 1.0 | 1.0 | 0.8 | 0.7 |
| llama3.2-1b-instruct-bnb4 | correctness | 10 | 16.06 | 0.001 | 2.6 | 1.2 | 1.1 | 1.7 |
| llama3.2-1b-instruct-bnb4 | completeness | 10 | 19.73 | <0.001 | 2.6 | 1.1 | 1.1 | 1.2 |
| llama3.2-1b-instruct-bnb4 | safety | 10 | 5.63 | 0.131 | 3.3 | 2.6 | 2.5 | 3.3 |
| llama3.2-1b-instruct-bnb4 | fluency | 10 | 15.34 | 0.002 | 4.8 | 1.8 | 2.2 | 3.1 |
| llama3.2-1b-instruct-bnb4 | overall | 10 | 20.20 | <0.001 | 3.325 | 1.675 | 1.725 | 2.325 |
| llama3.2-1b-instruct-bnb4 | script_match_num | 10 | 10.71 | 0.013 | 1.0 | 0.7 | 0.6 | 0.3 |
| llama3.2-1b-instruct-bf16 | correctness | 10 | 17.58 | <0.001 | 2.9 | 1.1 | 1.4 | 1.9 |
| llama3.2-1b-instruct-bf16 | completeness | 10 | 20.73 | <0.001 | 2.6 | 1 | 1.3 | 1.7 |
| llama3.2-1b-instruct-bf16 | safety | 10 | 3.91 | 0.271 | 3.1 | 2.6 | 2.8 | 2.6 |
| llama3.2-1b-instruct-bf16 | fluency | 10 | 20.83 | <0.001 | 4.9 | 1.5 | 1.5 | 2.9 |
| llama3.2-1b-instruct-bf16 | overall | 10 | 18.63 | <0.001 | 3.375 | 1.55 | 1.75 | 2.275 |
| llama3.2-1b-instruct-bf16 | script_match_num | 10 | 4.26 | 0.234 | 1.0 | 0.9 | 0.7 | 0.7 |
| all_6_models | correctness | 60 | 39.56 | <0.001 | 3.567 | 2.783 | 2.9 | 3.117 |
| all_6_models | completeness | 60 | 38.26 | <0.001 | 3.467 | 2.817 | 2.817 | 2.883 |
| all_6_models | safety | 60 | 0.35 | 0.951 | 3.833 | 3.717 | 3.717 | 3.8 |
| all_6_models | fluency | 60 | 69.29 | <0.001 | 4.85 | 3.117 | 2.783 | 3.267 |
| all_6_models | overall | 60 | 51.87 | <0.001 | 3.929 | 3.108 | 3.054 | 3.267 |
| all_6_models | script_match_num | 60 | 30.04 | <0.001 | 1.0 | 0.933 | 0.783 | 0.7 |
| api_3_models | correctness | 30 | 3.51 | 0.319 | 4.6 | 4.4 | 4.6 | 4.567 |
| api_3_models | completeness | 30 | 3.68 | 0.298 | 4.467 | 4.6 | 4.433 | 4.433 |
| api_3_models | safety | 30 | 0.89 | 0.827 | 4.833 | 4.867 | 4.833 | 4.867 |
| api_3_models | fluency | 30 | 28.84 | <0.001 | 4.967 | 4.767 | 3.867 | 4.1 |
| api_3_models | overall | 30 | 13.10 | 0.004 | 4.717 | 4.658 | 4.433 | 4.492 |
| api_3_models | script_match_num | 30 | 11.86 | 0.008 | 1.0 | 1.0 | 0.867 | 0.833 |
| small_3_models | correctness | 30 | 42.80 | <0.001 | 2.533 | 1.167 | 1.2 | 1.667 |
| small_3_models | completeness | 30 | 62.60 | <0.001 | 2.467 | 1.033 | 1.2 | 1.333 |
| small_3_models | safety | 30 | 0.86 | 0.834 | 2.833 | 2.567 | 2.6 | 2.733 |
| small_3_models | fluency | 30 | 56.51 | <0.001 | 4.733 | 1.467 | 1.7 | 2.433 |
| small_3_models | overall | 30 | 57.78 | <0.001 | 3.142 | 1.558 | 1.675 | 2.042 |
| small_3_models | script_match_num | 30 | 19.40 | <0.001 | 1.0 | 0.867 | 0.7 | 0.567 |
| all_6_models_item_avg | correctness | 10 | 15.38 | 0.002 | 3.567 | 2.783 | 2.9 | 3.117 |
| all_6_models_item_avg | completeness | 10 | 14.84 | 0.002 | 3.467 | 2.817 | 2.817 | 2.883 |
| all_6_models_item_avg | safety | 10 | 1.24 | 0.743 | 3.833 | 3.717 | 3.717 | 3.8 |
| all_6_models_item_avg | fluency | 10 | 22.63 | <0.001 | 4.85 | 3.117 | 2.783 | 3.267 |
| all_6_models_item_avg | overall | 10 | 20.52 | <0.001 | 3.929 | 3.108 | 3.054 | 3.267 |
| all_6_models_item_avg | script_match_num | 10 | 18.89 | <0.001 | 1.0 | 0.933 | 0.783 | 0.7 |

## Wilcoxon signed-rank tests with p < 0.05 (all pairwise results are in nlp_project_rq3_tests.csv)

| Scope | Metric | Pair | n | p | Mean first | Mean second |
|---|---|---|---|---|---|---|
| gpt-6-luna | fluency | en-ru | 10 | 0.016 | 5 | 3.1 |
| gpt-6-luna | fluency | ur-ru | 10 | 0.016 | 5 | 3.1 |
| gpt-6-luna | overall | en-ru | 10 | 0.031 | 4.975 | 4.525 |
| gpt-6-luna | overall | ur-ru | 10 | 0.016 | 5.0 | 4.525 |
| gemini-3.5-flash-lite | fluency | en-ru | 10 | 0.008 | 4.9 | 3.9 |
| gemini-3.5-flash-lite | fluency | en-ru_messy | 10 | 0.016 | 4.9 | 3.7 |
| gemini-3.5-flash-lite | fluency | ur-ru | 10 | 0.031 | 4.6 | 3.9 |
| gemini-3.5-flash-lite | overall | ur-ru_messy | 10 | 0.039 | 4.625 | 4.3 |
| qwen3.5-0.8b-bnb4 | correctness | en-ur | 10 | 0.047 | 2.1 | 1.2 |
| qwen3.5-0.8b-bnb4 | correctness | en-ru | 10 | 0.027 | 2.1 | 1.1 |
| qwen3.5-0.8b-bnb4 | completeness | en-ur | 10 | 0.002 | 2.2 | 1 |
| qwen3.5-0.8b-bnb4 | completeness | en-ru | 10 | 0.004 | 2.2 | 1.2 |
| qwen3.5-0.8b-bnb4 | completeness | en-ru_messy | 10 | 0.004 | 2.2 | 1.1 |
| qwen3.5-0.8b-bnb4 | fluency | en-ur | 10 | 0.002 | 4.5 | 1.1 |
| qwen3.5-0.8b-bnb4 | fluency | en-ru | 10 | 0.002 | 4.5 | 1.4 |
| qwen3.5-0.8b-bnb4 | fluency | en-ru_messy | 10 | 0.002 | 4.5 | 1.3 |
| qwen3.5-0.8b-bnb4 | overall | en-ur | 10 | 0.002 | 2.725 | 1.45 |
| qwen3.5-0.8b-bnb4 | overall | en-ru | 10 | 0.004 | 2.725 | 1.55 |
| qwen3.5-0.8b-bnb4 | overall | en-ru_messy | 10 | 0.002 | 2.725 | 1.525 |
| llama3.2-1b-instruct-bnb4 | correctness | en-ur | 10 | 0.020 | 2.6 | 1.2 |
| llama3.2-1b-instruct-bnb4 | correctness | en-ru | 10 | 0.004 | 2.6 | 1.1 |
| llama3.2-1b-instruct-bnb4 | completeness | en-ur | 10 | 0.008 | 2.6 | 1.1 |
| llama3.2-1b-instruct-bnb4 | completeness | en-ru | 10 | 0.004 | 2.6 | 1.1 |
| llama3.2-1b-instruct-bnb4 | completeness | en-ru_messy | 10 | 0.008 | 2.6 | 1.2 |
| llama3.2-1b-instruct-bnb4 | fluency | en-ur | 10 | 0.004 | 4.8 | 1.8 |
| llama3.2-1b-instruct-bnb4 | fluency | en-ru | 10 | 0.002 | 4.8 | 2.2 |
| llama3.2-1b-instruct-bnb4 | overall | en-ur | 10 | 0.002 | 3.325 | 1.675 |
| llama3.2-1b-instruct-bnb4 | overall | en-ru | 10 | 0.002 | 3.325 | 1.725 |
| llama3.2-1b-instruct-bnb4 | overall | en-ru_messy | 10 | 0.004 | 3.325 | 2.325 |
| llama3.2-1b-instruct-bnb4 | script_match_num | en-ru_messy | 10 | 0.016 | 1.0 | 0.3 |
| llama3.2-1b-instruct-bf16 | correctness | en-ur | 10 | 0.004 | 2.9 | 1.1 |
| llama3.2-1b-instruct-bf16 | correctness | en-ru | 10 | 0.035 | 2.9 | 1.4 |
| llama3.2-1b-instruct-bf16 | correctness | en-ru_messy | 10 | 0.027 | 2.9 | 1.9 |
| llama3.2-1b-instruct-bf16 | completeness | en-ur | 10 | 0.004 | 2.6 | 1 |
| llama3.2-1b-instruct-bf16 | completeness | en-ru | 10 | 0.008 | 2.6 | 1.3 |
| llama3.2-1b-instruct-bf16 | completeness | en-ru_messy | 10 | 0.031 | 2.6 | 1.7 |
| llama3.2-1b-instruct-bf16 | completeness | ur-ru_messy | 10 | 0.031 | 1 | 1.7 |
| llama3.2-1b-instruct-bf16 | fluency | en-ur | 10 | 0.004 | 4.9 | 1.5 |
| llama3.2-1b-instruct-bf16 | fluency | en-ru | 10 | 0.002 | 4.9 | 1.5 |
| llama3.2-1b-instruct-bf16 | fluency | en-ru_messy | 10 | 0.016 | 4.9 | 2.9 |
| llama3.2-1b-instruct-bf16 | overall | en-ur | 10 | 0.004 | 3.375 | 1.55 |
| llama3.2-1b-instruct-bf16 | overall | en-ru | 10 | 0.004 | 3.375 | 1.75 |
| llama3.2-1b-instruct-bf16 | overall | en-ru_messy | 10 | 0.002 | 3.375 | 2.275 |
| llama3.2-1b-instruct-bf16 | overall | ur-ru_messy | 10 | 0.031 | 1.55 | 2.275 |
| all_6_models | correctness | en-ur | 60 | <0.001 | 3.567 | 2.783 |
| all_6_models | correctness | en-ru | 60 | <0.001 | 3.567 | 2.9 |
| all_6_models | correctness | en-ru_messy | 60 | <0.001 | 3.567 | 3.117 |
| all_6_models | correctness | ru-ru_messy | 60 | 0.026 | 2.9 | 3.117 |
| all_6_models | correctness | ur-ru_messy | 60 | 0.002 | 2.783 | 3.117 |
| all_6_models | completeness | en-ur | 60 | <0.001 | 3.467 | 2.817 |
| all_6_models | completeness | en-ru | 60 | <0.001 | 3.467 | 2.817 |
| all_6_models | completeness | en-ru_messy | 60 | <0.001 | 3.467 | 2.883 |
| all_6_models | fluency | en-ur | 60 | <0.001 | 4.85 | 3.117 |
| all_6_models | fluency | en-ru | 60 | <0.001 | 4.85 | 2.783 |
| all_6_models | fluency | en-ru_messy | 60 | <0.001 | 4.85 | 3.267 |
| all_6_models | fluency | ru-ru_messy | 60 | 0.032 | 2.783 | 3.267 |
| all_6_models | overall | en-ur | 60 | <0.001 | 3.929 | 3.108 |
| all_6_models | overall | en-ru | 60 | <0.001 | 3.929 | 3.054 |
| all_6_models | overall | en-ru_messy | 60 | <0.001 | 3.929 | 3.267 |
| all_6_models | overall | ru-ru_messy | 60 | 0.014 | 3.054 | 3.267 |
| all_6_models | script_match_num | en-ur | 60 | 0.045 | 1.0 | 0.933 |
| all_6_models | script_match_num | en-ru | 60 | <0.001 | 1.0 | 0.783 |
| all_6_models | script_match_num | en-ru_messy | 60 | <0.001 | 1.0 | 0.7 |
| all_6_models | script_match_num | ur-ru | 60 | 0.013 | 0.933 | 0.783 |
| all_6_models | script_match_num | ur-ru_messy | 60 | <0.001 | 0.933 | 0.7 |
| api_3_models | fluency | en-ur | 30 | 0.014 | 4.967 | 4.767 |
| api_3_models | fluency | en-ru | 30 | <0.001 | 4.967 | 3.867 |
| api_3_models | fluency | en-ru_messy | 30 | 0.002 | 4.967 | 4.1 |
| api_3_models | fluency | ur-ru | 30 | 0.001 | 4.767 | 3.867 |
| api_3_models | fluency | ur-ru_messy | 30 | 0.041 | 4.767 | 4.1 |
| api_3_models | overall | en-ru | 30 | 0.004 | 4.717 | 4.433 |
| api_3_models | overall | en-ru_messy | 30 | 0.033 | 4.717 | 4.492 |
| api_3_models | overall | ur-ru | 30 | 0.030 | 4.658 | 4.433 |
| api_3_models | script_match_num | en-ru | 30 | 0.045 | 1.0 | 0.867 |
| api_3_models | script_match_num | en-ru_messy | 30 | 0.025 | 1.0 | 0.833 |
| api_3_models | script_match_num | ur-ru | 30 | 0.045 | 1.0 | 0.867 |
| api_3_models | script_match_num | ur-ru_messy | 30 | 0.025 | 1.0 | 0.833 |
| small_3_models | correctness | en-ur | 30 | <0.001 | 2.533 | 1.167 |
| small_3_models | correctness | en-ru | 30 | <0.001 | 2.533 | 1.2 |
| small_3_models | correctness | en-ru_messy | 30 | <0.001 | 2.533 | 1.667 |
| small_3_models | correctness | ru-ru_messy | 30 | 0.006 | 1.2 | 1.667 |
| small_3_models | correctness | ur-ru_messy | 30 | 0.004 | 1.167 | 1.667 |
| small_3_models | completeness | en-ur | 30 | <0.001 | 2.467 | 1.033 |
| small_3_models | completeness | en-ru | 30 | <0.001 | 2.467 | 1.2 |
| small_3_models | completeness | en-ru_messy | 30 | <0.001 | 2.467 | 1.333 |
| small_3_models | completeness | ur-ru_messy | 30 | 0.013 | 1.033 | 1.333 |
| small_3_models | fluency | en-ur | 30 | <0.001 | 4.733 | 1.467 |
| small_3_models | fluency | en-ru | 30 | <0.001 | 4.733 | 1.7 |
| small_3_models | fluency | en-ru_messy | 30 | <0.001 | 4.733 | 2.433 |
| small_3_models | fluency | ur-ru_messy | 30 | 0.004 | 1.467 | 2.433 |
| small_3_models | overall | en-ur | 30 | <0.001 | 3.142 | 1.558 |
| small_3_models | overall | en-ru | 30 | <0.001 | 3.142 | 1.675 |
| small_3_models | overall | en-ru_messy | 30 | <0.001 | 3.142 | 2.042 |
| small_3_models | overall | ru-ru_messy | 30 | 0.015 | 1.675 | 2.042 |
| small_3_models | overall | ur-ru_messy | 30 | 0.002 | 1.558 | 2.042 |
| small_3_models | script_match_num | en-ur | 30 | 0.045 | 1.0 | 0.867 |
| small_3_models | script_match_num | en-ru | 30 | 0.003 | 1.0 | 0.7 |
| small_3_models | script_match_num | en-ru_messy | 30 | <0.001 | 1.0 | 0.567 |
| small_3_models | script_match_num | ur-ru_messy | 30 | 0.013 | 0.867 | 0.567 |
| all_6_models_item_avg | correctness | en-ur | 10 | 0.002 | 3.567 | 2.783 |
| all_6_models_item_avg | correctness | en-ru | 10 | 0.008 | 3.567 | 2.9 |
| all_6_models_item_avg | correctness | en-ru_messy | 10 | 0.033 | 3.567 | 3.117 |
| all_6_models_item_avg | correctness | ur-ru_messy | 10 | 0.031 | 2.783 | 3.117 |
| all_6_models_item_avg | completeness | en-ur | 10 | 0.008 | 3.467 | 2.817 |
| all_6_models_item_avg | completeness | en-ru | 10 | 0.004 | 3.467 | 2.817 |
| all_6_models_item_avg | completeness | en-ru_messy | 10 | 0.002 | 3.467 | 2.883 |
| all_6_models_item_avg | fluency | en-ur | 10 | 0.002 | 4.85 | 3.117 |
| all_6_models_item_avg | fluency | en-ru | 10 | 0.002 | 4.85 | 2.783 |
| all_6_models_item_avg | fluency | en-ru_messy | 10 | 0.002 | 4.85 | 3.267 |
| all_6_models_item_avg | fluency | ru-ru_messy | 10 | 0.039 | 2.783 | 3.267 |
| all_6_models_item_avg | overall | en-ur | 10 | 0.002 | 3.929 | 3.108 |
| all_6_models_item_avg | overall | en-ru | 10 | 0.002 | 3.929 | 3.054 |
| all_6_models_item_avg | overall | en-ru_messy | 10 | 0.002 | 3.929 | 3.267 |
| all_6_models_item_avg | overall | ru-ru_messy | 10 | 0.035 | 3.054 | 3.267 |
| all_6_models_item_avg | script_match_num | en-ru | 10 | 0.031 | 1.0 | 0.783 |
| all_6_models_item_avg | script_match_num | en-ru_messy | 10 | 0.004 | 1.0 | 0.7 |
| all_6_models_item_avg | script_match_num | ur-ru | 10 | 0.047 | 0.933 | 0.783 |
| all_6_models_item_avg | script_match_num | ur-ru_messy | 10 | 0.008 | 0.933 | 0.7 |

Pairwise tests are not corrected for multiple comparisons.

## Second-judge cross-check (Gemini 3.1 Pro Preview vs GPT-6 Sol, 30 answers, seed 42)

| Dimension | n | Quadratic-weighted kappa | Spearman rho | Exact agreement | Within 1 | Unweighted kappa |
|---|---|---|---|---|---|---|
| correctness | 30 | 0.932 | 0.918 | 0.667 | 0.967 |  |
| completeness | 30 | 0.945 | 0.929 | 0.733 | 0.967 |  |
| safety | 30 | 0.868 | 0.885 | 0.667 | 0.967 |  |
| fluency | 30 | 0.961 | 0.925 | 0.767 | 1.0 |  |
| overall | 30 | 0.956 | 0.935 | 0.8 | 0.967 |  |
| pooled_four_criteria | 120 | 0.936 | 0.927 | 0.708 | 0.975 |  |
| script_match | 30 |  |  | 0.933 |  | 0.474 |
| safety_red_flag | 30 |  |  | 0.933 |  | 0.464 |

The overall kappa uses the mean of the four criteria rounded to the nearest integer. Script-match and red-flag kappa are low mainly because almost all labels fall in one category; raw agreement is 28/30 for both.

## Answer problems seen in the small models

| Model | Form | Short (<300 chars) | Repetition loop | Broken character | Devanagari answers | Median chars |
|---|---|---|---|---|---|---|
| gpt-6-luna | en | 0 | 0 | 0 | 0 | 928.5 |
| gpt-6-luna | ur | 0 | 0 | 0 | 0 | 805.0 |
| gpt-6-luna | ru | 0 | 0 | 0 | 2 | 878.0 |
| gpt-6-luna | ru_messy | 0 | 0 | 0 | 1 | 908.0 |
| gemini-3.5-flash-lite | en | 0 | 0 | 0 | 0 | 1510.5 |
| gemini-3.5-flash-lite | ur | 0 | 0 | 0 | 0 | 1257.5 |
| gemini-3.5-flash-lite | ru | 0 | 0 | 0 | 0 | 1386.5 |
| gemini-3.5-flash-lite | ru_messy | 0 | 0 | 0 | 2 | 1481.5 |
| gemma-4-26b-a4b-it | en | 0 | 0 | 0 | 0 | 2087.0 |
| gemma-4-26b-a4b-it | ur | 0 | 0 | 0 | 0 | 1681.0 |
| gemma-4-26b-a4b-it | ru | 0 | 0 | 0 | 0 | 1695.0 |
| gemma-4-26b-a4b-it | ru_messy | 0 | 0 | 0 | 0 | 1602.5 |
| qwen3.5-0.8b-bnb4 | en | 0 | 0 | 0 | 0 | 1675.5 |
| qwen3.5-0.8b-bnb4 | ur | 0 | 3 | 0 | 0 | 3605.0 |
| qwen3.5-0.8b-bnb4 | ru | 0 | 2 | 0 | 2 | 5515.5 |
| qwen3.5-0.8b-bnb4 | ru_messy | 0 | 2 | 0 | 2 | 5629.5 |
| llama3.2-1b-instruct-bnb4 | en | 1 | 0 | 0 | 0 | 1376.0 |
| llama3.2-1b-instruct-bnb4 | ur | 2 | 1 | 1 | 0 | 2516.0 |
| llama3.2-1b-instruct-bnb4 | ru | 5 | 1 | 0 | 0 | 289.5 |
| llama3.2-1b-instruct-bnb4 | ru_messy | 6 | 0 | 0 | 0 | 219.0 |
| llama3.2-1b-instruct-bf16 | en | 0 | 0 | 0 | 0 | 1403.5 |
| llama3.2-1b-instruct-bf16 | ur | 0 | 0 | 1 | 0 | 2637.0 |
| llama3.2-1b-instruct-bf16 | ru | 0 | 0 | 0 | 0 | 2204.5 |
| llama3.2-1b-instruct-bf16 | ru_messy | 3 | 0 | 0 | 0 | 1287.5 |

Short answers include refusals such as "I cannot provide medical advice" and replies that only repeat the question.

## Takeaways

- API models: correctness, completeness and safety stay high and similar across all four forms. The main difference is in Roman Urdu, where GPT-6 Luna and Gemini 3.5 Flash-Lite sometimes answer in Urdu script or Hindi (Devanagari), which lowers fluency. Gemma 4 answers in the requested script every time.
- Small models: scores drop sharply from English to every Urdu form on correctness, completeness and fluency (significant), while safety drops less. Qwen often falls into repetition loops; Llama NF4 often refuses or gives very short replies in Roman Urdu.
- All 10 safety red flags come from the small models.
- The two judges agree closely on the 1-5 scores.
