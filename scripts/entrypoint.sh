#!/usr/bin/env bash
set -euo pipefail

echo "Waiting for database..."
python - <<'PY'
import os, time
import psycopg
url = os.environ.get("DATABASE_URL", "")
# Translate SQLAlchemy-style driver URL (postgresql+psycopg://) to libpq-compatible (postgresql://)
if url.startswith("postgresql+"):
    url = url.replace("+psycopg", "")
for i in range(60):
    try:
        with psycopg.connect(url) as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1;")
                print("Database is ready")
                break
    except Exception as e:
        print(f"DB not ready yet: {e}")
        time.sleep(2)
else:
    raise SystemExit("Database not reachable")
PY

echo "Running migrations..."
alembic upgrade head

echo "Starting Uvicorn..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000


