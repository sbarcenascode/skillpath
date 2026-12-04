from collections.abc import Callable

import pytest
from tests.conftest import StubCoach

from skillpath.application.coaching import Briefing, Coach, ask_coach
from skillpath.application.paths import describe_path, finish_step
from skillpath.application.profiles import (
    ProfileRepository,
    create_profile,
    remove_requirement,
    set_skill,
)
from skillpath.domain.goals import GoalCatalog, GoalId
from skillpath.domain.levels import Level
from skillpath.domain.prerequisites import Prerequisites
from skillpath.domain.profiles import ProfileId, StepAdvice
from skillpath.domain.skills import SkillGraph, SkillId

JAVASCRIPT = SkillId(1)
NODE = SkillId(2)
DOCKER = SkillId(5)
ADVICE = (StepAdvice(NODE, 10, "You know it."), StepAdvice(DOCKER, 20, "It's new."))

type Ask = Callable[[Coach], bool]


@pytest.fixture
def sam(profiles: ProfileRepository, goals: GoalCatalog) -> ProfileId:
    return create_profile(
        profiles,
        goals,
        nickname="Sam",
        years_experience=5,
        goal_id=GoalId("backend"),
    ).id


@pytest.fixture
def ask(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    graph: SkillGraph,
    prerequisites: Prerequisites,
    sam: ProfileId,
) -> Ask:
    return lambda coach: ask_coach(profiles, goals, graph, prerequisites, coach, sam)


def test_advice_is_saved_and_adapts_the_path(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    graph: SkillGraph,
    prerequisites: Prerequisites,
    sam: ProfileId,
    coach: StubCoach,
    ask: Ask,
) -> None:
    coach.advice = ADVICE

    assert ask(coach)

    overview = describe_path(profiles, goals, graph, prerequisites, sam)
    assert overview.path.total_hours == 70
    assert overview.adapted is not None
    assert overview.adapted.total_hours == 30


def test_an_unavailable_coach_leaves_the_standard_path(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    graph: SkillGraph,
    prerequisites: Prerequisites,
    sam: ProfileId,
    coach: StubCoach,
    ask: Ask,
) -> None:
    before = describe_path(profiles, goals, graph, prerequisites, sam)

    assert not ask(coach)

    assert describe_path(profiles, goals, graph, prerequisites, sam) == before


def test_an_edit_made_while_the_coach_thinks_is_not_lost(
    profiles: ProfileRepository, graph: SkillGraph, sam: ProfileId, ask: Ask
) -> None:
    class SlowCoach:
        def advise(self, briefing: Briefing) -> tuple[StepAdvice, ...]:
            set_skill(profiles, graph, sam, JAVASCRIPT, Level.ADVANCED)
            return ADVICE

    assert not ask(SlowCoach())

    assert profiles.get(sam).skills == {JAVASCRIPT: Level.ADVANCED}
    assert profiles.get(sam).advice == ()


def test_finishing_or_skipping_a_step_keeps_the_advice_for_the_rest(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    graph: SkillGraph,
    prerequisites: Prerequisites,
    sam: ProfileId,
    coach: StubCoach,
    ask: Ask,
) -> None:
    coach.advice = ADVICE
    ask(coach)

    finish_step(profiles, goals, graph, prerequisites, sam, NODE)
    assert profiles.get(sam).advice == ADVICE[1:]

    remove_requirement(profiles, graph, sam, DOCKER)
    assert profiles.get(sam).advice == ()


def test_advice_is_dropped_when_the_skills_behind_it_change(
    profiles: ProfileRepository,
    graph: SkillGraph,
    sam: ProfileId,
    coach: StubCoach,
    ask: Ask,
) -> None:
    coach.advice = ADVICE
    ask(coach)

    set_skill(profiles, graph, sam, JAVASCRIPT, Level.BEGINNER)

    assert profiles.get(sam).advice == ()
