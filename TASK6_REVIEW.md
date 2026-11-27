# Pilot task 6 fixture diagnosis

The 14 saved BigCodeBench/6 pilot solutions all fail the published tests when
re-evaluated in the local isolated Docker evaluator. All 14 pass a diagnostic
variant with consistent filesystem-existence mocks, and all 14 pass three
independent checks using real temporary directories and files. No model calls
were needed. Evidence: `validation/task6-diagnosis.json`, including source and
test hashes and the evaluator image identity.

The published tests mock directory listings and modification times under a
fictional `/mock_dir/`, but do not make filesystem-existence checks agree with
those mocks. Defensive checks such as `isdir`, `isfile`, or `exists` can therefore
return false before a solution reaches the mocked listing or timestamp lookup.
The diagnostic variant supplies those existence mocks. The real-filesystem
checks exercise selection of the newest matching file, no matching file, and
an empty directory. These checks support a fixture mismatch explanation; they
are not a complete proof of correctness for every possible input.

The original JSONL, summary, benchmark tests, and scores remain unchanged.
Do not reinterpret the original task's zero pass rate as evidence of model
incapability. Do not replace published scores with these diagnostic scores.
The pilot is still too small to establish a coordination advantage.

Before freezing the research cohort, both teammates should record how this
known fixture issue will be handled. Recommended: retain published-test scoring
for the primary benchmark and preregister a separate sensitivity analysis that
excludes this documented problematic task. Disclose that the issue was found
after viewing pilot outcomes. If choosing a corrected-test experiment instead,
give it a new dataset/test identity and report it separately. Neither labels
nor a frozen manifest have been changed by this diagnosis.

Reproduce without generation (requires Docker and the configured evaluator image):

```sh
python scripts/diagnose_task6.py --output results/task6-diagnosis.json
```

The uploaded pilot still lacks its original manifest/checkpoint, so this local
re-evaluation does not establish the exact environment of Mahika's original run.
