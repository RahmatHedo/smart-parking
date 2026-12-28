from datetime import datetime, timezone

import pymysql
import pytest

from app.core.database import connect_db
from app.core.security import hash_password


def test_me_tanpa_token_ditolak_401_format_seragam(client):
    r = client.get("/api/v1/auth/me")
    assert r.status_code == 401
    body = r.json()
    assert body["error"]["kode"] == "BELUM_LOGIN"


def test_login_validasi_body_422_format_seragam(client):
    r = client.post("/api/v1/auth/login", json={"email": "bukan-email"})
    assert r.status_code == 422
    assert r.json()["error"]["kode"] == "VALIDASI_GAGAL"


def test_login_end_to_end_dan_health_dengan_db(client, test_db_url):
    conn = connect_db(test_db_url)
    try:
        conn.execute("SET FOREIGN_KEY_CHECKS = 0")
        conn.execute("TRUNCATE TABLE audit_log")
        conn.execute("TRUNCATE TABLE pengawas_zona")
        conn.execute("TRUNCATE TABLE users")
        conn.execute("SET FOREIGN_KEY_CHECKS = 1")
        conn.execute(
            "INSERT INTO users (nama, email, password_hash, role) VALUES (%s, %s, %s, 'admin')",
            ("Admin Uji", "admin@uji.local", hash_password("password123")),
        )
    finally:
        conn.close()

    h = client.get("/api/v1/health")
    assert h.status_code == 200
    assert h.json() == {"status": "ok", "database": "ok"}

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


def test_constraint_tarif_anti_bertumpuk_dan_audit_append_only(test_db_url):
    conn = connect_db(test_db_url)
    try:
        conn.execute("SET FOREIGN_KEY_CHECKS = 0")
        for tbl in ("tarif", "zona", "kamera", "jenis_kendaraan", "audit_log"):
            conn.execute(f"TRUNCATE TABLE {tbl}")
        conn.execute("SET FOREIGN_KEY_CHECKS = 1")

        k_id = conn.execute("INSERT INTO kamera (nama) VALUES ('Kamera 1')").lastrowid
        z_id = conn.execute(
            "INSERT INTO zona (kamera_id, nama, poligon) VALUES (%s, 'Zona A', %s)",
            (k_id, '[[0,0],[10,0],[10,10]]'),
        ).lastrowid
        j_id = conn.execute("INSERT INTO jenis_kendaraan (nama) VALUES ('Mobil')").lastrowid

        t1 = datetime(2026, 1, 1, 0, 0, tzinfo=timezone.utc)
        t2 = datetime(2026, 6, 1, 0, 0, tzinfo=timezone.utc)
        t_irisan = datetime(2026, 5, 1, 0, 0, tzinfo=timezone.utc)

        conn.execute(
            """
            INSERT INTO tarif (zona_id, jenis_id, skema, nominal, berlaku_mulai, berlaku_sampai)
            VALUES (%s, %s, 'per_jam', 3000, %s, %s)
            """,
            (z_id, j_id, t1, t2),
        )

        # Tarif yang beririsan harus ditolak oleh trigger MySQL/MariaDB
        with pytest.raises(pymysql.err.OperationalError, match="TARIF_BERTUMPUK"):
            conn.execute(
                """
                INSERT INTO tarif (zona_id, jenis_id, skema, nominal, berlaku_mulai, berlaku_sampai)
                VALUES (%s, %s, 'per_jam', 4000, %s, NULL)
                """,
                (z_id, j_id, t_irisan),
            )

        # Tarif yang mulai tepat saat tarif lama berakhir ([mulai, sampai)) harus diizinkan
        conn.execute(
            """
            INSERT INTO tarif (zona_id, jenis_id, skema, nominal, berlaku_mulai, berlaku_sampai)
            VALUES (%s, %s, 'per_jam', 4000, %s, NULL)
            """,
            (z_id, j_id, t2),
        )

        # Audit log tidak boleh diubah atau dihapus
        a_id = conn.execute(
            "INSERT INTO audit_log (entitas, entitas_id, aksi) VALUES ('tarif', '1', 'buat')"
        ).lastrowid
        with pytest.raises(pymysql.err.OperationalError, match="audit_log"):
            conn.execute("UPDATE audit_log SET aksi = 'ubah' WHERE id = %s", (a_id,))
        with pytest.raises(pymysql.err.OperationalError, match="audit_log"):
            conn.execute("DELETE FROM audit_log WHERE id = %s", (a_id,))
    finally:
        conn.close()
