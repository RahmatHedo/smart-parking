"""Penentuan shift dan validasi shift bertumpuk (PRD bagian 8, Shift).

- Shift boleh melewati tengah malam (jam_selesai < jam_mulai).
- Tanggal shift adalah tanggal pada jam mulai.
- Sesi masuk ke shift berdasarkan jam keluar.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from app.core.config import settings

_MENIT_SEHARI = 24 * 60


@dataclass(frozen=True)
class ShiftDef:
    id: int
    nama: str
    jam_mulai: time
    jam_selesai: time

    @property
    def lintas_malam(self) -> bool:
        return self.jam_selesai < self.jam_mulai


def cari_shift(
    waktu: datetime, shifts: Iterable[ShiftDef], tz: ZoneInfo | None = None
) -> tuple[ShiftDef, date] | None:
    """Kembalikan (shift, tanggal_shift) untuk suatu waktu, atau None jika tidak ada."""
    if waktu.tzinfo is None:
        raise ValueError("waktu harus memiliki zona waktu")
    lokal = waktu.astimezone(tz or settings.tz)
    jam, tanggal = lokal.time(), lokal.date()

    for s in shifts:
        if not s.lintas_malam:
            if s.jam_mulai <= jam < s.jam_selesai:
                return s, tanggal
        else:
            if jam >= s.jam_mulai:
                return s, tanggal
            if jam < s.jam_selesai:
                return s, tanggal - timedelta(days=1)
    return None


def rentang_shift(
    shift: ShiftDef, tanggal: date, tz: ZoneInfo | None = None
) -> tuple[datetime, datetime]:
    """Rentang waktu [mulai, selesai) sebuah shift pada tanggal shift tertentu."""
    zona = tz or settings.tz
    mulai = datetime.combine(tanggal, shift.jam_mulai, tzinfo=zona)
    tanggal_selesai = tanggal + timedelta(days=1) if shift.lintas_malam else tanggal
    selesai = datetime.combine(tanggal_selesai, shift.jam_selesai, tzinfo=zona)
    return mulai, selesai


def _interval_menit(s: ShiftDef) -> list[tuple[int, int]]:
    m = s.jam_mulai.hour * 60 + s.jam_mulai.minute
    e = s.jam_selesai.hour * 60 + s.jam_selesai.minute
    if s.lintas_malam:
        return [(m, _MENIT_SEHARI), (0, e)]
    return [(m, e)]


def cari_bertumpuk(shifts: Iterable[ShiftDef]) -> list[tuple[ShiftDef, ShiftDef]]:
    """Daftar pasangan shift yang jamnya bertumpuk dalam satu zona."""
    daftar = list(shifts)
    hasil: list[tuple[ShiftDef, ShiftDef]] = []
    for i, a in enumerate(daftar):
        for b in daftar[i + 1 :]:
            if any(
                a0 < b1 and b0 < a1
                for a0, a1 in _interval_menit(a)
                for b0, b1 in _interval_menit(b)
            ):
                hasil.append((a, b))
    return hasil
