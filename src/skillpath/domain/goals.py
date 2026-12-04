"""Goals a developer can work towards, and the skills each one needs."""

from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import NewType

from skillpath.domain.errors import DomainError
from skillpath.domain.levels import Level
from skillpath.domain.skills import SkillId

GoalId = NewType("GoalId", str)


class GoalNotFoundError(DomainError):
    """No goal has the requested id."""

    def __init__(self, goal_id: GoalId) -> None:
        super().__init__(f"No goal with id {goal_id!r}")
        self.goal_id = goal_id


class GoalKind(StrEnum):
    ROLE = "role"
    PROJECT = "project"
    NEW_STACK = "new stack"


@dataclass(frozen=True, slots=True)
class Goal:
    id: GoalId
    kind: GoalKind
    title: str
    requirements: Mapping[SkillId, Level]


type GoalCatalog = Mapping[GoalId, Goal]


def find_goal(goals: GoalCatalog, goal_id: GoalId) -> Goal:
    """Return the goal with this id, or raise `GoalNotFoundError`."""
    try:
        return goals[goal_id]
    except KeyError:
        raise GoalNotFoundError(goal_id) from None
