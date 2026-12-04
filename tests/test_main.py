"""The composition root, end to end: settings -> real file -> HTTP."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from skillpath.adapters.skills_json import SkillsFileError
from skillpath.config import Settings
from skillpath.main import build_app

REAL_SKILLS_FILE = Path(__file__).parents[1] / "skills.json"


def test_app_serves_the_challenge_skill_graph() -> None:
    client = TestClient(build_app(Settings(skills_file=REAL_SKILLS_FILE)))

    assert len(client.get("/api/skills").json()) == 100


def test_app_refuses_to_start_without_its_skills_file(tmp_path: Path) -> None:
    with pytest.raises(SkillsFileError):
        build_app(Settings(skills_file=tmp_path / "absent.json"))


def test_settings_come_from_the_environment_with_defaults() -> None:
    assert Settings.from_env({}).skills_file == Path("skills.json")
    assert Settings.from_env({"SKILLPATH_SKILLS_FILE": "x.json"}).skills_file == Path(
        "x.json"
    )
