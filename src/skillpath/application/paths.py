"""Use cases for learning paths."""

from dataclasses import dataclass

from skillpath.application.profiles import ProfileRepository
from skillpath.domain.gaps import analyse_gaps
from skillpath.domain.goals import Goal, GoalCatalog, find_goal
from skillpath.domain.paths import LearningPath, build_path
from skillpath.domain.prerequisites import Prerequisites
from skillpath.domain.profiles import Profile, ProfileId
from skillpath.domain.skills import SkillGraph


@dataclass(frozen=True, slots=True)
class PathOverview:
    """Everything needed to show one profile's learning path."""

    profile: Profile
    goal: Goal
    path: LearningPath


def describe_path(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    graph: SkillGraph,
    prerequisites: Prerequisites,
    profile_id: ProfileId,
) -> PathOverview:
    profile = profiles.get(profile_id)
    goal = find_goal(goals, profile.goal_id)
    gaps = analyse_gaps(profile, goal, graph)
    return PathOverview(profile, goal, build_path(gaps.missing, prerequisites))
