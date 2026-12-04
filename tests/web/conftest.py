import pytest
from fastapi.testclient import TestClient

from skillpath.application.profiles import ProfileRepository
from skillpath.domain.goals import GoalCatalog
from skillpath.domain.prerequisites import Prerequisites
from skillpath.domain.skills import SkillGraph
from skillpath.web.app import create_app


@pytest.fixture
def client(
    graph: SkillGraph,
    goals: GoalCatalog,
    prerequisites: Prerequisites,
    profiles: ProfileRepository,
) -> TestClient:
    """The real app, with small in-memory collaborators."""
    return TestClient(
        create_app(
            skill_graph=graph,
            goals=goals,
            prerequisites=prerequisites,
            profiles=profiles,
        )
    )
