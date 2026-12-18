#!/usr/bin/env python3
"""Builds nlp_project_rq2_small_models.ipynb. The prompt/parser and Hugging Face runner cells are copied VERBATIM from the package's
notebooks/nlp_project_small_models.ipynb (so the edited-question runs use exactly the RQ1 code)."""
import json, os
PKG = os.environ.get('NLP_PKG', '/workspace/nlp_project_followup/package/nlp_project_replication_package')
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = json.load(open(f'{PKG}/notebooks/nlp_project_small_models.ipynb', encoding='utf-8'))
code = lambda i: ''.join(src['cells'][i]['source'])
assert code(10).lstrip().startswith('# --- from scripts/run_eval.py') and code(13).lstrip().startswith('# --- from scripts/run_local_hf.py')
cells = []
md = lambda t: cells.append({'cell_type': 'markdown', 'metadata': {}, 'source': t.strip('\n').splitlines(True)})
cd = lambda t: cells.append({'cell_type': 'code', 'metadata': {}, 'execution_count': None, 'outputs': [], 'source': t.strip('\n').splitlines(True)})

md("""# NLP project RQ2: code-mixing, small models on edited questions

RQ2 asks whether part of the Urdu gap comes from the English medical terms left inside the Roman Urdu (RU) and Urdu-script (UR) questions.
The team replaced those terms with Urdu equivalents (reviewed by native speakers). This notebook runs the three small models on the **edited**
questions, with **exactly the RQ1 prompts, parser and sampling** (the code cells below are copied verbatim from `nlp_project_small_models.ipynb`).
The API models are run with `scripts/nlp_project_rq2_run_api.py`.

| model | HF id | precision | results tag (same as RQ1) |
|---|---|---|---|
| Qwen3.5 0.8B (thinking off) | `Qwen/Qwen3.5-0.8B` | NF4 4-bit | `qwen3.5-0.8b-bnb4` |
| Llama 3.2 1B Instruct | `meta-llama/Llama-3.2-1B-Instruct` | NF4 4-bit | `llama3.2-1b-instruct-bnb4` |
| Llama 3.2 1B Instruct | `meta-llama/Llama-3.2-1B-Instruct` | bf16 | `llama3.2-1b-instruct-bf16` |

**Input:** `nlp_project_rq2_inputs.zip` (made by `scripts/nlp_project_rq2_prepare_edited.py` from the reviewed sheet). Upload it when asked, or put it on Drive.
Only questions that actually changed are run; unchanged questions reuse their RQ1 answer in the analysis.
**Before you start:** Runtime > Change runtime type > GPU (**L4 or A100**: the RQ1 bf16 run used bf16, so a T4 would not be comparable). Accept the Llama 3.2 licence on
Hugging Face and add a read token as Colab secret `HF_TOKEN` (never paste it into a cell). Run all. Re-running resumes.
**Output:** `nlp_project_rq2_small_models_results.zip` with `results_rq2_edited/<tag>/<script>_<cond>.jsonl` (and, if `RERUN_ORIGINALS`, `results_rq2_edited_original_rerun/`).
Then run `scripts/nlp_project_rq2_analyze.py` on your computer (needs the RQ1 results from the replication package).
Expected time (estimate from the RQ1 speed of about 0.75 s/call on an L4): roughly 10-15 min per model for the edited questions (about 720 calls each if 360 questions changed), plus the same again with `RERUN_ORIGINALS`; model loading adds a few minutes.""")
md("**Step 1: Settings.** Which models to run, smoke test first, batch size. Defaults match RQ1.\n\n*Output:* the settings variables.")
cd("""# ---- settings ----
DATA_DIR = ''             # '' = auto-detect / upload; or a Drive folder that contains rq2_inputs/
RUN_SMOKE = True          # 5 items per script first, into smoke_results_rq2/
SMOKE_ITEMS = 5
RUN_FULL = True
RERUN_ORIGINALS = True    # also run the ORIGINAL questions of the changed items in this same setup (a same-day control against sampling/batch noise); set False to halve the time
BATCH_SIZE = 32           # lower to 8-16 on CUDA out-of-memory
MAX_TOKENS = 2048
INSTALL_DEPS = True
REQUIRE_GPU = True
MODELS = [  # (hf model id, results tag, quant)
    ('Qwen/Qwen3.5-0.8B',                'qwen3.5-0.8b-bnb4',          'bnb4'),
    ('meta-llama/Llama-3.2-1B-Instruct', 'llama3.2-1b-instruct-bnb4',  'bnb4'),
    ('meta-llama/Llama-3.2-1B-Instruct', 'llama3.2-1b-instruct-bf16',  'none'),
]""")
md("**Step 2: Find the input data.** Looks for a folder containing `rq2_inputs/items_edited_ru.jsonl`; otherwise asks you to upload `nlp_project_rq2_inputs.zip`.\n\n*Output:* `DATA_DIR` / `ROOT`.")
cd("""import os, sys, zipfile
IN_COLAB = 'google.colab' in sys.modules
def is_data_dir(d):
    return bool(d) and os.path.isfile(os.path.join(d, 'rq2_inputs', 'items_edited_ru.jsonl'))
if IN_COLAB and DATA_DIR.startswith('/content/drive'):
    from google.colab import drive
    drive.mount('/content/drive')
here = os.getcwd()
found = next((os.path.abspath(d) for d in [DATA_DIR, here, os.path.dirname(here), '/content'] if is_data_dir(d)), None)
if found is None and IN_COLAB:
    from google.colab import files
    print('Upload nlp_project_rq2_inputs.zip')
    uploaded = files.upload()
    zname = next(n for n in uploaded if n.endswith('.zip'))
    zipfile.ZipFile(zname).extractall('/content')
    found = '/content' if is_data_dir('/content') else None
assert is_data_dir(found), 'rq2_inputs/ not found: set DATA_DIR to the folder that contains it.'
DATA_DIR = found
ROOT = DATA_DIR
import json
print({s: sum(1 for _ in open(os.path.join(DATA_DIR, 'rq2_inputs', f'items_edited_{s}.jsonl'), encoding='utf-8')) for s in ('ru', 'ur')}, 'edited items to run (RU, UR)')""")
md("**Step 3: Install the GPU stack and check the GPU.** Same pinned versions as RQ1. Requires bf16 support (L4/A100) so the bf16 row is comparable.\n\n*Output:* `FULL_DTYPE`.")
cd(code(7) + "\nassert FULL_DTYPE == 'bf16' or not any(q == 'none' for _, _, q in MODELS), 'This GPU has no bf16: the Llama bf16 row would not be comparable to RQ1. Use an L4/A100, or remove the bf16 model.'")
md("## Code (verbatim from the RQ1 notebook)\n**Step 4: Prompts and answer parser** (U-MIRAGE Figure 1 wording; parser v2). *Output:* `build_prompt`, `parse_answer`.")
cd(code(10))
md("**Step 5: Hugging Face runner** (4-bit NF4 or bf16, batched, resumable, same record format as RQ1). *Output:* `run_local_hf_main`.")
cd(code(13))
md("**Step 6: Hugging Face token for Llama.** Read from the Colab secret `HF_TOKEN` (never printed).")
cd(code(21))
md("""**Step 7: Run.** For each model and each script (RU, UR): the edited questions, both prompts (zero-shot and U-MIRAGE CoT), temperature 0.1, same seed and item order logic as RQ1.
Resumable: re-run this cell after a disconnect.

*Input:* `rq2_inputs/items_edited_{ru,ur}.jsonl` (and `items_original_*` for the control). *Output:* `results_rq2_edited/<tag>/<script>_<cond>.jsonl`.""")
cd("""import gc, torch
COMMON = ['--ur-original-questions', '--conds', 'zs', 'umcot', '--temperature', '0.1', '--max-tokens', str(MAX_TOKENS), '--seed', '42', '--batch-size', str(BATCH_SIZE)]
def hf_run_rq2(mid, tag, q, prefix, script, outdir, extra=()):
    items = os.path.join(DATA_DIR, 'rq2_inputs', f'{prefix}_{script}.jsonl')
    print(f'\\n=== {tag} | {prefix} | {script} -> {outdir}/{tag}')
    run_local_hf_main(['--model-id', mid, '--tag', tag, '--quant', q, '--dtype', 'bf16', '--items', items, '--scripts', script, *COMMON, '--outdir', outdir, *extra])
    gc.collect(); torch.cuda.empty_cache()
arms = [('items_edited', 'results_rq2_edited')] + ([('items_original', 'results_rq2_edited_original_rerun')] if RERUN_ORIGINALS else [])
if RUN_SMOKE:
    for mid, tag, q in MODELS:
        hf_run_rq2(mid, tag, q, 'items_edited', 'ru', os.path.join(DATA_DIR, 'smoke_results_rq2'), extra=['--limit', str(SMOKE_ITEMS)])
if RUN_FULL:
    for mid, tag, q in MODELS:
        for prefix, od in arms:
            for script in ('ru', 'ur'):
                hf_run_rq2(mid, tag, q, prefix, script, os.path.join(DATA_DIR, od))""")
