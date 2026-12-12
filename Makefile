# Makefile for AI-Powered GitHub Issue Classification

.PHONY: setup data features train eval api app test clean help

## Setup: Install dependencies and initialize environment
setup:
	@echo "Setting up Python environment..."
	python --version || (echo "Python 3.11 required" && exit 1)
	pip install --upgrade pip
	pip install pandas scikit-learn numpy fastapi uvicorn streamlit joblib pytest ruff pre-commit plotly pyyaml
	@echo "✅ Environment setup complete"
	@echo "📋 Remember to: copy .env.example to .env and set GITHUB_TOKEN"

## Data: Fetch raw issues from GitHub API
data:
	@echo "Fetching raw issues from GitHub..."
	@python -m src.issueclf.collect
	@echo "✅ Raw data saved to data/raw/"

## Features: Preprocess and create splits
features:
	@echo "Processing data and creating splits..."
	@python -m src.issueclf.preprocess
	@python -m src.issueclf.split_data
	@echo "✅ Processed data saved to data/processed/ and data/splits/"

## Train: Train ML models
train:
	@echo "Training ML models..."
	@python -m src.issueclf.train
	@echo "✅ Models saved to models/"

## Eval: Evaluate on test set
eval:
	@echo "Evaluating models..."
	@python -m src.issueclf.evaluate
	@echo "✅ Evaluation results in reports/"

## API: Start FastAPI server
api:
	@echo "Starting FastAPI server..."
	@cd api && uvicorn main:app --reload

## App: Start Streamlit dashboard
app:
	@echo "Starting Streamlit dashboard..."
	@cd app && streamlit run streamlit_app.py

## Test: Run pytest suite
test:
	@echo "Running test suite..."
	@pytest tests/ -v
	@echo "✅ Tests complete"

## Clean: Remove generated files
clean:
	@echo "Cleaning generated files..."
	rm -rf data/raw/* data/processed/* data/splits/* models/* reports/*
	@echo "✅ Clean complete"

## Help: Show this help
help:
	@grep -E '^[a-zA-Z_-]+:.*?## .+$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "} {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'