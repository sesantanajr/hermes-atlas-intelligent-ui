"""Optional browser test after npm run gallery. Requires Playwright with Chromium or Chrome."""
import json
import os
import sys
from pathlib import Path


def check():
    from playwright.sync_api import expect, sync_playwright

    root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(root))
    from hermes_atlas.schema.canvas import Canvas
    from hermes_atlas.storage.store import validated_payload

    errors = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.environ.get("ATLAS_BROWSER"), headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 960}, offline=True, locale="pt-BR", reduced_motion="reduce")
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((root / "work/atlas-gallery.html").as_uri())
        menu = page.locator("aside nav button")
        expect(menu).to_have_count(10)
        kinds = set()
        for index in range(menu.count()):
            menu.nth(index).click()
            with page.expect_download() as download:
                page.get_by_role("button", name="Baixar JSON").click()
            payload = download.value.path().read_bytes()
            assert len(payload) <= 256_000
            document = Canvas.model_validate(json.loads(payload))
            validated_payload(document)
            expect(page.locator(".atlas-block")).to_have_count(len(document.blocks))
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            if index:
                kinds.update(block.type for block in document.blocks)
        assert len(kinds) == 80
        search = page.get_by_role("searchbox", name="Buscar em todo o catálogo")
        search.fill("decisao")
        page.get_by_role("button", name="Matriz de decisão scorecard").click()
        expect(page.locator(".gal-found")).to_have_count(1)
        page.locator(".gal-found input[type=range]").first.press("ArrowLeft")
        page.get_by_role("button", name="Tema escuro").click()
        page.set_viewport_size({"width": 390, "height": 844})
        page.get_by_role("searchbox", name="Filtrar blocos do canvas").fill("scorecard")
        search.fill("pivot")
        search.press("Enter")
        expect(page.locator('[data-block-id="demo-pivot"].gal-found')).to_have_count(1)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        browser.close()
        print("PASS offline gallery, 80 blocks, 10 valid JSON downloads, desktop and mobile")


if __name__ == "__main__":
    check()
