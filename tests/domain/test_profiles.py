import pytest

from skillpath.domain.goals import GoalId
from skillpath.domain.levels import Level
from skillpath.domain.profiles import (
    InvalidProfileError,
    Profile,
    ProfileId,
    SkillAlreadyKnownError,
)
from skillpath.domain.skills import SkillId

DOCKER = SkillId(5)


@pytest.fixture
def profile() -> Profile:
    return Profile(
        id=ProfileId("p1"),
        nickname="Sam",
        years_experience=5,
        goal_id=GoalId("backend"),
    )


def test_changing_a_profile_returns_a_copy(profile: Profile) -> None:
    changed = profile.with_skill(DOCKER, Level.BEGINNER)

    assert changed.skills == {DOCKER: Level.BEGINNER}
    assert profile.skills == {}


def test_switching_goal_drops_adjustments_made_for_the_old_one(
    profile: Profile,
) -> None:
    adjusted = profile.without_requirement(DOCKER)

    assert adjusted.with_goal(GoalId("frontend")).adjustments == {}
    assert adjusted.with_goal(GoalId("backend")) == adjusted


def test_a_skill_already_known_cannot_be_added_to_the_gaps(profile: Profile) -> None:
    skilled = profile.with_skill(DOCKER, Level.INTERMEDIATE)

    with pytest.raises(SkillAlreadyKnownError):
        skilled.with_requirement(DOCKER, Level.INTERMEDIATE)
    assert skilled.with_requirement(DOCKER, Level.ADVANCED).adjustments == {
        DOCKER: Level.ADVANCED
    }


@pytest.mark.parametrize(("nickname", "years"), [("  ", 1), ("Sam", -1)])
def test_a_profile_needs_a_nickname_and_sensible_experience(
    nickname: str, years: int
) -> None:
    with pytest.raises(InvalidProfileError):
        Profile(ProfileId("p1"), nickname, years, GoalId("backend"))


@pytest.mark.parametrize("minutes", [0, 1441])
def test_free_minutes_must_fit_in_a_day(profile: Profile, minutes: int) -> None:
    with pytest.raises(InvalidProfileError):
        profile.with_daily_minutes(minutes)
