import asyncio, json, sys
from playwright.async_api import async_playwright
from PIL import Image, ImageDraw, ImageFont
W, H = 1540, 2940   # ditimpa per desain sesuai ukuran lahan
import json as _j
SUB = {k: 'Lahan 5 × 20 m (muka 5 m ke selatan) · full furnished · tampak atas tanpa atap · gang 1 m di kiri (barat) · utara ke atas' for k in ('l60', 'l45', 'l36', 'l27', 'l20')}
SUB.update({k: 'Lahan 7,5 × 9,2 m (muka 7,5 m) · full furnished · tampak atas tanpa atap · kiri-kanan tembok tetangga · muka di bawah' for k in ('n40', 'n45', 'n20')})
def dims(d):
    LW, LD = _j.load(open(f'/home/claude/dh/data/house_{d}.json'))['site'].get('lot', [7000, 14000])
    return 1540, round(1540 * (LD + 700) / (LW + 700) / 2) * 2, LW, LD
FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
async def render(d):
    W, H, _, _ = dims(d)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = await b.new_page(viewport={'width': W // 2, 'height': H // 2}, device_scale_factor=2)
        await pg.goto(f'http://localhost:8765/3d.html?d={d}')
        for i in range(60):
            await pg.wait_for_timeout(3000)
            if await pg.evaluate("typeof window.__plan") == 'function': break
        await pg.evaluate(f"window.__plan({W},{H})"); await pg.wait_for_timeout(3000)
        await pg.screenshot(path=f'/tmp/plan_{d}.png'); await b.close()
def label(d):
    W, H, LW, LD = dims(d)
    D = json.load(open(f'/home/claude/dh/data/house_{d}.json'))
    im = Image.open(f'/tmp/plan_{d}.png').convert('RGB').resize((W, H))
    dr = ImageDraw.Draw(im, 'RGBA')
    px = lambda x, y: ((x / 1000 + .35) / (LW / 1000 + .7) * W, (LD / 1000 + .35 - y / 1000) / (LD / 1000 + .7) * H)
    fb, fr = ImageFont.truetype(FB, 30), ImageFont.truetype(FR, 24)
    lab = D['site'].get('lab', {})
    for r in D['rooms']:
        x, y = lab.get(r['id'], (r['x'], r['y']))
        if r['id'] == 'halaman': x, y = (r['b'][0] + r['b'][2]) / 2 + 700, 1000
        if r['id'] == 'carport': x, y = (r['b'][0] + r['b'][2]) / 2, 5150
        if r['id'] == 'servis': y = (r['b'][1] + r['b'][3]) / 2 + 600
        X, Y = px(x, y); t1 = r['name'].replace('R. KELUARGA + MAKAN', 'R. KELUARGA'); t2 = f"{r['area']:.2f} m²".replace('.', ',')
        w = max(dr.textlength(t1, font=fb), dr.textlength(t2, font=fr)) + 24
        dr.rounded_rectangle((X - w / 2, Y - 38, X + w / 2, Y + 38), 12, fill=(29, 29, 27, 205))
        dr.text((X, Y - 14), t1, font=fb, fill='white', anchor='mm'); dr.text((X, Y + 18), t2, font=fr, fill=(232, 195, 158), anchor='mm')
    bar = Image.new('RGB', (W, 120), (250, 248, 244)); bd = ImageDraw.Draw(bar)
    bd.text((30, 36), f"DENAH BERWARNA · {D['name']}", font=ImageFont.truetype(FB, 36), fill=(23, 23, 23), anchor='lm')
    bd.text((30, 84), SUB.get(d, 'Lahan 11 × 10 m (muka 10 m) · full furnished · tampak atas tanpa atap · sisi gang/jalan di bawah (barat) · utara ke kiri'), font=ImageFont.truetype(FR, 24), fill=(95, 91, 85), anchor='lm')
    out = Image.new('RGB', (W, H + 120), 'white'); out.paste(bar, (0, 0)); out.paste(im, (0, 120))
    out.save(f'/home/claude/dh/img/A-01_Denah_Berwarna_{d}.jpg', quality=86)
async def main():
    for d in sys.argv[1:]:
        await render(d); label(d); print('plan', d)
asyncio.run(main())
