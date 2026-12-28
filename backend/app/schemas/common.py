from typing import Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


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
