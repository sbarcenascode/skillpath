import pytest

from skillpath.application.skill_catalog import describe_skill, list_skills
from skillpath.domain.skills import SkillGraph, SkillId, SkillNotFoundError


def test_list_skills_orders_by_name_ignoring_case(graph: SkillGraph) -> None:
    assert [skill.name for skill in list_skills(graph)] == [
        "Docker",
        "Express.js",
        "JavaScript",
        "Node.js",
        "TypeScript",
    ]


def test_describe_skill_includes_groups_and_children(graph: SkillGraph) -> None:
    detail = describe_skill(graph, SkillId(2))

    assert detail.skill.name == "Node.js"
    assert [skill.name for skill in detail.ancestors] == ["JavaScript"]
    assert [skill.name for skill in detail.children] == ["Express.js"]


def test_describe_skill_raises_for_an_unknown_id(graph: SkillGraph) -> None:
    with pytest.raises(SkillNotFoundError):
        describe_skill(graph, SkillId(99))
