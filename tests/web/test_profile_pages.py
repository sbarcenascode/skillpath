"""Page tests: real forms and redirects, with in-memory collaborators."""

import pytest
from fastapi.testclient import TestClient

from skillpath.application.profiles import ProfileRepository
from skillpath.domain.goals import GoalCatalog, GoalId
from skillpath.domain.levels import Level
from skillpath.domain.skills import SkillGraph, SkillId
from skillpath.web.app import create_app

NEW_PROFILE = {"nickname": "Sam", "years_experience": "5", "goal_id": "backend"}


@pytest.fixture
def client(
    graph: SkillGraph, goals: GoalCatalog, profiles: ProfileRepository
) -> TestClient:
    return TestClient(create_app(skill_graph=graph, goals=goals, profiles=profiles))


@pytest.fixture
def profile_url(client: TestClient) -> str:
    return client.post("/profiles", data=NEW_PROFILE).url.path


def test_creating_a_profile_shows_its_gaps(client: TestClient) -> None:
    page = client.post("/profiles", data=NEW_PROFILE)

    assert page.status_code == 200
    assert "Goal: Backend developer" in page.text
    assert "missing (2)" in page.text
    assert "Sam" in client.get("/").text


def test_adding_a_known_skill_closes_its_gap(
    client: TestClient, profile_url: str, profiles: ProfileRepository
) -> None:
    page = client.post(f"{profile_url}/skills", data={"skill_id": "5", "level": "3"})

    assert "missing (1)" in page.text
    (profile,) = profiles.list_all()
    assert profile.skills == {SkillId(5): Level.ADVANCED}

    assert "missing (2)" in client.post(f"{profile_url}/skills/5/remove").text


def test_gaps_can_be_removed_and_put_back(client: TestClient, profile_url: str) -> None:
    page = client.post(f"{profile_url}/gaps/5/remove")
    assert "missing (1)" in page.text
    assert "Put back" in page.text

    page = client.post(f"{profile_url}/gaps", data={"skill_id": "5", "level": "2"})
    assert "missing (2)" in page.text
    assert "Put back" not in page.text


def test_the_goal_can_be_changed(
    client: TestClient, profile_url: str, profiles: ProfileRepository
) -> None:
    page = client.post(f"{profile_url}/goal", data={"goal_id": "frontend"})

    assert "Goal: Typed frontend" in page.text
    (profile,) = profiles.list_all()
    assert profile.goal_id == GoalId("frontend")


def test_an_unknown_profile_gets_an_error_page(client: TestClient) -> None:
    page = client.get("/profiles/nobody")

    assert page.status_code == 404
    assert "No profile with id" in page.text


def test_nicknames_are_escaped(client: TestClient) -> None:
    page = client.post("/profiles", data={**NEW_PROFILE, "nickname": "<b>Sam</b>"})

    assert "<b>Sam</b>" not in page.text
