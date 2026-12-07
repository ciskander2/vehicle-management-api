import os

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

load_dotenv()


def get_connection():
    # Read at call time so tests (or a shell) can point at another database.
    url = os.getenv("DATABASE_URL")
    if not url:
        raise RuntimeError(
            "DATABASE_URL is not set. Copy .env.example to .env "
            "(see the README) or export it in your shell."
        )
    return psycopg.connect(url, row_factory=dict_row)
