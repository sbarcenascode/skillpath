"""Which skills should be learned before others.

This is separate from the skill graph, whose parent links only group skills.
"""

from collections.abc import Collection, Iterable, Mapping
from graphlib import CycleError, TopologicalSorter

from skillpath.domain.errors import DomainError
from skillpath.domain.skills import SkillId


class InvalidPrerequisitesError(DomainError):
    """Some skills require each other, so none of them could come first."""


class Prerequisites:
    """For each skill, the skills to learn first. Construction rejects loops."""

    def __init__(self, learn_first: Mapping[SkillId, Collection[SkillId]]) -> None:
        try:
            TopologicalSorter(learn_first).prepare()
        except CycleError as exc:
            raise InvalidPrerequisitesError(
                f"These skills require each other: {exc.args[1]}"
            ) from exc
        self._learn_first = learn_first

    def of(self, skill_id: SkillId) -> Collection[SkillId]:
        return self._learn_first.get(skill_id, ())

    def in_learning_order(self, skill_ids: Iterable[SkillId]) -> list[SkillId]:
        """Keep the given order, moving a skill earlier when another one needs it."""
        wanted = list(skill_ids)
        ordered: dict[SkillId, None] = {}  # a dict remembers insertion order

        def place(skill_id: SkillId) -> None:
            for earlier in self.of(skill_id):
                place(earlier)
            ordered.setdefault(skill_id)

        for skill_id in wanted:
            place(skill_id)
        return [skill_id for skill_id in ordered if skill_id in wanted]
