"""Use cases for learning paths and the progress made on them."""

from dataclasses import dataclass

from skillpath.application.profiles import ProfileRepository
from skillpath.domain.gaps import analyse_gaps
from skillpath.domain.goals import Goal, GoalCatalog, find_goal
from skillpath.domain.paths import LearningPath, StepNotFoundError, build_path
from skillpath.domain.prerequisites import Prerequisites
from skillpath.domain.profiles import Profile, ProfileId
from skillpath.domain.progress import Progress, track_progress
from skillpath.domain.skills import SkillGraph, SkillId


@dataclass(frozen=True, slots=True)
class PathOverview:
    """Everything needed to show one profile's learning path."""

    profile: Profile
    goal: Goal
    path: LearningPath
    progress: Progress


def describe_path(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    graph: SkillGraph,
    prerequisites: Prerequisites,
    profile_id: ProfileId,
) -> PathOverview:
    profile = profiles.get(profile_id)
    goal = find_goal(goals, profile.goal_id)
    path = build_path(analyse_gaps(profile, goal, graph).missing, prerequisites)
    return PathOverview(profile, goal, path, track_progress(profile, path, graph))


def finish_step(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    graph: SkillGraph,
    prerequisites: Prerequisites,
    profile_id: ProfileId,
    skill_id: SkillId,
) -> None:
    """Record that a step is done, which also raises the skill in the profile."""
    overview = describe_path(profiles, goals, graph, prerequisites, profile_id)
    gaps = {step.gap.skill.id: step.gap for step in overview.path.steps}
    if skill_id in gaps:
        gap = gaps.pop(skill_id)
        profiles.save(
            overview.profile.with_finished_step(skill_id, gap.target, steps_left=gaps)
        )
    elif skill_id not in overview.profile.finished:  # a double click is harmless
        raise StepNotFoundError(graph.get(skill_id))
