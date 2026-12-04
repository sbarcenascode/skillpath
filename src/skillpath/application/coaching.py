"""Use case for adapting a learning path with the AI coach."""

import logging
from dataclasses import dataclass
from typing import Protocol

from skillpath.application.paths import describe_path
from skillpath.application.profiles import ProfileRepository
from skillpath.domain.goals import Goal, GoalCatalog
from skillpath.domain.levels import Level
from skillpath.domain.paths import LearningPath
from skillpath.domain.prerequisites import Prerequisites
from skillpath.domain.profiles import ProfileId, StepAdvice
from skillpath.domain.skills import Skill, SkillGraph

logger = logging.getLogger(__name__)


class CoachUnavailableError(Exception):
    """The coach gave no usable advice, whatever the reason."""


@dataclass(frozen=True, slots=True)
class Briefing:
    """All the coach is told. It has no nickname, so none can be sent."""

    goal: Goal
    years_experience: int
    skills: tuple[tuple[Skill, Level], ...]
    path: LearningPath


class Coach(Protocol):
    def advise(self, briefing: Briefing) -> tuple[StepAdvice, ...]:
        """Return advice that fits the path, or raise `CoachUnavailableError`."""


def ask_coach(
    profiles: ProfileRepository,
    goals: GoalCatalog,
    graph: SkillGraph,
    prerequisites: Prerequisites,
    coach: Coach,
    profile_id: ProfileId,
) -> bool:
    """Save the coach's advice with the profile, and say whether there was any.

    Without advice nothing changes, and the standard path still applies.
    """
    overview = describe_path(profiles, goals, graph, prerequisites, profile_id)
    profile = overview.profile
    briefing = Briefing(
        goal=overview.goal,
        years_experience=profile.years_experience,
        skills=tuple((graph.get(id_), level) for id_, level in profile.skills.items()),
        path=overview.path,
    )
    try:
        advice = coach.advise(briefing)
    except CoachUnavailableError as error:
        logger.warning("AI coach unavailable: %s", error)
        return False

    # The coach takes a while. Saving over a profile edited since would undo the edit.
    if profiles.get(profile_id) != profile:
        logger.warning("AI coach's advice dropped: the profile changed meanwhile")
        return False
    profiles.save(profile.with_advice(advice))
    return True
