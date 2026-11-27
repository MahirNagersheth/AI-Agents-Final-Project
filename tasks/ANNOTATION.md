# Pilot selection and decomposability rubric

Pilot v1 freezes BigCodeBench v0.1.1 IDs 0, 1, 4, 5 and 6 and the snapshot
checksum in research_pilot.json before any model outputs. These five
standard-library tasks cover permutation/numerical aggregation, random strings,
histogram merging, per-key statistics, and filesystem/regex selection. They
form a bounded feasibility pilot, not a representative sample of all 1,140
benchmark tasks. Avoid generalizing pilot accuracy or costs to library-heavy
or more difficult tasks without a broader pilot.

Label true when the specification admits multiple independent subproblems with
an explicit merge and useful partial outputs. Mere sequential stages do not
qualify. Label false for one tightly coupled calculation/selection procedure.
This is structural task decomposability, not a claim that more LLMs will help
or that the current debate strategy explicitly assigns subtasks.

Labels: 0=false, 1=false, 4=true, 5=true, 6=false. Per-task reasoning is in the
manifest. Labels are Codex-assisted annotations made for Mahir, not independent
agreement by both teammates. Mahika should review the rubric blind to model
outcomes. Record disagreements as new manifest versions before inference;
never relabel after inspecting treatment performance. Tiny per-stratum counts
make pilot H2 estimates exploratory only.

The later 20–30 task set is not frozen yet: stratify by this rubric and task
family/dependencies, expand the evaluator as needed, and size it using measured
pilot costs. Do not select tasks based on which condition wins.

## November 26 assisted full-set draft

research_draft.json contains explicit structural labels and reasons for all
30 imported candidates. This supersedes the snapshot's library-count heuristic
for review purposes only. Mahir and Mahika have not independently signed off.
Pilot aggregate outcomes are already known; the five prior labels are unchanged.
The assistant did not review new-task model outputs. Labels must be reviewed
and a new frozen manifest committed before paid sweep generation. Dependency
validation is separate from labeling and does not justify outcome-based task
selection. The set remains a convenience sample with clustering in plotting,
random data and simple statistics; acknowledge that limitation in the report.

## November 27 approval and freeze

Mahika reported approval of the draft labels in the shared conversation, and
Mahir requested freezing the approved file. `research_frozen.json` preserves
all 30 IDs, their order and all labels/reasons unchanged. This is review of
assisted labels, not an independently measured inter-rater agreement study.
Keep task 6 in primary with published tests; separately analyze exclusion and
disclose that its fixture defect was diagnosed after the pilot.
