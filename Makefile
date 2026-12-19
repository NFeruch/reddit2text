.PHONY: all setup lint test integration

all: setup

setup:
	uv sync --locked --extra dev

lint:
	.venv/bin/ruff check reddit2text tests
	.venv/bin/ruff format --check reddit2text tests
	.venv/bin/mypy reddit2text

test:
	.venv/bin/python -m pytest tests -m "not integration"

integration:
	.venv/bin/python -m pytest tests -m integration

.PHONY: clean setup-clean
clean:
	rm -rf .venv .mypy_cache .pytest_cache .ruff_cache build dist reddit2text.egg-info reddit2text/__pycache__ tests/__pycache__

setup-clean: clean
	$(MAKE) setup
