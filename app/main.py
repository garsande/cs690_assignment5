"""The RoomBook application factory (spec section 3)."""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse

from . import repository
from .routes import router
from .service import BookingService

# D7: resolved from this file, not from the working directory.
FRONTEND = Path(__file__).resolve().parent.parent / "frontend"


def create_app(db_path: str = "roombook.db") -> FastAPI:
    repository.init_db(db_path)

    # IC4: no /docs, /redoc or /openapi.json.
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    app.state.service = BookingService(db_path)
    app.include_router(router)

    @app.get("/")
    def index() -> FileResponse:
        return FileResponse(FRONTEND / "index.html")

    @app.get("/app.js")
    def app_js() -> FileResponse:
        return FileResponse(FRONTEND / "app.js")

    @app.get("/styles.css")
    def styles_css() -> FileResponse:
        return FileResponse(FRONTEND / "styles.css")

    return app
