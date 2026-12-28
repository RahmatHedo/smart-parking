from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from app.core.errors import AppError
from app.services.biaya import durasi_menit, hitung_biaya, jumlah_jam

WIB = ZoneInfo("Asia/Jakarta")
MASUK = datetime(2026, 12, 28, 8, 0, 0, tzinfo=WIB)


def test_flat_mengembalikan_nominal():
    assert hitung_biaya("flat", 3000, MASUK, MASUK + timedelta(minutes=15)) == 3000
    assert hitung_biaya("flat", 3000, MASUK, MASUK + timedelta(hours=5)) == 3000


@pytest.mark.parametrize(
    ("tambah_menit", "ekspektasi_jam", "ekspektasi_biaya"),
    [
        (1, 1, 2000),       # minimal 1 jam
        (59, 1, 2000),
        (60, 1, 2000),      # tepat 1 jam
        (61, 2, 4000),      # 1 jam 1 menit -> 2 jam (PRD bagian 14)
        (130, 3, 6000),     # 2 jam 10 menit -> 3 jam (PRD bagian 8 & 14)
    ],
)
def test_per_jam_pembulatan_ke_atas(tambah_menit: int, ekspektasi_jam: int, ekspektasi_biaya: int):
    keluar = MASUK + timedelta(minutes=tambah_menit)
    assert jumlah_jam(MASUK, keluar) == ekspektasi_jam
    assert hitung_biaya("per_jam", 2000, MASUK, keluar) == ekspektasi_biaya


def test_detik_kurang_dari_satu_menit_tetap_minimal_satu_jam():
    keluar = MASUK + timedelta(seconds=30)
    assert durasi_menit(MASUK, keluar) == 0
    assert jumlah_jam(MASUK, keluar) == 1
    assert hitung_biaya("per_jam", 2000, MASUK, keluar) == 2000


def test_waktu_keluar_sebelum_atau_sama_masuk_ditolak():
    with pytest.raises(AppError) as exc_sama:
        hitung_biaya("per_jam", 2000, MASUK, MASUK)
    assert exc_sama.value.status_code == 400
    assert exc_sama.value.kode == "WAKTU_TIDAK_VALID"

    with pytest.raises(AppError):
        hitung_biaya("flat", 2000, MASUK, MASUK - timedelta(minutes=1))
