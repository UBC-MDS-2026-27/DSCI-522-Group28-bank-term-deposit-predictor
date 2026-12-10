# Changelog

## Milestone 4 Fixes

- **Feedback**: Only HTML output format was listed, and the report date was hardcoded (`"2026/11/19"`).
  - **Source**: TA feedback (Milestone 2, Gradescope)
  - **Change**: Updated `reports/bank_term_deposit_predictor.qmd` YAML header to use `date: today` and added `typst: default` under `format:` alongside `html: default`.
  - **Evidence**: [PR #105](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/pull/105)

- **Feedback**: Directly compare model precision (64.1%) to the overall subscription rate (11.7%) in the Results/Discussion section.
  - **Source**: Peer review (https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/30#issuecomment-7602350278)
  - **Change**: Added an inline-code comparison in `reports/bank_term_deposit_predictor.qmd` contrasting test precision against the baseline subscription rate.
  - **Evidence**: [PR #106](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/pull/106)

- **Feedback**: Document how the missing-value validation thresholds (1% `job`, 5% `education`, 85% `poutcome`) were determined in `scripts/split_data.py`.
  - **Source**: Peer review (https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/30#issuecomment-7602350278)
  - **Change**: Added explanatory comments in `scripts/split_data.py` noting the baseline missingness rates and buffer rationale.
  - **Evidence**: [PR #106](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/pull/106)

- **Feedback**: Add author affiliations to the report.
  - **Source**: Peer review (https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/30#issuecomment-7602350278)
  - **Change**: Added UBC MDS affiliations for all four authors in `reports/bank_term_deposit_predictor.qmd` YAML header.
  - **Evidence**: [PR #103](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/pull/103/changes)