# Smart Library Management & AI Assistant

A Python backend starter project adapted from the supplied Library Management API assignment and aligned with a Python/Django/FastAPI backend role. It intentionally does not use the company name printed in the assignment.

## Architecture

- **Django + Django REST Framework**: core library domain, CRUD APIs, borrowing rules, JWT authentication.
- **PostgreSQL**: persistent relational storage.
- **FastAPI**: separate AI assistant service.
- **RAG demo**: retrieves relevant library-policy/book snippets from a small in-memory knowledge base before answering. Replace the demo retrieval layer with a vector database/embedding provider for production.
- **Redis + Celery**: optional background-job foundation.
- **Docker Compose**: PostgreSQL and Redis services.

## Requirements

- Python 3.11+
- PostgreSQL (or Docker)
- Optional: OpenAI API key for LLM-generated answers

## Run locally

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env       # Windows
# cp .env.example .env       # macOS/Linux

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Django API: http://127.0.0.1:8000/api/
Django admin: http://127.0.0.1:8000/admin/
DRF schema: http://127.0.0.1:8000/api/schema/
Swagger UI: http://127.0.0.1:8000/api/docs/

For PostgreSQL, start dependencies first:

```bash
docker compose up -d db redis
```

For a quick local evaluation without PostgreSQL, set `DB_ENGINE=sqlite` in `.env`.

## Run the FastAPI AI service

In a second terminal, with the same virtual environment:

```bash
uvicorn ai_service.main:app --reload --port 8001
```

AI health: http://127.0.0.1:8001/health
AI docs: http://127.0.0.1:8001/docs

Set `OPENAI_API_KEY` in `.env` to enable LLM responses. Without it, the service returns a transparent extractive answer based on retrieved context.

## Main API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/authors/` | Create author |
| GET | `/api/authors/` | List authors |
| GET | `/api/authors/{id}/` | Retrieve author |
| PUT/PATCH | `/api/authors/{id}/` | Update author |
| POST | `/api/books/` | Create book |
| GET | `/api/books/?available=true` | List/filter books |
| GET | `/api/books/{id}/` | Retrieve book |
| PUT/PATCH | `/api/books/{id}/` | Update book |
| DELETE | `/api/books/{id}/` | Delete book |
| POST | `/api/members/` | Register member |
| GET | `/api/members/` | List members |
| POST | `/api/borrows/` | Borrow a book |
| POST | `/api/borrows/{id}/return/` | Return a book |
| GET | `/api/members/{id}/borrows/` | Member borrowing history |
| GET | `/api/info/` | App name/version |
| POST | `/api/token/` | Obtain JWT |
| POST | `/api/token/refresh/` | Refresh JWT |

## Example requests

Create an author:

```bash
curl -X POST http://127.0.0.1:8000/api/authors/ \
  -H "Content-Type: application/json" \
  -d '{"name":"R. K. Narayan","email":"author@example.com"}'
```

Create a book (replace `author` with an existing author ID):

```bash
curl -X POST http://127.0.0.1:8000/api/books/ \
  -H "Content-Type: application/json" \
  -d '{"title":"Malgudi Days","isbn":"978818598617 ಸಂಪ","author":1}'
```

Borrow a book:

```bash
curl -X POST http://127.0.0.1:8000/api/borrows/ \
  -H "Content-Type: application/json" \
  -d '{"book":1,"member":1}'
```

Get a JWT token:

```bash
curl -X POST http://127.0.0.1:8000/api/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"your-user","password":"your-password"}'
```

For protected endpoints, send `Authorization: Bearer <access-token>`.

Ask the AI assistant:

```bash
curl -X POST http://127.0.0.1:8001/assistant/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"What is the borrowing period and how do I return a book?"}'
```

## Business rules implemented

- A book can have only one active borrowing record at a time.
- A member cannot exceed `LIBRARY_MAX_ACTIVE_BORROWS_PER_MEMBER`.
- Due date is calculated from `LIBRARY_LOAN_PERIOD_DAYS`.
- Return sets `returned_at`, marks the record `RETURNED`, and makes the book available again.
- Borrow/return operations use database transactions and row-level locking where supported.
- Overdue status is derived when listing records; the persisted state is updated when a record is returned or can be maintained by a scheduled job.

## Configuration

See `.env.example`. Important settings are externalized:
- `APP_NAME`, `APP_VERSION`
- `LIBRARY_LOAN_PERIOD_DAYS`
- `LIBRARY_MAX_ACTIVE_BORROWS_PER_MEMBER`
- database credentials
- JWT lifetimes
- optional OpenAI model/key

## Tests

```bash
python manage.py test
```

The included tests cover core borrow/return rules. Add integration tests for authentication, pagination, and database concurrency before production deployment.

## Production hardening checklist

- Use a managed PostgreSQL service, TLS, backups and migrations.
- Store secrets in AWS Secrets Manager/SSM; never commit `.env`.
- Run Django and FastAPI behind a reverse proxy/API gateway.
- Add structured logging, metrics, tracing and health checks.
- Add Redis-backed caching and Celery workers for reminders/report generation.
- Replace the demo RAG knowledge base with embeddings + a vector store (pgvector, OpenSearch or another approved store).
- Add tenant/ownership checks, rate limiting, audit logs, prompt-injection defenses and data-access filtering.
- Add CI pipeline for lint, type checks, tests, image build and deployment.

## Suggested next development increments

1. Add pagination/filtering/search and richer validation.
2. Add Celery task for due-date reminders and overdue status refresh.
3. Persist AI knowledge chunks and use embeddings/vector search.
4. Add LangGraph workflow for multi-step library support actions with explicit tool permissions.
5. Deploy containers to AWS ECS/Fargate with RDS PostgreSQL, ElastiCache and CloudWatch.
