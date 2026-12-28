from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app, follow_redirects=False)


def shorten(url="https://example.com/pagina"):
    return client.post("/shorten", json={"url": url})


def test_shorten_returns_201_with_default_base_url():
    response = shorten()
    assert response.status_code == 201
    data = response.json()
    assert data == {
        "short_url": f"http://localhost:8000/{data['short_code']}",
        "original_url": "https://example.com/pagina",
        "short_code": data["short_code"],
    }


def test_short_url_uses_base_url(monkeypatch):
    monkeypatch.setenv("BASE_URL", "https://curto.example/")
    data = shorten().json()
    assert data["short_url"] == f"https://curto.example/{data['short_code']}"


@pytest.mark.parametrize("url", ["nao-e-url", "", "javascript:alert(1)"])
def test_rejects_invalid_url(url):
    assert shorten(url).status_code == 422


def test_redirect_is_307_and_not_cached():
    response = client.get(f"/{shorten().json()['short_code']}")
    assert response.status_code == 307
    assert response.headers["location"] == "https://example.com/pagina"
    assert response.headers["cache-control"] == "no-store"


def test_link_details_do_not_count_as_click():
    short_code = shorten().json()["short_code"]
    client.get(f"/{short_code}")

    first = client.get(f"/links/{short_code}")
    second = client.get(f"/links/{short_code}")

    assert first.status_code == 200
    assert first.json() == second.json()
    data = first.json()
    created_at = datetime.fromisoformat(data.pop("created_at"))
    assert datetime.now(UTC) - created_at < timedelta(minutes=1)
    assert data == {
        "short_code": short_code,
        "original_url": "https://example.com/pagina",
        "clicks": 1,
    }


@pytest.mark.parametrize("path", ["/naoexiste", "/links/naoexiste"])
def test_unknown_code_returns_404(path):
    response = client.get(path)
    assert response.status_code == 404
    assert response.json() == {"detail": "Link não encontrado"}


def test_errors_are_documented():
    paths = client.get("/openapi.json").json()["paths"]
    assert {"201", "422", "503"} <= paths["/shorten"]["post"]["responses"].keys()
    assert {"200", "404"} <= paths["/links/{short_code}"]["get"]["responses"].keys()
    assert {"307", "404"} <= paths["/{short_code}"]["get"]["responses"].keys()
