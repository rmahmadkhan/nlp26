#!/usr/bin/env python3
"""RQ2 step 5a (NOT RUN YET): run the 3 API models on the edited RU / UR questions with the SAME prompts, parser v2 and settings as RQ1.
Reuses scripts/run_eval.py from the replication package unchanged (prompts, parser, retries, cost cap, resumable).

  export OPENAI_API_KEY=...  GEMINI_API_KEY=...       # from the environment, never printed
  python scripts/nlp_project_rq2_run_api.py --inputs rq2_inputs --outdir results_rq2_edited [--smoke 5] [--models luna gemma fl35]

Writes results_rq2_edited/<model>/<script>_<cond>.jsonl (same record format as the package). Only items whose question changed are sent;
unchanged items reuse the RQ1 answer (identical prompt).
"""
import argparse, os, sys, datetime as dt
PKG = os.environ.get('NLP_PKG', '/workspace/nlp_project_followup/package/nlp_project_replication_package')
sys.path.insert(0, f'{PKG}/scripts')
from run_eval import run_eval_main   # noqa: E402

# exact per-model settings of the RQ1 runs (from notebooks/nlp_project_api_models.ipynb)
CMDS = {
    'luna': ['--provider', 'openai', '--base-url', 'https://api.openai.com/v1', '--model', 'gpt-6-luna', '--reasoning-effort', 'none', '--rpm', '900',
             '--workers', '16', '--price-in', '0.10', '--price-out', '0.50', '--max-cost-usd', '1'],
    'gemma': ['--provider', 'gemini', '--model', 'gemma-4-26b-a4b-it', '--thinking-level', 'minimal', '--rpm', '28', '--workers', '6', '--timeout', '120',
              '--price-in', '0.15', '--price-out', '0.60', '--max-cost-usd', '1'],
    'fl35': ['--provider', 'gemini', '--model', 'gemini-3.5-flash-lite', '--thinking-level', 'minimal', '--rpm', '60', '--workers', '4',
             '--price-in', '0.30', '--price-out', '2.50', '--max-cost-usd', '1.5'],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--inputs', default='rq2_inputs')
    ap.add_argument('--outdir', default='results_rq2_edited')
    ap.add_argument('--models', nargs='+', default=['luna', 'gemma', 'fl35'], choices=list(CMDS))
    ap.add_argument('--conds', nargs='+', default=['zs', 'umcot'])
    ap.add_argument('--rerun-originals', action='store_true', help='also re-run the ORIGINAL questions of the changed items into <outdir>_original_rerun (noise-floor / same-day control)')
    ap.add_argument('--smoke', type=int, default=None, help='only the first N items per script (smoke test)')
    a = ap.parse_args()
    since = dt.datetime.now(dt.timezone.utc).strftime('%Y-%m-%dT%H:%M')
    arms = [('edited', 'items_edited', a.outdir)] + ([('original control', 'items_original', a.outdir + '_original_rerun')] if a.rerun_originals else [])
    for m in a.models:
        for script in ('ru', 'ur'):
            for arm, prefix, outdir in arms:
                argv = CMDS[m] + ['--items', f'{a.inputs}/{prefix}_{script}.jsonl', '--ur-original-questions', '--scripts', script, '--conds', *a.conds,
                                  '--interleave', '--order', 'shuffle', '--seed', '42', '--temperature', '0.1', '--max-tokens', '2048',
                                  '--outdir', outdir, '--spend-this-model-only', '--spend-since', since]
                if a.smoke: argv += ['--limit', str(a.smoke)]
                print(f'\n=== {m} {script} [{arm}] -> {outdir}', flush=True)
                run_eval_main(argv)


if __name__ == '__main__':
    main()
