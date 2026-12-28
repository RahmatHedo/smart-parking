"""Pembatas percobaan login gagal (PRD: 5 kali gagal / 15 menit per email + IP).

Disimpan di memori proses. Cukup karena backend dijalankan sebagai satu instance.
"""

import threading
import time
from collections import defaultdict, deque

from app.core.config import settings
from app.core.errors import AppError


class LoginRateLimiter:
    def __init__(self, maks_gagal: int, jendela_detik: int):
        self.maks_gagal = maks_gagal
        self.jendela_detik = jendela_detik
        self._gagal: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def _bersihkan(self, key: str, sekarang: float) -> deque[float]:
        catatan = self._gagal[key]
        while catatan and sekarang - catatan[0] > self.jendela_detik:
            catatan.popleft()
        return catatan

    def cek(self, key: str) -> None:
        with self._lock:
            if len(self._bersihkan(key, time.monotonic())) >= self.maks_gagal:
                raise AppError(
                    429,
                    "TERLALU_BANYAK_PERCOBAAN",
                    "Terlalu banyak percobaan login. Coba lagi beberapa menit lagi.",
                )

    def catat_gagal(self, key: str) -> None:
        with self._lock:
            sekarang = time.monotonic()
            self._bersihkan(key, sekarang).append(sekarang)

    def reset(self, key: str) -> None:
        with self._lock:
            self._gagal.pop(key, None)


login_limiter = LoginRateLimiter(settings.LOGIN_MAKS_GAGAL, settings.LOGIN_JENDELA_MENIT * 60)
