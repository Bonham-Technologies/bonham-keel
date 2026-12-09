.PHONY: lint test build clean

lint:
	uv run ruff check .
	uv run ruff format --check .

test:
	uv run pytest

# The wheel and sdist, then the wheel alone in a fresh venv with only the core dependencies.
build:
	rm -rf dist
	uv build
	scripts/check_wheel.sh $(or $(PYTHON),3.12) dist/*.whl

clean:
	rm -rf dist .venv-check .coverage .pytest_cache .ruff_cache
