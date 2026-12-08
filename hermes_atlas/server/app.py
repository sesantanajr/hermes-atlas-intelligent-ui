"""Loopback-only standalone host protected by a per-start random access token.

Dashboard deployment mounts ``router`` inside Hermes and uses Hermes authentication instead.
"""
from contextlib import asynccontextmanager
import hmac
from pathlib import Path
import secrets
from urllib.parse import urlencode
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware
from .. import PLUGIN_NAME
from .api import router
from . import gateway, runs

API_PREFIX = f"/api/plugins/{PLUGIN_NAME}"
TOKEN_COOKIE = "atlas_ui_token"
TOKEN_HEADER = "x-atlas-token"
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": (
        "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data: blob: https:; media-src 'self' data: blob: https:; "
        "connect-src 'self'; frame-ancestors 'none'; base-uri 'none'"
    ),
}


def new_access_token() -> str:
    """Return a fresh URL-safe cryptographic token (256 bits of entropy)."""
    return secrets.token_urlsafe(32)


def _extract_token(request: Request) -> str:
    header = request.headers.get(TOKEN_HEADER)
    if header:
        return header.strip()
    auth = request.headers.get("authorization", "")
    scheme, _, credentials = auth.partition(" ")
    if scheme.lower() == "bearer" and credentials.strip():
        return credentials.strip()
    cookie = request.cookies.get(TOKEN_COOKIE)
    return cookie.strip() if cookie else ""


def _is_authorized(request: Request) -> bool:
    expected = getattr(request.app.state, "access_token", None)
    if not isinstance(expected, str) or not expected:
        return False
    candidate = _extract_token(request)
    return bool(candidate) and hmac.compare_digest(candidate, expected)


def _with_security_headers(response):
    for key, value in SECURITY_HEADERS.items():
        response.headers[key] = value
    return response


@asynccontextmanager
async def lifespan(app):
    yield
    await runs.shutdown()
    await gateway.close()


app = FastAPI(title="Atlas Intelligent UI", docs_url=None, redoc_url=None, lifespan=lifespan)
# Fail closed even when imported directly (e.g. `uvicorn hermes_atlas.server.app:app`); `serve()` rotates per start.
app.state.access_token = new_access_token()


@app.middleware("http")
async def local_guard(request: Request, call_next):
    origin = request.headers.get("origin")
    expected_origin = str(request.base_url).rstrip("/")
    path = request.url.path
    is_api = path == API_PREFIX or path.startswith(API_PREFIX + "/")

    # One-time URL bootstrap (`/?token=...`): set an HttpOnly SameSite=Strict cookie and strip the token from the URL.
    if not is_api and request.method in {"GET", "HEAD"} and "token" in request.query_params:
        supplied = request.query_params.get("token", "")
        expected_token = getattr(request.app.state, "access_token", "")
        safe_path = "/" + path.lstrip("/")
        remaining = [(k, v) for k, v in request.query_params.multi_items() if k != "token"]
        target = safe_path + (f"?{urlencode(remaining)}" if remaining else "")
        response = RedirectResponse(url=target, status_code=303)
        response.headers["Cache-Control"] = "no-store"
        if isinstance(expected_token, str) and expected_token and hmac.compare_digest(supplied, expected_token):
            response.set_cookie(
                TOKEN_COOKIE,
                expected_token,
                httponly=True,
                samesite="strict",
                path="/",
            )
        return _with_security_headers(response)

    if request.method not in {"GET", "HEAD"}:
        if request.headers.get("sec-fetch-site") == "cross-site" or (origin and origin != expected_origin):
            return _with_security_headers(JSONResponse({"detail": "Origin rejected"}, status_code=403))
        if "application/json" not in request.headers.get("content-type", ""):
            return _with_security_headers(JSONResponse({"detail": "JSON required"}, status_code=415))

    if is_api and not _is_authorized(request):
        response = JSONResponse({"detail": "Token de acesso ausente ou inválido."}, status_code=401)
        response.headers["Cache-Control"] = "no-store"
        return _with_security_headers(response)

    response = await call_next(request)
    if is_api:
        response.headers["Cache-Control"] = "no-store"
    return _with_security_headers(response)


# Added after local_guard so Starlette's LIFO stack validates Host before local_guard reads base_url.
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "[::1]"])

app.include_router(router, prefix=API_PREFIX)
dist = Path(__file__).resolve().parent.parent / "static"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True), name="ui")


def serve(port=7331, *, announce=None):
    """Run the standalone app on loopback, protected by a fresh random per-start token."""
    import uvicorn
    token = new_access_token()
    app.state.access_token = token
    url = f"http://127.0.0.1:{port}/?token={token}"
    if callable(announce):
        announce(url, token)
    else:
        print(f"Atlas Intelligent UI: {url} (Ctrl+C to stop)", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=port, log_level="warning")


if __name__ == "__main__":
    serve()
