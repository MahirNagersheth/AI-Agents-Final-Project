#!/usr/bin/env python3
"""Reproduce the numbers on the Claude version of the FinQL poster.

Everything here is computed offline from the archived results revision 546a937:
no Docker, no API keys, no model calls. Export that revision, then run:

    mkdir -p /tmp/finql-546a937
    git -C "Final Project" archive 546a937 | tar -x -C /tmp/finql-546a937
    python3 poster_analyses.py /tmp/finql-546a937 --out poster-analysis-output

Requires pandas and numpy. Inputs: the Phase 1 and Phase 2 exports, the two Phase 1
SQLite call checkpoints, the evaluator-outage replay overlay, the cached Docker verdicts
written by analysis/score_saved_drafts.py (results/draft-audit-cache.sqlite3), the Modal
latency export and the fresh 20-task export with its review verdicts.

The analyses marked "post hoc" on the poster are sections 2, 3 and 4 below. They are
descriptive: one generation per Phase 2 setting, task-level outcomes shared across cells.
"""
import argparse
import hashlib
import json
import sqlite3
import sys
from collections import Counter
from math import comb
from pathlib import Path

import numpy as np
import pandas as pd


def rows(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]


def exact_mcnemar(b, c):
    """Two-sided exact McNemar p-value from discordant counts b and c."""
    d = b + c
    if d == 0:
        return 1.0
    return min(1.0, 2 * sum(comb(d, i) for i in range(min(b, c) + 1)) / 2 ** d)


def pass_at_k(n, c, k):
    """Unbiased estimate of P(at least one pass among k draws) from c passes in n samples."""
    return 1.0 if n - c < k else 1 - comb(n - c, k) / comb(n, k)


def readonly(path):
    return sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True)


def section(title):
    print(f'\n== {title} ' + '=' * max(0, 70 - len(title)))


# 1. Verified headline results ------------------------------------------------------------

def phase1_outcomes(root):
    df = pd.DataFrame(rows(root / 'results/sweep-combined.jsonl'))
    overlay = {tuple(r['cell']): r['result']['passed']
               for r in rows(root / 'analysis/process_error_audit/replays.jsonl')}
    keys = zip(df.task_id, df.condition, df.n, df.seed)
    df['audited'] = [overlay.get(k, p) for k, p in zip(keys, df.passed)]
    assert len(df) == 990 and len(overlay) == 132
    return df


def phase2_outcomes(root):
    df = pd.DataFrame([r for budget in ('6k', '24k') for owner in ('mahir', 'mahika')
                       for r in rows(root / f'results/phase2-{budget}-{owner}.jsonl')])
    assert len(df) == 960 and not df.duplicated(['budget_tokens', 'condition', 'n', 'task_id']).any()
    df['calls'] = [n if c in ('single', 'ensemble') else 3 * n for c, n in zip(df.condition, df.n)]
    df['cap'] = df.budget_tokens // df.calls
    return df


# 2. Tokens per call explain the Phase 2 grid ---------------------------------------------

