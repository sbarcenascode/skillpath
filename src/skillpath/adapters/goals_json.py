"""Loads the ready-made goals from `goals.json`.

The file is written by hand, so it names skills ("Docker") instead of using ids.
"""

from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict, TypeAdapter

from skillpath.adapters.data_files import DataFileError, read_json, skill_ids_by_name
from skillpath.domain.goals import Goal, GoalCatalog, GoalId, GoalKind
from skillpath.domain.levels import Level
from skillpath.domain.skills import SkillGraph


class _GoalRecord(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    id: str
    kind: GoalKind
    title: str
    skills: dict[str, Literal["beginner", "intermediate", "advanced"]]


_records = TypeAdapter(list[_GoalRecord])


def load_goals(path: Path, graph: SkillGraph) -> GoalCatalog:
    """Read the goals, in file order; raise `DataFileError` if they can't be used."""
    goals: dict[GoalId, Goal] = {}
    for record in read_json(path, _records):
        goal_id = GoalId(record.id)
        if goal_id in goals:
            raise DataFileError(f"{path} has a duplicate goal id: {record.id!r}")
        ids = skill_ids_by_name(record.skills, graph, path)
        goals[goal_id] = Goal(
            id=goal_id,
            kind=record.kind,
            title=record.title,
            requirements={
                ids[name]: Level[level.upper()] for name, level in record.skills.items()
            },
        )
    return goals
