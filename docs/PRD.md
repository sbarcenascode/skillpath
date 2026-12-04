# Skillpath: product requirements

**Status:** approved on 4 December 2026.
**Deadline:** Wednesday 9 December 2026, 09:00 CET.

This is our plan. The challenge's own rules are in [CHALLENGE.md](CHALLENGE.md) and win if the two disagree.

## Summary

Skillpath helps a developer get from the skills they have to a goal they choose. They enter their skills and pick a goal. Skillpath shows what's missing, puts it in a sensible order, and tracks progress. An AI coach then adapts the path to what they already know.

**Who it's for:** a working developer moving to a new role, project or stack. They don't want a beginner course that repeats things they know from another language.

## Use cases

### 1. Create a skill profile
*"As a developer, I record what I know and where I want to go."*

- Enter a nickname, years of experience, and skills with a level: beginner, intermediate or advanced.
- Pick a goal. Each goal is a role, a project or a new stack.
- The profile is still there after the server restarts.

### 2. See the skill gaps
*"As a developer, I see which skills I'm missing for my goal."*

- A gap is a skill the goal needs that I don't have, or have at too low a level.
- I can add any skill from `skills.json` to the list, or remove one I don't want.

### 3. Get a learning path
*"As a developer, I see what to learn, in what order, and how long it takes."*

- Each gap becomes one step, with an estimate in hours and a total for the path.
- A step never comes before something it depends on.
- This works without AI.

### 4. Track progress
*"As a developer, I mark steps as done and see what's next."*

- Finishing a step updates that skill's level in my profile.
- The next step is always highlighted.
- If I change my goal or skills, the path is rebuilt. Finished work is kept, and the page lists which steps were added or removed.

### 5. Adapt the path with the AI coach
*"As a developer, I don't waste time on things I already know."*

- For each step, the coach suggests keeping, shortening or skipping it, and gives a reason based on my skills. Example: "You know async from JavaScript, so focus on how Python's event loop differs."
- The page shows the standard path and the adapted one, so the difference is clear.
- The coach only suggests. I decide whether to skip a step.

**When the AI fails**, the user still gets the standard path, with a short message saying the coach wasn't available. This covers missing credentials, timeouts, API errors, refusals and invalid answers.

## Where the data comes from

`skills.json` has 100 skills and their groups, but no goals, levels or learning order. We add:

| Data | Source |
|---|---|
| Goals | A small file of ready-made goals, each listing the skills and levels it needs |
| Learning order | A small hand-written list of which skill should come before which |
| Hours per step | A simple rule based on the level to reach, shown as a rough estimate |

We start with one goal of each type:

| Type | Goal | Skills |
|---|---|---|
| Role | Python backend developer | Python, FastAPI, SQL, PostgreSQL, REST API, Docker, Git |
| Project | Assistant that answers questions about documents | Python, FastAPI, Prompt Engineering, RAG, AI Engineering |
| New stack | Go services | Golang, REST API, PostgreSQL, Docker, Microservices |

## Tech stack

| Part | Choice | Why |
|---|---|---|
| Language | Python 3.13 | One of the two stacks assigned to us |
| Web | FastAPI | Validation and API docs come from the types |
| Pages | HTML rendered by Python (Jinja2) | Keeps almost all the code in Python, the stack being judged |
| Storage | SQLite, from the standard library | No database server to install |
| Ordering | `graphlib`, from the standard library | Catches skills that require each other in our hand-written list |
| AI | Claude Opus 5.5 through the official `anthropic` package | Can return answers in a fixed structure that we can check |
| Quality | ruff, mypy, pytest, import-linter | One command, `make check`, runs them all |

**How the AI is used:** one request per adaptation, with the answer in a fixed structure. Our code checks it before showing it: every step must exist in the standard path, appear once, and have a sensible time estimate. The nickname is never sent.

The code follows the layers described in [AGENTS.md](../AGENTS.md).

## Not included

Accounts and passwords, course content or links, deployment to a public server, and a mobile app.

## Schedule

| Day | Result |
|---|---|
| Fri 4 Dec | Foundations, profile and skill gaps |
| Sat 5 Dec | Learning path and progress |
| Sun 6 Dec | AI coach, including every failure case |
| Mon 7 Dec | Page design, full test, README; extensions if there's time |
| Tue 8 Dec | Demo video, public repo, cleaned agent logs, submission |

**Possible extensions**, which only break ties: plan steps around the minutes free each day, or describe a custom goal in your own words and let the AI suggest its skills.

## Demo (3 minutes)

1. Create a profile for a JavaScript developer who wants to become a Python backend developer.
2. Show the gaps, then add one skill and remove another.
3. Show the path with its order and hours.
4. Run the AI coach and compare the two paths.
5. Mark a step done, then change the goal and show what happened to the path.
6. Restart with the AI unreachable and show that the standard path still works.

## Done means

- All five use cases work on screen, following the demo above.
- The AI coach has a test for each failure case.
- `make check` passes, and the README's steps work on a fresh copy of the repo.
- Everything on the submission checklist in [CHALLENGE.md](CHALLENGE.md) is ready.

## Decisions for the owner

1. **AI access:** the coach needs Claude API access, which is billed by use. One adaptation should cost under about $0.10 (an estimate, to be measured). Without access, everything else still works, but the demo needs it.
2. **Goals:** are the three starting goals the right ones for the demo?
