import runpy
from pathlib import Path

import pytest
from fastapi.testclient import TestClient


API_MAIN = Path(__file__).resolve().parents[2] / "backend" / "api" / "main.py"
FRONTEND = "https://caregrid.example.com"
STAGING = "https://caregrid-staging.example.com"
UNLISTED = "https://unlisted.example.com"


@pytest.fixture
def make_cors_client(monkeypatch):
    def make(origins):
        monkeypatch.setenv("CORS_ORIGINS", origins)
        # Load a fresh application without reloading the module used by other tests.
        return TestClient(runpy.run_path(str(API_MAIN))["app"])

    return make


@pytest.fixture
def cors_client(make_cors_client):
    with make_cors_client(f" {FRONTEND}, , {STAGING} ") as client:
        yield client


def preflight(client, origin, path, method):
    return client.options(
        path,
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": method,
            "Access-Control-Request-Headers": "authorization, content-type",
        },
    )


@pytest.mark.parametrize(
    ("origin", "path", "method"),
    [
        (FRONTEND, "/patients", "GET"),
        (STAGING, "/surge/simulate", "POST"),
        (FRONTEND, "/auth/users/1", "PATCH"),
    ],
)
def test_preflight_accepts_configured_origins_and_request_headers(cors_client, origin, path, method):
    response = preflight(cors_client, origin, path, method)

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin
    assert method in response.headers["access-control-allow-methods"].split(", ")
    allowed_headers = response.headers["access-control-allow-headers"].lower().split(", ")
    assert {"authorization", "content-type"}.issubset(allowed_headers)
    assert "access-control-allow-credentials" not in response.headers


def test_actual_response_has_cors_headers_for_listed_origin(cors_client):
    response = cors_client.get("/", headers={"Origin": FRONTEND})

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == FRONTEND
    assert response.headers["vary"] == "Origin"
    assert "access-control-allow-credentials" not in response.headers


def test_unlisted_origin_is_denied(cors_client):
    response = preflight(cors_client, UNLISTED, "/patients", "GET")

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_empty_allowlist_denies_cross_origin_requests(make_cors_client):
    with make_cors_client("") as client:
        response = preflight(client, FRONTEND, "/patients", "GET")
        assert response.status_code == 400
        assert "access-control-allow-origin" not in response.headers
        assert client.get("/").status_code == 200


def test_wildcard_origin_is_rejected(make_cors_client):
    with pytest.raises(RuntimeError, match="CORS_ORIGINS must list explicit frontend origins"):
        make_cors_client(f"{FRONTEND}, *")
