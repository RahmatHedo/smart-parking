import os

TEST_DEFAULT_URL = "mysql://root:@127.0.0.1:3306/smartparking_test"

# Pastikan TestClient memakai database uji, bukan database utama!
os.environ["JWT_SECRET"] = "rahasia-pengujian-minimal-32-karakter-aman"
os.environ["DATABASE_URL"] = os.environ.get("TEST_DATABASE_URL", TEST_DEFAULT_URL)

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.core.database import close_pool, connect_db
from app.core.rate_limit import login_limiter
from app.db.migrate import migrate
from app.main import app

# Selaraskan instance settings bila sudah terlanjur dibuat
settings.DATABASE_URL = os.environ["DATABASE_URL"]


@pytest.fixture(autouse=True)
def _reset_rate_limiter():
    login_limiter._gagal.clear()
    yield
    login_limiter._gagal.clear()


@pytest.fixture()
def client():
    close_pool()
    with TestClient(app) as c:
        yield c
    close_pool()


@pytest.fixture(scope="session")
def test_db_url() -> str:
    url = os.environ.get("TEST_DATABASE_URL", TEST_DEFAULT_URL)
    try:
        conn = connect_db(url)
        conn.execute("SELECT 1")
        conn.close()
    except Exception as exc:
        pytest.skip(f"TEST_DATABASE_URL tidak dapat dihubungi ({exc})")
    migrate(url, cetak=lambda *_: None)
    return url
