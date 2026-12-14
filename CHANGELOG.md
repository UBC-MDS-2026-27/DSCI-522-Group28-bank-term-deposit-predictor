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

- **Feedback**: Add a dedicated validation file for all data validations (following the breast cancer predictor template's `validate_split_data.py`) and add comments explaining every validation check.
  - **Source**: TA feedback
  - **Change**: Extracted all 11 Pandera data validation checks (raw data checks 1–9 and training correlation checks 10–11) into `scripts/validation.py` with explanatory comments for each check, updated `scripts/split_data.py` to import and call the validation functions, and added a `validate` target to `Makefile`.
  - **Evidence**: [PR #111](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/pull/111), [commit 95a1eda](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/commit/95a1eda), [`scripts/validation.py`](scripts/validation.py)

- **Feedback**: Include a console message during the validation process confirming all checks passed even when no data anomalies occur, to help users reproducing the analysis.
  - **Source**: Peer review (`MisShenanigans`)
  - **Change**: Updated `scripts/split_data.py` and `scripts/validation.py` to print `"All data validation checks (1-11) passed; the data is valid."` after both raw data and training correlation checks succeed.
  - **Evidence**: [commit bb14388](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/commit/bb14388), [`scripts/split_data.py#L52-L63`](scripts/split_data.py#L52-L63), [`scripts/validation.py#L290-L292`](scripts/validation.py#L290-L292)

- **Feedback**: Replace the two-bar Figure 1 (prior contact vs. no prior contact) with concise text or a table, and add a more informative graph for context.
  - **Source**: Peer review (`MisShenanigans`)
  - **Change**: Summarized the prior-contact comparison in two sentences in `reports/bank_term_deposit_predictor.qmd` (populated via inline code from `results/eda_metrics.csv`) and updated `scripts/eda.py` so Figure 1 (`results/training_subscription.png`) shows term-deposit subscription rates across client occupations (`job`) with percentage labels and a dashed overall-average reference line.
  - **Evidence**: [commit bb14388](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/commit/bb14388), [`scripts/eda.py#L67-L114`](scripts/eda.py#L67-L114), [`reports/bank_term_deposit_predictor.qmd#L112-L120`](reports/bank_term_deposit_predictor.qmd#L112-L120)

- **Feedback**: Make the report writing more engaging and interesting for the reader.
  - **Source**: Peer review (`MisShenanigans`)
  - **Change**: Revised the Summary, Introduction, Training Data Exploration, and Discussion sections in `reports/bank_term_deposit_predictor.qmd` to highlight practical telemarketing stakes (call-center capacity, wasted outreach, and precision–recall trade-offs) while preserving all inline metrics, cross-references, and BibTeX citations.
  - **Evidence**: [commit bb14388](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/commit/bb14388), [`reports/bank_term_deposit_predictor.qmd`](reports/bank_term_deposit_predictor.qmd)

- **Feedback**: In `scripts/split_data.py` / `scripts/validation.py`, issue warnings instead of rejecting the dataset when high feature/target correlations are detected.
  - **Source**: Peer review (`@Anh-Nikhrean`, https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/30#issuecomment-7570841288)
  - **Change**: Updated `validate_training_correlations` in `scripts/validation.py` to emit a `UserWarning` and console warning instead of raising `ClickException` when correlation thresholds are exceeded.
  - **Evidence**: [PR #121](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/pull/121), [`scripts/validation.py`](scripts/validation.py)

- **Feedback**: Handle the `pdays == -1` sentinel value ("no previous contact") separately from actual elapsed days instead of passing `-1` directly into `StandardScaler()`.
  - **Source**: Peer review (`@Anh-Nikhrean`, https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/30#issuecomment-7570841288)
  - **Change**: Added a binary `previously_contacted` indicator in `scripts/fit_and_evaluate.py`, replaced `-1` in `pdays` with `NaN` (median-imputed and standardized inside the `ColumnTransformer`), and updated the Methods section of `reports/bank_term_deposit_predictor.qmd`.
  - **Evidence**: [PR #122](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/pull/122), [`scripts/fit_and_evaluate.py`](scripts/fit_and_evaluate.py)

- **Feedback**: Tune the classification threshold using cross-validation instead of using the default `0.5` threshold given the class imbalance.
  - **Source**: Peer review (`@Anh-Nikhrean`, https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/30#issuecomment-7570841288)
  - **Change**: Wrapped the logistic regression pipeline in `TunedThresholdClassifierCV` (5-fold stratified CV maximizing F1 for `"yes"` via `predict_proba`) in `scripts/fit_and_evaluate.py`, saved `best_threshold` to `results/test_metrics.csv`, and updated `reports/bank_term_deposit_predictor.qmd` to report the tuned threshold inline.
  - **Evidence**: [PR #123](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/pull/123), [`scripts/fit_and_evaluate.py`](scripts/fit_and_evaluate.py)

  - **Feedback**: Restrict the `--test-size` option in `scripts/split_data.py` to valid proportions strictly between 0 and 1.
  - **Source**: Peer review (`@jerushatwinklefrancis`, https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/30)
  - **Change**: Replaced `type=float` with `click.FloatRange(min=0.0, max=1.0, min_open=True, max_open=True)` in `scripts/split_data.py` to reject invalid test-size values and provide a clear error message before calling `train_test_split()`.
  - **Evidence**: [`scripts/split_data.py`](scripts/split_data.py)

- **Feedback**: Remove the unused `Value` import and correct inconsistent keyword argument spacing in `scripts/split_data.py` and `scripts/validation.py`.
  - **Source**: Peer review (`@jerushatwinklefrancis`, https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/30)
  - **Change**: Removed the unused `Value` import and standardized code formatting in `scripts/split_data.py` and `scripts/validation.py` to improve readability and consistency.
  - **Evidence**: [`scripts/split_data.py`](scripts/split_data.py), [`scripts/validation.py`](scripts/validation.py)

- **Feedback**: Clarify that SSH-key creation is only required for the remote Positron/container workflow rather than the basic analysis workflow.
  - **Source**: Peer review (`@jerushatwinklefrancis`, https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/30)
  - **Change**: Updated `README.md` to clarify that SSH-key setup is optional for users who do not require remote container access.
  - **Evidence**: [`README.md`](README.md)

- **Feedback**: Include institutional affiliations for all authors in the report metadata.
  - **Source**: Peer review (`@jerushatwinklefrancis`, https://github.com/UBC-MDS-2026-27/data-analysis-review-2026/issues/30)
  - **Change**: Added the Master of Data Science program at the University of British Columbia as the institutional affiliation for all four authors in the YAML header of `reports/bank_term_deposit_predictor.qmd`.
  - **Evidence**: [PR #103](https://github.com/UBC-MDS-2026-27/DSCI-522-Group28-bank-term-deposit-predictor/pull/103), [`reports/bank_term_deposit_predictor.qmd`](reports/bank_term_deposit_predictor.qmd)