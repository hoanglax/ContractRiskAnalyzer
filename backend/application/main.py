
import sqlite3
import tempfile
import threading
from contextlib import asynccontextmanager, closing

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool

from application import env, logs

env.load()
logs.setup()

from application.analysis import privacy, run
from application.api import analyses, frontend
from application.modules.explain import packet_context
from application.modules.legal_basis import basis

@asynccontextmanager
async def lifespan(_app: FastAPI):
    days = privacy.retention_days()
    privacy.upload_limit()
    packet_context.validate_release(privacy.trace_mode())
    with run.storage_owner():
        run.recover()
        run.expire(days)
        stop = threading.Event()

        def expire_periodically():
            while not stop.wait(3600):
                run.expire(days)

        cleanup = threading.Thread(target=expire_periodically, daemon=True) if days else None
        if cleanup:
            cleanup.start()
        threading.Thread(target=basis.warm, daemon=True).start()
        try:
            yield
        finally:
            stop.set()
            if cleanup:
                await run_in_threadpool(cleanup.join)


app = FastAPI(
    lifespan=lifespan,
    title="Contract Risk Analyzer API",
    version="0.1.0",
    description="API for analyzing risks in contracts.",
)

DEV_ORIGINS = {"http://localhost:5173", "http://127.0.0.1:5173"}
app.add_middleware(
    CORSMiddleware,
    allow_origins=sorted(DEV_ORIGINS),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["localhost", "127.0.0.1"])


@app.middleware("http")
async def private_origin(request: Request, call_next):
    origin = request.headers.get("origin")
    if request.method in {"POST", "DELETE"} and origin is not None:
        own_origin = f"{request.url.scheme}://{request.headers.get('host', '')}"
        if origin != own_origin and origin not in DEV_ORIGINS:
            return JSONResponse({"detail": "Use the local application origin."}, status_code=403)
    response = await call_next(request)
    response.headers.setdefault("Referrer-Policy", "no-referrer")
    if request.url.path == "/analyses" or request.url.path.startswith("/analyses/"):
        response.headers.setdefault("Cache-Control", "no-store")
    return response

app.include_router(analyses.router)
app.include_router(analyses.demo)
app.include_router(frontend.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.exception_handler(404)
async def navigation_or_not_found(request: Request, exc):
    if frontend.is_navigation(request):
        return await run_in_threadpool(frontend.index)
    return await http_exception_handler(request, exc)


@app.get("/ready")
def readiness_check():
    checks = {}
    try:
        frontend.check_build()
        checks["frontend"] = "ok"
    except (OSError, ValueError):
        checks["frontend"] = "unavailable"

    try:
        with closing(sqlite3.connect(basis.DEFAULT_DB.as_uri() + "?mode=ro", uri=True)) as db:
            row = db.execute(
                "SELECT 1 FROM chunks_fts JOIN chunks ON chunks.id = chunks_fts.rowid "
                "JOIN articles ON articles.id = chunks.article_id LIMIT 1"
            ).fetchone()
        checks["legal_kb"] = "ok" if row else "unavailable"
    except sqlite3.Error:
        checks["legal_kb"] = "unavailable"

    try:
        run.RUNS_DIR.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryFile(dir=run.RUNS_DIR) as probe:
            probe.write(b"ready")
        checks["runs"] = "ok"
    except OSError:
        checks["runs"] = "unavailable"

    ready = all(value == "ok" for value in checks.values())
    return JSONResponse({"status": "ready" if ready else "unavailable", "checks": checks},
                        status_code=200 if ready else 503)
