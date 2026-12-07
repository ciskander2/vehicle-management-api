import os
from pathlib import Path

import psycopg
import pytest
from dotenv import load_dotenv

load_dotenv()

# Let the tests use their own database without touching the app's .env.
if os.getenv("TEST_DATABASE_URL"):
    os.environ["DATABASE_URL"] = os.environ["TEST_DATABASE_URL"]

SCHEMA = Path(__file__).resolve().parent.parent / "schema.sql"


@pytest.fixture(scope="session")
def database_schema():
    """Create the table if needed (schema.sql is idempotent).

    Only component tests use this, so unit tests run without a database.
    """
    url = os.getenv("DATABASE_URL")
    if not url:
        pytest.exit(
            "DATABASE_URL (or TEST_DATABASE_URL) is not set; component "
            "tests need PostgreSQL. See the README.",
            returncode=2,
        )
    with psycopg.connect(url) as conn:
        conn.execute(SCHEMA.read_text())
