# Skillpath

A service that takes a developer's skills and a goal, and returns a learning
path they work through step by step. Built for the "Go beyond your stack"
hackathon; the original brief is kept unedited in
[docs/CHALLENGE.md](docs/CHALLENGE.md).

## Stack

**Python 3.13** with **FastAPI**, served by uvicorn. Tooling: uv, ruff, mypy,
import-linter and pytest. Planned: SQLite (standard library) for profiles and
progress, and a small web page.

## Status

Foundations and one reference slice: the skill graph from `skills.json`,
served over HTTP. The five core capabilities are built on top of this.

## Run it locally

You need [uv](https://docs.astral.sh/uv/) and nothing else: uv installs the
right Python and every dependency the first time you run a command.

```sh
make run
# or, without make:
uv run uvicorn skillpath.main:build_app --factory --reload
```

Then open:

- <http://127.0.0.1:8000/api/skills> for every skill
- <http://127.0.0.1:8000/api/skills/33> for one skill with its groups and children
- <http://127.0.0.1:8000/docs> for interactive API docs

Run these from the repository root, where `skills.json` lives. To load the
skills from another place, set `SKILLPATH_SKILLS_FILE` to its path.

## Check it

```sh
make check
```

This runs the format check, the linter, the type checker, the layer rule and
the tests, and stops at the first failure. `make fmt` applies formatting.

## How the code is organised

```
src/skillpath/
  domain/        the model and its rules; standard library only
  application/   use cases, written as plain functions over the domain
  adapters/      outbound I/O: the skills file now; SQLite and the LLM later
  web/           inbound HTTP: routes, response schemas, error mapping
  config.py      settings read from environment variables
  main.py        wires the layers together
tests/           mirrors src/skillpath/
```

Imports only point inward (`main` → `web`, `adapters` → `application` →
`domain`), and `make check` fails if one does not. [AGENTS.md](AGENTS.md) has
the conventions for adding a feature, and
[.worklog/README.md](.worklog/README.md) records the main decisions and why.

## Secrets

None are needed yet. When the LLM feature arrives, its API key is read from an
environment variable. `.env` files are ignored by git and must never be
committed.