def per_call_caps(p2, out, summary):
    section('Phase 2 by output tokens allowed per call (post hoc)')
    g = (p2.groupby(['condition', 'budget_tokens', 'n'])
           .agg(cap=('cap', 'first'), passed=('passed', 'sum'), tasks=('passed', 'size'),
                cells_with_truncation=('truncated_calls', lambda s: int((s > 0).sum())),
                truncated_calls=('truncated_calls', 'sum'), calls=('calls', 'sum'),
                mean_output_tokens=('measured_output_tokens', 'mean'))
           .reset_index())
    g['truncated_call_share'] = (g.truncated_calls / g.calls).round(4)
    g.to_csv(out / 'phase2_settings.csv', index=False)
    hi, lo = g[g.cap >= 750], g[g.cap <= 500]
    print(f'{len(hi)} settings with >=750 tokens per call passed {hi.passed.min()} to {hi.passed.max()} of 30')
    print(f'{len(lo)} settings with <=500 tokens per call passed {lo.passed.min()} to {lo.passed.max()} of 30')
    trunc = g[g.cap <= 500].groupby('cap').truncated_call_share.agg(['min', 'max'])
    print('share of calls cut off, by cap:\n' + trunc.round(3).to_string())
    print('share cut off at >=750 tokens per call:', float(g[g.cap >= 750].truncated_call_share.max()))

    pairs = []
    for cond in ('coordinated', 'independent_revision', 'ensemble'):
        low = p2[(p2.condition == cond) & (p2.budget_tokens == 6000)]
        high = p2[(p2.condition == cond) & (p2.budget_tokens == 24000)]
        for cap in sorted(set(low.cap) & set(high.cap)):
            a = low[low.cap == cap].set_index('task_id')
            b = high[high.cap == cap].set_index('task_id').loc[a.index]
            only6, only24 = int((a.passed & ~b.passed).sum()), int((~a.passed & b.passed).sum())
            pairs.append(dict(policy=cond, tokens_per_call=int(cap), n_at_6k=int(a.n.iloc[0]),
                              n_at_24k=int(b.n.iloc[0]), passed_6k=int(a.passed.sum()),
                              passed_24k=int(b.passed.sum()), only_6k=only6, only_24k=only24,
                              exact_p=exact_mcnemar(only6, only24),
                              mean_output_tokens_6k=round(a.measured_output_tokens.mean()),
                              mean_output_tokens_24k=round(b.measured_output_tokens.mean())))
    pairs = pd.DataFrame(pairs)
    pairs.to_csv(out / 'matched_cap_pairs.csv', index=False)
    print(pairs[['policy', 'tokens_per_call', 'n_at_6k', 'n_at_24k', 'passed_6k', 'passed_24k',
                 'only_6k', 'only_24k']].to_string(index=False))
    gap = int((pairs.passed_6k - pairs.passed_24k).abs().max())
    disc = int((pairs.only_6k + pairs.only_24k).sum())
    print(f'{len(pairs)} matched pairs: largest difference {gap} task; {disc} of {30 * len(pairs)} task pairs disagree')
    summary['phase2_per_call'] = dict(
        settings_ge_750=len(hi), range_ge_750=[int(hi.passed.min()), int(hi.passed.max())],
        settings_le_500=len(lo), range_le_500=[int(lo.passed.min()), int(lo.passed.max())],
        matched_pairs=len(pairs), matched_max_difference=gap, matched_discordant=disc,
        matched_task_pairs=30 * len(pairs))


# 3. What broke passing drafts -------------------------------------------------------------

def load_drafts(root):
    """Every coordinated agent-stage program in Phase 1 with its cached Docker verdict."""
    sys.path.insert(0, str(root))
    from agents.base import extract_code, vote_details  # the project's own extraction and vote
    res = root / 'results'
    namespace = hashlib.sha256((res / 'sweep-combined.jsonl.manifest.json').read_text().encode()).hexdigest()
    with readonly(res / 'draft-audit-cache.sqlite3') as cache:
        verdict = {(t, h): (s, bool(p)) for m, t, h, s, p in
                   cache.execute('select manifest, task, hash, status, passed from scores') if m == namespace}
    drafts, lengths = [], []
    for owner in ('mahir', 'mahika'):
        shard = res / f'sweep-{owner}.jsonl'
        db = readonly(str(shard) + '.sqlite3')
        for req, resp in db.execute("select request, response from calls where state='done'"):
            q, r = json.loads(req), json.loads(resp)
            kind = 'revision' if 'Your previous solution' in q['prompt'] else 'first'
            lengths.append(dict(kind=kind, cap=q['max_tokens'], output_tokens=r['output_tokens'],
                                truncated=r.get('finish_reason') == 'length'))
        for row in rows(shard):
            if row['condition'] != 'coordinated':
                continue
            codes = {}
            for call in row['call_ids']:
                req, resp = db.execute('select request, response from calls where experiment=? and id=?',
                                       (row['experiment_id'], call)).fetchone()
                q, r = json.loads(req), json.loads(resp)
                stage, agent = divmod(q['seed'] - 1000 * row['seed'], 100)
                code = extract_code(r['text'])
                codes[stage, agent] = code
                status, ok = verdict[(row['task_id'], hashlib.sha256(code.encode()).hexdigest())]
                drafts.append(dict(task=row['task_id'], rep=row['seed'], n=row['n'], stage=stage, agent=agent,
                                   passed=ok, status=status, truncated=r.get('finish_reason') == 'length',
                                   cap=q['max_tokens'], output_tokens=r['output_tokens']))
            final = [codes[2, i] for i in range(row['n'])]
            assert vote_details(final)['code'] == row['code'], 'final vote did not reproduce'
        db.close()
    drafts = pd.DataFrame(drafts)
    assert len(drafts) == 8370, len(drafts)
    return drafts, pd.DataFrame(lengths)


