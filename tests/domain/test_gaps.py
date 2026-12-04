import pytest

from skillpath.domain.gaps import GapAnalysis, SkillGap, analyse_gaps
from skillpath.domain.goals import Goal, GoalCatalog, GoalId
from skillpath.domain.levels import Level
from skillpath.domain.profiles import Profile, ProfileId
from skillpath.domain.skills import SkillGraph, SkillId

NODE = SkillId(2)
TYPESCRIPT = SkillId(4)
DOCKER = SkillId(5)


@pytest.fixture
def backend(goals: GoalCatalog) -> Goal:
    return goals[GoalId("backend")]


@pytest.fixture
def profile() -> Profile:
    return Profile(ProfileId("p1"), "Sam", 5, GoalId("backend"))


def test_a_gap_is_a_skill_that_is_absent_or_below_the_target(
    profile: Profile, backend: Goal, graph: SkillGraph
) -> None:
    skilled = profile.with_skill(NODE, Level.BEGINNER)

    assert analyse_gaps(skilled, backend, graph) == GapAnalysis(
        missing=(
            SkillGap(graph.get(NODE), current=Level.BEGINNER, target=Level.ADVANCED),
            SkillGap(graph.get(DOCKER), current=None, target=Level.INTERMEDIATE),
        ),
        removed=(),
    )


def test_a_skill_at_the_target_level_is_not_a_gap(
    profile: Profile, backend: Goal, graph: SkillGraph
) -> None:
    skilled = profile.with_skill(NODE, Level.ADVANCED)

    gaps = analyse_gaps(skilled, backend, graph)

    assert [gap.skill.id for gap in gaps.missing] == [DOCKER]


def test_added_and_removed_skills_change_the_gaps(
    profile: Profile, backend: Goal, graph: SkillGraph
) -> None:
    adjusted = profile.with_requirement(TYPESCRIPT, Level.BEGINNER).without_requirement(
        DOCKER
    )

    gaps = analyse_gaps(adjusted, backend, graph)

    assert [gap.skill.id for gap in gaps.missing] == [NODE, TYPESCRIPT]
    assert [gap.skill.id for gap in gaps.removed] == [DOCKER]


def test_a_skill_that_was_added_then_removed_disappears(
    profile: Profile, backend: Goal, graph: SkillGraph
) -> None:
    adjusted = profile.with_requirement(TYPESCRIPT, Level.BEGINNER).without_requirement(
        TYPESCRIPT
    )

    assert analyse_gaps(adjusted, backend, graph) == analyse_gaps(
        profile, backend, graph
    )
