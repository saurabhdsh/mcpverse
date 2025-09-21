# MCPify Makefile
# Universal MCP Converter with Interactive CLI

.PHONY: help install install-dev test lint format clean demo registry docker-build docker-run

# Default target
help:
	@echo "🚀 MCPify - Universal MCP Converter"
	@echo "=================================="
	@echo ""
	@echo "Available targets:"
	@echo "  install      Install MCPify in development mode"
	@echo "  install-dev  Install with development dependencies"
	@echo "  test         Run tests with coverage"
	@echo "  lint         Run linting (ruff, black, mypy)"
	@echo "  format       Format code (black, ruff)"
	@echo "  clean        Clean build artifacts"
	@echo "  demo         Run the demo script"
	@echo "  registry     Start the registry service"
	@echo "  docker-build Build Docker images"
	@echo "  docker-run   Run with Docker Compose"
	@echo "  check        Run all checks (lint + test)"

# Installation
install:
	pip install -e .

install-dev:
	pip install -e ".[dev]"
	pre-commit install

# Testing
test:
	python -m pytest tests/ -v --cov=mcpify --cov-report=html --cov-report=term-missing

test-quick:
	python -m pytest tests/ -v

# Linting and formatting
lint:
	ruff check .
	black --check .
	mypy mcpify/

format:
	black .
	ruff check --fix .

# Clean up
clean:
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf .coverage
	rm -rf htmlcov/
	rm -rf .mypy_cache/
	rm -rf .ruff_cache/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# Demo and examples
demo:
	python examples/demo.py

demo-langgraph:
	python -m mcpify convert examples/langgraph_example.py --output ./demo-output --framework langgraph

demo-crewai:
	python -m mcpify convert examples/crewai_example.py --output ./demo-output --framework crewai

# Registry service
registry:
	python scripts/run_registry.py

registry-dev:
	uvicorn mcpify.registry.app:create_app --reload --host 0.0.0.0 --port 8000

# Docker
docker-build:
	docker-compose build

docker-run:
	docker-compose up

docker-registry:
	docker-compose up mcpify-registry

# Development
dev-setup: install-dev
	@echo "✅ Development environment set up!"
	@echo "Run 'make test' to verify everything works"

# All checks
check: lint test

# CI/CD
ci: clean install-dev check

# Release
release-check:
	python -c "import mcpify; print(f'MCPify v{mcpify.__version__}')"

# Quick start
quickstart: install-dev demo
	@echo "🎉 Quick start complete!"
	@echo "Try: python -m mcpify --help"

# Show project info
info:
	@echo "📊 MCPify Project Info"
	@echo "====================="
	@echo "Python version: $(shell python --version)"
	@echo "Project root: $(shell pwd)"
	@echo "Package: $(shell python -c 'import mcpify; print(mcpify.__version__)' 2>/dev/null || echo 'Not installed')"
	@echo ""
	@echo "Available commands:"
	@echo "  make help        - Show this help"
	@echo "  make install     - Install MCPify"
	@echo "  make demo        - Run demo"
	@echo "  make test        - Run tests"
	@echo "  make registry    - Start registry"
