# Architecture and design notes

## Request flow

1. A client authenticates with Django SimpleJWT.
2. DRF views validate request DTOs through serializers.
3. ViewSets call the borrowing service for business operations.
4. The service layer applies business rules inside database transactions.
5. Django ORM persists relational entities in PostgreSQL.
6. The independent FastAPI service handles AI assistant requests and performs retrieval before optional LLM generation.

## Domain relationships

- Author 1 -> many Books.
- Book 1 -> many historical BorrowRecords.
- Member 1 -> many BorrowRecords.
- A BorrowRecord belongs to exactly one Book and one Member.

## Important design choices

- `Book.available` is retained because the assignment explicitly requires it. The active BorrowRecord is also the audit/history source. Production deployments should enforce consistency with database constraints and concurrency tests.
- `BorrowRecord.effective_status` reports `OVERDUE` dynamically when an active record passes its due date; the stored status remains `ACTIVE` until returned. A scheduled Celery task can persist overdue transitions if reporting requires it.
- Member registration is distinct from authentication. A staff/admin can create member records; a future customer self-service flow should create/link a Django user and apply ownership permissions.
- The AI endpoint uses a tiny keyword-based retrieval demonstration so it works without paid API credentials. It is not semantic vector search. The README describes the production upgrade path.

## Scalability roadmap

- Add PostgreSQL indexes for ISBN, title, author, member and active loan lookups.
- Add Redis cache for catalog reads and invalidate on book updates.
- Use Celery for reminders, reports and scheduled overdue updates.
- Add request throttling, structured logs, tracing and metrics.
- Use pgvector/OpenSearch for embeddings and retrieval; filter results by authorization scope.
- Add LangGraph for controlled multi-step agent workflows; require confirmation for write actions.
