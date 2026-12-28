from fastapi import APIRouter, Request

from app.core.deps import CurrentUser, Db
from app.schemas.auth import LoginIn, TokenOut, UserOut
from app.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, request: Request, db: Db):
    ip = request.client.host if request.client else None
    return auth_service.login(db, data.email, data.password, ip)


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser, db: Db):
    return auth_service.profil(db, user)
