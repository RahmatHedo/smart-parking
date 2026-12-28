from typing import Literal

from pydantic import BaseModel, EmailStr, Field


class LoginIn(BaseModel):
    email: EmailStr
    # bcrypt hanya memakai 72 byte pertama, jadi panjang dibatasi.
    password: str = Field(min_length=1, max_length=72)


class TokenOut(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int


class UserOut(BaseModel):
    id: int
    nama: str
    email: EmailStr
    role: Literal["admin", "pengawas"]
    aktif: bool
    zona_ids: list[int] = []
