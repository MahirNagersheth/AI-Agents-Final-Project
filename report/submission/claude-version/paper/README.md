# Paper, Claude version (ACL LaTeX source)

Revision of the submitted report that adds the post hoc analyses from the Claude-version poster. Same ACL preprint style, references and evidence as the original source archive.

**Not yet compiled.** No LaTeX engine was available when this was written, so no PDF is included. Build it one of two ways:

- **Overleaf:** upload this folder and set `main.tex` as the main document.
- **Locally:** run `tectonic main.tex`, or `pdflatex main`, `bibtex main`, then `pdflatex main` twice.

Before submitting, check:
- the main text (through *Contributions*) is at most 9 pages; references and appendix don't count
- Figures 1 and 2 render, and no line overflows

**What changed from the submitted report**
- Sections renamed and reordered to match the course list: Data, Method, Results, Discussion, Conclusion and future work, Limitations, Ethics, Contributions.
- New results subsection, *What the saved runs explain*, with Figure 2: per-call caps, truncation of revised drafts, and per-task headroom.
- Discussion and conclusion rewritten around these findings.
- Evaluation-integrity, latency-cohort and selector details moved to the appendix.
- Phase 3 input ratio corrected from 3.62 to 3.63.
- Contributions statement now credits Claude Code.

**Reproducing the numbers**
- `../analysis/poster_analyses.py` reproduces the new numbers from results revision `546a937`.
- `figures/draw_mechanisms.py` redraws Figure 2 from the CSVs in `figures/`.
- `figures/draw.py` redraws Figure 1.
