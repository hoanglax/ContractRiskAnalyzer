"""Serve the Vite production build from the API origin."""

from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse

DIST = Path(__file__).resolve().parents[3] / "frontend" / "dist"
router = APIRouter(include_in_schema=False)
RESERVED = {"analyses", "assets", "demo", "docs", "openapi.json", "redoc", "health", "ready", "privacy"}


def build_file(name: str, *, directory: str = "") -> Path:
    root = (DIST / directory).resolve()
    path = (root / name).resolve()
    if not root.is_relative_to(DIST.resolve()) or not path.is_relative_to(root) or not path.is_file():
        raise FileNotFoundError(name)
    return path


class BuildAssets(HTMLParser):
    def __init__(self):
        super().__init__()
        self.scripts: list[str] = []
        self.styles: list[str] = []

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "script" and attributes.get("type") == "module":
            self.scripts.append(attributes.get("src") or "")
        if tag == "link" and attributes.get("rel") == "stylesheet":
            self.styles.append(attributes.get("href") or "")


def check_build() -> None:
    assets = BuildAssets()
    assets.feed(build_file("index.html").read_text(encoding="utf-8"))
    assets.close()
    if not assets.scripts or not assets.styles:
        raise ValueError("React entry point is missing its JavaScript or CSS")
    for url in assets.scripts + assets.styles:
        path = urlsplit(url).path
        if not url.startswith("/assets/") or not path.startswith("/assets/"):
            raise ValueError("React assets must use the application origin")
        with build_file(path.removeprefix("/assets/"), directory="assets").open("rb") as asset:
            if not asset.read(1):
                raise ValueError("React asset is empty")


@router.api_route("/", methods=["GET", "HEAD"])
def index():
    try:
        return FileResponse(build_file("index.html"), headers={"Cache-Control": "no-cache"})
    except OSError:
        return JSONResponse({"detail": "React build unavailable. Build frontend/dist or start with Docker Compose."},
                            status_code=503)


@router.api_route("/favicon.svg", methods=["GET", "HEAD"])
def favicon():
    try:
        return FileResponse(build_file("favicon.svg"))
    except OSError:
        raise HTTPException(404, "Asset not found") from None


@router.api_route("/assets/{name:path}", methods=["GET", "HEAD"])
def asset(name: str):
    try:
        return FileResponse(build_file(name, directory="assets"))
    except OSError:
        raise HTTPException(404, "Asset not found") from None


def is_navigation(request: Request) -> bool:
    path = request.url.path.strip("/")
    return (
        request.method in {"GET", "HEAD"}
        and "endpoint" not in request.scope
        and path.split("/", 1)[0] not in RESERVED
        and "." not in path.rsplit("/", 1)[-1]
        and "text/html" in request.headers.get("accept", "").lower()
    )
