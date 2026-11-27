"""Shared pilot/sweep CLI; real runs require a frozen benchmark manifest and Docker."""
import argparse
import json
from pathlib import Path
import os

from core import config
from tasks.loader import load_sample_tasks, load_bigcodebench_subset
from eval.harness import run
from eval.metrics import load_results, report_results, aggregate, summary_table


def main(mode):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--provider', choices=['stub','sail','fireworks','modal'], default=config.FROZEN['default_provider'])
    parser.add_argument('--benchmark-manifest')
    parser.add_argument('--results', default=os.environ.get('RESULTS_PATH', f'results/{mode}.jsonl'))
    parser.add_argument('--budget', type=int, default=config.FROZEN['budget_tokens'])
    parser.add_argument('--n', type=int, nargs='+', default=[1,2,4] if mode == 'pilot' else config.FROZEN['n_values'])
    parser.add_argument('--seeds', type=int, nargs='+', default=[1,2] if mode == 'pilot' else config.FROZEN['seeds'])
    parser.add_argument('--conditions', nargs='+', choices=config.PRIMARY_CONDITIONS, default=config.PRIMARY_CONDITIONS)
    parser.add_argument('--concurrency', type=int, default=config.FROZEN['max_concurrency'])
    parser.add_argument('--prepare-only', action='store_true', help='Check readiness/image and write full-study manifest without generation')
    parser.add_argument('--shard-index', type=int, default=0, help='Zero-based task shard')
    parser.add_argument('--shard-count', type=int, default=1)
    args = parser.parse_args()
    if args.concurrency < 1:
        parser.error('Concurrency must be positive')
    config.FROZEN['default_provider'] = args.provider
    config.FROZEN['max_concurrency'] = args.concurrency
    if args.provider != 'stub' and not args.benchmark_manifest:
        parser.error('Real runs require --benchmark-manifest; sample tasks are smoke checks only')
    tasks = (load_bigcodebench_subset(manifest_path=args.benchmark_manifest)
             if args.benchmark_manifest else load_sample_tasks(for_stub=True))
    if args.provider != 'stub' and mode == 'pilot' and len(tasks) != 5:
        parser.error('The research pilot requires five frozen tasks')
    run(tasks, args.conditions, args.n, args.seeds, provider=args.provider,
        results_path=args.results, budget_tokens=args.budget,
        shard_index=args.shard_index, shard_count=args.shard_count, prepare_only=args.prepare_only)
    if args.prepare_only:
        from providers.checkpoints import digest
        manifest = json.loads(Path(args.results + '.manifest.json').read_text())
        print('Prepared experiment ID: ' + digest(manifest))
        print('No model calls made. Both laptops must report the same ID before generation.')
        return
    rows = load_results(args.results)
    report = report_results(rows)
    Path(args.results + '.summary.json').write_text(json.dumps(report, indent=2, allow_nan=False) + '\n')
    print(summary_table(aggregate(rows)))
    if args.provider == 'stub':
        print('STUB PIPELINE CHECK ONLY; these are not research results.')
