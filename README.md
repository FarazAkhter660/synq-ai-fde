# Synq AI – Forward Deployed Engineer exercise

This repository implements the required Python evidence API. The optional React + TypeScript dashboard is an operator-facing client; it does not replace or alter the required Python service.

## Stack
- Required: Python 3.11+, Neon PostgreSQL, versioned Alembic migrations, Docker.
- Backend: FastAPI + Psycopg.
- Optional frontend: React, TypeScript, Vite.
- The exercise does not require a frontend, a generative model, or a model account. Deterministic extraction is sufficient.

## Local setup
```bash
cp .env.example .env
# Replace demo bearer tokens before using outside local development.
docker compose up --build
```
API: http://localhost:8000. Readiness: `GET /health/ready`.

## Authentication
The server maps bearer tokens to `identity`, `company`, and `role`. Company is derived from the credential, never from the request payload. Configure the two feed identities exactly as `alder_feed` and `birch_feed`, and four reader identities: `alder_ops`, `alder_finance`, `birch_ops`, `birch_finance`. The values in `.env.example` are disposable local demo credentials, not production secrets.

## Feed replay
Run `python replay_events.py` with the API running and `AUTH_TOKENS` loaded in your shell. The script maps each JSONL `feed` label to the corresponding credential identity, posts only its nested `event` object, and continues after expected 4xx responses. The provided final Alder event intentionally conflicts with an earlier revision and should return HTTP 409. Use a fresh database for a clean replay.

## Endpoints
- `POST /events`: feed-role only. Higher revision wins; stale events are recorded without changing current state. Withdrawals remain as current-state markers. Same event ID and canonical payload is a retry; changed payload for that event ID is 409. A new ID with identical revision business fields is duplicate_revision; changed business fields for the same document revision are 409. Event recording and projection updates are atomic.
- `POST /answers`: operations and finance reader roles only. Exact supplier match after trimming and case folding. Only current, visible, non-withdrawn document revisions are considered. The only accepted evidence is a line matching `Payment terms: net N days.` with positive integer N. Results: answered, insufficient_evidence, or conflicting_evidence. Citations include document ID, revision and exact source line.

## Database and deployment
`DATABASE_URL` is used by the app and Alembic. For Neon, use a pooled URL for app traffic and a direct URL for migrations when appropriate. This design uses a transaction-scoped PostgreSQL advisory lock, not session state. Keep credentials in environment secrets. Rehearse migrations on a disposable Neon branch first. For a bad app release, roll back the application image while preserving the database and forward-fix schema/data rather than restoring over newly ingested records.

## Tests
Install dependencies with `pip install -e '.[test]'`. Run `pytest`. Real PostgreSQL integration tests require `TEST_DATABASE_URL`; they are skipped otherwise. The concurrency test sends simultaneous HTTP requests against PostgreSQL, not an in-memory fake.

## Operations
- Readiness checks a real `SELECT 1`.
- Diagnose repeated failures using deployment logs, migration status, DB connectivity and pool saturation. Do not log tokens or confidential excerpts.
- Customer verification shows exact supporting document ID, revision and source line.
- Known gaps: no rate limiting, credential rotation UI, audit export or integrated production monitoring.

## AI assistance disclosure
AI assistance was used to scaffold and review parts of this implementation. The candidate should run the acceptance tests, inspect the transaction logic and be prepared to explain and modify submitted code. The live review explicitly asks candidates to turn off generative tools and AI autocomplete.
