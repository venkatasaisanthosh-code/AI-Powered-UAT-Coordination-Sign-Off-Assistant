import uuid
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text
from app.api.main import api_router
from app.core.config import settings
from app.core.db import engine

app = FastAPI(
    title="AcceptIQ",
    version="0.1.0",
    docs_url="/api/v1/docs",
    redoc_url="/api/v1/redoc",
    openapi_url="/api/v1/openapi.json",
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    request.state.request_id = str(uuid.uuid4())
    response = await call_next(request)
    response.headers.update({"X-Request-ID": request.state.request_id, "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "no-referrer", "X-Frame-Options": "DENY", "Cache-Control": "no-store",
        "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
        "Content-Security-Policy": "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"})
    if settings.FASTAPI_ENV != "development":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


@app.exception_handler(HTTPException)
async def http_error(request, exc):
    return JSONResponse(status_code=exc.status_code, content={"code": f"HTTP_{exc.status_code}", "message": str(exc.detail),
        "request_id": getattr(request.state, "request_id", "")}, headers=exc.headers)


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    return JSONResponse(status_code=422, content={"code": "VALIDATION_ERROR", "message": "Check the required fields and their formats.",
        "fields": [".".join(str(x) for x in err["loc"]) for err in exc.errors()], "request_id": request.state.request_id})


@app.exception_handler(Exception)
async def internal_error(request, exc):
    return JSONResponse(status_code=500, content={"code": "INTERNAL_ERROR", "message": "The request could not be completed.",
        "request_id": getattr(request.state, "request_id", "")})


@app.get("/api/v1/health/live", tags=["health"])
def live() -> dict:
    return {"status": "ok"}


@app.get("/api/v1/health/ready", tags=["health"])
def ready() -> dict:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except Exception:
        raise HTTPException(503, "Service unavailable")
    return {"status": "ready"}


app.include_router(api_router, prefix="/api/v1")
frontend = Path(__file__).parent / "frontend"
if (frontend / "assets").is_dir():
    app.mount("/assets", StaticFiles(directory=frontend / "assets"), name="assets")


@app.get("/{path:path}", include_in_schema=False)
def spa(path: str):
    if path.startswith("api/") or not (frontend / "index.html").is_file():
        raise HTTPException(404, "Page not found")
    if path == "favicon.svg" and (frontend / path).is_file():
        return FileResponse(frontend / path)
    return FileResponse(frontend / "index.html")
