import pytest

from skillpath.domain.prerequisites import InvalidPrerequisitesError, Prerequisites
from skillpath.domain.skills import SkillId

JAVASCRIPT, NODE, TYPESCRIPT, DOCKER = map(SkillId, (1, 2, 4, 5))


def test_order_is_kept_when_nothing_depends_on_anything(
    prerequisites: Prerequisites,
) -> None:
    assert prerequisites.in_learning_order([TYPESCRIPT, NODE]) == [TYPESCRIPT, NODE]


def test_a_prerequisite_moves_ahead_of_the_skill_that_needs_it(
    prerequisites: Prerequisites,
) -> None:
    order = prerequisites.in_learning_order([TYPESCRIPT, NODE, JAVASCRIPT])

    assert order == [JAVASCRIPT, TYPESCRIPT, NODE]


def test_order_holds_through_a_skill_that_is_not_on_the_list(
    prerequisites: Prerequisites,
) -> None:
    # Docker needs Node.js, which needs JavaScript. Node.js is already known.
    assert prerequisites.in_learning_order([DOCKER, JAVASCRIPT]) == [JAVASCRIPT, DOCKER]


def test_skills_that_require_each_other_are_rejected() -> None:
    with pytest.raises(InvalidPrerequisitesError):
        Prerequisites({NODE: [DOCKER], DOCKER: [NODE]})
