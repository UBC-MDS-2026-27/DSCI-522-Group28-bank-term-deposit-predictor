# All Target
all: results/bank_model.pickle publish

.PHONY: all clean publish validate test

# Download the Bank Marketing dataset
data/raw/bank_marketing.csv: scripts/download_data.py
	uv run python scripts/download_data.py \
		--dataset-id 222 \
		--write-to data/raw/bank_marketing.csv

# Validate the raw dataset and training correlations
validate: data/raw/bank_marketing.csv scripts/validation.py
	uv run python scripts/validation.py \
		--raw-data data/raw/bank_marketing.csv \
		--test-size 0.2 \
		--seed 522

# Validate, clean, and split the raw data
data/processed/bank_train.csv data/processed/bank_test.csv &: data/raw/bank_marketing.csv scripts/split_data.py scripts/validation.py
	uv run python scripts/split_data.py \
		--raw-data data/raw/bank_marketing.csv \
		--out-dir data/processed \
		--test-size 0.2 \
		--seed 522

# Perform EDA, generate exploratory tables and figures
results/training_summary.csv results/training_subscription.png results/eda_metrics.csv &: data/processed/bank_train.csv scripts/eda.py src/split_features_target.py src/calculate_subscription_rates.py src/build_training_summary.py
	uv run python scripts/eda.py \
		--training-data data/processed/bank_train.csv \
		--out-dir results

# Fit the model and evaluate its performance on test data
results/bank_model.pickle results/test_performance.csv results/test_metrics.csv results/test_confusion.png &: data/processed/bank_train.csv data/processed/bank_test.csv scripts/fit_and_evaluate.py src/split_features_target.py src/compute_metrics.py
	uv run python scripts/fit_and_evaluate.py \
		--train-data data/processed/bank_train.csv \
		--test-data data/processed/bank_test.csv \
		--out-dir results \
		--seed 522

# Render Quarto report (HTML and PDF)
reports/bank_term_deposit_predictor.html reports/bank_term_deposit_predictor.pdf &: \
	reports/bank_term_deposit_predictor.qmd \
	reports/references.bib \
	_quarto.yml \
	data/raw/bank_marketing.csv \
	results/training_summary.csv \
	results/training_subscription.png \
	results/eda_metrics.csv \
	results/test_performance.csv \
	results/test_metrics.csv \
	results/test_confusion.png
	uv run quarto render reports/bank_term_deposit_predictor.qmd

# Publish rendered report
publish: reports/bank_term_deposit_predictor.html
	mkdir -p docs
	cp reports/bank_term_deposit_predictor.html docs/index.html


# Run the pytest test suite
test:
	uv run python -m pytest tests/

# Clean Target
clean:
	rm -f data/raw/bank_marketing.csv
	rm -f data/processed/bank_train.csv
	rm -f data/processed/bank_test.csv
	rm -rf results/
	rm -f reports/bank_term_deposit_predictor.html
	rm -f reports/bank_term_deposit_predictor.pdf
	rm -rf reports/bank_term_deposit_predictor_files/
	rm -rf .quarto/
