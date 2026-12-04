"""The skill graph: every skill the service knows, and how skills are grouped.

A skill's parent is a *grouping* (RabbitMQ is filed under DevOps), not a
prerequisite, and the data carries no levels. Nothing here may assume that a
parent has to be learned before its children.
"""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from typing import NewType

from skillpath.domain.errors import DomainError

# A distinct type for ids, so a type checker rejects a bare int (a count, an
# index, a profile id) passed where a skill id is expected. Free at runtime.
SkillId = NewType("SkillId", int)


class SkillNotFoundError(DomainError):
    """No skill has the requested id."""

    def __init__(self, skill_id: SkillId) -> None:
        super().__init__(f"No skill with id {skill_id}")
        self.skill_id = skill_id


class InvalidSkillGraphError(DomainError):
    """The skills do not form a valid graph (duplicate id, missing parent, cycle)."""


@dataclass(frozen=True, slots=True)
class Skill:
    """One entry of the skill graph. Immutable; equal when all fields are equal."""

    id: SkillId
    name: str
    parent_id: SkillId | None = None


class SkillGraph:
    """An immutable, validated collection of skills.

    It behaves like a built-in collection: `len(graph)`, `skill_id in graph`
    and `for skill in graph` all work, in the order the skills were given.
    Construction fails unless ids are unique, every parent exists and no skill
    is its own ancestor, so code holding a `SkillGraph` never has to re-check.
    """

    def __init__(self, skills: Iterable[Skill]) -> None:
        by_id: dict[SkillId, Skill] = {}
        for skill in skills:
            if skill.id in by_id:
                raise InvalidSkillGraphError(f"Duplicate skill id {skill.id}")
            by_id[skill.id] = skill

        children: dict[SkillId, list[Skill]] = {skill_id: [] for skill_id in by_id}
        for skill in by_id.values():
            if skill.parent_id is None:
                continue
            if skill.parent_id not in by_id:
                raise InvalidSkillGraphError(
                    f"Skill {skill.id} ({skill.name!r}) has unknown parent "
                    f"{skill.parent_id}"
                )
            children[skill.parent_id].append(skill)

        self._by_id = by_id
        self._children = {
            skill_id: tuple(found) for skill_id, found in children.items()
        }
        for skill in by_id.values():
            self._reject_cycle_through(skill)

    def __len__(self) -> int:
        return len(self._by_id)

    def __iter__(self) -> Iterator[Skill]:
        return iter(self._by_id.values())

    def __contains__(self, skill_id: object) -> bool:
        return skill_id in self._by_id

    @property
    def roots(self) -> tuple[Skill, ...]:
        """The skills that have no parent."""
        return tuple(skill for skill in self if skill.parent_id is None)

    def get(self, skill_id: SkillId) -> Skill:
        """Return the skill with this id, or raise `SkillNotFoundError`."""
        try:
            return self._by_id[skill_id]
        except KeyError:
            raise SkillNotFoundError(skill_id) from None

    def children_of(self, skill_id: SkillId) -> tuple[Skill, ...]:
        """The skills grouped directly under this one."""
        self.get(skill_id)  # raises for an unknown id
        return self._children[skill_id]

    def ancestors_of(self, skill_id: SkillId) -> tuple[Skill, ...]:
        """The groups this skill sits in, outermost first (a breadcrumb)."""
        ancestors: list[Skill] = []
        current = self.get(skill_id)
        while current.parent_id is not None:
            current = self._by_id[current.parent_id]
            ancestors.append(current)
        ancestors.reverse()
        return tuple(ancestors)

    def _reject_cycle_through(self, start: Skill) -> None:
        seen = {start.id}
        current = start
        while current.parent_id is not None:
            if current.parent_id in seen:
                raise InvalidSkillGraphError(
                    f"Skill {start.id} ({start.name!r}) is its own ancestor"
                )
            seen.add(current.parent_id)
            current = self._by_id[current.parent_id]
