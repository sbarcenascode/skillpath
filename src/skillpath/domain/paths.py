"""Learning paths: skill gaps put in order, with a time estimate for each."""

from collections.abc import Sequence
from dataclasses import dataclass

from skillpath.domain.errors import DomainError
from skillpath.domain.gaps import SkillGap
from skillpath.domain.levels import Level
from skillpath.domain.prerequisites import Prerequisites
from skillpath.domain.skills import Skill

# Rough estimates, not measurements: the hours to climb from the level below.
HOURS_TO_REACH = {Level.BEGINNER: 5, Level.INTERMEDIATE: 15, Level.ADVANCED: 30}


class StepNotFoundError(DomainError):
    """The skill isn't a step on the current path."""

    def __init__(self, skill: Skill) -> None:
        super().__init__(f"{skill.name} is no longer on your path")
        self.skill = skill


@dataclass(frozen=True, slots=True)
class PathStep:
    gap: SkillGap
    hours: int
    after: tuple[Skill, ...]
    """Skills from earlier steps that this one builds on."""


@dataclass(frozen=True, slots=True)
class LearningPath:
    steps: tuple[PathStep, ...]

    @property
    def total_hours(self) -> int:
        return sum(step.hours for step in self.steps)


def estimate_hours(current: Level | None, target: Level) -> int:
    """Add up the hours of every level between the current one and the target."""
    return sum(
        hours
        for level, hours in HOURS_TO_REACH.items()
        if (current or 0) < level <= target
    )


def build_path(gaps: Sequence[SkillGap], prerequisites: Prerequisites) -> LearningPath:
    by_id = {gap.skill.id: gap for gap in gaps}
    return LearningPath(
        steps=tuple(
            PathStep(
                gap=by_id[skill_id],
                hours=estimate_hours(by_id[skill_id].current, by_id[skill_id].target),
                after=tuple(
                    by_id[earlier].skill
                    for earlier in prerequisites.of(skill_id)
                    if earlier in by_id
                ),
            )
            for skill_id in prerequisites.in_learning_order(by_id)
        )
    )
