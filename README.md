# PyFlow – Distributed Task Queue and Workflow Engine

PyFlow is a Python-based distributed task queue and workflow engine designed to execute background jobs asynchronously using Redis, PostgreSQL, and multiple concurrent workers.

It demonstrates task scheduling, distributed execution, retry handling, task monitoring, persistence, and reliable event publishing using the transactional outbox pattern.

## Key Features

- **Task Registry:** Register Python functions as executable background tasks.
- **Redis Task Queue:** Queue tasks for asynchronous execution.
- **Concurrent Workers:** Execute multiple tasks using worker processes.
- **Automatic Retries:** Retry failed tasks according to configured retry rules.
- **Task Tracking:** Track task status, results, and errors.
- **Worker Heartbeats:** Monitor worker activity and support crash recovery.
- **FastAPI Integration:** Expose task-management functionality through an API.
- **PostgreSQL Persistence:** Store task information persistently.
- **Database Transactions:** Support transaction commit and rollback.
- **Transactional Outbox:** Store task events in PostgreSQL before publishing them to Redis.
- **Duplicate Prevention:** Use Redis Lua scripting to prevent duplicate task enqueueing.

## Technology Stack

| Technology | Purpose                            |
| ---------- | ---------------------------------- |
| Python     | Core implementation                |
| Redis      | Task queue and task-state tracking |
| PostgreSQL | Persistent storage                 |
| FastAPI    | REST API                           |
| Docker     | Database and Redis containers      |
| Pytest     | Automated testing                  |

## Architecture

```text
        Client Application
                |
                v
             FastAPI
                |
                v
         Task Submission
                |
                v
           PostgreSQL
          /          \
         v            v
   Task Record    Outbox Event
                       |
                       v
               Outbox Dispatcher
                       |
                       v
                  Redis Queue
                       |
                       v
                Worker Processes
                       |
                       v
                 Task Execution
                       |
                       v
             Status / Result Storage
```

## Project Structure

```text
pyflow-task-engine/
│
├── pyflow/
│   ├── api/
│   ├── core/
│   ├── database/
│   ├── queue/
│   ├── retry/
│   ├── scheduler/
│   └── worker/
│
├── tests/
├── examples/
├── screenshots/
├── .gitignore
├── README.md
└── requirements.txt
```

## Screenshots

### API Documentation

![PyFlow API Documentation](screenshots/pyflow-api.png)

### API Health Check

![API Health](screenshots/pyflow-health-api.png)

### Registered Tasks

![Registered Tasks](screenshots/pyflow-registered-tasks.png)

### Task Submission

![Task Submission](screenshots/pyflow-task-submission.png)

### Task Status

![Task Status](screenshots/pyflow-task-status.png)

### Worker Execution

![Worker Execution](screenshots/pyflow-worker-execution.png)

### Automated Tests

![PyFlow Tests](screenshots/pyflow-tests.png)

### Final End-to-End Result

![Successful Task Result](screenshots/pyflow-final-task-result.png)

## Testing

Run the automated test suite:

```bash
pytest -v
```

The project has passed **34 automated tests** in the development environment.

## Reliability Model

PyFlow uses a transactional outbox pattern to coordinate PostgreSQL task submission and Redis queue publishing.

The system is designed around **at-least-once task execution semantics**. Tasks should therefore be designed to be idempotent where possible.

## Future Enhancements

- Distributed scheduling
- Improved worker monitoring dashboard
- Task prioritization
- Workflow dependencies
- Production deployment and scaling

## Author

### Nandini Madavi

Electronics and Telecommunication Engineering

GitHub: [nandinimadavi2504-stack](https://github.com/nandinimadavi2504-stack)

---

_PyFlow – Building reliable distributed background task execution with Python._
