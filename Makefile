.PHONY: install run test format lint clean help dev

help: ## Show this help message
	@echo "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies with Poetry
	poetry install

dev: ## Install all dependencies including dev tools
	poetry install --with dev

run: ## Run the Streamlit app
	poetry run streamlit run streamlit_app.py

test: ## Run tests
	poetry run python test_rank_utils.py

test-pytest: ## Run pytest tests (when available)
	poetry run pytest

test-cov: ## Run tests with coverage
	poetry run pytest --cov --cov-report=html --cov-report=term

format: ## Format code with black and isort
	poetry run black .
	poetry run isort .

lint: ## Run linting checks
	poetry run flake8 .
	poetry run mypy .

check: format lint test ## Run all checks (format, lint, test)

shell: ## Activate Poetry virtual environment
	poetry shell

update: ## Update dependencies
	poetry update

show: ## Show installed packages
	poetry show

clean: ## Clean cache and generated files
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".pytest_cache" -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name ".mypy_cache" -exec rm -rf {} + 2>/dev/null || true
	rm -rf htmlcov/
	rm -f .coverage

clean-all: clean ## Clean everything including venv
	poetry env remove python 2>/dev/null || true

build: ## Build the package
	poetry build

info: ## Show environment info
	poetry env info
