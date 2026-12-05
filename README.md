# PyFlow – Distributed Task Queue and Workflow Engine

PyFlow is a Python-based distributed task queue for executing background jobs using Redis, PostgreSQL, and distributed workers.

## Features

- Python task registration and decorators
- Redis-based task queue
- Background worker execution
- Automatic retries
- Concurrent workers
- Task status, result, and error tracking
- Worker heartbeat monitoring
- Worker crash recovery
- FastAPI integration
- PostgreSQL task persistence
- Database transactions and rollback
- Transactional outbox pattern
- Outbox dispatcher
- Redis Lua-based duplicate task prevention

## Technology Stack
- Python
- Redis
- PostgreSQL- FastAPI- Docker
- Pytest

## Architecture

1. Application registers tasks.
2. Task submission creates a PostgreSQL task record and outbox event.
3. Outbox dispatcher publishes pending events to Redis.
4. Workers retrieve and execute jobs.
5. Results and statuses are tracked in Redis and PostgreSQL.

## Installation

```powershell
python -m venv venv
.\\venv\\scripts\\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root:

```env
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=pyflo_db
POSTGRES_USER=pyflow
POSTGRES_PASSWORD=your_password
b``

Never upload `.env` to GitHub.

## Database Setup

```powershell
python -m pyflow.database.schema
```

## Run Tests

```powershell
pytest -v
```

## Reliability

PyFlow uses a transactional outbox to coordinate PostgreSQL task submissions and Redis publishing. Redis Lua scripting helps prevent duplicate task IDs from being enqueued.

The execution model supports retries and recovery and should be treated as at-least-once execution, not exactly-once execution.

## Testing Status

The existing automated test suite contains 34 tests, which passed in the development environment.

## Future Improvements

- Task scheduling
- Workflow orcestration
- Enhanced monitoring dashboard
- Multi-dispatcher coordination
- Production deployment improvements

## Project Structure

`	ext
pyflow-task-engine/
+-- dashboard/
+-- examples/
+-- pyflow/
|   +-- api/
|   +-- core/
|   +-- database/
|   +-- queue/
|   +-- worker/
+-- tests/
+-- .gitignore
+-- README.md
+-- requirements.txt
`
