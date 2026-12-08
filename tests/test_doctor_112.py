"""1.1.2 doctor checks: what this Hermes offers for canvases, and where the atlas_ui toolset is missing."""
from hermes_atlas import doctor


def test_reach_says_what_an_older_hermes_lacks():
    status, name, detail = doctor.check_reach()  # no Hermes in the test environment
    assert (status, name) == (doctor.WARN, "hermes reach")
    assert "plugin RPC" in detail and "turn client" in detail


def test_toolset_lists_platforms_without_atlas(monkeypatch):
    monkeypatch.setattr(doctor, "_config_view", lambda: {"platform_toolsets": {
        "cli": ["web", "atlas_ui"], "whatsapp": ["web"], "telegram": ["atlas_ui"], "cron": ["web"]}})
    status, name, detail = doctor.check_toolset()
    assert status == doctor.WARN and "platform_toolsets.cron, platform_toolsets.whatsapp" in detail
    monkeypatch.setattr(doctor, "_config_view", lambda: {"platform_toolsets": {"cli": ["atlas_ui"]}})
    assert doctor.check_toolset()[0] == doctor.OK
    monkeypatch.setattr(doctor, "_config_view", lambda: {"agent": {"disabled_toolsets": ["atlas_ui"]}})
    assert "disabled_toolsets" in doctor.check_toolset()[2]
    monkeypatch.setattr(doctor, "_config_view", lambda: {})
    assert doctor.check_toolset() == (doctor.OK, "toolset", "default toolsets")


def test_the_new_checks_run_with_the_others():
    names = [name for _, name, _ in doctor.run()]
    assert {"hermes reach", "toolset", "install record", "desktop extension"} <= set(names)


def test_desktop_extension_warns_when_missing_or_stale(isolated_hermes_home):
    # No desktop-plugins directory yet (CLI-only install): OK.
    assert doctor.check_desktop_extension()[0] == doctor.OK

    desktop_dir = isolated_hermes_home / "desktop-plugins"
    desktop_dir.mkdir(parents=True)
    status, _, detail = doctor.check_desktop_extension()
    assert status == doctor.WARN and "Rescan" in detail

    target = desktop_dir / doctor.PLUGIN_NAME
    target.mkdir(parents=True)
    (target / "plugin.js").write_text("// stale bundle\n", encoding="utf-8")
    status, _, detail = doctor.check_desktop_extension()
    assert status == doctor.WARN and "out of date" in detail

    (target / "plugin.js").write_bytes((doctor.ROOT / "desktop" / "plugin.js").read_bytes())
    assert doctor.check_desktop_extension()[0] == doctor.OK


def test_install_record_warns_when_metadata_drifts_behind_head(isolated_hermes_home, monkeypatch):
    plugin_root = isolated_hermes_home / "plugins" / doctor.PLUGIN_NAME
    (plugin_root / ".git" / "refs" / "heads").mkdir(parents=True)
    head_sha = "b" * 40
    stale_sha = "a" * 40
    (plugin_root / ".git" / "HEAD").write_text("ref: refs/heads/main\n", encoding="utf-8")
    (plugin_root / ".git" / "refs" / "heads" / "main").write_text(head_sha + "\n", encoding="utf-8")
    monkeypatch.setattr(doctor, "ROOT", plugin_root)

    meta = isolated_hermes_home / "plugins" / ".install-metadata.json"
    meta.write_text('{"atlas-intelligent-ui": {"revision": "' + stale_sha + '"}}', encoding="utf-8")
    status, _, detail = doctor.check_install_record()
    assert status == doctor.WARN and "hermes plugins update" in detail

    meta.write_text('{"atlas-intelligent-ui": {"revision": "' + head_sha + '"}}', encoding="utf-8")
    assert doctor.check_install_record()[0] == doctor.OK
