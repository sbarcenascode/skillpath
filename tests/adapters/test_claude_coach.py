"""The real Claude package, talking to a fake server: nothing leaves the machine."""

import json
from collections.abc import Callable

import httpx2
import pytest
from anthropic import Anthropic, CredentialsError, DefaultHttpxClient

from skillpath.adapters.claude_coach import ClaudeCoach
from skillpath.application.coaching import Briefing, CoachUnavailableError
from skillpath.domain.gaps import SkillGap
from skillpath.domain.goals import Goal, GoalId, GoalKind
from skillpath.domain.levels import Level
from skillpath.domain.paths import LearningPath, PathStep
from skillpath.domain.profiles import StepAdvice
from skillpath.domain.skills import Skill, SkillId

type Server = Callable[[httpx2.Request], httpx2.Response]

PYTHON = Skill(SkillId(33), "Python")
BRIEFING = Briefing(
    goal=Goal(
        id=GoalId("python"),
        kind=GoalKind.NEW_STACK,
        title="Python services",
        requirements={PYTHON.id: Level.INTERMEDIATE},
    ),
    years_experience=8,
    skills=((Skill(SkillId(1), "JavaScript"), Level.ADVANCED),),
    path=LearningPath(
        (PathStep(SkillGap(PYTHON, None, Level.INTERMEDIATE), hours=20, after=()),)
    ),
)


def coach_talking_to(server: Server) -> ClaudeCoach:
    return ClaudeCoach(
        lambda: Anthropic(
            api_key="not-a-real-key",
            base_url="https://claude.test",
            max_retries=0,
            http_client=DefaultHttpxClient(transport=httpx2.MockTransport(server)),
        )
    )


def reply(text: str, stop_reason: str = "end_turn") -> httpx2.Response:
    return httpx2.Response(
        200,
        json={
            "id": "msg_1",
            "type": "message",
            "role": "assistant",
            "model": "claude-opus-5-5",
            "content": [{"type": "text", "text": text}] if text else [],
            "stop_reason": stop_reason,
            "stop_sequence": None,
            "usage": {"input_tokens": 1, "output_tokens": 1},
        },
    )


def answer(*hours: int, skill_id: int = PYTHON.id) -> httpx2.Response:
    steps = [
        {"skill_id": skill_id, "hours": h, "reason": "You know it."} for h in hours
    ]
    return reply(json.dumps({"steps": steps}))


def time_out(request: httpx2.Request) -> httpx2.Response:
    raise httpx2.ReadTimeout("too slow", request=request)


def drop_connection(request: httpx2.Request) -> httpx2.Response:
    raise httpx2.ConnectError("unreachable", request=request)


def test_claude_gets_the_skills_and_path_and_its_advice_is_returned() -> None:
    requests: list[str] = []

    def server(request: httpx2.Request) -> httpx2.Response:
        requests.append(json.loads(request.content)["messages"][0]["content"])
        return answer(8)

    advice = coach_talking_to(server).advise(BRIEFING)

    assert advice == (StepAdvice(PYTHON.id, 8, "You know it."),)
    (sent,) = map(json.loads, requests)
    assert sent["skills"] == [{"name": "JavaScript", "level": "Advanced"}]
    assert sent["standard_path"][0]["standard_hours"] == 20


@pytest.mark.parametrize(
    "server",
    [
        pytest.param(time_out, id="timeout"),
        pytest.param(drop_connection, id="unreachable"),
        pytest.param(lambda _: httpx2.Response(401), id="rejected credentials"),
        pytest.param(lambda _: httpx2.Response(429), id="rate limit"),
        pytest.param(lambda _: httpx2.Response(500), id="server error"),
        pytest.param(lambda _: reply("", "refusal"), id="refusal"),
        pytest.param(lambda _: reply("I can't.", "refusal"), id="refusal in words"),
        pytest.param(lambda _: reply('{"steps": [', "max_tokens"), id="cut short"),
        pytest.param(lambda _: reply('{"steps": [{}]}'), id="wrong structure"),
        pytest.param(lambda _: httpx2.Response(200, text="<html>"), id="not the API"),
        pytest.param(lambda _: answer(), id="a step is missing"),
        pytest.param(lambda _: answer(5, 5), id="a step comes twice"),
        pytest.param(lambda _: answer(5, skill_id=99), id="an invented step"),
        pytest.param(lambda _: answer(500), id="hours that make no sense"),
    ],
)
def test_every_failure_means_the_coach_is_unavailable(server: Server) -> None:
    with pytest.raises(CoachUnavailableError):
        coach_talking_to(server).advise(BRIEFING)


def test_missing_credentials_mean_the_coach_is_unavailable() -> None:
    with pytest.raises(CoachUnavailableError, match="no Claude API credentials"):
        ClaudeCoach(lambda: Anthropic(api_key="")).advise(BRIEFING)


def test_broken_credentials_mean_the_coach_is_unavailable() -> None:
    def connect() -> Anthropic:
        raise CredentialsError("profile not found")

    with pytest.raises(CoachUnavailableError):
        ClaudeCoach(connect).advise(BRIEFING)
