"""Which weeks each step falls in, for someone studying a little every day."""

from collections.abc import Iterable
from dataclasses import dataclass
from itertools import accumulate, pairwise


@dataclass(frozen=True, slots=True)
class Weeks:
    """The first and last week of a step, counting from 1."""

    first: int
    last: int


@dataclass(frozen=True, slots=True)
class Schedule:
    steps: tuple[Weeks | None, ...]
    """One entry per step, in order. A step that needs no time has no weeks."""

    @property
    def total_weeks(self) -> int:
        return max((weeks.last for weeks in self.steps if weeks), default=0)


def plan_weeks(hours: Iterable[int], daily_minutes: int) -> Schedule:
    """Lay the steps end to end. A step can start midweek, when the last one ends."""
    weekly_minutes = daily_minutes * 7
    boundaries = accumulate((step * 60 for step in hours), initial=0)
    return Schedule(
        tuple(
            Weeks(
                first=start // weekly_minutes + 1,
                last=(end - 1) // weekly_minutes + 1,
            )
            if end > start
            else None
            for start, end in pairwise(boundaries)
        )
    )
