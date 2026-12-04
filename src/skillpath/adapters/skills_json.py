"""Loads the skill graph from the challenge's `skills.json`.

The file is outside input, so its shape is checked once, here at the edge.
Past this function the rest of the code works with a valid `SkillGraph`.
"""

from pathlib import Path

from pydantic import BaseModel, ConfigDict, TypeAdapter

from skillpath.adapters.data_files import read_json
from skillpath.domain.skills import Skill, SkillGraph, SkillId


class _SkillRecord(BaseModel):
    """One JSON object in the file. Private: only this module knows the format."""

    model_config = ConfigDict(extra="forbid", strict=True)

    id: int
    name: str
    parent_id: int | None


_records = TypeAdapter(list[_SkillRecord])


def load_skill_graph(path: Path) -> SkillGraph:
    """Read and validate the file; raise `DataFileError` if it cannot be used.

    A file that parses but describes an impossible graph (duplicate id, missing
    parent, cycle) raises the domain's `InvalidSkillGraphError` instead.
    """
    return SkillGraph(
        Skill(
            id=SkillId(record.id),
            name=record.name,
            parent_id=None if record.parent_id is None else SkillId(record.parent_id),
        )
        for record in read_json(path, _records)
    )
