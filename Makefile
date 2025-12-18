.PHONY: help install dev-install test test-cov test-unit test-integration lint format type-check clean build docs serve-docs pre-commit install-pre-commit

# Default target
help: ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  %-20s %s\n", $$1, $$2}'

# Installation
install: ## Install the package
	pip install -e .

dev-install: ## Install development dependencies
	pip install -e ".[dev,test]"

# Testing
test: ## Run all tests
	pytest

test-cov: ## Run tests with coverage
	pytest --cov=src --cov-report=html --cov-report=term-missing

test-unit: ## Run unit tests only
	pytest -m "not integration"

test-integration: ## Run integration tests only
	pytest -m integration

# Code quality
lint: ## Run linting
	ruff check src tests

format: ## Format code with black and isort
	black src tests
	isort src tests

type-check: ## Run mypy type checking
	mypy src

# Pre-commit
pre-commit: ## Run pre-commit on all files
	pre-commit run --all-files

install-pre-commit: ## Install pre-commit hooks
	pre-commit install

# Cleanup
clean: ## Clean up build artifacts and cache
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .pytest_cache/
	rm -rf .mypy_cache/
	rm -rf __pycache__/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# Build
build: ## Build the package
	python -m build

# Documentation
docs: ## Build documentation
	sphinx-build docs docs/_build/html

serve-docs: ## Serve documentation locally
	sphinx-autobuild docs docs/_build/html --open-browser --reload-delay 1

# Development server
run-agent: ## Run the stock agent
	python -m stock_agent.agent.stock_agent

run-api: ## Run the FastAPI server
	uvicorn stock_agent.api:app --reload

# Database
init-db: ## Initialize the database
	python -c "from stock_agent.database.db_manager import DatabaseManager; db = DatabaseManager(); db.init_db()"

# Jupyter
notebook: ## Start Jupyter notebook
	jupyter notebook

# Docker (if needed in future)
# docker-build: ## Build Docker image
# 	docker build -t stock-agent .

# docker-run: ## Run Docker container
# 	docker run -p 8000:8000 stock-agent
