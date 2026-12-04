from pathlib import Path

import pytest

from skillpath.adapters.data_files import DataFileError
from skillpath.adapters.skills_json import load_skill_graph
from skillpath.domain.skills import InvalidSkillGraphError, SkillId

REAL_SKILLS_FILE = Path(__file__).parents[2] / "skills.json"


def write(tmp_path: Path, content: str) -> Path:
    path = tmp_path / "skills.json"
    path.write_text(content, encoding="utf-8")
    return path


def test_loads_skills_and_their_parent_links(tmp_path: Path) -> None:
    path = write(
        tmp_path,
        '[{"id": 1, "name": "SQL", "parent_id": null},'
        ' {"id": 2, "name": "PostgreSQL", "parent_id": 1}]',
    )

    graph = load_skill_graph(path)

    assert [skill.name for skill in graph.roots] == ["SQL"]
    assert graph.get(SkillId(2)).parent_id == 1


def test_the_challenge_file_loads_as_given() -> None:
    graph = load_skill_graph(REAL_SKILLS_FILE)

    assert len(graph) == 100
    assert len(graph.roots) == 40


def test_missing_file_is_reported_with_its_path(tmp_path: Path) -> None:
    with pytest.raises(DataFileError, match="Cannot read"):
        load_skill_graph(tmp_path / "absent.json")


@pytest.mark.parametrize(
    "content",
    [
        "not json",
        '{"id": 1}',
        '[{"id": 1, "name": "SQL"}]',
        '[{"id": "1", "name": "SQL", "parent_id": null}]',
        '[{"id": 1, "name": "SQL", "parent_id": null, "level": 3}]',
    ],
    ids=["not-json", "not-a-list", "missing-field", "wrong-type", "unknown-field"],
)
def test_malformed_file_is_rejected(tmp_path: Path, content: str) -> None:
    with pytest.raises(DataFileError, match="malformed"):
        load_skill_graph(write(tmp_path, content))


def test_well_formed_file_with_an_impossible_graph_is_rejected(
    tmp_path: Path,
) -> None:
    path = write(tmp_path, '[{"id": 1, "name": "SQL", "parent_id": 9}]')

    with pytest.raises(InvalidSkillGraphError):
        load_skill_graph(path)
