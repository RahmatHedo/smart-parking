from fastapi import APIRouter
from fastapi.responses import JSONResponse

from app.core.database import get_pool

router = APIRouter(tags=["Health"])


@router.get("/health")
def health():
    try:
        with get_pool().connection(timeout=2) as conn:
            conn.execute("SELECT 1")
        return {"status": "ok", "database": "ok"}
    except Exception:
        return JSONResponse(
            status_code=503, content={"status": "degraded", "database": "tidak_terhubung"}
        )
