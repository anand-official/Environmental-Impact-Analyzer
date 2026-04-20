# Environmental Impact Analyzer

[![CI](https://github.com/anand-official/Environmental-Impact-Analyzer/actions/workflows/ci.yml/badge.svg)](https://github.com/anand-official/Environmental-Impact-Analyzer/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](./LICENSE)

Environmental Impact Analyzer is a full-stack environmental intelligence platform that ingests live OpenAQ measurements, normalizes pollutant data with Pandas, stores curated records in PostgreSQL, computes impact scores, exposes analytics through FastAPI, and presents the results in a polished Next.js dashboard.

## Why this project stands out

- End-to-end data pipeline from third-party API ingestion to analytics UI.
- Production-oriented stack: FastAPI, PostgreSQL, Airflow, Docker Compose, Next.js.
- Clear operational model with batch ingestion, persistent storage, cached API responses, and scheduled orchestration.
- GitHub-ready repository structure with CI, Docker exclusions, environment templates, and clean ignore rules.

## Architecture

```text
OpenAQ API
   |
   v
Ingestion Layer
   |
   v
Raw Snapshot Storage
   |
   v
Transformation + Normalization
   |
   v
PostgreSQL
   |
   +--> Impact Scoring
   |
   +--> Trend + Ranking Analytics
   |
   v
FastAPI Service
   |
   v
Next.js Dashboard
```

## Tech Stack

- Backend: FastAPI, SQLAlchemy, Pydantic, cachetools
- Data processing: Pandas, Requests, Tenacity
- Database: PostgreSQL
- Orchestration: Apache Airflow
- Frontend: Next.js 15, React 19, TypeScript, Recharts
- DevOps: Docker Compose, GitHub Actions

## Core Features

- Live OpenAQ v3 ingestion with API-key authentication
- Raw payload persistence in `data/raw`
- Data normalization for PM2.5, CO, and NO2
- PostgreSQL-backed storage for measurements and impact scores
- Weighted scoring formula: `0.4 * PM2.5 + 0.3 * CO + 0.3 * NO2`
- Risk classification bands: `Low`, `Moderate`, `High`
- Trend analytics with anomaly flags
- Top-polluted-city ranking endpoint
- Airflow DAG scheduled every 6 hours
- Responsive Next.js dashboard with KPI cards, trends, ranking, and risk display

## Repository Layout

```text
env-impact-analyzer/
|-- analytics/            # scoring and anomaly logic
|-- airflow/              # scheduler image and DAG
|-- api/                  # FastAPI application
|-- data/                 # tracked placeholders for raw/processed outputs
|-- db/                   # schema, models, loaders, initialization
|-- frontend/             # Next.js dashboard
|-- ingestion/            # OpenAQ ingestion layer
|-- processing/           # data cleaning and normalization
|-- scripts/              # pipeline entrypoint
|-- .env.example
|-- docker-compose.yml
`-- README.md
```

## API Surface

| Endpoint | Description |
|---|---|
| `GET /health` | Health probe for the API service |
| `GET /cities` | Returns monitored cities |
| `GET /impact/{city}` | Latest impact score and pollutant breakdown |
| `GET /top-polluted?limit=10` | Latest city ranking by impact score |
| `GET /trend/{city}?days=14` | Historical pollutant trend with anomaly flags |

## Quick Start

### 1. Configure environment variables

```powershell
Copy-Item .env.example .env
```

Update `.env` and set a valid `OPENAQ_API_KEY`.

### 2. Run the full stack with Docker

```bash
docker-compose up --build
```

Services:

- API: `http://localhost:8000`
- API docs: `http://localhost:8000/docs`
- Frontend: `http://localhost:3000`
- Airflow: `http://localhost:8080`

Default Airflow credentials:

- Username: `admin`
- Password: `admin`

### 3. Run the pipeline manually

```bash
python scripts/run_pipeline.py
```

## Local Development Notes

- `.env.example` contains the full required configuration surface.
- Raw JSON snapshots and processed CSVs are intentionally ignored and not committed.
- The frontend uses Next.js route handlers to proxy requests to the FastAPI backend.
- CI validates Python import compilation and a production frontend build on every push and pull request.

## Database Tables

### `environment_data`

| Column | Type | Notes |
|---|---|---|
| id | SERIAL PK | Primary key |
| city | VARCHAR(255) | Indexed |
| pollutant | VARCHAR(50) | Indexed |
| value | DOUBLE PRECISION | Normalized reading |
| timestamp | TIMESTAMPTZ | Measurement timestamp |

### `impact_scores`

| Column | Type | Notes |
|---|---|---|
| id | SERIAL PK | Primary key |
| city | VARCHAR(255) | Indexed |
| score | DOUBLE PRECISION | Weighted impact score |
| risk_level | VARCHAR(50) | Low, Moderate, High |
| calculated_at | TIMESTAMPTZ | Score calculation timestamp |

## Example API Calls

```bash
curl http://localhost:8000/health
curl http://localhost:8000/cities
curl http://localhost:8000/impact/Delhi
curl "http://localhost:8000/top-polluted?limit=5"
curl "http://localhost:8000/trend/Delhi?days=14"
```

## License

Released under the [MIT License](./LICENSE).
