"""A developer's profile: what they know and what they are working towards."""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from typing import NewType, Self

from skillpath.domain.errors import DomainError
from skillpath.domain.goals import GoalId
from skillpath.domain.levels import Level
from skillpath.domain.skills import SkillId

ProfileId = NewType("ProfileId", str)


class ProfileNotFoundError(DomainError):
    """No profile has the requested id."""

    def __init__(self, profile_id: ProfileId) -> None:
        super().__init__(f"No profile with id {profile_id!r}")
        self.profile_id = profile_id


class InvalidProfileError(DomainError):
    """The profile's own details do not make sense."""


class SkillAlreadyKnownError(DomainError):
    """A skill was added to the gaps, but the developer already has that level."""


@dataclass(frozen=True, slots=True)
class Profile:
    """Immutable: each `with_...` method returns a changed copy.

    `adjustments` holds the developer's own edits to what the goal needs: a
    level means "I also need this", `None` means "I don't need this".
    `finished` holds the level reached by each finished step, and `steps_left`
    what was still on the path at that moment.
    """

    id: ProfileId
    nickname: str
    years_experience: int
    goal_id: GoalId
    skills: Mapping[SkillId, Level] = field(default_factory=dict)
    adjustments: Mapping[SkillId, Level | None] = field(default_factory=dict)
    finished: Mapping[SkillId, Level] = field(default_factory=dict)
    steps_left: frozenset[SkillId] = frozenset()

    def __post_init__(self) -> None:
        if not self.nickname.strip():
            raise InvalidProfileError("A profile needs a nickname")
        if self.years_experience < 0:
            raise InvalidProfileError("Years of experience cannot be negative")

    def with_skill(self, skill_id: SkillId, level: Level) -> Self:
        return replace(self, skills={**self.skills, skill_id: level})

    def without_skill(self, skill_id: SkillId) -> Self:
        kept = {id_: level for id_, level in self.skills.items() if id_ != skill_id}
        return replace(self, skills=kept)

    def with_goal(self, goal_id: GoalId) -> Self:
        """Switch goal. Adjustments belong to the old goal, so they are dropped."""
        if goal_id == self.goal_id:
            return self
        return replace(self, goal_id=goal_id, adjustments={})

    def with_requirement(self, skill_id: SkillId, target: Level) -> Self:
        if self.skills.get(skill_id, 0) >= target:
            raise SkillAlreadyKnownError(
                f"You already have this skill at {target.label.lower()} level or above"
            )
        return replace(self, adjustments={**self.adjustments, skill_id: target})

    def without_requirement(self, skill_id: SkillId) -> Self:
        return replace(self, adjustments={**self.adjustments, skill_id: None})

    def with_finished_step(
        self, skill_id: SkillId, reached: Level, steps_left: Iterable[SkillId]
    ) -> Self:
        return replace(
            self.with_skill(skill_id, reached),
            finished={**self.finished, skill_id: reached},
            steps_left=frozenset(steps_left),
        )
