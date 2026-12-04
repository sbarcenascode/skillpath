"""HTTP tests: the real app and routing, with a small in-memory graph."""

import pytest
from fastapi.testclient import TestClient

from skillpath.application.profiles import ProfileRepository
from skillpath.domain.goals import GoalCatalog
from skillpath.domain.skills import SkillGraph
from skillpath.web.app import create_app


@pytest.fixture
def client(
    graph: SkillGraph, goals: GoalCatalog, profiles: ProfileRepository
) -> TestClient:
    return TestClient(create_app(skill_graph=graph, goals=goals, profiles=profiles))


def test_list_returns_every_skill_ordered_by_name(client: TestClient) -> None:
    response = client.get("/api/skills")

    assert response.status_code == 200
    body = response.json()
    assert [skill["name"] for skill in body] == [
        "Docker",
        "Express.js",
        "JavaScript",
        "Node.js",
        "TypeScript",
    ]
    assert body[0] == {"id": 5, "name": "Docker", "parent_id": None}


def test_detail_returns_the_skill_with_its_groups_and_children(
    client: TestClient,
) -> None:
    response = client.get("/api/skills/2")

    assert response.status_code == 200
    assert response.json() == {
        "id": 2,
        "name": "Node.js",
        "parent_id": 1,
        "ancestors": [{"id": 1, "name": "JavaScript", "parent_id": None}],
        "children": [{"id": 3, "name": "Express.js", "parent_id": 2}],
    }


def test_unknown_skill_is_a_404_with_a_message(client: TestClient) -> None:
    response = client.get("/api/skills/99")

    assert response.status_code == 404
    assert response.json() == {"detail": "No skill with id 99"}


def test_non_numeric_id_is_rejected_by_validation(client: TestClient) -> None:
    assert client.get("/api/skills/abc").status_code == 422
