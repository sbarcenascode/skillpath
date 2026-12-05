# The project's task runner. `make check` is the one command to run before
# handing work over; it is what "the checks pass" means in AGENTS.md.
.PHONY: check fmt run tokens

check:  ## format check, lint, types, layer rule, tests
	uv run ruff format --check .
	uv run ruff check .
	uv run mypy
	uv run lint-imports
	uv run pytest

fmt:  ## apply formatting and the lint fixes that are safe to automate
	uv run ruff format .
	uv run ruff check --fix .

run:  ## start the service on http://127.0.0.1:8000 with auto-reload
	uv run uvicorn skillpath.main:build_app --factory --reload

tokens:  ## rebuild the stylesheet's tokens.css from design_tokens/tokens/*.json
	uv run python -m design_tokens.build
