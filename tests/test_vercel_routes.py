import json
import re
from pathlib import Path


def test_dashboard_routes_resolve_to_frontend_files():
    root = Path(__file__).resolve().parents[1]
    routes = json.loads((root / "vercel.json").read_text(encoding="utf-8"))["routes"]
    for path, expected in {
        "/app/login.html": "/frontend/login.html",
        "/app/index.html": "/frontend/index.html",
        "/app/js/dashboard.js": "/frontend/js/dashboard.js",
        "/js/api.js": "/frontend/js/api.js",
    }.items():
        for route in routes:
            match = re.fullmatch(route["src"], path)
            if match:
                destination = route["dest"]
                for index, value in enumerate(match.groups(), 1):
                    destination = destination.replace(f"${index}", value or "")
                assert destination == expected
                assert (root / destination.lstrip("/")).is_file()
                break
        else:
            raise AssertionError(f"No route for {path}")
