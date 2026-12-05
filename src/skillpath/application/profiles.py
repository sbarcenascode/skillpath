"""Use cases for a developer's profile and skill gaps."""

from dataclasses import dataclass
from typing import Protocol
from uuid import uuid4

from skillpath.domain.gaps import GapAnalysis, analyse_gaps
from skillpath.domain.goals import Goal, GoalCatalog, GoalId, find_goal
from skillpath.domain.levels import Level
from skillpath.domain.profiles import Profile, ProfileId
from skillpath.domain.skills import Skill, SkillGraph, SkillId


class ProfileRepository(Protocol):
    """Where profiles are kept. Any object with these methods will do."""

    def save(self, profile: Profile) -> None:
        """Store a new profile, or replace the one with the same id."""

    def get(self, profile_id: ProfileId) -> Profile:
        """Return the profile, or raise `ProfileNotFoundError`."""

    def list_all(self) -> tuple[Profile, ...]:
        """Every profile, ordered by nickname."""


@dataclass(frozen=True, slots=True)
class ProfileOverview:
    """Everything needed to show one profile."""

    profile: Profile
    goal: Goal
    known: tuple[tuple[Skill, Level], ...]
    gaps: GapAnalysis


def create_profile(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    *,
    nickname: str,
    years_experience: int,
    goal_id: GoalId,
) -> Profile:
    profile = Profile(
        id=ProfileId(uuid4().hex),
        nickname=nickname.strip(),
        years_experience=years_experience,
        goal_id=find_goal(goals, goal_id).id,
    )
    profiles.save(profile)
    return profile


def describe_profile(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    graph: SkillGraph,
    profile_id: ProfileId,
) -> ProfileOverview:
    profile = profiles.get(profile_id)
    goal = find_goal(goals, profile.goal_id)
    known = ((graph.get(skill_id), level) for skill_id, level in profile.skills.items())
    return ProfileOverview(
        profile=profile,
        goal=goal,
        known=tuple(sorted(known, key=lambda entry: entry[0].name.casefold())),
        gaps=analyse_gaps(profile, goal, graph),
    )


def change_goal(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    profile_id: ProfileId,
    goal_id: GoalId,
) -> None:
    goal = find_goal(goals, goal_id)
    profiles.save(profiles.get(profile_id).with_goal(goal.id))


def set_skill(
    profiles: ProfileRepository,
    graph: SkillGraph,
    profile_id: ProfileId,
    skill_id: SkillId,
    level: Level,
) -> None:
    skill = graph.get(skill_id)
    profiles.save(profiles.get(profile_id).with_skill(skill.id, level))


def remove_skill(
    profiles: ProfileRepository, profile_id: ProfileId, skill_id: SkillId
) -> None:
    profiles.save(profiles.get(profile_id).without_skill(skill_id))


def set_daily_minutes(
    profiles: ProfileRepository, profile_id: ProfileId, minutes: int
) -> None:
    profiles.save(profiles.get(profile_id).with_daily_minutes(minutes))


def add_requirement(
    profiles: ProfileRepository,
    graph: SkillGraph,
    profile_id: ProfileId,
    skill_id: SkillId,
    target: Level,
) -> None:
    skill = graph.get(skill_id)
    profiles.save(profiles.get(profile_id).with_requirement(skill.id, target))


def remove_requirement(
    profiles: ProfileRepository,
    graph: SkillGraph,
    profile_id: ProfileId,
    skill_id: SkillId,
) -> None:
    skill = graph.get(skill_id)
    profiles.save(profiles.get(profile_id).without_requirement(skill.id))
