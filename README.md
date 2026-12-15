# Synq AI – Forward Deployed Engineer exercise

A deterministic, evidence-first procurement API implementing the supplied candidate exercise. It uses tenant-scoped event history and a latest-document projection; no LLM is required.

## Requirements
- Python 3.11+
- Docker + Docker Compose (or PostgreSQL 15+)
- Neon PostgreSQL for the deployed environment

## Local setup
```bash
cp .env.example .env
# Edit .env if needed; never commit it.
docker compose up --build
```
The API is at `http://localhost:8000`; readiness: `GET /health/ready`. Compose starts local PostgreSQL and the container runs `alembic upgrade head` before Uvicorn.

For a local Python workflow: `python -m venv .venv && . .venv/bin/activate && pip install -e '.[test]'`; start PostgreSQL, export variables from `.env`, run `alembic upgrade head`, then `uvicorn app.main:app --reload`.

## Authentication
Pass `Authorization: Bearer <token>`. `AUTH_TOKENS` is a server-side JSON mapping token to `{company, role}`. Roles are `feed`, `operations`, and `finance`. Generate high-entropy credentials for real deployments; `.env.example` values are disposable local-only examples. The company is never accepted from request bodies. Never log authorization headers or token values.

Fixture identities required by the exercise: `alder_feed` maps to Alder, `birch_feed` maps to Birch; create separate operations and finance readers for each. Configure these six credentials through `AUTH_TOKENS` (the example uses lower-case company keys `alder` and `birch`).

## API
### `POST /events` (feed role)
Accepts one event. `upsert` requires supplier, visibility and excerpt; `withdraw` must omit those fields. Responses include `applied`, `stale`, `retry`, or `duplicate_revision`. Conflicting reuse of event IDs or revisions returns `409`. Event insertion and projection update share one PostgreSQL transaction. A transaction-scoped advisory lock serializes a company/document pair; it does not depend on session state and works with Neon pooled connections.

### `POST /answers` (operations or finance role)
Example: `{"supplier":"Kite Bearings","question":"What are the payment terms?"}`. Supplier matching is exact after trimming and case folding. Only the current projection is considered; withdrawn documents and inaccessible current revisions are excluded. A line must exactly match `Payment terms: net N days.` (case-insensitive) with a positive integer. Responses are `answered`, `insufficient_evidence`, or `conflicting_evidence`. Citations contain document ID, revision and exact supporting line.

## Migrations and database connections
`DATABASE_URL` is the single connection string used by both the app and Alembic. For Neon, use the pooled URL for application traffic and the direct URL for migrations if the migration provider requires session-level behavior; this migration uses ordinary transactional DDL and does not rely on session state. Keep both URLs in deployment secrets, never source control. Rehearse `alembic upgrade head` on a disposable Neon branch before production. To stop a bad release, roll back the application image while retaining the database and forward-fix schema/data; do not drop or restore over newly ingested records.

## Fixture replay
The supplied `events.jsonl` fixture is included at the repository root. Run `python replay_events.py` after starting the API and configuring `AUTH_TOKENS`. The helper resolves each `feed` label to the unique credential whose company matches the label and whose role is `feed`; it then POSTs only each line's `event` object in file order. Expected `409` responses are printed and do not stop replay. Always use a fresh disposable database for a clean replay.

The fixture deliberately exercises tenant isolation (Alder and Birch reuse `evt-001` independently), event retry (`evt-002`), stale revisions (`evt-003` and `evt-007`), same-revision duplicate business content (`evt-004`), withdrawals (`evt-006`), missing exact payment evidence (`evt-008`), finance-only visibility (`evt-009`), and a conflicting reuse of revision 2 (`evt-010`, expected HTTP 409).

## Tests
Run `pytest`. Tests use a real PostgreSQL database when `TEST_DATABASE_URL` is set. The concurrency test opens independent HTTP requests against PostgreSQL. It is skipped without that variable; it is not replaced by an in-memory fake.

## Operations note
- Readiness: `GET /health/ready` checks an actual `SELECT 1` against the configured database.
- Repeated post-deploy failures: inspect deploy logs and PostgreSQL connectivity/migration status; correlate request IDs at the edge, inspect status-code rates and database pool saturation, and never print supplier excerpts or credentials.
- Customer verification: show the exact document ID, revision and matching line returned as citation; let the reader confirm the source document and visibility.
- Known gaps: no rate limiting, token rotation UI, audit export, or production observability integration. Run the included fixture against a fresh disposable Neon branch before deployment.

## Implementation decisions and AI disclosure
The event ledger is immutable and the `documents` table is a latest-state projection. A transaction-scoped advisory lock makes revision comparison and event deduplication atomic per tenant/document. A key test is that a higher-revision withdrawal remains current after a delayed lower-revision upsert. AI assistance was used to scaffold and review code; the candidate should personally run the acceptance tests, inspect the SQL transaction, and be ready to explain and modify it in the live review.
