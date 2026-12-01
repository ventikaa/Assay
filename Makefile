.PHONY: install test lint format typecheck check

install:
	uv venv --python 3.11 .venv
	uv pip install --python .venv/bin/python -e ".[dev,llm]"

test:
	.venv/bin/pytest

lint:
	.venv/bin/ruff check .

format:
	.venv/bin/ruff format .

typecheck:
	.venv/bin/mypy

check: lint typecheck test
