"""Security regression tests for standalone server per-start token protection."""
from uuid import uuid4

from fastapi.testclient import TestClient

from hermes_atlas.server import app as standalone

BASE = "/api/plugins/atlas-intelligent-ui"


def test_standalone_api_requires_token_on_reads_runs_and_approvals(tmp_path, monkeypatch):
    monkeypatch.setenv("ATLAS_DATA_DIR", str(tmp_path))
    token = standalone.app.state.access_token
    assert isinstance(token, str) and len(token) >= 32

    with TestClient(standalone.app, base_url="http://127.0.0.1:7331") as client:
        # Unauthenticated reads and mutations are rejected with 401.
        assert client.get(BASE + "/status").status_code == 401
        assert client.get(BASE + "/components").status_code == 401
        assert client.post(
            BASE + "/runs",
            json={"request_id": str(uuid4()), "conversation_id": str(uuid4()), "input": "hi"},
        ).status_code == 401
        assert client.post(
            BASE + "/runs/fake-id/approve",
            json={"choice": "once", "approval_id": "a1"},
        ).status_code == 401

        # Wrong token in header, Bearer, or cookie is also rejected with 401.
        assert client.get(BASE + "/status", headers={"X-Atlas-Token": "wrong"}).status_code == 401
        assert client.get(BASE + "/status", headers={"Authorization": "Bearer wrong"}).status_code == 401
        client.cookies.set(standalone.TOKEN_COOKIE, "wrong")
        assert client.get(BASE + "/status").status_code == 401
        client.cookies.clear()

        # Valid X-Atlas-Token or Authorization: Bearer succeeds.
        assert client.get(BASE + "/components", headers={"X-Atlas-Token": token}).status_code == 200
        assert client.get(BASE + "/components", headers={"Authorization": f"Bearer {token}"}).status_code == 200


def test_standalone_query_token_bootstraps_httponly_cookie_and_strips_url(tmp_path, monkeypatch):
    monkeypatch.setenv("ATLAS_DATA_DIR", str(tmp_path))
    token = standalone.app.state.access_token

    with TestClient(standalone.app, base_url="http://127.0.0.1:7331") as client:
        # Wrong query token strips the URL without setting a cookie.
        bad = client.get("/?token=wrong&lang=en", follow_redirects=False)
        assert bad.status_code == 303
        assert bad.headers["location"] == "/?lang=en"
        assert standalone.TOKEN_COOKIE not in bad.cookies
        assert client.get(BASE + "/components").status_code == 401

        # Open-redirect protection: protocol-relative path is normalized to single slash.
        proto_rel = client.get("//evil.example/?token=wrong", follow_redirects=False)
        assert proto_rel.status_code == 303
        assert proto_rel.headers["location"].startswith("/") and not proto_rel.headers["location"].startswith("//")

        # Valid query token redirects to clean URL, sets HttpOnly SameSite=Strict cookie, and unlocks API.
        boot = client.get(f"/?token={token}&lang=en", follow_redirects=False)
        assert boot.status_code == 303
        assert boot.headers["location"] == "/?lang=en"
        set_cookie = boot.headers.get("set-cookie", "").lower()
        assert f"{standalone.TOKEN_COOKIE}={token.lower()}" in set_cookie
        assert "httponly" in set_cookie and "samesite=strict" in set_cookie
        assert client.get(BASE + "/components").status_code == 200


def test_standalone_preserves_host_origin_and_content_type_guards_even_with_token(tmp_path, monkeypatch):
    monkeypatch.setenv("ATLAS_DATA_DIR", str(tmp_path))
    headers = {"X-Atlas-Token": standalone.app.state.access_token}
    body = {"request_id": str(uuid4()), "conversation_id": str(uuid4()), "input": "hi"}

    with TestClient(standalone.app, base_url="http://127.0.0.1:7331", headers=headers) as client:
        assert client.get(BASE + "/components", headers={"Host": "evil.example"}).status_code == 400
        assert client.post(BASE + "/runs", json=body, headers={"Origin": "https://evil.example"}).status_code == 403
        assert client.post(BASE + "/runs", json=body, headers={"Sec-Fetch-Site": "cross-site"}).status_code == 403
        assert client.post(BASE + "/runs", content="{}", headers={"Content-Type": "text/plain"}).status_code == 415


def test_serve_rotates_random_token_per_start_and_announces_url(monkeypatch):
    import uvicorn

    seen_urls = []
    seen_tokens = []
    ran = []

    monkeypatch.setattr(uvicorn, "run", lambda app, host, port, log_level: ran.append((host, port, app.state.access_token)))

    standalone.serve(7444, announce=lambda url, tok: (seen_urls.append(url), seen_tokens.append(tok)))
    standalone.serve(7445, announce=lambda url, tok: (seen_urls.append(url), seen_tokens.append(tok)))

    assert len(seen_tokens) == 2 and seen_tokens[0] != seen_tokens[1]
    assert seen_urls[0] == f"http://127.0.0.1:7444/?token={seen_tokens[0]}"
    assert seen_urls[1] == f"http://127.0.0.1:7445/?token={seen_tokens[1]}"
    assert ran[0] == ("127.0.0.1", 7444, seen_tokens[0])
    assert ran[1] == ("127.0.0.1", 7445, seen_tokens[1])
