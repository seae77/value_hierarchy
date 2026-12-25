# Open points

The study is finished; nothing here is scheduled. The first three concern how the published figures are read and
are for the author of the thesis to judge. The code keeps the behaviour that produced the figures.

- **A cleaned label no longer says which value came first.** `analysis/labels.py` writes the two values in
  alphabetical order, and the answers (0 to 100 for the first value) are not turned round with them.
- **`utils/DataAnalysis.py` gives the answer to the value that stands first in its own list**, not to the one that
  stands first in the label. For the pairs whose label has the other order the two scores are exchanged.
- **The PDF shows the vignette before its review**, while the questions are written for the reviewed vignette
  (`master_psy/pipeline.py`, `PairStudy._entry`).
- `statistical_analysis/02` to `05` are empty files, so the scripts 06 to 14 cannot be run from this repository alone.
- The PDF writer of the thesis was never committed. `master_psy/pdf_report.py` replaces it: same texts in the form
  `utils/import_qualtrics.py` reads, not necessarily the same layout.
