import pytest

from skillpath.application.profiles import (
    ProfileRepository,
    add_requirement,
    create_profile,
    describe_profile,
    set_skill,
)
from skillpath.domain.goals import GoalCatalog, GoalId, GoalNotFoundError
from skillpath.domain.levels import Level
from skillpath.domain.profiles import Profile
from skillpath.domain.skills import SkillGraph, SkillId, SkillNotFoundError


@pytest.fixture
def sam(profiles: ProfileRepository, goals: GoalCatalog) -> Profile:
    return create_profile(
        profiles,
        goals,
        nickname=" Sam ",
        years_experience=5,
        goal_id=GoalId("backend"),
    )


def test_a_new_profile_is_saved(profiles: ProfileRepository, sam: Profile) -> None:
    assert sam.nickname == "Sam"
    assert profiles.get(sam.id) == sam


def test_a_profile_needs_an_existing_goal(
    profiles: ProfileRepository, goals: GoalCatalog
) -> None:
    with pytest.raises(GoalNotFoundError):
        create_profile(
            profiles,
            goals,
            nickname="Sam",
            years_experience=5,
            goal_id=GoalId("astronaut"),
        )


def test_the_overview_lists_known_skills_by_name_and_the_gaps(
    profiles: ProfileRepository, goals: GoalCatalog, graph: SkillGraph, sam: Profile
) -> None:
    set_skill(profiles, graph, sam.id, SkillId(2), Level.ADVANCED)
    set_skill(profiles, graph, sam.id, SkillId(1), Level.ADVANCED)

    overview = describe_profile(profiles, goals, graph, sam.id)

    assert [skill.name for skill, _ in overview.known] == ["JavaScript", "Node.js"]
    assert [gap.skill.name for gap in overview.gaps.missing] == ["Docker"]


def test_skills_outside_the_graph_are_rejected(
    profiles: ProfileRepository, graph: SkillGraph, sam: Profile
) -> None:
    with pytest.raises(SkillNotFoundError):
        set_skill(profiles, graph, sam.id, SkillId(99), Level.BEGINNER)
    with pytest.raises(SkillNotFoundError):
        add_requirement(profiles, graph, sam.id, SkillId(99), Level.BEGINNER)
