"""Asks Claude which steps of a learning path to keep, shorten or skip.

Every way this can fail ends as one `CoachUnavailableError`. Its message is
logged, so it names the kind of failure and never repeats an API response.
"""

import json
from collections.abc import Callable

import anthropic
from pydantic import BaseModel

from skillpath.application.coaching import Briefing, CoachUnavailableError
from skillpath.domain.coaching import InvalidAdviceError, adapt_path
from skillpath.domain.profiles import StepAdvice
from skillpath.domain.skills import SkillId

_MODEL = "claude-opus-5-5"

_INSTRUCTIONS = """\
You coach experienced developers who are moving to a new role, project or stack.
You get a developer's skills, their goal, and the standard learning path to it.
The standard hours assume no head start. Work out what this developer can save.

Give every step its hours:
- The standard hours, when nothing they know carries over.
- Fewer, when something they know carries over. Never more than the standard hours.
- 0, only when the skills they listed already give them the target level.

Give every step a reason, in one or two short sentences addressed to "you". Name \
the skill that carries over and what is different enough to focus on. Use only the \
skills and experience you were given; don't assume others.\
"""


class _Step(BaseModel):
    skill_id: int
    hours: int
    reason: str


class _Answer(BaseModel):
    steps: list[_Step]


def connect() -> anthropic.Anthropic:
    """A client with credentials from the environment.

    Someone is waiting for the page, so it gives up after 45 seconds and tries
    at most twice.
    """
    return anthropic.Anthropic(timeout=45, max_retries=1)


class ClaudeCoach:
    """Connects only when asked, so bad credentials can't stop the app starting."""

    def __init__(self, connect: Callable[[], anthropic.Anthropic] = connect) -> None:
        self._connect = connect

    def advise(self, briefing: Briefing) -> tuple[StepAdvice, ...]:
        try:
            with self._connect() as client:
                answer = _ask(client, briefing)
        except CoachUnavailableError:
            raise
        except Exception as error:
            # Broad on purpose. Besides the package's own errors, a reply that isn't
            # from the API (a proxy's login page) surfaces as almost any exception.
            raise CoachUnavailableError(type(error).__name__) from error

        advice = tuple(
            StepAdvice(SkillId(step.skill_id), step.hours, step.reason)
            for step in answer.steps
        )
        try:
            adapt_path(briefing.path, advice)
        except InvalidAdviceError as error:
            raise CoachUnavailableError(str(error)) from error
        return advice


def _ask(client: anthropic.Anthropic, briefing: Briefing) -> _Answer:
    if not (client.api_key or client.auth_token or client.credentials):
        raise CoachUnavailableError("no Claude API credentials")

    message = client.beta.messages.parse(
        model=_MODEL,
        max_tokens=16_000,
        output_config={"effort": "medium"},
        system=_INSTRUCTIONS,
        messages=[{"role": "user", "content": _describe(briefing)}],
        output_format=_Answer,
        # If Claude declines, the API retries on another model it picks.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if message.parsed_output is None:
        raise CoachUnavailableError(f"no answer (stop reason: {message.stop_reason})")
    return message.parsed_output


def _describe(briefing: Briefing) -> str:
    return json.dumps(
        {
            "goal": briefing.goal.title,
            "years_of_experience": briefing.years_experience,
            "skills": [
                {"name": skill.name, "level": level.label}
                for skill, level in briefing.skills
            ],
            "standard_path": [
                {
                    "skill_id": step.gap.skill.id,
                    "skill": step.gap.skill.name,
                    "current_level": step.gap.current and step.gap.current.label,
                    "target_level": step.gap.target.label,
                    "standard_hours": step.hours,
                }
                for step in briefing.path.steps
            ],
        }
    )
