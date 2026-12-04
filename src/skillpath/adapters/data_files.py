"""Reads the JSON data files that ship with the project."""

from collections.abc import Iterable
from pathlib import Path

from pydantic import TypeAdapter, ValidationError

from skillpath.domain.skills import SkillGraph, SkillId


class DataFileError(Exception):
    """A data file is missing, malformed or names a skill that doesn't exist."""


def read_json[T](path: Path, shape: TypeAdapter[T]) -> T:
    """Read a file and check it has the expected shape."""
    try:
        return shape.validate_json(path.read_bytes())
    except OSError as exc:
        raise DataFileError(f"Cannot read {path}: {exc}") from exc
    except ValidationError as exc:
        raise DataFileError(f"{path} is malformed: {exc}") from exc


def skill_ids_by_name(
    names: Iterable[str], graph: SkillGraph, path: Path
) -> dict[str, SkillId]:
    """Look up the skills a hand-written file refers to by name."""
    known = {skill.name: skill.id for skill in graph}
    wanted = set(names)
    if unknown := wanted - known.keys():
        raise DataFileError(
            f"{path} names unknown skills: {', '.join(sorted(unknown))}"
        )
    return {name: known[name] for name in wanted}
