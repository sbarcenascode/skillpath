from pathlib import Path

import pytest

from skillpath.adapters.data_files import DataFileError
from skillpath.adapters.goals_json import load_goals
from skillpath.domain.goals import GoalId, GoalKind
from skillpath.domain.levels import Level
from skillpath.domain.skills import SkillGraph, SkillId

GOAL = '{"id": "ops", "kind": "role", "title": "Ops", "skills": {"Docker": "advanced"}}'


def test_skill_names_become_ids(tmp_path: Path, graph: SkillGraph) -> None:
    path = tmp_path / "goals.json"
    path.write_text(f"[{GOAL}]")

    goal = load_goals(path, graph)[GoalId("ops")]

    assert goal.kind is GoalKind.ROLE
    assert goal.requirements == {SkillId(5): Level.ADVANCED}


@pytest.mark.parametrize(
    "content",
    [
        "not json",
        GOAL,
        f"[{GOAL}, {GOAL}]",
        f"[{GOAL.replace('Docker', 'Juggling')}]",
        f"[{GOAL.replace('advanced', 'wizard')}]",
    ],
    ids=["not json", "not a list", "duplicate id", "unknown skill", "unknown level"],
)
def test_an_unusable_file_is_rejected(
    tmp_path: Path, graph: SkillGraph, content: str
) -> None:
    path = tmp_path / "goals.json"
    path.write_text(content)

    with pytest.raises(DataFileError):
        load_goals(path, graph)


def test_a_missing_file_is_rejected(tmp_path: Path, graph: SkillGraph) -> None:
    with pytest.raises(DataFileError):
        load_goals(tmp_path / "absent.json", graph)
