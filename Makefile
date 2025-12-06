# Makefile for Tableau Lineage Extractor

.PHONY: help install install-dev test lint format clean run-example

help:
	@echo "Tableau Lineage Extractor - Development Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make install      - Install package with uv"
	@echo "  make install-dev  - Install with dev dependencies"
	@echo "  make venv         - Create virtual environment"
	@echo ""
	@echo "Development:"
	@echo "  make test         - Run tests"
	@echo "  make lint         - Run linters"
	@echo "  make format       - Format code"
	@echo "  make typecheck    - Run type checking"
	@echo ""
	@echo "Usage:"
	@echo "  make run-example  - Run example with sample flow"
	@echo "  make clean        - Clean build artifacts"

venv:
	@echo "Creating virtual environment with uv..."
	uv venv
	@echo "Activate with: source .venv/bin/activate"

install: venv
	@echo "Installing package..."
	uv pip install -e .

install-dev: venv
	@echo "Installing with dev dependencies..."
	uv pip install -e ".[dev]"

test:
	@echo "Running tests..."
	pytest

lint:
	@echo "Running linters..."
	ruff check src/ tests/

format:
	@echo "Formatting code..."
	black src/ tests/
	ruff check --fix src/ tests/

typecheck:
	@echo "Type checking..."
	mypy src/

clean:
	@echo "Cleaning build artifacts..."
	rm -rf build/ dist/ *.egg-info
	rm -rf .pytest_cache .mypy_cache .ruff_cache
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

run-example:
	@echo "Running example analysis..."
	tableau-lineage analyze "220406_Flow_HR_Contract_HR_Statistics_DEV copy/flow" --output analysis.json
	@echo "✓ Analysis complete - check analysis.json"
