# Working in this repository

Skillpath turns a developer's skills and a goal into a step-by-step learning
path. It is a five-day solo hackathon entry in Python. Judges score how
idiomatic the Python is and how well the LLM feature works, including when an
LLM call fails. The brief is in `docs/CHALLENGE.md`; never edit that file.

What we are building, and in what order, is in `docs/PRD.md`. Read it before
starting a feature, and update it when the owner changes the plan.

The owner is a senior JavaScript/TypeScript engineer using this project to
learn Python. **Explain your choices as you work**: what you chose, the main
alternative, why, and what it costs, with a TypeScript comparison where one
helps. A change with no explanation is not finished.

## Before you hand work over

```sh
make check   # format check, lint, types, layer rule, tests; must pass
make fmt     # apply formatting and safe lint fixes
make run     # serve on http://127.0.0.1:8000 (API docs at /docs)
```

Use `uv add <pkg>` (or `uv add --dev <pkg>`) for dependencies; never pip.
Every new dependency needs a reason you can state in one sentence.

## Where things go

```
src/skillpath/
  domain/        model and rules. Standard library only.
  application/   use cases: plain functions over the domain. No I/O.
  adapters/      outbound I/O (files, SQLite, the Claude API)
  web/           inbound HTTP: pages, API routes, templates, styles, errors
  config.py      settings from SKILLPATH_* environment variables
  main.py        composition root: the only module that knows every layer
tests/           mirrors the tree above
```

**The dependency rule:** imports point inward only.
`main` → `web`, `adapters` → `application` → `domain`. `web` and `adapters`
never import each other. `domain` and `application` never import FastAPI,
pydantic, sqlite3 or an LLM SDK. `make check` enforces this with import-linter
(contracts in `pyproject.toml`). If a contract breaks, move the code; do not
relax the contract.

## Adding a feature

Copy the skills slice. Read these four files first, in this order:
`domain/skills.py`, `application/skill_catalog.py`, `adapters/skills_json.py`,
`web/skills.py`, plus their tests.

1. **Domain**: frozen dataclasses (`@dataclass(frozen=True, slots=True)`) and
   the rules that are true whatever the interface or storage. Errors subclass
   `DomainError`.
2. **Application**: one module per area; each use case is a function that takes
   its collaborators as arguments and returns domain values or small frozen
   read models.
3. **Adapters**: one module per outside system. Validate outside data here,
   once (pydantic is fine), and return domain objects.
4. **Web**: one router module per area, with its pydantic schemas beside it.
   Handlers are plain `def`, ask for dependencies via `web/dependencies.py`,
   call one use case, and map the result to a response schema. No `try/except`
   in handlers: add the error to the table in `web/errors.py`.
5. **Wire it** in `main.py` and `web/app.py` (`create_app` takes collaborators
   as keyword arguments).
6. **Test each layer** where the logic is: domain and application with plain
   objects, adapters against real files or a temporary database, web through
   `TestClient(create_app(...))` with in-memory stand-ins.

### When a use case needs I/O (database, LLM)

The skills slice has no port because its data is loaded once and passed in as
a value. Storage and the LLM are different: the use case must call out. Copy
`ProfileRepository` (`application/profiles.py`), `adapters/sqlite_profiles.py`
and the in-memory stand-in in `tests/conftest.py`:

- Declare what the use case needs as a `typing.Protocol` in the application
  module that uses it, named for the role (`ProfileRepository`,
  `Coach`), with only the methods that use case calls.
- Implement it in `adapters/` (for example `adapters/sqlite_profiles.py`,
  `adapters/claude_coach.py`). The adapter does not inherit from the Protocol;
  matching its methods is enough, and mypy checks the match in `main.py`.
- In tests, pass a small fake class or function. Do not patch modules.
- Do not add a Protocol for something with one implementation and no I/O.

### The LLM feature

The core must work with no LLM. The LLM adapter turns every failure (timeout,
HTTP error, refusal, malformed or invalid output) into one error type declared
next to its Protocol. The use case catches that one error, returns the
standard path, and says in the result which source produced it, so the
interface can show it. Set an explicit timeout. Test the failure path with a
fake that raises.

The coach does this: `application/coaching.py`, `adapters/claude_coach.py`. Its
tests run the real `anthropic` package against a fake server; add a case there
for any new way to fail.

### Storage and pages

SQLite lives in `adapters/sqlite_*.py`; database files are ignored by git. Pages
follow `web/profiles.py`: a form posts, the handler calls one use case, then
redirects back to the page.

Before styling a page, load the `design-system` skill
(`.claude/skills/design-system/SKILL.md`): pages use the Blureffect tokens, and
`tokens.css` is generated from `design_tokens/tokens/` with `make tokens`.

## Conventions

- Python 3.13 syntax: `X | None`, built-in generics (`list[int]`),
  `from collections.abc import ...`.
- Every function is fully typed; mypy runs in strict mode. No `Any`, and no
  `# type: ignore` without the error code and a reason.
- Absolute imports only (`from skillpath.domain.skills import Skill`).
- Prefer functions and the standard library. Add a class when there is state
  with rules to protect; add an abstraction when there is a real boundary.
- Immutable by default: frozen dataclasses, tuples for returned collections.
- Raise specific exceptions; never return `None` or an error code for failure.
  Chain causes with `raise ... from exc`.
- Nothing happens at import time: no file reads, no connections, no global app.
- Docstrings say what a caller cannot see from the signature. Comments explain
  why, not what.
- Tests are named for the behaviour (`test_unknown_skill_is_a_404_...`),
  use plain `assert`, and share setup through fixtures in `tests/conftest.py`.
- The skill graph's `parent_id` is a grouping, not a prerequisite, and the
  data has no levels. Do not derive learning order from it alone.

## Challenge rules that bind every change

- **Secrets:** no keys, tokens or `.env` values in the repo, in logs, or in
  data the service stores. Read them from environment variables. No personal
  names, emails, account IDs or absolute machine paths in any file.
- **No client code or client data** anywhere, including examples and tests.
- **Stack:** Python only. A solution in another stack is discarded.
- **Decision log** (`.worklog/README.md`): when a real choice between
  alternatives is made, add a `D<n>` entry in the same commit as the first
  code that carries it out, or earlier. Follow the template, keep the file
  under 200 lines, and never write opinions or experiences on the owner's
  behalf: leave "Looking back" to them.
- **Commits:** end the message of every commit that carries out a decision
  with a trailer line `Decision: D<n>` (one line per decision). Never squash,
  rebase, amend pushed commits or force-push. Commit only when the owner asks.
