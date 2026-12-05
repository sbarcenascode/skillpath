"""The composition root, end to end: settings -> real file -> HTTP."""

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from skillpath.adapters.data_files import DataFileError
from skillpath.config import Settings
from skillpath.main import build_app

REPOSITORY_ROOT = Path(__file__).parents[1]


def test_app_serves_the_real_skills_and_goals(tmp_path: Path) -> None:
    settings = Settings(
        skills_file=REPOSITORY_ROOT / "skills.json",
        goals_file=REPOSITORY_ROOT / "goals.json",
        prerequisites_file=REPOSITORY_ROOT / "prerequisites.json",
        database_file=tmp_path / "test.db",
    )
    client = TestClient(build_app(settings))

    assert len(client.get("/api/skills").json()) == 100
    assert "Python backend developer" in client.get("/").text
    assert client.get("/static/style.css").is_success


def test_app_refuses_to_start_without_its_skills_file(tmp_path: Path) -> None:
    with pytest.raises(DataFileError):
        build_app(Settings(skills_file=tmp_path / "absent.json"))


def test_settings_come_from_the_environment_with_defaults() -> None:
    assert Settings.from_env({}).skills_file == Path("skills.json")
    assert Settings.from_env({"SKILLPATH_SKILLS_FILE": "x.json"}).skills_file == Path(
        "x.json"
    )
