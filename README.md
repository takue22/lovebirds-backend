# LoveBirds

Relationship companion app with chat, games, and couples features.

## Tech Stack

- Python, FastAPI, SQLAlchemy, Alembic, SQLite (dev), PostgreSQL (prod)
- Stripe for payments (stub in dev)
- GitHub Actions for CI

## Local Setup

1. Install Python 3.10+
2. Copy `.env.example` to `.env` and adjust settings.
3. Run migrations with Alembic.
4. `uvicorn app.main:app --reload`
5. Run tests with `pytest tests`

## API Docs

Visit `http://localhost:8000/docs` for interactive docs.

## License

MIT