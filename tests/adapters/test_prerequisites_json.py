from pathlib import Path

import pytest

from skillpath.adapters.data_files import DataFileError
from skillpath.adapters.prerequisites_json import load_prerequisites
from skillpath.domain.skills import SkillGraph, SkillId


def test_skill_names_become_ids(tmp_path: Path, graph: SkillGraph) -> None:
    path = tmp_path / "prerequisites.json"
    path.write_text('{"Node.js": ["JavaScript"]}')

    assert load_prerequisites(path, graph).of(SkillId(2)) == (SkillId(1),)


@pytest.mark.parametrize("content", ['{"Juggling": []}', '{"Docker": ["Juggling"]}'])
def test_unknown_skills_are_rejected(
    tmp_path: Path, graph: SkillGraph, content: str
) -> None:
    path = tmp_path / "prerequisites.json"
    path.write_text(content)

    with pytest.raises(DataFileError, match="Juggling"):
        load_prerequisites(path, graph)
