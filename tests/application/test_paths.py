import pytest

from skillpath.application.paths import describe_path, finish_step
from skillpath.application.profiles import (
    ProfileRepository,
    change_goal,
    create_profile,
    remove_skill,
)
from skillpath.domain.goals import GoalCatalog, GoalId
from skillpath.domain.levels import Level
from skillpath.domain.paths import StepNotFoundError
from skillpath.domain.prerequisites import Prerequisites
from skillpath.domain.profiles import ProfileId
from skillpath.domain.skills import SkillGraph, SkillId

NODE = SkillId(2)
TYPESCRIPT = SkillId(4)
DOCKER = SkillId(5)


@pytest.fixture
def sam(profiles: ProfileRepository, goals: GoalCatalog) -> ProfileId:
    """Sam wants to be a backend developer, which needs Node.js and Docker."""
    return create_profile(
        profiles,
        goals,
        nickname="Sam",
        years_experience=5,
        goal_id=GoalId("backend"),
    ).id


def test_finishing_a_step_raises_the_skill_and_takes_it_off_the_path(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    graph: SkillGraph,
    prerequisites: Prerequisites,
    sam: ProfileId,
) -> None:
    finish_step(profiles, goals, graph, prerequisites, sam, NODE)

    overview = describe_path(profiles, goals, graph, prerequisites, sam)
    assert overview.profile.skills == {NODE: Level.ADVANCED}
    assert [step.gap.skill.id for step in overview.path.steps] == [DOCKER]
    assert overview.progress.done == ((graph.get(NODE), Level.ADVANCED),)
    assert overview.progress.added == overview.progress.removed == ()


def test_a_new_goal_keeps_finished_steps_and_reports_the_changes(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    graph: SkillGraph,
    prerequisites: Prerequisites,
    sam: ProfileId,
) -> None:
    finish_step(profiles, goals, graph, prerequisites, sam, NODE)
    change_goal(profiles, goals, sam, GoalId("frontend"))

    progress = describe_path(profiles, goals, graph, prerequisites, sam).progress

    assert progress.done == ((graph.get(NODE), Level.ADVANCED),)
    assert progress.added == (graph.get(TYPESCRIPT),)
    assert progress.removed == (graph.get(DOCKER),)


def test_removing_a_finished_skill_reopens_its_step(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    graph: SkillGraph,
    prerequisites: Prerequisites,
    sam: ProfileId,
) -> None:
    finish_step(profiles, goals, graph, prerequisites, sam, NODE)
    remove_skill(profiles, sam, NODE)

    overview = describe_path(profiles, goals, graph, prerequisites, sam)

    assert overview.progress.done == ()
    assert [step.gap.skill.id for step in overview.path.steps] == [NODE, DOCKER]


def test_finishing_twice_is_harmless_but_other_skills_are_rejected(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    graph: SkillGraph,
    prerequisites: Prerequisites,
    sam: ProfileId,
) -> None:
    finish_step(profiles, goals, graph, prerequisites, sam, NODE)
    finish_step(profiles, goals, graph, prerequisites, sam, NODE)

    with pytest.raises(StepNotFoundError):
        finish_step(profiles, goals, graph, prerequisites, sam, TYPESCRIPT)
