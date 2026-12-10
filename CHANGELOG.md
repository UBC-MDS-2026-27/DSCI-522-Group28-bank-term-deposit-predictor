# Changelog

## Milestone 4 Fixes

- **Feedback**: Only HTML output format was listed, and the report date was hardcoded (`"2026/11/19"`).
  - **Source**: TA feedback (Milestone 2, Gradescope)
  - **Change**: Updated `reports/report.qmd` YAML header to use `date: today` and added `typst: default` under `format:` alongside `html: default`.
  - **Evidence**: [PR #105](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/pull/105)