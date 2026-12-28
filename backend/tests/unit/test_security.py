from app.core.security import (
    create_access_token,
    create_foto_token,
    decode_access_token,
    decode_foto_token,
    generate_api_key,
    hash_api_key,
    hash_password,
    verify_password,
)


def test_hash_dan_verifikasi_password():
    h = hash_password("rahasia123")
    assert h != "rahasia123"
    assert verify_password("rahasia123", h) is True
    assert verify_password("salah", h) is False


def test_token_akses_dan_foto_tidak_saling_tertukar():
    akses = create_access_token(7, "admin")
    foto = create_foto_token("2026-12-28/masuk.jpg")

    payload = decode_access_token(akses)
    assert payload is not None
    assert payload["sub"] == "7"
    assert payload["role"] == "admin"

    # Token foto tidak boleh diterima sebagai token akses dashboard, begitu pula sebaliknya
    assert decode_access_token(foto) is None
    assert decode_foto_token(akses) is None
    assert decode_foto_token(foto) == "2026-12-28/masuk.jpg"


def test_api_key_format_dan_hash():
    k = generate_api_key()
    assert k.startswith("spk_")
    assert len(hash_api_key(k)) == 64
