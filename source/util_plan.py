"""U-01 Rencana utilitas di atas denah berwarna: air hujan, air bekas, air kotor, aliran udara & cahaya siang."""
import json, sys
from PIL import Image, ImageDraw, ImageFont

FB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
C_RAIN, C_GREY, C_BLACK, C_AIR, C_SUN = (30, 120, 230), (20, 160, 120), (140, 80, 40), (90, 90, 100), (245, 180, 20)


def run(did):
    D = json.load(open(f'/home/claude/dh/data/house_{did}.json'))
    st = D['site']; LW, LD = st['lot']; BE = st['build_end']
    im = Image.open(f'/home/claude/dh/img/A-01_Denah_Berwarna_{did}.jpg').convert('RGB')
    W, H = im.size
    # pudarkan denah supaya garis utilitas terbaca
    im = Image.blend(im, Image.new('RGB', im.size, (255, 255, 255)), .45)
    dr = ImageDraw.Draw(im, 'RGBA')
    px = lambda x, y: ((x / 1000 + .35) / (LW / 1000 + .7) * W, (LD / 1000 + .35 - y / 1000) / (LD / 1000 + .7) * H)
    k = W / (LW / 1000 + .7) / 1000          # px per mm
    f, fb = ImageFont.truetype(FR, 22), ImageFont.truetype(FB, 24)

    def line(pts, col, w=7, dash=None):
        P = [px(*p) for p in pts]
        if not dash:
            dr.line(P, fill=col, width=w, joint='curve'); return
        for (x0, y0), (x1, y1) in zip(P, P[1:]):
            L = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5; n = max(1, int(L / dash))
            for i in range(0, n, 2):
                a, b = i / n, min(1, (i + 1) / n)
                dr.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], fill=col, width=w)

    def arrow(p0, p1, col, w=6, head=22):
        import math
        (x0, y0), (x1, y1) = px(*p0), px(*p1)
        dr.line([(x0, y0), (x1, y1)], fill=col, width=w)
        a = math.atan2(y1 - y0, x1 - x0)
        dr.polygon([(x1, y1), (x1 - head * math.cos(a - .45), y1 - head * math.sin(a - .45)), (x1 - head * math.cos(a + .45), y1 - head * math.sin(a + .45))], fill=col)

    def node(x, y, col, r=16, label=None, sq=False):
        X, Y = px(x, y)
        (dr.rectangle if sq else dr.ellipse)([X - r, Y - r, X + r, Y + r], fill=(255, 255, 255, 235), outline=col, width=5)
        if label:
            tw = dr.textlength(label, font=f)
            dr.rounded_rectangle([X + r + 6, Y - 15, X + r + 16 + tw, Y + 15], 6, fill=(255, 255, 255, 230))
            dr.text((X + r + 11, Y - 13), label, font=f, fill=col)

    km = next(r for r in D['rooms'] if r['id'] == 'km')
    dp = next(r for r in D['rooms'] if r['id'] == 'dapur')
    wct = next((r for r in D['rooms'] if r['id'] == 'wctamu'), None)
    tm = next((r for r in D['rooms'] if r['id'] == 'taman'), None)
    kol = st.get('kolam')
    XP = 4300 if LW < 6000 else 6300              # jalur pipa di bawah lantai lorong / sisi dapur
    # ---------- air hujan: talang di kedua dinding batas → pipa tegak → bak kontrol → sumur resapan ----------
    for x in (230, LW - 230):
        line([(x, 1300), (x, BE + 250)], C_RAIN, 6, dash=26)
    for (x, y) in [(230, 1400), (LW - 230, 1400), (230, BE + 200), (LW - 230, BE + 200)]:
        node(x, y, C_RAIN, 11)
    bk_f, bk_r = (1000, 1150), (2600, BE + 650)
    line([(230, 1400), bk_f, (LW - 230, 1400)], C_RAIN, 6)
    line([(230, BE + 200), (230, BE + 650), bk_r, (LW - 230, BE + 650), (LW - 230, BE + 200)], C_RAIN, 6)
    node(*bk_f, C_RAIN, 15, 'BK', sq=True); node(*bk_r, C_RAIN, 15, None, sq=True)
    sr1, sr2 = (3900, 500), (3300, LD - 500)
    line([bk_f, (3900, 1150), sr1], C_RAIN, 6); node(*sr1, C_RAIN, 26, 'sumur resapan 1')
    line([bk_r, (3300, BE + 650), sr2], C_RAIN, 6); node(*sr2, C_RAIN, 26, 'sumur resapan 2')
    if kol and tm:
        b = tm['b']; line([(b[0] + 300, b[1] + 250), (b[0] + 300, b[3] - 100)], C_RAIN, 5, dash=20)
        X, Y = px(b[0] + 350, (b[1] + b[3]) / 2); dr.text((X + 8, Y - 30), 'talang atap kaca', font=f, fill=C_RAIN)
        dr.text((X + 8, Y - 4), '+ overflow kolam', font=f, fill=C_RAIN)
    line([(300, 180), (LW - 300, 180)], C_RAIN, 9)               # saluran depan → saluran gang
    X, Y = px(300, 180); dr.text((X, Y + 8), 'saluran U-ditch + grill → saluran gang', font=f, fill=C_RAIN)
    # ---------- air bekas: KM, sink dapur (via grease trap), mesin cuci → bak kontrol → saluran depan ----------
    sink = next(fu for fu in D['furn'] if fu['k'] == 'counter')
    gt = (sink['x'] + 300, sink['y'] + sink['d'] + 250)
    wash = next((fu for fu in D['furn'] if fu['k'] == 'washer'), None)
    fd_km = ((km['b'][0] + km['b'][2]) / 2, km['b'][1] + 450)
    line([gt, (XP, gt[1]), (XP, 1700), (2400, 1700), (2400, 180)], C_GREY, 6)
    line([fd_km, (XP, fd_km[1])], C_GREY, 5)
    if wash: line([(wash['x'] + 300, wash['y'] + 600), (wash['x'] + 300, gt[1]), gt], C_GREY, 5)
    node(*gt, C_GREY, 14, 'grease trap', sq=True); node(*fd_km, C_GREY, 10, 'FD')
    # ---------- air kotor: kloset → septic biotech (depan, bisa disedot dari gang) ----------
    wc = [fu for fu in D['furn'] if fu['k'] == 'toilet']
    sep = st.get('septic', [2700, 700])
    XB = XP + 250
    for w_ in wc:
        line([(w_['x'] + 190, w_['y'] + 300), (XB, w_['y'] + 300)], C_BLACK, 5)
    ymax = max(w_['y'] for w_ in wc) + 300
    line([(XB, ymax), (XB, 1000), (sep[0] + 400, 1000), (sep[0] + 400, sep[1])], C_BLACK, 6, dash=22)
    node(sep[0] + 400, sep[1], C_BLACK, 26, 'septic biotech')
    # ---------- aliran udara & cahaya ----------
    if LW < 6000:   # 5 × 20: angin dari depan + jendela gang di barat
        for y in (3200, 4100):
            arrow((-300, y), (1200, y), C_AIR)
        arrow((2400, -250), (2400, 1300), C_AIR)
        for r in D['rooms']:
            if r['id'].startswith('kt'):
                arrow((-300, (r['b'][1] + r['b'][3]) / 2), (900, (r['b'][1] + r['b'][3]) / 2), C_AIR, 5, 18)
    else:           # 11 × 10: angin dari gang di depan (barat) menembus ke belakang
        for x in (1200, 3600, 5600):
            arrow((x, -300), (x, 3300), C_AIR)
    if kol and tm:
        b = tm['b']; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        X, Y = px(cx + 1100, cy); dr.ellipse([X - 26, Y - 26, X + 26, Y + 26], fill=C_SUN)
        for sgn in (-1, 1):
            arrow((cx, cy + sgn * 500), (cx, cy + sgn * 1500), C_SUN, 5, 20)
        X, Y = px(b[0] + 120, b[3] - 80); dr.rounded_rectangle([X - 4, Y - 4, X + 420, Y + 56], 8, fill=(255, 250, 230, 235))
        dr.text((X + 4, Y), 'atap kaca: cahaya siang ke 2 kamar', font=f, fill=(180, 120, 0))
        dr.text((X + 4, Y + 26), 'udara panas naik keluar lewat louvre', font=f, fill=C_AIR)
    arrow((2600, BE - 900), (2600, BE + 700), C_AIR, 6)
    X, Y = px(2700, BE - 300); dr.text((X, Y), 'asap dapur → keluar', font=f, fill=C_AIR)
    # ---------- judul & legenda ----------
    dr.rectangle([0, 0, W, 118], fill=(252, 250, 246))
    dr.text((30, 18), f"U-01 RENCANA UTILITAS · {D['name']}", font=ImageFont.truetype(FB, 38), fill=(30, 30, 30))
    dr.text((30, 70), 'air hujan · air bekas · air kotor · aliran udara · cahaya siang', font=f, fill=(90, 90, 90))
    items = [(C_RAIN, 'air hujan: talang → bak kontrol (BK) → sumur resapan / saluran gang'),
             (C_GREY, 'air bekas: KM, cuci piring (grease trap), mesin cuci → saluran depan'),
             (C_BLACK, 'air kotor: kloset → septic biotech di depan (bisa disedot dari gang)'),
             (C_AIR, 'aliran udara: masuk dari depan & jendela gang, keluar di atap kaca & dapur'),
             (C_SUN, 'cahaya siang dari atap kaca kolam')]
    dk = (D.get('garden') or {}).get('deck')
    if dk:   # arah kiblat di dek sholat
        import math
        a = math.radians(dk.get('kiblat', 295)); cx, cy = (dk['x0'] + dk['x1']) / 2, (dk['y0'] + dk['y1']) / 2
        arrow((cx - 450 * math.sin(a), cy - 450 * math.cos(a)), (cx + 750 * math.sin(a), cy + 750 * math.cos(a)), (0, 120, 70), 7, 26)
        X, Y = px(cx - 200, cy - 350); dr.text((X, Y), 'kiblat ± 295°', font=fb, fill=(0, 110, 60))
    LH = 40 + 38 * len(items)
    out = Image.new('RGB', (W, H + LH), (255, 255, 255)); out.paste(im, (0, 0)); d2 = ImageDraw.Draw(out)
    for i, (c, t) in enumerate(items):
        yy = H + 20 + i * 38
        d2.line([(40, yy + 12), (110, yy + 12)], fill=c, width=8)
        d2.text((125, yy), t, font=f, fill=(40, 40, 40))
    im = out
    im.save(f'/home/claude/dh/img/U-01_Utilitas_{did}.jpg', quality=88)
    print('util', did)


if __name__ == '__main__':
    for d in sys.argv[1:]:
        run(d)
