from fastapi.testclient import TestClient
from tests.conftest import StubCoach

from skillpath.domain.profiles import StepAdvice
from skillpath.domain.skills import SkillId

NEW_PROFILE = {"nickname": "Sam", "years_experience": "5", "goal_id": "backend"}


def test_the_path_shows_ordered_steps_with_hours(client: TestClient) -> None:
    profile_url = client.post("/profiles", data=NEW_PROFILE).url.path

    page = client.get(f"{profile_url}/path").text

    assert page.index("<strong>Node.js") < page.index("<strong>Docker")
    assert "Builds on Node.js" in page
    assert "About 70 hours" in page


def test_a_finished_profile_is_told_so(client: TestClient) -> None:
    profile_url = client.post("/profiles", data=NEW_PROFILE).url.path
    for skill_id in ("2", "5"):
        client.post(f"{profile_url}/skills", data={"skill_id": skill_id, "level": "3"})

    assert "every skill on your list" in client.get(f"{profile_url}/path").text


def test_finishing_a_step_moves_it_to_done(client: TestClient) -> None:
    profile_url = client.post("/profiles", data=NEW_PROFILE).url.path

    page = client.post(f"{profile_url}/path/2/finish").text

    assert "1 done, 1 to go" in page
    assert (
        'Node.js</strong><span class="eyebrow done-label"><span class="dot"></span>Done'
        in page
    )


def test_changing_goal_says_what_happened_to_the_path(client: TestClient) -> None:
    profile_url = client.post("/profiles", data=NEW_PROFILE).url.path
    client.post(f"{profile_url}/path/2/finish")

    client.post(f"{profile_url}/goal", data={"goal_id": "frontend"})
    page = client.get(f"{profile_url}/path").text

    assert "Added: TypeScript" in page
    assert "Removed: Docker" in page
    assert "Done · Advanced" in page


def test_the_coach_shows_both_estimates_and_lets_the_developer_skip(
    client: TestClient, coach: StubCoach
) -> None:
    coach.advice = (
        StepAdvice(SkillId(2), 0, "You already write JavaScript on servers."),
        StepAdvice(SkillId(5), 12, "Containers are new to you."),
    )
    profile_url = client.post("/profiles", data=NEW_PROFILE).url.path

    page = client.post(f"{profile_url}/path/coach").text
    assert "70 hours" in page
    assert "12 hours" in page
    assert "You already write JavaScript on servers." in page

    page = client.post(f"{profile_url}/path/2/skip").text
    assert "<strong>Node.js" not in page
    assert "Not on your path: Node.js" in page
    assert "Containers are new to you." in page


def test_without_the_coach_the_standard_path_is_shown_with_a_message(
    client: TestClient,
) -> None:
    profile_url = client.post("/profiles", data=NEW_PROFILE).url.path

    response = client.post(f"{profile_url}/path/coach")

    assert response.status_code == 200
    assert "The AI coach isn't available right now" in response.text
    assert "About 70 hours" in response.text
    assert "<strong>Docker" in response.text


def test_the_plan_follows_the_minutes_free_and_the_coach(
    client: TestClient, coach: StubCoach
) -> None:
    coach.advice = (
        StepAdvice(SkillId(2), 0, "You already write JavaScript on servers."),
        StepAdvice(SkillId(5), 12, "Containers are new to you."),
    )
    profile_url = client.post("/profiles", data=NEW_PROFILE).url.path

    # 60 minutes a day is 7 hours a week, and the path is 50 hours, then 20.
    page = client.post(f"{profile_url}/path/minutes", data={"minutes": "60"}).text
    assert "About 10 weeks at 60 minutes a day" in page
    assert "Weeks 1 to 8" in page
    assert "Weeks 8 to 10" in page

    page = client.post(f"{profile_url}/path/coach").text
    assert "About 2 weeks at 60 minutes a day" in page
    assert "Weeks 1 to 2" in page
