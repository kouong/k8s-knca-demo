# Backend Notes

This backend intentionally stays small so the Kubernetes parts of the demo stay easy to understand.

## Local development with uv

```bash
uv sync
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Useful `uv` commands:

```bash
uv add <package-name>
uv lock
uv run python
```

The backend reads these environment variables:

- `DB_HOST`
- `DB_PORT`
- `DB_NAME`
- `DB_USER`
- `DB_PASSWORD`
