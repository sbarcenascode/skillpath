from fastapi.testclient import TestClient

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
    assert "✓ Node.js" in page


def test_changing_goal_says_what_happened_to_the_path(client: TestClient) -> None:
    profile_url = client.post("/profiles", data=NEW_PROFILE).url.path
    client.post(f"{profile_url}/path/2/finish")

    client.post(f"{profile_url}/goal", data={"goal_id": "frontend"})
    page = client.get(f"{profile_url}/path").text

    assert "Added: TypeScript" in page
    assert "Removed: Docker" in page
    assert "✓ Node.js" in page
