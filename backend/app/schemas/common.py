import re
from typing import Annotated, Generic, TypeVar

from pydantic import AfterValidator, BaseModel

T = TypeVar("T")

_POLA_EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]{2,}$")


def _validasi_email(nilai: str) -> str:
    bersih = nilai.strip().lower()
    if len(bersih) > 255 or not _POLA_EMAIL.match(bersih):
        raise ValueError("Format alamat email tidak valid")
    return bersih


# Mengizinkan domain lokal (.local, .test) karena sistem berjalan di jaringan lokal (PRD bagian 4).
AlamatEmail = Annotated[str, AfterValidator(_validasi_email)]


class Page(BaseModel, Generic[T]):
    items: list[T]
    total: int
    page: int
    size: int


class ErrorDetail(BaseModel):
    kode: str
    pesan: str
    detail: object | None = None


class ErrorResponse(BaseModel):
    error: ErrorDetail
