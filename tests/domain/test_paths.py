import pytest

from skillpath.domain.gaps import SkillGap
from skillpath.domain.levels import Level
from skillpath.domain.paths import build_path, estimate_hours
from skillpath.domain.prerequisites import Prerequisites
from skillpath.domain.skills import SkillGraph, SkillId


@pytest.mark.parametrize(
    ("current", "target", "hours"),
    [
        (None, Level.BEGINNER, 5),
        (None, Level.ADVANCED, 50),
        (Level.BEGINNER, Level.INTERMEDIATE, 15),
        (Level.BEGINNER, Level.ADVANCED, 45),
    ],
)
def test_hours_cover_every_level_still_to_climb(
    current: Level | None, target: Level, hours: int
) -> None:
    assert estimate_hours(current, target) == hours


def test_a_path_orders_the_gaps_and_says_what_each_builds_on(
    graph: SkillGraph, prerequisites: Prerequisites
) -> None:
    node = SkillGap(graph.get(SkillId(2)), current=None, target=Level.BEGINNER)
    javascript = SkillGap(
        graph.get(SkillId(1)), current=Level.BEGINNER, target=Level.INTERMEDIATE
    )

    path = build_path([node, javascript], prerequisites)

    assert [step.gap for step in path.steps] == [javascript, node]
    assert [step.after for step in path.steps] == [(), (javascript.skill,)]
    assert path.total_hours == 20


def test_no_gaps_means_an_empty_path(prerequisites: Prerequisites) -> None:
    assert build_path([], prerequisites).steps == ()
