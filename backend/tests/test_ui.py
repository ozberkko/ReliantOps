"""Tests for the static UI served by the API."""

from fastapi.testclient import TestClient
from reliantops.main import app

client = TestClient(app)


def test_ui_page_is_served() -> None:
    response = client.get("/ui/")
    assert response.status_code == 200
    assert "ReliantOps" in response.text


def test_ui_data_lists_the_validation_cases() -> None:
    response = client.get("/ui/data/index.json")
    assert response.status_code == 200
    cases = response.json()["cases"]
    assert len(cases) == 18
    view = client.get(f"/ui/data/{cases[0]['case']}.json").json()
    assert view["case"] == cases[0]["case"]
    assert len(view["ranking"]) == 10


def test_root_redirects_to_the_ui() -> None:
    response = client.get("/", follow_redirects=False)
    assert response.status_code in (302, 307)
    assert response.headers["location"] == "/ui/"