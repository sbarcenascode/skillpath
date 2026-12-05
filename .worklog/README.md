# Work log

Record the decisions that shaped your solution, and why you made them. Pick real choices you had to weigh, not every small step. Judges and reviewers read this alongside your code, demo and agent files.

Keep it short: a few lines per field is enough. Don't put your name or other personal details in this file.

## Linking decisions to your git history

Every decision must be traceable in your commits. Follow these three rules:

1. **Give each decision an ID**: `D1`, `D2`, `D3`, and so on, in the order you make them.
2. **Log it when you make it.** Add the entry to this file in the same commit as the first code that carries the decision out, or in an earlier commit. Don't write the log at the end.
3. **Tag every commit that carries the decision out** with a trailer on the last line of the commit message:

   ```
   Add retry wrapper for outbound HTTP calls

   Decision: D4
   ```

   A commit that carries out more than one decision gets one trailer line per decision.

Don't squash, rebase or force-push your history, because that removes the link between this log and your code.

Check your links before you submit:

```
git log --grep="Decision: D4" --oneline
git log --oneline -- .worklog/README.md
```

The first command should list the commits for that decision. The second should show this file growing over the five days, not appearing in one commit at the end.

## About your build

| | |
|---|---|
| Stack you built in | Python 3.13 (FastAPI) |
| Interface (API, CLI, UI, other) | Web pages, plus a small JSON API for the skill graph |
| Coding agent(s) and model(s) | Claude Code: Claude Opus 5.5 in the main session, with a Claude Fable sub-agent |
| LLM used in the agent feature | Claude Opus 5.5, through the official `anthropic` package |
| Extensions built, if any | A study plan based on the minutes free each day |

## Decisions

Copy the block below once per decision.

### D1. Build in Python

- **When:** day 1
- **Area:** stack
- **Context:** my home stack is JavaScript/TypeScript, and the stacks assigned to me were Python and PHP. I had to pick one for the whole build.
- **Options considered:** Python; PHP.
- **Choice:** Python.
- **Why:** Python has the more mature LLM libraries, which matters for the agent feature, and it has widely shared style conventions (PEP 8, type hints, one common formatter), which gives "idiomatic" a clear target. Trade-off: it is a stack I am learning as I go.
- **Agent's role:** The agent recommended Python for its LLM libraries and shared style conventions, and I agreed.
- **Commits:** `b373b02`
- **Looking back:**

---

### D2. Layered package, with the dependency rule checked by a tool

- **When:** day 1
- **Area:** architecture
- **Context:** several agent sessions will extend this code over five days, so its structure has to survive without anyone guarding it. The LLM feature also has to fail safely, which is easier if the core logic never depends on the LLM.
- **Options considered:** (a) a flat FastAPI app with logic in the route handlers; (b) full ports-and-adapters, with an interface and a class for every layer crossing; (c) four layers (domain, application, adapters, web) with plain functions and frozen dataclasses, an interface only where a use case calls out to I/O, and import-linter failing the checks when an import points the wrong way.
- **Choice:** (c).
- **Why:** (a) is the fastest start, but nothing would stop LLM or database calls spreading into handlers, and the core could not be tested without HTTP. (b) reads as Java written in Python and adds files with no behaviour. (c) keeps the core free of frameworks and testable with plain objects, and the rule is enforced by `make check` instead of by review. Trade-offs: more files than a flat app, one extra dev dependency, and separate response schemas at the HTTP edge that repeat some domain fields.
- **Agent's role:** I asked for clean architecture, SOLID and idiomatic Python, and for a Fable sub-agent to build the foundations. The sub-agent proposed this shape, built one reference slice (the skill graph over HTTP) for later sessions to copy, and wrote the conventions into `AGENTS.md`.
- **Commits:** `b373b02`
- **Looking back:**

---

### D3. Treat the skill graph's parent link as a grouping, not a prerequisite

- **When:** day 1
- **Area:** data
- **Context:** `skills.json` has 100 skills with an id, a name and a `parent_id` (40 roots, at most three levels). A learning path needs an order, and the parent link is the only relation in the data.
- **Options considered:** read `parent_id` as "learn the parent first"; read it as a category and get ordering from somewhere else later.
- **Choice:** a category. The domain model exposes groups and children, and nothing in it implies order.
- **Why:** the links are not reliable prerequisites (RabbitMQ sits under DevOps), and the data has no levels. Building order on them would produce paths that look confident and are wrong. Trade-off: the ordering of a path is still an open problem for the learning-path work.
- **Agent's role:** the agent inspected the file and reported what the parent link does and does not mean; the foundations were built on that reading.
- **Commits:** `b373b02`
- **Looking back:**

---

### D4. Render the pages in Python instead of building a separate frontend

