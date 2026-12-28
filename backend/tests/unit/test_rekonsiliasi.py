from app.services.rekonsiliasi import StatusRekonsiliasi, hitung_rentang, tentukan_status


def test_ilustrasi_prd_560_ribu_margin_10_persen():
    rentang = hitung_rentang(560_000, 10)
    assert rentang.batas_bawah == 504_000
    assert rentang.batas_atas == 616_000

    assert tentukan_status(rentang, None) == StatusRekonsiliasi.MENUNGGU_SETORAN
    assert tentukan_status(rentang, 400_000) == StatusRekonsiliasi.PERLU_DICEK
    assert tentukan_status(rentang, 504_000) == StatusRekonsiliasi.AMAN
    assert tentukan_status(rentang, 560_000) == StatusRekonsiliasi.AMAN
    assert tentukan_status(rentang, 616_000) == StatusRekonsiliasi.AMAN
    assert tentukan_status(rentang, 650_000) == StatusRekonsiliasi.PERIKSA_DATA


def test_pembulatan_rupiah():
    rentang = hitung_rentang(10_005, 10)
    # 10% dari 10005 = 1000.5 -> batas bawah 9004.5 -> 9005, batas atas 11005.5 -> 11006
    assert rentang.batas_bawah == 9_005
    assert rentang.batas_atas == 11_006