md("**Step 8: Quick check and package the results.** Counts the records written and zips them so they can be downloaded and analysed with `nlp_project_rq2_analyze.py`.\n\n*Output:* `nlp_project_rq2_small_models_results.zip`.")
cd("""import glob, shutil, tempfile
for od in ['results_rq2_edited', 'results_rq2_edited_original_rerun']:
    for f in sorted(glob.glob(os.path.join(DATA_DIR, od, '*', '*.jsonl'))):
        n = sum(1 for _ in open(f, encoding='utf-8'))
        print(f'{n:5d}  {os.path.relpath(f, DATA_DIR)}')
pack = tempfile.mkdtemp()
for od in ['results_rq2_edited', 'results_rq2_edited_original_rerun', 'smoke_results_rq2']:
    if os.path.isdir(os.path.join(DATA_DIR, od)):
        shutil.copytree(os.path.join(DATA_DIR, od), os.path.join(pack, od))
out = shutil.make_archive(os.path.join(DATA_DIR, 'nlp_project_rq2_small_models_results'), 'zip', pack)
print('wrote', out)
if IN_COLAB:
    from google.colab import files
    files.download(out)""")
nb = {'cells': cells, 'metadata': src['metadata'], 'nbformat': 4, 'nbformat_minor': 5}
for i, c in enumerate(nb['cells']): c['id'] = f'c{i:02d}'
json.dump(nb, open(f'{HERE}/nlp_project_rq2_small_models.ipynb', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wrote notebook with', len(cells), 'cells')
