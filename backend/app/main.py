from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.database import close_pool, open_pool
from app.core.errors import register_error_handlers
from app.core.logging import register_request_logging, setup_logging
from app.routers import auth, health


@asynccontextmanager
async def lifespan(_: FastAPI):
    setup_logging()
    open_pool()
    yield
    close_pool()


app = FastAPI(
    title="Smart Parking API",
    version="0.1.0",
    description="Backend sistem parkir pintar berbasis CCTV.",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
register_request_logging(app)
register_error_handlers(app)

api = APIRouter(prefix="/api/v1")
api.include_router(health.router)
api.include_router(auth.router)
app.include_router(api)
