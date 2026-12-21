# Lint only; it never rewrites files. Fix findings with `uvx ruff@0.17.8 format .` and
# `uvx ruff@0.17.8 check --fix .`.
RUFF := uvx --quiet ruff@0.17.8
TY := uvx --quiet ty@1.5.0
PY := $(wildcard scripts/*.py tests/*_test.py)

.PHONY: lint test

lint:
	$(RUFF) check .
	$(RUFF) format --check .
	TY="$(TY)" bin/ty-script $(PY)

test:
	uv run --quiet --no-project --python 3.13 --with pytest==9.2.0 pytest -q tests
