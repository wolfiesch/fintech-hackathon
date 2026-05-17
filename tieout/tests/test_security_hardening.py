from __future__ import annotations

import importlib
import sys

from fastapi.testclient import TestClient


def load_app(monkeypatch, **env):
    for key in (
        "TIEOUT_ALLOWED_ORIGINS",
        "TIEOUT_API_KEY",
        "TIEOUT_ENV",
        "APP_ENV",
        "ENVIRONMENT",
        "TIEOUT_REQUIRE_API_KEY",
    ):
        monkeypatch.delenv(key, raising=False)
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test-key")
    monkeypatch.setenv("TIEOUT_USE_CACHE", "1")
    for key, value in env.items():
        monkeypatch.setenv(key, value)

    sys.modules.pop("backend.main", None)
    return importlib.import_module("backend.main").app


def test_default_cors_allows_localhost_origins(monkeypatch):
    client = TestClient(load_app(monkeypatch))

    response = client.options(
        "/api/memory",
        headers={
            "Origin": "http://localhost:5173",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://localhost:5173"


def test_default_cors_rejects_non_localhost_origins(monkeypatch):
    client = TestClient(load_app(monkeypatch))

    response = client.options(
        "/api/memory",
        headers={
            "Origin": "https://attacker.example",
            "Access-Control-Request-Method": "GET",
        },
    )

    assert response.status_code == 400
    assert "access-control-allow-origin" not in response.headers


def test_local_demo_allows_mutation_without_api_key(monkeypatch):
    client = TestClient(load_app(monkeypatch, TIEOUT_ENV="demo"))

    response = client.post("/api/reset")

    assert response.status_code == 200


def test_production_mutation_routes_fail_closed_without_configured_key(monkeypatch):
    client = TestClient(load_app(monkeypatch, TIEOUT_ENV="production"))

    response = client.post("/api/reset")

    assert response.status_code == 503
    assert "TIEOUT_API_KEY" in response.json()["detail"]


def test_production_mutation_routes_require_valid_api_key(monkeypatch):
    client = TestClient(
        load_app(
            monkeypatch,
            TIEOUT_ENV="production",
            TIEOUT_API_KEY="expected-secret",
        )
    )

    assert client.post("/api/reset").status_code == 401
    assert client.post("/api/reset", headers={"X-API-Key": "wrong"}).status_code == 401
    assert client.post("/api/reset", headers={"X-API-Key": "expected-secret"}).status_code == 200
    assert (
        client.post("/api/reset", headers={"Authorization": "Bearer expected-secret"}).status_code
        == 200
    )
