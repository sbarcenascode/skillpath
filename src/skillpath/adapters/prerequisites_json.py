"""Loads the learning order from `prerequisites.json`, written by hand."""

from itertools import chain
from pathlib import Path

from pydantic import TypeAdapter

from skillpath.adapters.data_files import read_json, skill_ids_by_name
from skillpath.domain.prerequisites import Prerequisites
from skillpath.domain.skills import SkillGraph

_records = TypeAdapter(dict[str, list[str]])


def load_prerequisites(path: Path, graph: SkillGraph) -> Prerequisites:
    """Read which skills come first; raise `DataFileError` if the file is unusable.

    Skills that require each other raise `InvalidPrerequisitesError` instead.
    """
    records = read_json(path, _records)
    ids = skill_ids_by_name(chain(records, *records.values()), graph, path)
    return Prerequisites(
        {
            ids[name]: tuple(ids[earlier] for earlier in learn_first)
            for name, learn_first in records.items()
        }
    )
