"""Smoke-test the enabled Atlas plugin via the real Hermes tool registry in a disposable home.

Run after installing a checkout with Hermes. Never set ATLAS_TEST_HOME to a personal profile.
No credentials, LLM, network requests or special plugin preferences are needed.
"""
import json
import os
from pathlib import Path


def check():
    home = Path(os.environ["ATLAS_TEST_HOME"]).resolve()
    if home != Path(os.environ["HERMES_HOME"]).resolve() or not (home / ".atlas-test").is_file():
        raise RuntimeError("Create .atlas-test in a disposable HERMES_HOME and set ATLAS_TEST_HOME first")
    from hermes_cli.version_info import get_version_info
    from hermes_cli.plugins import discover_plugins, invoke_hook
    from hermes_cli.plugin_rpc import plugin_rpc_handler
    from tools.registry import registry

    version = get_version_info().base_version
    if target := os.environ.get("ATLAS_HERMES_TARGET"):
        assert version == target.removeprefix("v"), (version, target)
    discover_plugins()
    plugin = "atlas-intelligent-ui"
    root = home / "plugins" / plugin
    tools = {"atlas_" + name for name in ("components", "render", "get", "update", "list", "resources", "export")}
    assert tools <= set(registry.get_tool_names_for_toolset("atlas"))
    assert all(registry.get_entry(name) for name in tools)
    session = "atlas-check-install"

    def call(name, **args):
        result = registry.dispatch("atlas_" + name, args, session_id=session, user_message="Use only the provided data")
        result = json.loads(result) if isinstance(result, str) else result
        assert result.get("success"), (name, str(result)[:500])
        return result

    catalogue = json.loads((root / "hermes_atlas/catalog.json").read_text(encoding="utf8"))
    assert len(catalogue) == 80
    assert call("resources")
    assert call("components", format="index")["count"] == len(catalogue)
    hints = invoke_hook("pre_llm_call", session_id=session, user_message="Monte uma tabela dinâmica com os dados fornecidos", platform="desktop")
    assert any("pivot" in str(hint) for hint in hints), hints
    rpc = plugin_rpc_handler("plugin." + plugin + ".http")
    assert rpc, "Gateway did not register Atlas RPC"
    samples = [dict(item["example"], id="b" + str(i)) for i, item in enumerate(catalogue)]
    for start in range(0, len(samples), 20):
        blocks = samples[start:start+20]
        result = call("render", canvas={"title": "Atlas smoke", "blocks": blocks})
        cid = result["id"]
        read = rpc({"path": "/canvases/" + cid}, session_id=session)
        assert read["status"] == 200, str(read)[:300]
        canvas = read["body"]["canvas"]
        assert [b["type"] for b in canvas["blocks"]] == [b["type"] for b in blocks]
        validated = rpc({"method": "POST", "path": "/validate", "body": canvas}, session_id=session)
        assert validated["status"] == 200 and validated["body"]["canvas"]["id"] == cid
        first = blocks[0]["id"]
        canvas["state"] = {first: {"note": "from Desktop"}}
        draft = rpc({"method": "PUT", "path": f"/canvases/{cid}/draft",
                     "body": {"canvas": canvas, "base_revision": 1, "expected_token": "absent"}}, session_id=session)
        assert draft["status"] == 200, str(draft)[:300]
        assert first in call("get", id=cid, view="changes")["changed_blocks"]
        saved = call("update", id=cid, expected_revision=1, operations=[{"op": "set", "field": "title", "text": "Reviewed"}])
        assert saved["revision"] == 2
        check = rpc({"path": "/canvases/" + cid}, session_id=session)
        assert check["body"]["canvas"]["state"][first]["note"] == "from Desktop"
        assert call("get", id=cid, view="text")["text"]
        assert call("export", id=cid, format="html")
        assert rpc({"path": f"/canvases/{cid}/draft"}, session_id=session)["body"] is None
    call("list")
    try:
        from hermes_cli.desktop_plugin_halves import reconcile_desktop_halves
    except ImportError:
        desktop = "SDK only"
    else:
        folder = home / "desktop-plugins"
        reconcile_desktop_halves(home, folder)
        assert (folder / plugin / "plugin.js").read_bytes() == (root / "desktop/plugin.js").read_bytes()
        desktop = "bundle reconciled"
    print(f"PASS Hermes {version}, {len(tools)} registrations, {len(samples)} blocks, hook, RPC, draft, update, export, {desktop}")


if __name__ == "__main__":
    check()