def transitions(drafts, lengths, out, summary):
    section('Phase 1 revision transitions by group size (post hoc)')
    key = ['task', 'rep', 'n', 'agent']
    before = drafts[key + ['stage', 'passed', 'status']].rename(columns={'passed': 'before', 'status': 'before_status'})
    before['stage'] += 1
    t = drafts[drafts.stage > 0].merge(before, on=key + ['stage'], validate='one_to_one')
    assert len(t) == 5580
    c = Counter(zip(t.before, t.passed))
    print(f'pass->fail {c[True, False]}, fail->pass {c[False, True]}, pass->pass {c[True, True]}, fail->fail {c[False, False]}')
    table = []
    for n, g in t.groupby('n'):
        p = g[g.before]
        broke = p[~p.passed]
        table.append(dict(N=n, tokens_per_call=int(g.cap.iloc[0]), passing_before=len(p), broken=len(broke),
                          broken_cut_off=int(broke.truncated.sum()), broken_with_room=int((~broke.truncated).sum()),
                          broken_share=round(len(broke) / len(p), 4)))
    table = pd.DataFrame(table)
    table.to_csv(out / 'revision_transitions_by_n.csv', index=False)
    print(table.to_string(index=False))
    passing = t[t.before]
    broke = passing[~passing.passed]
    room = passing[~passing.truncated]
    fixable = t[(~t.before) & (t.before_status == 'test_failure') & (~t.truncated)]
    print(f'broken drafts whose revision was cut off: {int(broke.truncated.sum())} of {len(broke)} '
          f'(statuses {broke.status.value_counts().to_dict()})')
    print(f'with room to finish: broke {int((~room.passed).sum())} of {len(room)} passing drafts; '
          f'repaired {int(fixable.passed.sum())} of {len(fixable)} complete but failing drafts')

    section('Length of complete answers (Phase 1 checkpoints)')
    done = lengths[~lengths.truncated]
    one_shot = done[(done.kind == 'first') & (done.cap >= 6000)].output_tokens
    rev = drafts[(drafts.stage > 0) & (drafts.n <= 2)].output_tokens
    print(f'complete calls: {len(done)} of {len(lengths)}; longest complete answer: {int(done.output_tokens.max())} tokens')
    print(f'one-shot programs (cap 6000): median {int(one_shot.median())}, 90th pct {int(np.percentile(one_shot, 90))}, max {int(one_shot.max())}')
    print(f'revision answers with ample room (N<=2): median {int(rev.median())}, 90th pct {int(np.percentile(rev, 90))}')
    summary['phase1_revision'] = dict(
        broken=len(broke), broken_cut_off=int(broke.truncated.sum()),
        passing_with_room=len(room), broken_with_room=int((~room.passed).sum()),
        complete_failing_with_room=len(fixable), repaired_with_room=int(fixable.passed.sum()),
        by_n=table.to_dict('records'),
        longest_complete_answer=int(done.output_tokens.max()),
        one_shot_median=int(one_shot.median()), revision_median_ample_room=int(rev.median()))


# 4. Per-task headroom ----------------------------------------------------------------------

def headroom(p1, p2, drafts, out, summary):
    section('Per-task one-shot pass rates and selection headroom (post hoc)')
    one = p1[(p1.condition == 'single') | ((p1.condition == 'ensemble') & (p1.n == 1))]
    first = drafts[(drafts.stage == 0) & (drafts.n <= 2)]
    assert (one.truncated_calls == 0).all() and not first.truncated.any()
    samples = pd.concat([one[['task_id', 'audited']].rename(columns={'audited': 'passed'}),
                         first[['task', 'passed']].rename(columns={'task': 'task_id'})])
    per = samples.groupby('task_id').passed.agg(passes='sum', attempts='size')
    per['rate'] = per.passes / per.attempts
    per.sort_values('rate', ascending=False).to_csv(out / 'task_pass_rates.csv')
    never, always = per.index[per.rate == 0], per.index[per.rate == 1]
    mixed = per[(per.rate > 0) & (per.rate < 1)]
    print(f'attempts per task: {per.attempts.min()} to {per.attempts.max()}; mean one-shot pass rate {per.rate.mean():.3f}')
    print(f'always solved {len(always)}, never solved {len(never)}, mixed {len(mixed)}: '
          + ', '.join(f'{t} {int(r.passes)}/{int(r.attempts)}' for t, r in mixed.iterrows()))
    oracle = {k: round(30 * float(np.mean([pass_at_k(int(a), int(p), k) for p, a in zip(per.passes, per.attempts)])), 2)
              for k in (1, 2, 4, 8, 15)}
    print('tasks a perfect selector would pass with k samples:', oracle)
    sub = pd.concat([p1[['task_id', 'condition', 'audited']].rename(columns={'audited': 'passed'}),
                     p2[['task_id', 'condition', 'passed']]])
    on_never = sub[sub.task_id.isin(never)]
    hits = on_never[on_never.passed.astype(bool)]
    d_never = drafts[drafts.task.isin(never)]
    print(f'never-solved tasks: {len(hits)} of {len(on_never)} submitted programs passed '
          f'({hits.condition.value_counts().to_dict()}); {int(d_never.passed.sum())} of {len(d_never)} coordinated drafts passed')
    ties = p1[(p1.condition == 'ensemble') & (p1.n > 1)]
    print(f'Phase 1 multi-sample ensemble cells with a tied vote: {int(ties.selection_tied.sum())} of {len(ties)}')
    summary['headroom'] = dict(always=len(always), never=len(never), mixed=len(mixed),
                               oracle_tasks=oracle, never_task_passes=len(hits),
                               never_task_submissions=len(on_never),
                               never_task_drafts=len(d_never), never_task_draft_passes=int(d_never.passed.sum()))


