"""Rentang estimasi dan status rekonsiliasi (PRD bagian 8, Rekonsiliasi). Fungsi murni."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum


class StatusRekonsiliasi(StrEnum):
    MENUNGGU_SETORAN = "menunggu_setoran"
    AMAN = "aman"
    PERLU_DICEK = "perlu_dicek"
    PERIKSA_DATA = "periksa_data"


@dataclass(frozen=True)
class Rentang:
    estimasi: int
    batas_bawah: int
    batas_atas: int


def _bulat(nilai: Decimal) -> int:
    return int(nilai.quantize(Decimal("1"), rounding=ROUND_HALF_UP))


def hitung_rentang(estimasi: int, margin_persen: Decimal | float | int) -> Rentang:
    if estimasi < 0:
        raise ValueError("estimasi tidak boleh negatif")
    margin = Decimal(str(margin_persen))
    if not Decimal(0) <= margin <= Decimal(100):
        raise ValueError("margin harus antara 0 dan 100")
    selisih = Decimal(estimasi) * margin / Decimal(100)
    return Rentang(
        estimasi=estimasi,
        batas_bawah=_bulat(Decimal(estimasi) - selisih),
        batas_atas=_bulat(Decimal(estimasi) + selisih),
    )


def tentukan_status(rentang: Rentang, setoran: int | None) -> StatusRekonsiliasi:
    if setoran is None:
        return StatusRekonsiliasi.MENUNGGU_SETORAN
    if setoran < rentang.batas_bawah:
        return StatusRekonsiliasi.PERLU_DICEK
    if setoran > rentang.batas_atas:
        return StatusRekonsiliasi.PERIKSA_DATA
    return StatusRekonsiliasi.AMAN
