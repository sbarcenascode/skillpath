"""The path adapted to one developer, from the advice given for its steps."""

from collections.abc import Sequence
from dataclasses import dataclass
from enum import Enum

from skillpath.domain.errors import DomainError
from skillpath.domain.paths import LearningPath, PathStep
from skillpath.domain.profiles import StepAdvice


class InvalidAdviceError(DomainError):
    """The advice doesn't fit the path it was given for."""


class Verdict(Enum):
    KEEP = "Keep"
    SHORTEN = "Shorten"
    SKIP = "Skip"


@dataclass(frozen=True, slots=True)
class AdaptedStep:
    standard: PathStep
    hours: int
    reason: str

    @property
    def verdict(self) -> Verdict:
        if self.hours == 0:
            return Verdict.SKIP
        return Verdict.SHORTEN if self.hours < self.standard.hours else Verdict.KEEP


@dataclass(frozen=True, slots=True)
class AdaptedPath:
    steps: tuple[AdaptedStep, ...]

    @property
    def total_hours(self) -> int:
        return sum(step.hours for step in self.steps)


def adapt_path(path: LearningPath, advice: Sequence[StepAdvice]) -> AdaptedPath:
    """Apply the advice, which must cover each step once and never add hours."""
    by_skill = {item.skill_id: item for item in advice}
    if len(by_skill) < len(advice):
        raise InvalidAdviceError("A step has more than one piece of advice")
    if by_skill.keys() != {step.gap.skill.id for step in path.steps}:
        raise InvalidAdviceError("The advice doesn't cover the same steps as the path")

    adapted = AdaptedPath(
        tuple(
            AdaptedStep(
                standard=step,
                hours=by_skill[step.gap.skill.id].hours,
                reason=by_skill[step.gap.skill.id].reason,
            )
            for step in path.steps
        )
    )
    if any(not 0 <= step.hours <= step.standard.hours for step in adapted.steps):
        raise InvalidAdviceError("A step's hours are outside its standard estimate")
    return adapted
