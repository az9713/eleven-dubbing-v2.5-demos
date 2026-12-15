"""Check the four recordings and exercise the player in Chromium, offline or live."""

import hashlib
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def sha(data):
    return hashlib.sha256(data).hexdigest()


for row in json.loads(Path("verification.json").read_text()):
    assert row["project_model"] == row["target_model"] == "dubbing_v2.5"
    for which in ("source", "dub"):
        d = row[which]
        assert sha(Path(d["file"]).read_bytes()) == d["sha256"]
url = sys.argv[1] if len(sys.argv) > 1 else Path("docs/index.html").resolve().as_uri()
with sync_playwright() as p:
    browser = p.chromium.launch()
    page = browser.new_page(viewport={"width": 1280, "height": 900})
    errors = []
    page.on("pageerror", lambda err: errors.append(err))
    page.set_default_timeout(8000)
    response = page.goto(url, timeout=60000)
    if response:
        assert response.status == 200
    for idx in range(2):
        page.set_viewport_size({"width": 1280 if idx == 0 else 375, "height": 850})
        page.locator(".pick").nth(idx).click()
        assert page.evaluate(
            "document.documentElement.scrollWidth<=innerWidth && $('art').naturalWidth>0"
        )
        page.locator("#play").click()
        page.wait_for_function("playing && now()>.15")
        assert page.evaluate(
            "nodes.length===2 && nodes.every(n=>Math.abs(n.buffer.duration-dur())<0.004)"
        )
        page.keyboard.press("b")
        page.wait_for_function("side===1 && gains[1].gain.value>.90")
        assert page.evaluate("now()>.15")
        page.locator("#play").click()
        assert page.evaluate("!playing && position>0")
        for j in range(2):
            page.locator(".mode").nth(j).click()
            with page.expect_download() as downloading:
                page.locator("#download").click()
            f = downloading.value
            assert sha(f.path().read_bytes()) == sha(
                (Path("docs/audio") / f.suggested_filename).read_bytes()
            )
        page.locator(".line").nth(1).click()
        page.wait_for_function("playing && which(now())===1")
        page.locator("#repeat").click()
        page.wait_for_function("playing && loop===1 && nodes.every(n=>n.loop)")
        page.wait_for_timeout(5400)
        assert page.evaluate("which(now())===1")
        page.locator("#repeat").click()
        page.wait_for_function("playing && loop===-1")
        box = page.locator("#seek").bounding_box()
        page.mouse.click(box["x"] + box["width"] * 0.6, box["y"] + 12)
        page.wait_for_function("playing && now()/dur()>.55 && now()/dur()<.7")
        page.locator("#both").click()
        page.wait_for_function("playing && chain && side===0")
        page.evaluate("run(dur()-.2)")
        page.wait_for_function("playing && chain && side===1 && now()<2")
        page.evaluate("run(dur()-.2)")
        page.wait_for_function("!playing && !chain && position===0")
        assert page.locator("#error").text_content() == ""
        print("Passed", page.locator("h1").text_content(), flush=True)
    assert not errors, errors
    browser.close()
