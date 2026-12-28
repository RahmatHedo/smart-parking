"""Perhitungan biaya parkir (PRD bagian 8, Biaya). Fungsi murni, tanpa database."""

import math
from datetime import datetime

from app.core.errors import AppError


def durasi_menit(waktu_masuk: datetime, waktu_keluar: datetime) -> int:
    """Durasi dalam menit penuh (detik sisa diabaikan)."""
    if waktu_masuk.tzinfo is None or waktu_keluar.tzinfo is None:
        raise ValueError("waktu harus memiliki zona waktu")
    if waktu_keluar <= waktu_masuk:
        raise AppError(400, "WAKTU_TIDAK_VALID", "Jam keluar harus setelah jam masuk")
    return int((waktu_keluar - waktu_masuk).total_seconds() // 60)


def jumlah_jam(waktu_masuk: datetime, waktu_keluar: datetime) -> int:
    """Menit dibagi 60, dibulatkan ke atas, minimal 1 jam."""
    return max(1, math.ceil(durasi_menit(waktu_masuk, waktu_keluar) / 60))


def hitung_biaya(skema: str, nominal: int, waktu_masuk: datetime, waktu_keluar: datetime) -> int:
    if nominal < 0:
        raise ValueError("nominal tarif tidak boleh negatif")
    if skema == "flat":
        # Tetap validasi urutan waktu walaupun tidak dipakai untuk hitungan.
        durasi_menit(waktu_masuk, waktu_keluar)
        return nominal
    if skema == "per_jam":
        return jumlah_jam(waktu_masuk, waktu_keluar) * nominal
    raise ValueError(f"skema tarif tidak dikenal: {skema}")
