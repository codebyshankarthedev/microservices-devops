"""Container entrypoint: wait for MySQL, ensure tables exist, then launch service."""
import os
import sys
import time
from run import app, db


def wait_for_db_and_init(max_attempts=30, delay_seconds=2):
    """Wait for database connectivity and initialize schema idempotently."""
    for attempt in range(1, max_attempts + 1):
        try:
            with app.app_context():
                db.create_all()
            print(
                f"[entrypoint] Database ready and tables verified (attempt {attempt}).",
                flush=True,
            )
            return
        except Exception as exc:
            print(
                f"[entrypoint] Waiting for database (attempt {attempt}/{max_attempts}): {exc}",
                flush=True,
            )
            time.sleep(delay_seconds)
    raise RuntimeError("Database did not become ready in time.")


if __name__ == "__main__":
    wait_for_db_and_init()
    os.execv(sys.executable, [sys.executable, "run.py"])
