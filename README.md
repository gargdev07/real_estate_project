# Real Estate Listing & Market Analysis

A full stack prototype for browsing property listings and market summaries. The backend uses FastAPI and PostgreSQL; a lightweight HTML, CSS, and JavaScript dashboard calls the API. The project includes authentication, listing and transaction workflows, analytical endpoints, a SQL schema, and a CSV ingestion script.

[Hosted sign-in](https://realestateproject-two-hazel.vercel.app/app/login.html) requires an authorized account. The local synthetic demo below is available for evaluation.

## What it demonstrates

- A normalized relational schema for listings, agents, localities, buildings, and transactions.
- FastAPI routes with Pydantic request and response validation.
- PostgreSQL indexes and materialized views for dashboard queries.
- A CSV ingestion pipeline that parses property fields and batches inserts.
- JWT authentication and a browser dashboard served at `/app`.

The ingestion script also generates transaction rows and dates for demonstration. These generated values are synthetic and must not be presented as observed market transactions.

## Architecture

```mermaid
flowchart LR
  UI[Browser dashboard] -->|REST / JSON| API[FastAPI]
  API --> DB[(PostgreSQL)]
  CSV[Locally supplied CSV files] --> ETL[Python seeder]
  ETL --> DB
```

## Database relationships

```mermaid
erDiagram
  CITIES ||--o{ LOCALITIES : contains
  CITIES ||--o{ LISTINGS : contains
  LOCALITIES ||--o{ LISTINGS : locates
  LOCALITIES ||--o{ BUILDINGS : locates
  BUILDINGS ||--o{ LISTINGS : includes
  AGENTS ||--o{ LISTINGS : manages
  FURNISH_TYPES ||--o{ LISTINGS : classifies
  LISTINGS ||--o{ TRANSACTIONS : records
```

Some relationships are optional. See `scripts/schema.sql` for nullability and constraints.

## Run with Docker Compose

Requires Docker Compose v2 and Python 3.10 or newer for the optional CSV seeder. The source CSVs are not included in this repository.

1. From the repository root, create a local development configuration. This command refuses to overwrite an existing file.

   ```bash
   python scripts/configure_local.py
   ```

   The generated `.env` is ignored by Git. Read the local `ADMIN_PASSWORD` or `ANALYST_PASSWORD` value for dashboard sign-in. Use `.env.example` as the reference for manual configuration.
2. Start the database and API:

   ```bash
   docker compose up --build -d
   ```

3. Install the Python dependencies locally and seed the synthetic demo. Set `DATABASE_URL` in your local `.env` to the host connection on port 5433 before running the command. Compose supplies its own container connection.

   ```bash
   python -m pip install -r api/requirements.txt bcrypt
   python scripts/seed_demo.py
   ```

4. Check `http://localhost:8000/health`, open the API docs at `http://localhost:8000/docs`, and sign in at `http://localhost:8000/app/login.html` using the configured admin or analyst password.

The demo contains four synthetic listings, two synthetic transactions and a fictional agent. Repeating the seed leaves existing accounts and listings unchanged. Use a disposable development database. Set `CORS_ORIGINS` to a comma-separated list of trusted origins when serving a separate frontend.

### Local demonstration preview

![Dashboard using the local synthetic dataset](docs/synthetic-dashboard.png)

Captured from the authenticated dashboard using the repository’s synthetic seed data. The hosted sign-in requires an authorized account.

PostgreSQL is exposed on host port `5433`; the API is on `8000`. Compose initializes the schema from `scripts/schema.sql`.

## Load listing data

Obtain and review your permitted source data separately. Place these files in a local directory (they are intentionally not committed):

- `gurgaon_10k.csv`
- `hyderabad.csv`
- `kolkata.csv`
- `mumbai.csv`

Install the API requirements plus the seeder dependencies (`pandas` and `bcrypt`) in a local Python environment. With `.env` configured and Compose running, execute from the repository root:

```bash
python -m pip install -r api/requirements.txt pandas bcrypt
python scripts/seed_db.py --data-dir path/to/csvs
```

The script logs the number of usable rows it actually imports. Dataset size and ingestion time depend on the external CSV files and the machine running PostgreSQL. The repository does not include the data or a reproducible benchmark report, so earlier claims of a fixed row count or query latency are not asserted here.

Seeded local accounts use the `ADMIN_PASSWORD` and `ANALYST_PASSWORD` values from `.env`; configure these before running either seed script. Never use local demonstration credentials in a deployed environment.

The API verifies HS256 tokens with PyJWT and requires an expiry and subject. Use a randomly generated `SECRET_KEY` of at least 32 bytes in deployed environments and keep it outside source control.

## Tests

The integration tests use a running, seeded PostgreSQL database configured through `.env` and can create or update records. Run them only against a disposable development database:

```bash
python -m pip install pytest httpx
python -m pytest tests/test_api.py -v
```

## Limitations and next steps

- Input data and its source/licensing details are not included; document both before sharing a dataset.
- Transactions and selected date fields generated by the seeder are synthetic.
- The integration tests expect seeded database state and are not isolated from an existing database.
- The integration workflow initializes a disposable PostgreSQL service and seeds synthetic data.
- CORS is restricted to configured origins. Production deployment still requires deployment-specific security review.

## Structure

```text
api/          FastAPI application, models, schemas, routers
frontend/     static dashboard and CRUD pages
scripts/      SQL schema and CSV ingestion script
tests/        API integration tests
.env.example  local configuration template
docker-compose.yml
```