# 5. Delegation token anatomy ---------------------------------------------------------------

def delegation(root, out, summary):
    section('Phase 3 delegation on 20 fresh tasks')
    m = rows(root / 'results/fresh20-merged.jsonl')
    df = pd.DataFrame([dict(task=r['task_id'], condition=r['condition'], passed=r['passed'],
                            input_tokens=r['input_tokens'], output_tokens=r['measured_output_tokens']) for r in m])
    wide = df.pivot(index='task', columns='condition', values='passed')
    joint = Counter(zip(wide.strong_single, wide.manager_team))
    print(f'single {int(wide.strong_single.sum())}/20, team {int(wide.manager_team.sum())}/20; both {joint[True, True]}, '
          f'team only {joint[False, True]}, single only {joint[True, False]}, neither {joint[False, False]}')
    stages = pd.DataFrame([dict(task=r['task_id'], condition=r['condition'], stage=s['stage'],
                                output_tokens=s['output_tokens'], input_tokens=s['input_tokens'])
                           for r in m for s in r['communication']['stages']])
    anatomy = (stages.groupby(['condition', 'stage'])[['output_tokens', 'input_tokens']].sum() / 20).round(1)
    anatomy.to_csv(out / 'phase3_stage_means.csv')
    print(anatomy.to_string())
    tot = df.groupby('condition')[['output_tokens', 'input_tokens']].mean()
    out_ratio = tot.loc['manager_team', 'output_tokens'] / tot.loc['strong_single', 'output_tokens']
    in_ratio = tot.loc['manager_team', 'input_tokens'] / tot.loc['strong_single', 'input_tokens']
    paired = df.pivot(index='task', columns='condition', values='output_tokens')
    extra = paired.manager_team - paired.strong_single
    print(f'output ratio {out_ratio:.2f}, input ratio {in_ratio:.2f}; team used more output on {int((extra > 0).sum())}/20 tasks')
    review = rows(root / 'results/fresh20-review-verdicts.jsonl')
    edited = sum(r['before_review']['sha256'] != r['after_review']['sha256'] for r in review)
    flipped = sum(r['before_review']['passed'] != r['after_review']['passed'] for r in review)
    print(f'review edited {edited} of {len(review)} programs and changed {flipped} verdicts')
    summary['phase3'] = dict(output_ratio=round(out_ratio, 2), input_ratio=round(in_ratio, 2),
                             review_edited=edited, review_flipped=flipped,
                             stage_means=anatomy.reset_index().to_dict('records'))


def latency(root, summary):
    section('Modal latency cohort')
    lat = pd.DataFrame(rows(root / 'results/latency-modal.jsonl'))
    g = lat.groupby(['condition', 'n']).agg(mean_s=('latency_s', 'mean'), passes=('passed', 'sum'), runs=('passed', 'size'))
    print(g.round(2).to_string())
    ens, peer = g.loc['ensemble'], g.loc['coordinated']
    ratio = (peer.mean_s / ens.mean_s).round(2)
    print('peer revision / ensemble solve time:', ratio.to_dict())
    summary['latency_ratio'] = ratio.to_dict()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('checkout', type=Path, help='export of results revision 546a937')
    parser.add_argument('--out', type=Path, default=Path('poster-analysis-output'))
    args = parser.parse_args()
    root = args.checkout.resolve()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    summary = {'source_revision': '546a937'}
    p1, p2 = phase1_outcomes(root), phase2_outcomes(root)
    section('Verified headline counts')
    print('Phase 1 audited pass rate by condition and N:')
    print((100 * p1.groupby(['condition', 'n']).audited.mean()).round(1).to_string())
    print('Phase 2 passes of 30:')
    print(p2.pivot_table(index=['condition', 'n'], columns='budget_tokens', values='passed', aggfunc='sum').to_string())
    per_call_caps(p2, out, summary)
    drafts, lengths = load_drafts(root)
    transitions(drafts, lengths, out, summary)
    headroom(p1, p2, drafts, out, summary)
    delegation(root, out, summary)
    latency(root, summary)
    (out / 'summary.json').write_text(json.dumps(summary, indent=2, default=int))
    print(f'\nWrote CSV tables and summary.json to {out}')


if __name__ == '__main__':
    main()
