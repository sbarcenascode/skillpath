import sqlite3
from contextlib import closing
from dataclasses import replace
from pathlib import Path

import pytest

from skillpath.adapters.sqlite_profiles import SqliteProfiles
from skillpath.domain.goals import GoalId
from skillpath.domain.levels import Level
from skillpath.domain.profiles import (
    Profile,
    ProfileId,
    ProfileNotFoundError,
    StepAdvice,
)
from skillpath.domain.skills import SkillId


@pytest.fixture
def database(tmp_path: Path) -> Path:
    return tmp_path / "test.db"


def make_profile(id_: str, nickname: str) -> Profile:
    return Profile(
        id=ProfileId(id_),
        nickname=nickname,
        years_experience=5,
        goal_id=GoalId("backend"),
        skills={SkillId(1): Level.ADVANCED},
        adjustments={SkillId(2): None, SkillId(4): Level.BEGINNER},
        finished={SkillId(1): Level.ADVANCED},
        steps_left=frozenset({SkillId(4), SkillId(5)}),
        advice=(StepAdvice(SkillId(4), 3, "You know JavaScript."),),
        daily_minutes=45,
    )


def test_a_profile_survives_a_restart(database: Path) -> None:
    profile = make_profile("p1", "Sam")
    SqliteProfiles(database).save(profile)

    assert SqliteProfiles(database).get(profile.id) == profile


def test_saving_again_replaces_the_profile(database: Path) -> None:
    profiles = SqliteProfiles(database)
    profile = make_profile("p1", "Sam")
    profiles.save(profile)

    changed = profile.without_skill(SkillId(1)).with_goal(GoalId("frontend"))
    profiles.save(changed)

    assert profiles.list_all() == (changed,)


def test_a_database_from_before_study_time_existed_still_works(database: Path) -> None:
    profile = replace(make_profile("p1", "Sam"), daily_minutes=None)
    SqliteProfiles(database).save(profile)
    with closing(sqlite3.connect(database)) as db:
        db.execute("DROP TABLE study_time")

    assert SqliteProfiles(database).get(profile.id) == profile


def test_profiles_are_listed_by_nickname_ignoring_case(database: Path) -> None:
    profiles = SqliteProfiles(database)
    for id_, nickname in [("p1", "Zoe"), ("p2", "ana"), ("p3", "Bo")]:
        profiles.save(make_profile(id_, nickname))

    assert [p.nickname for p in profiles.list_all()] == ["ana", "Bo", "Zoe"]


def test_an_unknown_profile_is_an_error(database: Path) -> None:
    with pytest.raises(ProfileNotFoundError):
        SqliteProfiles(database).get(ProfileId("nobody"))
