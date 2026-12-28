def test_me_tanpa_token_ditolak_401_format_seragam(client):
    r = client.get("/api/v1/auth/me")
    assert r.status_code == 401
    body = r.json()
    assert body["error"]["kode"] == "BELUM_LOGIN"


def test_login_validasi_body_422_format_seragam(client):
    r = client.post("/api/v1/auth/login", json={"email": "bukan-email"})
    assert r.status_code == 422
    assert r.json()["error"]["kode"] == "VALIDASI_GAGAL"


def test_login_end_to_end_dengan_db(client, test_db_url):
    import psycopg
    from psycopg.rows import dict_row

    from app.core.security import hash_password

    with psycopg.connect(test_db_url, autocommit=True, row_factory=dict_row) as conn:
        conn.execute("DELETE FROM audit_log; DELETE FROM pengawas_zona; DELETE FROM users;")
        conn.execute(
            "INSERT INTO users (nama, email, password_hash, role) VALUES (%s, %s, %s, 'admin')",
            ("Admin Uji", "admin@uji.local", hash_password("password123")),
        )

    salah = client.post(
        "/api/v1/auth/login", json={"email": "admin@uji.local", "password": "salah"}
    )
    assert salah.status_code == 401
    assert salah.json()["error"]["kode"] == "LOGIN_GAGAL"

    ok = client.post(
        "/api/v1/auth/login", json={"email": "admin@uji.local", "password": "password123"}
    )
    assert ok.status_code == 200
    token = ok.json()["access_token"]

    me = client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["email"] == "admin@uji.local"
    assert me.json()["role"] == "admin"
