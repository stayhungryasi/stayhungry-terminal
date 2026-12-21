#!/usr/bin/env python3
"""Open the AI-models pages in a browser from the local repo and fail on script errors, empty parts, wrong date or sideways scroll.
usage: python3 -B view_check.py [screenshot dir]   (needs playwright and Chrome/Chromium)"""
import asyncio, functools, http.server, json, os, shutil, sys, threading
from playwright.async_api import async_playwright
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../.."))
SHOTS = sys.argv[1] if len(sys.argv) > 1 else None
SIZES = [(1440, 900), (1280, 760), (390, 860)]
TABS = ["summary", "all", "effort", "heat", "cross", "gen", "kit", "src"]


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a): pass


async def one(browser, sem, base, live, lang, size, kind, bad):
    async with sem:
        ctx = await browser.new_context(viewport={"width": size[0], "height": size[1]}, locale=lang)
        await ctx.add_init_script(f'try{{localStorage.setItem("sha-lang",JSON.stringify("{lang}"))}}catch(e){{}}')
        pg = await ctx.new_page(); tag = f"{kind} {lang} {size[0]}"
        pg.on("pageerror", lambda e: bad.append(f"{tag}: script error {e}"))
        url = f"{base}/{lang}/#models" if kind == "hub" else f"{base}/p/ai-models/" + ("?ko" if lang == "ko" else lang + "/")
        await pg.goto(url, wait_until="load"); await pg.wait_for_timeout(1500)
        text = await pg.inner_text("#models" if kind == "hub" else "body")
        if live["asof"] not in text: bad.append(f"{tag}: date {live['asof']} not shown")
        if live["leader"]["model"].replace("Claude ", "") not in text: bad.append(f"{tag}: leader not shown")
        if kind == "hub" and (live["ruler"].split()[-1] not in text or "{v}" in text): bad.append(f"{tag}: index version not shown")
        for tab in (TABS if kind == "page" else [None]):
            if tab:
                await pg.click(f'.tab[data-tab="{tab}"]'); await pg.wait_for_timeout(150)
                t = await pg.inner_text(f"#p-{tab}")
                if len(t) < 200 or "undefined" in t or "NaN" in t or "Infinity" in t: bad.append(f"{tag}: tab {tab} is broken")
            if await pg.evaluate("document.documentElement.scrollWidth > innerWidth + 1"): bad.append(f"{tag} {tab or ''}: sideways scroll")
            if SHOTS and tab in (None, "summary", "gen"): await pg.screenshot(path=f"{SHOTS}/{kind}-{lang}-{size[0]}-{tab or 'models'}.png", full_page=bool(tab))
        await ctx.close()


async def main():
    if SHOTS: os.makedirs(SHOTS, exist_ok=True)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=ROOT))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    live, bad = json.load(open(f"{ROOT}/live/models.json", encoding="utf-8")), []
    async with async_playwright() as p:
        exe = next((x for x in map(shutil.which, ("google-chrome", "chromium", "chromium-browser")) if x), None)
        b = await p.chromium.launch(executable_path=exe)
        sem = asyncio.Semaphore(4)
        await asyncio.gather(*(one(b, sem, f"http://127.0.0.1:{srv.server_port}", live, l, z, k, bad) for l in ("ko", "en", "es", "ja") for z in SIZES for k in ("hub", "page")))
        await b.close()
    srv.shutdown()
    print("\n".join(bad) if bad else "all 24 views fine")
    sys.exit(1 if bad else 0)


asyncio.run(main())
