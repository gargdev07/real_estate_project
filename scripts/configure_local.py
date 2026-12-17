"""Create a new local development configuration without overwriting existing files."""
import argparse
import secrets
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parents[1] / ".env")
    args = parser.parse_args()
    password = secrets.token_hex(24)
    values = {
        "DB_USER": "real_estate",
        "DB_PASSWORD": password,
        "DB_NAME": "real_estate",
        "DATABASE_URL": f"postgresql://real_estate:{password}@localhost:5433/real_estate",
        "SECRET_KEY": secrets.token_hex(32),
        "ADMIN_PASSWORD": secrets.token_hex(16),
        "ANALYST_PASSWORD": secrets.token_hex(16),
        "ACCESS_TOKEN_EXPIRE_MINUTES": "60",
        "CORS_ORIGINS": "http://localhost:8000,http://127.0.0.1:8000",
    }
    with args.output.open("x", encoding="utf-8") as output:
        output.write("".join(f"{key}={value}\n" for key, value in values.items()))
    print(f"Created {args.output}. Keep this development file private.")


if __name__ == "__main__":
    main()
