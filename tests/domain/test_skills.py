import pytest

from skillpath.domain.skills import (
    InvalidSkillGraphError,
    Skill,
    SkillGraph,
    SkillId,
    SkillNotFoundError,
)


def names(skills: tuple[Skill, ...]) -> list[str]:
    return [skill.name for skill in skills]


def test_graph_behaves_like_a_collection(graph: SkillGraph) -> None:
    assert len(graph) == 5
    assert SkillId(3) in graph
    assert SkillId(99) not in graph
    assert [skill.id for skill in graph] == [1, 4, 2, 3, 5]


def test_roots_are_the_skills_without_a_parent(graph: SkillGraph) -> None:
    assert names(graph.roots) == ["JavaScript", "Docker"]


def test_get_returns_the_skill(graph: SkillGraph) -> None:
    assert graph.get(SkillId(2)) == Skill(SkillId(2), "Node.js", SkillId(1))


def test_children_are_the_direct_children_only(graph: SkillGraph) -> None:
    assert names(graph.children_of(SkillId(1))) == ["TypeScript", "Node.js"]
    assert graph.children_of(SkillId(3)) == ()


def test_ancestors_run_from_the_outermost_group_inward(graph: SkillGraph) -> None:
    assert names(graph.ancestors_of(SkillId(3))) == ["JavaScript", "Node.js"]
    assert graph.ancestors_of(SkillId(5)) == ()


@pytest.mark.parametrize("lookup", ["get", "children_of", "ancestors_of"])
def test_unknown_id_raises_skill_not_found(graph: SkillGraph, lookup: str) -> None:
    with pytest.raises(SkillNotFoundError) as raised:
        getattr(graph, lookup)(SkillId(99))

    assert raised.value.skill_id == 99


def test_duplicate_id_is_rejected() -> None:
    with pytest.raises(InvalidSkillGraphError, match="Duplicate skill id 1"):
        SkillGraph([Skill(SkillId(1), "Go"), Skill(SkillId(1), "Rust")])


def test_unknown_parent_is_rejected() -> None:
    with pytest.raises(InvalidSkillGraphError, match="unknown parent 7"):
        SkillGraph([Skill(SkillId(1), "Go", parent_id=SkillId(7))])


def test_cycle_is_rejected() -> None:
    with pytest.raises(InvalidSkillGraphError, match="its own ancestor"):
        SkillGraph(
            [
                Skill(SkillId(1), "Go", parent_id=SkillId(2)),
                Skill(SkillId(2), "Rust", parent_id=SkillId(1)),
            ]
        )


def test_an_empty_graph_is_valid() -> None:
    assert len(SkillGraph([])) == 0
