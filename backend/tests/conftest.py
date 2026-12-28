import os

# Pastikan variabel wajib tersedia saat import app.core.config di test unit
os.environ.setdefault("JWT_SECRET", "rahasia-pengujian-minimal-32-karakter-aman")
os.environ.setdefault(
    "DATABASE_URL",
    os.environ.get(
        "TEST_DATABASE_URL",
        "postgresql://smartparking:smartparking@localhost:5432/smartparking_test",
    ),
)

import psycopg
import pytest
from fastapi.testclient import TestClient

from app.core.database import close_pool
from app.db.migrate import migrate
from app.main import app


@pytest.fixture()
def client():
    with TestClient(app) as c:
        yield c
    close_pool()


@pytest.fixture(scope="session")
def test_db_url() -> str:
    url = os.environ.get(
        "TEST_DATABASE_URL",
        "postgresql://smartparking:smartparking@localhost:5432/smartparking_test",
    )
    try:
        with psycopg.connect(url, connect_timeout=2) as conn:
            conn.execute("SELECT 1")
    except Exception as exc:
        pytest.skip(f"TEST_DATABASE_URL tidak dapat dihubungi ({exc})")
    migrate(url, cetak=lambda *_: None)
    return url
