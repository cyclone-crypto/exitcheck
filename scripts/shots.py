from playwright.sync_api import sync_playwright
import time
with sync_playwright() as p:
    b=p.chromium.launch(executable_path="/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome",args=["--no-sandbox"])
    pg=b.new_page(viewport={"width":1280,"height":800})
    pg.goto("http://localhost:8091/"); pg.wait_for_timeout(1200)
    pg.screenshot(path="docs/screenshots/1-home.png")
    pg.click("text=BONK"); pg.wait_for_selector("#result",state="visible",timeout=30000); pg.wait_for_timeout(800)
    print("BONK:",pg.inner_text("#vtitle"))
    pg.screenshot(path="docs/screenshots/2-bonk-green.png")
    pg.evaluate("window.scrollTo(0,0)")
    pg.click("text=brand-new"); pg.wait_for_timeout(6000)
    print("NEW:",pg.inner_text("#vtitle"))
    pg.screenshot(path="docs/screenshots/3-new-token-red.png")
    pg2=b.new_page(viewport={"width":390,"height":844})
    pg2.goto("http://localhost:8091/"); pg2.wait_for_timeout(1000)
    pg2.screenshot(path="docs/screenshots/4-mobile.png")
    b.close()
