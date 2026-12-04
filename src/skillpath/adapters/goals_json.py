"""Loads the ready-made goals from `goals.json`.

The file is written by hand, so it names skills ("Docker") instead of using ids.
"""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, TypeAdapter, ValidationError

from skillpath.domain.goals import Goal, GoalCatalog, GoalId, GoalKind
from skillpath.domain.levels import Level
from skillpath.domain.skills import SkillGraph


class GoalsFileError(Exception):
    """The goals file is missing, malformed or names a skill that doesn't exist."""


class _GoalRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    id: str
    kind: GoalKind
    title: str
    skills: dict[str, Literal["beginner", "intermediate", "advanced"]]


_records = TypeAdapter(list[_GoalRecord])


def load_goals(path: Path, graph: SkillGraph) -> GoalCatalog:
    """Read the goals, in file order; raise `GoalsFileError` if they can't be used."""
    try:
        records = _records.validate_json(path.read_bytes())
    except OSError as exc:
        raise GoalsFileError(f"Cannot read goals file {path}: {exc}") from exc
    except ValidationError as exc:
        raise GoalsFileError(f"Goals file {path} is malformed: {exc}") from exc

    ids_by_name = {skill.name: skill.id for skill in graph}
    goals: dict[GoalId, Goal] = {}
    for record in records:
        goal_id = GoalId(record.id)
        if goal_id in goals:
            raise GoalsFileError(f"Duplicate goal id {record.id!r}")
        if unknown := record.skills.keys() - ids_by_name.keys():
            raise GoalsFileError(
                f"Goal {record.id!r} names unknown skills: {', '.join(sorted(unknown))}"
            )
        goals[goal_id] = Goal(
            id=goal_id,
            kind=record.kind,
            title=record.title,
            requirements={
                ids_by_name[name]: Level[level.upper()]
                for name, level in record.skills.items()
            },
        )
    return goals
