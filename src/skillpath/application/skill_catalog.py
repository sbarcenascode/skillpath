"""Use cases for browsing the skill graph.

A use case is a plain function: it takes what it needs as arguments and returns
domain values or small read models. It knows nothing about HTTP or files, so a
test can call it directly with a hand-built `SkillGraph`.
"""

from dataclasses import dataclass

from skillpath.domain.skills import Skill, SkillGraph, SkillId


@dataclass(frozen=True, slots=True)
class SkillDetail:
    """One skill with its surroundings: what a caller needs to show it."""

    skill: Skill
    ancestors: tuple[Skill, ...]
    children: tuple[Skill, ...]


def list_skills(graph: SkillGraph) -> tuple[Skill, ...]:
    """Every skill, ordered by name without regard to case."""
    return tuple(sorted(graph, key=lambda skill: skill.name.casefold()))


def describe_skill(graph: SkillGraph, skill_id: SkillId) -> SkillDetail:
    """One skill with its groups and children; raises `SkillNotFoundError`."""
    return SkillDetail(
        skill=graph.get(skill_id),
        ancestors=graph.ancestors_of(skill_id),
        children=graph.children_of(skill_id),
    )
