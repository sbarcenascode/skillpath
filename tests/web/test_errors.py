import pytest
from fastapi.testclient import TestClient


def test_an_incomplete_form_gets_a_page_not_json(client: TestClient) -> None:
    response = client.post("/profiles", data={"nickname": "Sam"})

    assert response.status_code == 422
    assert "Some details were missing or not valid" in response.text
    assert "<html" in response.text


def test_an_unknown_address_gets_a_page(client: TestClient) -> None:
    response = client.get("/nowhere")

    assert response.status_code == 404
    assert "no page at this address" in response.text


@pytest.mark.parametrize(
    ("url", "status_code"), [("/api/skills/abc", 422), ("/api/nowhere", 404)]
)
def test_the_api_keeps_returning_json(
    client: TestClient, url: str, status_code: int
) -> None:
    response = client.get(url)

    assert response.status_code == status_code
    assert "detail" in response.json()
