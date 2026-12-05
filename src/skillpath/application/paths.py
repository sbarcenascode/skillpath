"""Use cases for learning paths and the progress made on them."""

from dataclasses import dataclass

from skillpath.application.profiles import ProfileRepository
from skillpath.domain.coaching import AdaptedPath, InvalidAdviceError, adapt_path
from skillpath.domain.gaps import SkillGap, analyse_gaps
from skillpath.domain.goals import Goal, GoalCatalog, find_goal
from skillpath.domain.paths import LearningPath, StepNotFoundError, build_path
from skillpath.domain.prerequisites import Prerequisites
from skillpath.domain.profiles import Profile, ProfileId
from skillpath.domain.progress import Progress, track_progress
from skillpath.domain.schedule import Schedule, plan_weeks
from skillpath.domain.skills import SkillGraph, SkillId


@dataclass(frozen=True, slots=True)
class PathOverview:
    """Everything needed to show one profile's learning path."""

    profile: Profile
    goal: Goal
    path: LearningPath
    adapted: AdaptedPath | None
    """The path with the AI coach's advice, if there is any for it."""
    schedule: Schedule | None
    """Follows the adapted hours if there are any. `None` until minutes are set."""
    left_out: tuple[SkillGap, ...]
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
    gaps = analyse_gaps(profile, goal, graph)
    path = build_path(gaps.missing, prerequisites)
    try:
        adapted = adapt_path(path, profile.advice)
    except InvalidAdviceError:  # none given yet, or the goal's file has changed since
        adapted = None
    schedule = None
    if profile.daily_minutes is not None:
        hours = [step.hours for step in (adapted or path).steps]
        schedule = plan_weeks(hours, profile.daily_minutes)
    return PathOverview(
        profile=profile,
        goal=goal,
        path=path,
        adapted=adapted,
        schedule=schedule,
        left_out=gaps.removed,
        progress=track_progress(profile, path, graph),
    )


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
