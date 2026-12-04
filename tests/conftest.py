"""Fixtures shared by every test.

pytest passes a fixture to any test that names it as a parameter; no import
is needed in the test file.
"""

import pytest

from skillpath.application.coaching import Briefing, CoachUnavailableError
from skillpath.application.profiles import ProfileRepository
from skillpath.domain.goals import Goal, GoalCatalog, GoalId, GoalKind
from skillpath.domain.levels import Level
from skillpath.domain.prerequisites import Prerequisites
from skillpath.domain.profiles import (
    Profile,
    ProfileId,
    ProfileNotFoundError,
    StepAdvice,
)
from skillpath.domain.skills import Skill, SkillGraph, SkillId


@pytest.fixture
def graph() -> SkillGraph:
    """A small graph, three levels deep, deliberately not in name order.

    JavaScript (1)
      Node.js (2)
        Express.js (3)
      TypeScript (4)
    Docker (5)
    """
    return SkillGraph(
        [
            Skill(SkillId(1), "JavaScript"),
            Skill(SkillId(4), "TypeScript", parent_id=SkillId(1)),
            Skill(SkillId(2), "Node.js", parent_id=SkillId(1)),
            Skill(SkillId(3), "Express.js", parent_id=SkillId(2)),
            Skill(SkillId(5), "Docker"),
        ]
    )


@pytest.fixture
def goals() -> GoalCatalog:
    """Two goals: "backend" needs Node.js and Docker, "frontend" needs TypeScript."""
    backend = Goal(
        id=GoalId("backend"),
        kind=GoalKind.ROLE,
        title="Backend developer",
        requirements={
            SkillId(2): Level.ADVANCED,
            SkillId(5): Level.INTERMEDIATE,
        },
    )
    frontend = Goal(
        id=GoalId("frontend"),
        kind=GoalKind.NEW_STACK,
        title="Typed frontend",
        requirements={SkillId(4): Level.INTERMEDIATE},
    )
    return {goal.id: goal for goal in (backend, frontend)}


@pytest.fixture
def prerequisites() -> Prerequisites:
    """Node.js and TypeScript come after JavaScript; Docker after Node.js."""
    return Prerequisites(
        {
            SkillId(2): [SkillId(1)],
            SkillId(4): [SkillId(1)],
            SkillId(5): [SkillId(2)],
        }
    )


class InMemoryProfiles:
    """A `ProfileRepository` backed by a dict."""

    def __init__(self) -> None:
        self._profiles: dict[ProfileId, Profile] = {}

    def save(self, profile: Profile) -> None:
        self._profiles[profile.id] = profile

    def get(self, profile_id: ProfileId) -> Profile:
        try:
            return self._profiles[profile_id]
        except KeyError:
            raise ProfileNotFoundError(profile_id) from None

    def list_all(self) -> tuple[Profile, ...]:
        return tuple(sorted(self._profiles.values(), key=lambda p: p.nickname))


@pytest.fixture
def profiles() -> ProfileRepository:
    return InMemoryProfiles()


class StubCoach:
    """A `Coach` that gives the advice it was set up with, or is unavailable."""

    def __init__(self) -> None:
        self.advice: tuple[StepAdvice, ...] | None = None

    def advise(self, briefing: Briefing) -> tuple[StepAdvice, ...]:
        if self.advice is None:
            raise CoachUnavailableError("no advice set up")
        return self.advice


@pytest.fixture
def coach() -> StubCoach:
    """Unavailable until a test gives it some advice."""
    return StubCoach()
