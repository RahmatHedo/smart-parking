"""Log format JSON dan middleware pencatat request."""

import json
import logging
import time
from datetime import datetime, timezone

from fastapi import FastAPI, Request


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        data = {
            "waktu": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "pesan": record.getMessage(),
        }
        for kunci in ("metode", "path", "status", "durasi_ms", "ip"):
            if hasattr(record, kunci):
                data[kunci] = getattr(record, kunci)
        if record.exc_info:
            data["exc"] = self.formatException(record.exc_info)
        return json.dumps(data, ensure_ascii=False)


def setup_logging(level: int = logging.INFO) -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger("app")
    root.handlers = [handler]
    root.setLevel(level)
    root.propagate = False


def register_request_logging(app: FastAPI) -> None:
    log = logging.getLogger("app.request")

    @app.middleware("http")
    async def _log_request(request: Request, call_next):
        mulai = time.perf_counter()
        response = await call_next(request)
        log.info(
            "request",
            extra={
                "metode": request.method,
                "path": request.url.path,
                "status": response.status_code,
                "durasi_ms": round((time.perf_counter() - mulai) * 1000, 1),
                "ip": request.client.host if request.client else None,
            },
        )
        return response
