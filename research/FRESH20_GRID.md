# Fresh 20-task comparison for sign-off

**Proposed grid.** Run the reviewed strong single and the reviewed manager with three workers on every eligible task. The question is whether delegating implementation improves the final reviewed program over giving one author the same output allowance and review opportunity. One replicate on 20 tasks gives **40 paired-design cells, 20 task pairs, and 160 scheduled model calls**. Each teammate runs both systems on their own ten tasks.

| Condition key | N | Output caps per stage | Calls per task |
|---|---:|---|---:|
| `strong_single` | 1 | Draft 16,000, review 8,000 | 2 |
| `manager_team` | 4 | Plan 2,000, three parallel workers at 3,000 each, integration 5,000, review 8,000 | 6 |

Both systems use the scoped-helper calibration implementation at `c15e7c0`, the same task prompt and final review instruction, and text generation with no tools. Each cell gets a 24,000-output-token ceiling across all calls. The full grid ceiling is 960,000 output tokens, excluding input tokens. Report actual usage. The ensemble and coordinated peer-revision conditions are outside this proposed grid. Existing runs address those methods on the development cohort. Adding each at N=4 to these same fresh tasks would answer a broader question and make 80 cells. If both teammates want that extension, agree before examining fresh outputs and specify the two extra N=4 cells explicitly; the current CLI would also schedule those conditions at N=1 if all four were passed together with `--n 1 4`.

## Shared settings

| Setting | Value |
|---|---|
| Provider and model | `sail`, `google/gemma-4-31B-it` |
| Revision and serving declarations | `sail-unreported-revision-study-v1`, `sail-hosted-unreported-study-v1` (provider revision unavailable) |
| Replicate, temperature, concurrency | `--seeds 1`, 0.7, 4. SAIL uses the seed as a replicate ID only. |
| Evaluator | Docker, 30-second test timeout, `sha256:5960fc9a5ef03bf6aacb22a249fc53d567c523aed351d76f509980406e0b3db9` |
| Cohort | The 20 IDs in the eligible annotation template from cohort PR #14, commit `b60dd55`, in file order |

## Shards

The harness takes alternating positions from the frozen manifest. The following lists use the numeric suffix of each BigCodeBench ID. Keep this order when freezing the manifest.

| Owner | Index | Task IDs | Cells |
|---|---:|---|---:|
| Mahika | 0 | 527, 962, 882, 65, 474, 209, 520, 333, 130, 763 | 20 |
| Mahir | 1 | 843, 1058, 465, 1045, 628, 328, 976, 199, 717, 709 | 20 |

## Before either launch

1. Each teammate reviews their own sheet before seeing the other's. Preserve both initial sheets and record how each was produced, including assistance and human edits. Compare by task ID and record the initial two-by-two table, raw agreement and Cohen's kappa before reconciling disagreements. Keep a reason for each reconciled label.
2. Commit the reconciled labels and exact task order in a single shared manifest. The proposed path below is reserved for that file. Both teammates use the same merged code and pinned image. Review the existing scoped-helper traces together. Repeat calibration only if the implementation changes.
3. On each machine use its own validated SAIL configuration and a single-owner account order. Set `OWNER=MAHIKA SHARD=0` or `OWNER=MAHIR SHARD=1`, then prepare with the same argument order.

```sh
export USER_PREFIX="$OWNER" SAIL_ACCOUNT="$OWNER" SAIL_ACCOUNT_ORDER="$OWNER"
export MODEL_ID=google/gemma-4-31B-it EVAL_BACKEND=docker
export EVAL_IMAGE=sha256:5960fc9a5ef03bf6aacb22a249fc53d567c523aed351d76f509980406e0b3db9
export "${OWNER}_SAIL_MODEL_ID=$MODEL_ID"
export "${OWNER}_SAIL_MODEL_REVISION=sail-unreported-revision-study-v1"
export "${OWNER}_SAIL_SERVING_ID=sail-hosted-unreported-study-v1"
python scripts/run_sweep.py --prepare-only --provider sail \
  --benchmark-manifest tasks/manager_worker_fresh20_frozen.json \
  --conditions strong_single manager_team --n 1 4 --budget 24000 \
  --seeds 1 --concurrency 4 --shard-count 2 --shard-index "$SHARD" \
  --results "results/fresh20-shard-${SHARD}.jsonl"
```

4. Compare the full prepared experiment ID and the frozen manifest checksum. Verify each machine has its assigned index and the ten IDs above, zero overlap, and a 20-ID union. Both shards share a full-study experiment ID even if someone accidentally selects the wrong index. Launch by removing `--prepare-only` only after these checks and joint sign-off. Keep the same results path on resume.

## Readout

Use the post-review Docker verdict as the primary outcome. Report each system's pass count out of 20, the paired pass-rate difference (team minus single), and how many tasks only one system solved in each direction. Resample whole task pairs for a 95% interval; report the exact paired McNemar test for discordant tasks. A single replicate limits conclusions about sampling variability. Report measured input and output tokens by system; SAIL does not provide the project's controlled latency measurement.

Preserve both complete versions, stage usage, call IDs, and manager assignments. Score pre-review and post-review versions offline with the same tests and image. Compare keep-original, take-reviewed, and the same selector frozen on prior data before fresh outcomes are opened. Treat these comparisons and subgroup results by reconciled decomposability as secondary. Verify 40 unique cells and 20 complete pairs when merging the shards.
