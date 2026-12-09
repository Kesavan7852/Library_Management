# Smart Library React Frontend

React + Vite frontend for the Django REST Framework and FastAPI services.

## Run

1. Start Django at `http://127.0.0.1:8000`.
2. Start FastAPI at `http://127.0.0.1:8001`.
3. In this folder run:

```bash
npm install
copy .env.example .env
npm run dev
```

Open `http://localhost:5173`.

On macOS/Linux use `cp .env.example .env` instead of `copy`.

## Notes
- Read endpoints work without login under the supplied Django permission defaults.
- Click **Admin login** and use the Django superuser credentials before create/update/delete/borrow actions.
- Books use the existing backend's `author` foreign-key ID field.
- Return uses `PUT /api/borrows/{id}/return/` to match the Django ViewSet implementation.
- AI Assistant calls `POST http://127.0.0.1:8001/assistant/ask`.
- If your backend runs on another host/port, update `.env`.
