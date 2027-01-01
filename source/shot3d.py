import asyncio, sys
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        for d in sys.argv[1:]:
            pg = await b.new_page(viewport={'width':1280,'height':800})
            errs=[]; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: errs.append('C:'+m.text) if m.type=='error' else None)
            await pg.goto(f'http://localhost:8765/3d.html?d={d}')
            ok=False
            for i in range(40):
                await pg.wait_for_timeout(3000)
                if await pg.evaluate("typeof window.__view")=='function': ok=True; break
            if not ok: print(d,'timeout',errs[:5]); continue
            await pg.evaluate("document.getElementById('start').classList.add('hide'); document.querySelectorAll('.tools,.top').forEach(e=>e.style.display='none'); window.__view('vAir', true, false)"); await pg.wait_for_timeout(2500)
            await pg.screenshot(path=f'/tmp/air_{d}.png')
            await pg.evaluate("window.__view('vFront', true, false)"); await pg.wait_for_timeout(2500)
            await pg.screenshot(path=f'/tmp/front_{d}.png')
            await pg.evaluate("window.__view('vTop', false, true)"); await pg.wait_for_timeout(2500)
            await pg.screenshot(path=f'/tmp/top_{d}.png')
            print(d, 'ok', errs[:5])
        await b.close()
asyncio.run(main())
