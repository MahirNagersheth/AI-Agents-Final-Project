# FinQL poster, Claude version

A redesigned 48 × 36 in print poster for *When Do Coding Agents Benefit from Coordination?*, with three new post hoc analyses computed from the archived runs. No new model calls were made.

| File | What it is |
|---|---|
| `FinQL-poster-claude.pdf` | Print file, one page, 48 × 36 in, fonts embedded, all content at least 0.6 in from every edge |
| `FinQL-poster-claude-36x48-rotated.pdf` | Same poster turned 90°: page 36 in wide × 48 in tall, for forms that need width = roll width |
| `FinQL-poster-claude-preview.png` | Half-resolution preview (2304 × 1728) |
| `FinQL-poster-claude.html` | Editable source; the PDF is printed from it |
| `analysis/poster_analyses.py` | Reproduces every number on the poster from results revision `546a937` |
| `analysis/output/` | Tables and `summary.json` written by that script |

## What changed from the submitted poster

The submitted poster reports what happened. This version adds why it happened. The center column keeps the two-budget figure and adds three panels built from saved drafts, call logs and cached Docker verdicts.

1. **Tokens per call set the score.** Re-plotting all 32 Phase 2 settings by the output tokens each call was allowed makes the 6k and 24k results line up. In 9 pairs of settings that share a per-call cap but differ 4× in agents and budget, pass counts are within one task, and only 9 of 270 task pairs disagree. Every setting with 750 or more tokens per call passed 13–16 of 30; every setting with 500 or fewer passed 11 or fewer. The longest complete answer in the Phase 1 logs was 733 tokens.
2. **Revision broke drafts by running out of room.** Of the 205 passing drafts that revision broke in Phase 1, 187 were cut off at the cap and became syntax errors. With room to finish, revision broke 18 of 603 passing drafts (3%) and repaired 6 of 526 complete but failing drafts (1%). The report's "26% of passing drafts broke" is accurate, but it is mostly truncation, not harmful peer advice.
3. **Most tasks were solved every time or never.** In 15 independent one-shot attempts per task, 12 tasks always passed, 14 never passed and 4 were mixed. A perfect selector over unlimited samples would reach 16.0 tasks, against 15.3 for one attempt. On the 14 never-solved tasks, 3 of 910 submitted programs from any system passed, and 0 of 3,906 coordinated drafts did.

Phase 3 also gets a token breakdown by stage (`analysis/output/phase3_stage_means.csv`). The team's integration call alone averaged 624 output tokens, more than the single agent's whole draft (355).

All three panels are descriptive, with one generation per Phase 2 setting, and the poster labels them post hoc. If you keep them, the report should get matching text before anyone cites the poster.

## Checked against the raw exports

Every headline on the submitted poster reproduces from revision `546a937`: Phase 1 audited rates, Phase 2 counts and truncation, latency, the 345/360 tied votes, the Holm-adjusted exact tests and the Phase 3 outcomes. One small correction: the Phase 3 input ratio is 67,495 / 18,619 = 3.625, which rounds to **3.63**, not the 3.62 in the report. The poster says 3.6×.

## Rebuild or edit

Edit `FinQL-poster-claude.html`, then print it with Chrome (needs internet for the Literata font):

```
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --no-pdf-header-footer \
  --virtual-time-budget=15000 --print-to-pdf=FinQL-poster-claude.pdf FinQL-poster-claude.html
```

The same design is also an editable canvas at https://claude.ai/artifact/BqpzJhvVe2f6SVaCn6RXrm. It is private until shared from its Share menu. The canvas also holds a blank starter artboard the editor created, which you can delete. The print shop does not print to the edge, so keep everything at least 0.5 in inside the page.

## Reproduce the numbers

```
mkdir -p /tmp/finql-546a937
git archive 546a937  # run from the repository root | tar -x -C /tmp/finql-546a937
python3 analysis/poster_analyses.py /tmp/finql-546a937 --out analysis/output
```

Requires pandas and numpy. No Docker, API keys or model calls.