- **When:** day 1
- **Area:** interface
- **Context:** all five capabilities have to be shown on screen, and judges score how idiomatic the Python is.
- **Options considered:** a React frontend calling a JSON API; HTML pages rendered by FastAPI with Jinja2.
- **Choice:** pages rendered with Jinja2, using plain forms and no JavaScript.
- **Why:** nearly all the code stays in the language being judged, and there is one app to run. Trade-off: every change reloads the page. One exception was added later: a line of JavaScript that shows the AI coach is working.
- **Agent's role:** the agent proposed this in the product plan (`docs/PRD.md`), and I approved the plan.
- **Commits:** `a8bf202`
- **Looking back:**

---

### D5. Ready-made goals in a hand-written file

- **When:** day 1
- **Area:** data
- **Context:** gap analysis compares a developer with a goal, but `skills.json` doesn't say which skills any goal needs.
- **Options considered:** ask an LLM for the skills each time; a small file of goals that the developer can adjust.
- **Choice:** the file (`goals.json`). Developers can add or remove skills from the list they get.
- **Why:** gaps are the same every time and work without an LLM. Trade-off: only a few goals to choose from.
- **Agent's role:** the agent proposed this and the three starting goals in the product plan, and I approved the plan.
- **Commits:** `a8bf202`
- **Looking back:**

---

### D6. Order the path with a hand-written list of what comes first

- **When:** day 1
- **Area:** data
- **Context:** a path needs an order, and D3 ruled out using the skill graph's parent links for it.
- **Options considered:** let an LLM order the steps; write a short list of which skills come before others.
- **Choice:** the list (`prerequisites.json`). Steps follow the goal's own order, except when one skill needs another first.
- **Why:** the order is the same every time, can be tested, and works when the LLM doesn't. Trade-off: skills missing from the list keep the goal's order, and the list reflects judgement, not data.
- **Agent's role:** the agent proposed the list in the product plan, which I approved, and wrote its first version.
- **Commits:** `b044ea6`
- **Looking back:**

---

### D7. Work out the path each time instead of saving it

- **When:** day 1
- **Area:** architecture
- **Context:** a path has to change when the goal or skills change, without losing finished work.
- **Options considered:** save the path and update it after every change; work it out from the profile each time it is shown.
- **Choice:** work it out each time. Finishing a step saves only the level reached and which steps were left.
- **Why:** a saved path could disagree with the profile, and this one can't. Comparing it with the steps left shows what was added or removed. Trade-off: a little more work per page, which is negligible at this size.
- **Agent's role:** the agent chose this while building progress tracking, after I asked for that feature.
- **Commits:** `dd7bf61`
- **Looking back:**

---

### D8. The AI coach adapts the standard path instead of writing its own

- **When:** day 1
- **Area:** agent feature
- **Context:** the LLM has to change the experience, and the service has to keep working when a call fails.
- **Options considered:** the LLM writes the whole path; the LLM only says how many hours each existing step deserves, and why.
- **Choice:** the second. Code checks the answer against the standard path, and any failure leaves that path in place.
- **Why:** the two paths can be compared step by step, and a bad answer can't invent skills or add hours. Trade-off: the coach can't suggest a skill that isn't already on the path.
- **Agent's role:** the agent proposed this in the product plan, which I approved, and built it.
- **Commits:** `ea96c05`
- **Looking back:**

---

### D9. Plan study time in weeks, not calendar dates

- **When:** day 1
- **Area:** extension
- **Context:** developers can say how many minutes they have each day, and the path should show when each step fits.
- **Options considered:** a date for each step; week numbers counted from now.
- **Choice:** week numbers.
- **Why:** the hours are rough estimates, so exact dates would promise too much. Trade-off: the plan doesn't record when someone started, so it can't say they're behind.
- **Agent's role:** the extension was in the product plan, which I approved. The agent chose weeks while building it.
- **Commits:** `e745c2f`
- **Looking back:**

---

### D10. Reuse the Blureffect design system, with its token build ported to Python

- **When:** day 1
- **Area:** interface
- **Context:** I asked for the design system of my Handsdown project to replace the pages' own styles, keeping its principles and organisation. There it is built with Node tools (Style Dictionary and Tailwind).
- **Options considered:** (a) bring over its Node build; (b) hand-write the values into one CSS file; (c) copy the token files and port the build to a short Python script.
- **Choice:** (c), with the brand copied in full: palette, fonts, gradient and voice.
- **Why:** (a) adds a second stack to a Python-only entry; (b) loses the tiers that let a rebrand touch only the tokens. (c) keeps primitives, roles and component tokens, and pytest checks that the CSS is up to date and that every colour pairing used is readable. Trade-off: the dark mode the pages had is gone, because the design system has none.
- **Agent's role:** the agent pointed out that the source repository is private and that the hackathon rules forbid earlier code, and asked how much to copy; I chose a full copy. It ported the build, wrote the contrast tests, and the tests found one unreadable pairing, which it fixed.
- **Commits:**
- **Looking back:**

## Anything else

Optional: known limitations, shortcuts you took because of the five-day window, or what you'd build next.
