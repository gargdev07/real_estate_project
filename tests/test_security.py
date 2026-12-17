import asyncio
import sys
from pathlib import Path

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "api"))
from main import app, global_exception_handler


def test_error_response_does_not_expose_exception():
    response = asyncio.run(global_exception_handler(None, RuntimeError("private detail")))
    assert response.status_code == 500
    assert b"private detail" not in response.body
    assert "access-control-allow-origin" not in response.headers


def test_cors_rejects_unconfigured_origin():
    client = TestClient(app)
    response = client.options("/health", headers={
        "Origin": "https://untrusted.example",
        "Access-Control-Request-Method": "GET",
    })
    assert "access-control-allow-origin" not in response.headers
