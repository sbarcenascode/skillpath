import pytest

from skillpath.domain.coaching import InvalidAdviceError, Verdict, adapt_path
from skillpath.domain.gaps import SkillGap
from skillpath.domain.levels import Level
from skillpath.domain.paths import LearningPath, PathStep
from skillpath.domain.profiles import StepAdvice
from skillpath.domain.skills import Skill, SkillId


def step(id_: int, hours: int) -> PathStep:
    gap = SkillGap(Skill(SkillId(id_), f"Skill {id_}"), None, Level.INTERMEDIATE)
    return PathStep(gap, hours, after=())


def advice(id_: int, hours: int) -> StepAdvice:
    return StepAdvice(SkillId(id_), hours, "Because.")


PATH = LearningPath((step(1, 20), step(2, 20), step(3, 20)))


def test_the_hours_decide_whether_a_step_is_kept_shortened_or_skipped() -> None:
    adapted = adapt_path(PATH, [advice(3, 0), advice(1, 20), advice(2, 8)])

    assert [item.verdict for item in adapted.steps] == [
        Verdict.KEEP,
        Verdict.SHORTEN,
        Verdict.SKIP,
    ]
    assert adapted.total_hours == 28


@pytest.mark.parametrize(
    "given",
    [
        pytest.param([], id="no advice"),
        pytest.param([advice(1, 5), advice(2, 5)], id="a step is missing"),
        pytest.param([advice(n, 5) for n in (1, 2, 3, 4)], id="an unknown step"),
        pytest.param([advice(n, 5) for n in (1, 2, 3, 3)], id="a step comes twice"),
        pytest.param([advice(1, 21), advice(2, 5), advice(3, 5)], id="hours added"),
        pytest.param([advice(1, -1), advice(2, 5), advice(3, 5)], id="negative hours"),
    ],
)
def test_advice_that_does_not_fit_the_path_is_rejected(given: list[StepAdvice]) -> None:
    with pytest.raises(InvalidAdviceError):
        adapt_path(PATH, given)
