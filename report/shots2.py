import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width":1280,"height":900}, device_scale_factor=2, color_scheme="light")
        await pg.goto("file:///home/claude/italy-macro-dashboard/docs/index.html"); await pg.wait_for_timeout(1500)
        await pg.locator("header").screenshot(path="pdfimg/header.png")
        secs = pg.locator("section")
        await secs.nth(0).screenshot(path="pdfimg/monitor.png")
        cards = pg.locator("article.card")
        for i in range(await cards.count()):
            await cards.nth(i).screenshot(path=f"pdfimg/card{i}.png")
        await secs.nth(2).screenshot(path="pdfimg/models_log.png")
        await b.close()
asyncio.run(main())
