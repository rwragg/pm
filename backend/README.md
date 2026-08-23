# PM backend

```bash
cd backend
uv sync
uv run pytest
uv run uvicorn pm_backend.main:app --reload --port 8000
```

Docker: use `scripts/start` from the repo root.
