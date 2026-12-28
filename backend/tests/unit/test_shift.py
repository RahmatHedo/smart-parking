from datetime import date, datetime, time
from zoneinfo import ZoneInfo

from app.services.shift import ShiftDef, cari_bertumpuk, cari_shift, rentang_shift

WIB = ZoneInfo("Asia/Jakarta")

PAGI = ShiftDef(1, "Pagi", time(7, 0), time(15, 0))
SORE = ShiftDef(2, "Sore", time(15, 0), time(23, 0))
MALAM = ShiftDef(3, "Malam", time(23, 0), time(7, 0))
SEMUA = [PAGI, SORE, MALAM]


def test_shift_normal_pagi_dan_sore():
    hasil_pagi = cari_shift(datetime(2026, 12, 28, 8, 30, tzinfo=WIB), SEMUA, WIB)
    assert hasil_pagi == (PAGI, date(2026, 12, 28))

    # Tepat pukul 15:00 sudah masuk shift Sore ([mulai, selesai))
    hasil_batas = cari_shift(datetime(2026, 12, 28, 15, 0, tzinfo=WIB), SEMUA, WIB)
    assert hasil_batas == (SORE, date(2026, 12, 28))


def test_shift_lintas_tengah_malam_memakai_tanggal_jam_mulai():
    sebelum_tengah_malam = cari_shift(datetime(2026, 12, 28, 23, 30, tzinfo=WIB), SEMUA, WIB)
    assert sebelum_tengah_malam == (MALAM, date(2026, 12, 28))

    lewat_tengah_malam = cari_shift(datetime(2026, 12, 29, 2, 15, tzinfo=WIB), SEMUA, WIB)
    assert lewat_tengah_malam == (MALAM, date(2026, 12, 28))


def test_waktu_di_luar_shift_mengembalikan_none():
    hanya_pagi = [PAGI]
    assert cari_shift(datetime(2026, 12, 28, 20, 0, tzinfo=WIB), hanya_pagi, WIB) is None


def test_rentang_shift_lintas_malam():
    mulai, selesai = rentang_shift(MALAM, date(2026, 12, 28), WIB)
    assert mulai == datetime(2026, 12, 28, 23, 0, tzinfo=WIB)
    assert selesai == datetime(2026, 12, 29, 7, 0, tzinfo=WIB)


def test_deteksi_shift_bertumpuk():
    assert cari_bertumpuk(SEMUA) == []

    bentrok_sore = ShiftDef(4, "Bentrok", time(14, 0), time(18, 0))
    assert (PAGI, bentrok_sore) in cari_bertumpuk([PAGI, SORE, bentrok_sore])

    bentrok_malam = ShiftDef(5, "Dini Hari", time(1, 0), time(5, 0))
    assert (MALAM, bentrok_malam) in cari_bertumpuk([MALAM, bentrok_malam])
