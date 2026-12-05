from skillpath.domain.schedule import Weeks, plan_weeks


def test_a_step_starts_in_the_week_the_previous_one_ends() -> None:
    # 60 minutes a day is 7 hours a week.
    schedule = plan_weeks([5, 15], daily_minutes=60)

    assert schedule.steps == (Weeks(1, 1), Weeks(1, 3))
    assert schedule.total_weeks == 3


def test_a_step_that_fills_its_week_leaves_the_next_one_a_fresh_start() -> None:
    assert plan_weeks([7, 7], daily_minutes=60).steps == (Weeks(1, 1), Weeks(2, 2))


def test_steps_without_hours_take_no_weeks() -> None:
    assert plan_weeks([0, 5], daily_minutes=60).steps == (None, Weeks(1, 1))
    assert plan_weeks([0], daily_minutes=60).total_weeks == 0
