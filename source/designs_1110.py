"""Desain DreamHouse di lahan 10 × 11 m (110 m²), Joglo, Kembangan, Jakarta Barat.
Satuan mm. x = lebar lahan (0 = sisi utara, 10000 = sisi selatan), y = kedalaman dari gang di barat (0) ke timur (11000).
Muka rumah menghadap barat (gang). Semua tipe: taman dalam + carport di depan kanan.
"""
from shapely.geometry import box
from shapely.ops import unary_union
import geom as G

T = 150
LW, LD = 10000, 11000


def W(id, a, b, kind="house", openings=None, h=None):
    return dict(id=id, a=a, b=b, kind=kind, t=T, openings=openings or [], h=h)


def lot_walls(left_end, right_end, gate):
    """Dinding batas kiri/kanan (party) + pagar. gate = (s, e) pintu pagar geser."""
    XE = LW - 75
    return [
        W("W-pagar-samping-kiri-depan", (75, 75), (75, 1500), "fence_side", h=1800),
        W("W-kiri", (75, 1500), (75, left_end), "party"),
        W("W-pagar-samping-kiri-blk", (75, left_end), (75, LD - 75), "fence_side", h=2200),
        W("W-pagar-samping-kanan-depan", (XE, 75), (XE, 1500), "fence_side", h=1800),
        W("W-kanan", (XE, 1500), (XE, right_end), "party"),
        W("W-pagar-samping-kanan-blk", (XE, right_end), (XE, LD - 75), "fence_side", h=2200),
        W("PAGAR-DEPAN", (150, 75), (LW - 150, 75), "fence_front", [dict(type="gate", s=gate[0], e=gate[1])], h=1800),
        W("PAGAR-BELAKANG", (150, LD - 75), (LW - 150, LD - 75), "fence_rear", h=2200),
    ]


def win(s, e, sill=900, head=2400, tag="J"):
    return dict(type="window", s=s, e=e, sill=sill, head=head, tag=tag)


def hwin(s, e, tag="JA"):
    return dict(type="highwin", s=s, e=e, sill=1900, head=2600, tag=tag)


def door(s, e, swing, hinge="s", leaves=1, head=2400, tag="P"):
    return dict(type="door", s=s, e=e, leaves=leaves, swing=swing, hinge=hinge, head=head, tag=tag)


def slide(s, e, open_half=None):
    o = dict(type="slide", s=s, e=e, sill=0, head=2400, tag="PG")
    if open_half: o["open"] = open_half
    return o


def R(id, name, zone, poly, lvl, akses):
    return dict(id=id, name=name, zone=zone, poly=poly, lvl=lvl, akses=akses)


def F(k, x, y, w, d, h, face=None, label=None, **kw):
    f = dict(k=k, x=x, y=y, w=w, d=d, h=h, mat="", **kw)
    if face: f["face"] = face
    if label: f["label"] = label
    return f


def gable(y0, y1, x0=150, x1=LW - 150, eave=3450):
    return dict(x0=x0, x1=x1, y0=y0, y1=y1, ridge=(y0 + y1) / 2, eave_z=eave)


def common_site(**kw):
    s = dict(lot=[LW, LD], lamps=[2400, 5000], ftree=[600, 800], motors=[], septic=[2300, 350])
    s.update(kw)
    return s


# ============================ T60 ============================
t60 = dict(
    id="t60", name="Tipe 60 · desain penuh", area=60, kt="2 KT + foyer keluarga, WC tamu, carport",
    desc="Tamu & keluarga terpisah lewat dua pintu; taman dalam di tengah; carport mobil di depan.",
    walls=lot_walls(9700, 9700, (7400, 9750)) + [
        W("W-depan", (150, 2500), (7300, 2500), "house", [win(400, 1600, tag="J1"), door(1900, 2900, +1, tag="P1"),
                                                          door(3650, 4450, +1, hinge="e", tag="P2"), win(5200, 6800, tag="J2")]),
        W("W-ktanak-carport", (7300, 2500), (7300, 5700), "house", [win(3300, 4900, tag="J3")]),
        W("W-ktu-depan", (7300, 5700), (9850, 5700), "house", [win(9250, 9750, 1500, 2300, "J4")]),
        W("W-tamu-foyer", (3400, 2500), (3400, 5700), "house", [door(3000, 3800, +1, tag="P3")]),
        W("W-wc-1", (2000, 4400), (2000, 5700), "house", [door(4550, 5250, -1, hinge="e", head=2100, tag="P5")]),
        W("W-wc-2", (2000, 4400), (3400, 4400)),
        W("W-foyer-ktanak", (4700, 2500), (4700, 5700), "house", [door(4800, 5600, +1, hinge="e", tag="P4")]),
        W("W-tamu-taman", (150, 5700), (3400, 5700), "house", [hwin(500, 1800)]),
        W("W-ktanak-rk", (4700, 5700), (7300, 5700)),
        W("W-taman-rk", (3400, 5700), (3400, 8400), "house", [slide(5850, 8250)]),
        W("W-taman-km", (150, 8400), (3400, 8400), "house", [hwin(600, 2800)]),
        W("W-km-dapur", (3400, 8400), (3400, 9700), "house", [door(8600, 9300, +1, head=2100, tag="P5")]),
        W("W-rk-ktu", (7300, 5700), (7300, 9700), "house", [door(5900, 6700, +1, tag="P4")]),
        W("W-belakang", (150, 9700), (9850, 9700), "house", [win(1100, 1900, 1600, 2200, "J5"), door(3600, 4400, +1, tag="P6"),
                                                             win(5600, 6900, 1050, 2200, "J6"), win(7600, 8700, tag="J7")]),
    ],
    rooms=[
        R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, 7300, 1500), -300, "Publik – dari gang, jalur ke teras"),
        R("carport", "CARPORT", "luar", box(7300, 150, 9850, 5700), -250, "Publik – mobil/motor, pintu pagar geser"),
        R("teras", "TERAS", "publik", box(150, 1500, 7300, 2500), -150, "Publik – pintu tamu P1 & pintu keluarga P2"),
        R("tamu", "R. TAMU", "publik", box(75, 2500, 3400, 5700).difference(box(2000, 4400, 3400, 5700)), 0, "Tamu – dari teras P1"),
        R("wctamu", "WC TAMU", "publik", box(2000, 4400, 3400, 5700), -30, "Tamu – dari ruang tamu"),
        R("foyer", "FOYER KELUARGA", "semi", box(3400, 2500, 4700, 5700), 0, "Keluarga – dari teras P2; P3 terkunci ke ruang tamu"),
        R("kt2", "KT. ANAK", "privat", box(4700, 2500, 7300, 5700), 0, "Privat – dari foyer"),
        R("taman", "TAMAN DALAM", "taman", box(75, 5700, 3400, 8400), -200, "Keluarga – pintu geser dari R. keluarga"),
        R("rk", "R. KELUARGA + MAKAN", "semi", box(3400, 5700, 7300, 8400), 0, "Keluarga – pusat rumah, terbuka ke dapur"),
        R("km", "KM / CUCI", "servis", box(75, 8400, 3400, 9700), -30, "Keluarga – dari dapur"),
        R("dapur", "DAPUR", "servis", box(3400, 8400, 7300, 9700), 0, "Keluarga – terbuka ke R. keluarga; pintu belakang"),
        R("kt1", "KT. UTAMA", "privat", box(7300, 5700, LW - 75, 9700), 0, "Privat – dari R. keluarga"),
        R("servis", "HALAMAN SERVIS", "servis", box(150, 9700, LW - 150, LD - 150), -300, "Keluarga – jemur, tandon, resapan"),
    ],
    furn=[
        F("sofa", 230, 3000, 800, 1900, 800, "e", "sofa"),
        F("table", 1380, 3100, 500, 700, 420),
        F("toilet", 2880, 5025, 380, 600, 400, "s"),
        F("sink", 2150, 5275, 450, 350, 850, "s"),
        F("cabinet", 3490, 3950, 300, 1400, 1000, "e", "rak sepatu"),
        F("bed", 6150, 2650, 1000, 2000, 450, "s", "1000x2000"),
        F("wardrobe", 4800, 2650, 550, 1200, 2100, "e"),
        F("desk", 4800, 3950, 500, 800, 750, "e", "meja belajar"),
        F("cabinet", 4800, 5800, 800, 350, 900, "n", "rak buku"),
        F("sofa", 6400, 6900, 800, 1400, 800, "w", "sofa"),
        F("table", 5550, 7150, 450, 800, 420),
        F("table", 4050, 6700, 1000, 700, 750, None, "meja makan"),
        F("stool", 4150, 6260, 380, 380, 650), F("stool", 4650, 6260, 380, 380, 650),
        F("stool", 4150, 7450, 380, 380, 650), F("stool", 4650, 7450, 380, 380, 650),
        F("fridge", 4600, 8975, 650, 650, 1700, "s", "kulkas"),
        F("counter", 5350, 9025, 1850, 600, 850, "s", "meja dapur"),
        F("bed", 7850, 6900, 2000, 1600, 450, "w", "1600x2000", rot=True),
        F("nightstand", 9400, 6450, 450, 400, 500, "w"),
        F("nightstand", 9400, 8550, 450, 400, 500, "w"),
        F("wardrobe", 8250, 5800, 900, 600, 2100, "n"),
        F("toilet", 2400, 9025, 380, 600, 400, "s"),
        F("sink", 1800, 9275, 450, 350, 850, "s"),
        F("shower", 230, 8480, 800, 1100, 20, None, "shower"),
        F("washer", 1100, 9025, 600, 600, 850, "s", "mesin cuci"),
        F("tank", 8850, 9800, 900, 900, 1100, None, "tandon 550 L"),
        F("car", 7950, 450, 1750, 4400, 1500, "s", "mobil"),
    ],
    garden=dict(tree=(900, 6400, 700), pond=[(1500, 7200), (2800, 7200), (2800, 8150), (1500, 8150)],
                stones=[(3000, 6300), (2500, 6550), (1900, 6800)], shrubs=[(300, 7900, 180), (300, 7400, 160)],
                gravel=[150, 7500, 1350, 8325], sr=(1000, 7800)),
    site=common_site(
        floors=[[75, 2500, 7300, 5700], [3400, 5700, LW - 75, 9700], [75, 8400, 3400, 9700]],
        taman=[75, 5700, 3400, 8400], build_end=9700, rear=dict(y0=9775, kind="servis", label="halaman servis"),
        yards=[[150, 9775, LW - 150, LD - 150, "concrete"]], carport=[7300, 150, LW - 150, 5700], teras=[150, 7300],
        gables=[gable(1200, 6000), gable(8200, 10000)],
        flats=[dict(x0=3400, x1=LW - 150, y0=5700, y1=8400, z=3650, sky=[4300, 6300, 6300, 7900])],
        ceilings=[[75, 2500, 7300, 5700], [75, 8400, LW - 75, 9700]],
        accent=[3400, 4700], kisi=[5300, 6700], lamps=[2400, 4050, 5900],
        pots=[[1700, 2200, 160, 850], [3250, 2200, 150, 800], [6100, 5960, 140, 1000]],
        rugs=[[5400, 6950, 6300, 8200], [1150, 2900, 2150, 4000]],
        tour=[['Gang', 8600, -3600, 0, 0], ['Teras', 6900, 1950, 90, 0.05], ['R. Tamu', 3000, 5200, 135, -0.2], ['Foyer', 4050, 3200, 0, -0.05],
              ['R. Keluarga', 5100, 8100, 160, -0.15], ['Taman dalam', 3000, 6500, 90, -0.3], ['Dapur', 4300, 8300, -20, -0.2],
              ['KT. Utama', 7800, 6300, -60, -0.15], ['KT. Anak', 5400, 5200, -160, -0.2], ['KM', 3900, 8900, 90, -0.25], ['Carport', 7200, 1000, -30, -0.1],
              ['Halaman servis', 5500, 10300, -90, -0.1]],
        grid_x=[0, 2200, 3400, 4700, 7300, LW], grid_y=[0, 1500, 2500, 5700, 8400, 9700, LD],
        lab={'foyer': (4050, 4600), 'km': (1500, 8950)},
    ),
)

# ============================ T45 ============================
t45 = dict(
    id="t45", name="Tipe 45 · taman dalam", area=45, kt="2 KT, ruang tamu, R. keluarga + dapur, carport",
    desc="Lebih ringkas: tamu di ruang depan, taman dalam menerangi R. keluarga, carport di depan.",
    walls=lot_walls(9200, 9200, (7400, 9750)) + [
        W("W-depan", (150, 2500), (7300, 2500), "house", [win(400, 1500, tag="J1"), door(1800, 2800, +1, tag="P1"), win(4300, 6300, tag="J2")]),
        W("W-ktu-carport", (7300, 2500), (7300, 5700), "house", [win(3300, 4700, tag="J3")]),
        W("W-tamu-ktu", (3400, 2500), (3400, 5700)),
        W("W-tamu-taman", (150, 5700), (2600, 5700), "house", [hwin(450, 2200)]),
        W("W-tamu-rk", (2600, 5700), (3400, 5700), "house", [door(2650, 3350, +1, tag="P3")]),
        W("W-ktu-rk", (3400, 5700), (7300, 5700), "house", [door(6450, 7150, -1, hinge="e", tag="P4")]),
        W("W-kta-depan", (7300, 5700), (9850, 5700), "house", [win(8900, 9600, 1500, 2300, "J4")]),
        W("W-taman-rk", (2600, 5700), (2600, 9200), "house", [slide(5850, 7650)]),
        W("W-rk-km", (2600, 7800), (4200, 7800), "house", [door(2680, 3380, +1, head=2100, tag="P5")]),
        W("W-km-dapur", (4200, 7800), (4200, 9200)),
        W("W-rk-kta", (7300, 5700), (7300, 9200), "house", [door(5900, 6700, +1, tag="P4")]),
        W("W-belakang", (150, 9200), (9850, 9200), "house", [win(3000, 3800, 1600, 2200, "J5"), door(5050, 5850, +1, tag="P6"),
                                                             win(6100, 7000, 1050, 2200, "J6"), win(7900, 9300, tag="J7")]),
    ],
    rooms=[
        R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, 7300, 1500), -300, "Publik – dari gang"),
        R("carport", "CARPORT", "luar", box(7300, 150, 9850, 5700), -250, "Publik – mobil/motor"),
        R("teras", "TERAS", "publik", box(150, 1500, 7300, 2500), -150, "Publik – pintu utama P1"),
        R("tamu", "R. TAMU", "publik", box(75, 2500, 3400, 5700), 0, "Tamu – dari teras; P3 ke R. keluarga"),
        R("kt1", "KT. UTAMA", "privat", box(3400, 2500, 7300, 5700), 0, "Privat – dari R. keluarga"),
        R("taman", "TAMAN DALAM", "taman", box(75, 5700, 2600, 9200), -200, "Keluarga – pintu geser dari R. keluarga"),
        R("rk", "R. KELUARGA + MAKAN", "semi", box(2600, 5700, 7300, 7800), 0, "Keluarga – pusat rumah, terbuka ke dapur"),
        R("km", "KM/WC", "servis", box(2600, 7800, 4200, 9200), -30, "Keluarga – dari R. keluarga"),
        R("dapur", "DAPUR", "servis", box(4200, 7800, 7300, 9200), 0, "Keluarga – terbuka ke R. keluarga; pintu belakang"),
        R("kt2", "KT. ANAK", "privat", box(7300, 5700, LW - 75, 9200), 0, "Privat – dari R. keluarga"),
        R("servis", "HALAMAN BELAKANG", "servis", box(150, 9200, LW - 150, LD - 150), -300, "Keluarga – jemur, tandon"),
    ],
    furn=[
        F("sofa", 230, 3000, 800, 1900, 800, "e", "sofa"),
        F("table", 1400, 3800, 600, 1000, 420),
        F("wardrobe", 3500, 2650, 560, 1800, 2100, "e"),
        F("bed", 5200, 3200, 2000, 1600, 450, "w", "1600x2000", rot=True),
        F("nightstand", 6750, 2700, 450, 400, 500, "w"),
        F("cabinet", 3550, 5800, 1100, 350, 550, "n", "rak TV"),
        F("sofa", 3300, 6800, 1600, 780, 800, "s", "sofa"),
        F("table", 5400, 6500, 1100, 700, 750, None, "meja makan"),
        F("stool", 5500, 6060, 380, 380, 650), F("stool", 6050, 6060, 380, 380, 650),
        F("stool", 5500, 7250, 380, 380, 650), F("stool", 6050, 7250, 380, 380, 650),
        F("fridge", 4300, 8475, 650, 650, 1700, "s", "kulkas"),
        F("counter", 5950, 8525, 1250, 600, 850, "s", "meja dapur"),
        F("toilet", 3700, 8450, 380, 600, 400, "w"),
        F("sink", 2700, 8650, 310, 450, 850, "e"),
        F("bed", 8850, 7000, 1000, 2000, 450, "s", "1000x2000"),
        F("wardrobe", 7400, 7100, 560, 900, 2100, "e"),
        F("desk", 7400, 8150, 500, 800, 750, "e", "meja belajar"),
        F("washer", 6400, 9400, 600, 600, 850, "n", "mesin cuci"),
        F("tank", 8850, 9700, 900, 900, 1100, None, "tandon 550 L"),
        F("car", 7950, 450, 1750, 4400, 1500, "s", "mobil"),
    ],
    garden=dict(tree=(800, 6300, 650), pond=[(1300, 7700), (2300, 7700), (2300, 8600), (1300, 8600)],
                stones=[(2200, 6400), (1800, 6900), (1600, 7300)], shrubs=[(300, 8300, 170), (300, 8800, 160)],
                gravel=[150, 8650, 1150, 9125], sr=(700, 7700)),
    site=common_site(
        floors=[[75, 2500, 7300, 5700], [2600, 5700, LW - 75, 9200]],
        taman=[75, 5700, 2600, 9200], build_end=9200, rear=dict(y0=9275, kind="servis", label="halaman belakang"),
        yards=[[150, 9275, LW - 150, LD - 150, "concrete"]], carport=[7300, 150, LW - 150, 5700], teras=[150, 7300],
        gables=[gable(1200, 6000), gable(7500, 9500, x0=2600)],
        flats=[dict(x0=2600, x1=LW - 150, y0=5700, y1=7600, z=3650, sky=[3300, 6100, 5200, 7300])],
        ceilings=[[75, 2500, 7300, 5700], [2600, 7800, LW - 75, 9200]],
        accent=[1600, 3100], kisi=[4400, 6200], lamps=[2300, 5300],
        pots=[[1600, 2200, 160, 850], [3250, 2200, 150, 800]],
        rugs=[[3400, 6250, 4800, 6750]],
        tour=[['Gang', 8600, -3600, 0, 0], ['Teras', 6900, 1950, 90, 0.05], ['R. Tamu', 2900, 5100, 135, -0.2], ['R. Keluarga', 2900, 7500, -120, -0.15],
              ['Taman dalam', 2200, 6200, 160, -0.3], ['Dapur', 5500, 7900, 20, -0.2], ['KT. Utama', 4000, 5100, -140, -0.2],
              ['KT. Anak', 8000, 6200, -40, -0.2], ['KM', 3200, 7600, 0, -0.25], ['Carport', 7200, 1000, -30, -0.1], ['Halaman belakang', 5500, 9900, -90, -0.1]],
        grid_x=[0, 2600, 3400, 4200, 7300, LW], grid_y=[0, 1500, 2500, 5700, 7800, 9200, LD],
    ),
)

# ============================ T36 ============================
_t36_servis = box(150, 8775, LW - 150, LD - 150).union(box(6775, 5775, LW - 150, 8775))
t36 = dict(
    id="t36", name="Tipe 36 · rumah tumbuh", area=36, kt="1 KT + R. keluarga/tamu, dapur-makan, carport",
    desc="Inti rumah dulu: taman dalam tetap ada, lahan belakang & samping disiapkan untuk perluasan.",
    walls=lot_walls(8700, 5700, (6800, 9750)) + [
        W("W-depan", (150, 2500), (6700, 2500), "house", [win(400, 1600, tag="J1"), door(1900, 2800, +1, tag="P1"), win(4200, 5800, tag="J2")]),
        W("W-kt-carport", (6700, 2500), (6700, 5700), "house", [win(3400, 4800, tag="J3")]),
        W("W-rk-kt", (3400, 2500), (3400, 5700), "house", [door(4800, 5600, +1, hinge="e", tag="P4")]),
        W("W-rk-taman", (150, 5700), (2600, 5700), "house", [win(400, 2300, tag="J4")]),
        W("W-kt-dapur", (3400, 5700), (6700, 5700)),
        W("W-taman-dapur", (2600, 5700), (2600, 8700), "house", [slide(5850, 8550)]),
        W("W-dapur-km", (5200, 7300), (6700, 7300), "house", [door(5400, 6100, +1, head=2100, tag="P5")]),
        W("W-km", (5200, 7300), (5200, 8700)),
        W("W-timur", (6700, 5700), (6700, 8700), "house", [win(6100, 7000, 1050, 2200, "J6"), win(7700, 8400, 1600, 2200, "J5")]),
        W("W-belakang", (2600, 8700), (6700, 8700), "house", [win(2900, 3900, 1050, 2200, "J7"), door(4350, 5100, +1, tag="P6")]),
        W("W-taman-blk", (150, 8700), (2600, 8700), "fence_mid", h=2400),
    ],
    rooms=[
        R("servis", "LAHAN TUMBUH", "luar", _t36_servis, -300, "Cadangan KT 2 / taman belakang, jemur"),
        R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, 6700, 1500), -300, "Publik – dari gang"),
        R("carport", "CARPORT", "luar", box(6700, 150, 9850, 5700), -250, "Publik – mobil/motor"),
        R("teras", "TERAS", "publik", box(150, 1500, 6700, 2500), -150, "Publik – pintu utama P1"),
        R("rk", "R. KELUARGA / TAMU", "semi", box(75, 2500, 3400, 5700), 0, "Tamu & keluarga – dari teras"),
        R("kt1", "KT. UTAMA", "privat", box(3400, 2500, 6700, 5700), 0, "Privat – dari R. keluarga"),
        R("taman", "TAMAN DALAM", "taman", box(75, 5700, 2600, 8700), -200, "Keluarga – pintu geser dari dapur-makan"),
        R("dapur", "DAPUR + MAKAN", "servis", box(2600, 5700, 6700, 8700).difference(box(5200, 7300, 6700, 8700)), 0, "Keluarga – terbuka ke R. keluarga"),
        R("km", "KM/WC", "servis", box(5200, 7300, 6700, 8700), -30, "Keluarga – dari dapur"),
    ],
    furn=[
        F("sofa", 230, 3100, 800, 1900, 800, "e", "sofa"),
        F("table", 1450, 3600, 600, 1000, 420),
        F("cabinet", 2950, 3300, 350, 1200, 550, "w", "rak TV"),
        F("bed", 4600, 3300, 2000, 1600, 450, "w", "1600x2000", rot=True),
        F("wardrobe", 3500, 2650, 560, 1500, 2100, "e"),
        F("nightstand", 6150, 2850, 450, 400, 500, "w"),
        F("fridge", 3450, 5800, 650, 650, 1700, "n", "kulkas"),
        F("counter", 4150, 5800, 2450, 600, 850, "n", "meja dapur"),
        F("table", 3300, 7000, 1100, 700, 750, None, "meja makan"),
        F("stool", 3400, 7750, 380, 380, 650), F("stool", 3950, 7750, 380, 380, 650), F("stool", 2860, 7160, 380, 380, 650),
        F("toilet", 6200, 7900, 380, 600, 400, "w"),
        F("sink", 5290, 8150, 310, 450, 850, "e"),
        F("washer", 5400, 8900, 600, 600, 850, "n", "mesin cuci"),
        F("tank", 8850, 9700, 900, 900, 1100, None, "tandon 550 L"),
        F("car", 7400, 450, 1750, 4400, 1500, "s", "mobil"),
    ],
    garden=dict(tree=(800, 6300, 650), pond=[(1200, 7300), (2300, 7300), (2300, 8300), (1200, 8300)],
                stones=[(2200, 6300), (1700, 6700)], shrubs=[(300, 7800, 170), (300, 8300, 160)],
                gravel=[150, 8350, 1100, 8625], sr=(700, 7600)),
    site=common_site(
        floors=[[75, 2500, 6700, 5700], [2600, 5700, 6700, 8700]],
        taman=[75, 5700, 2600, 8700], build_end=8700, rear=dict(y0=8775, kind="tumbuh", label="lahan tumbuh"),
        yards=[[150, 8775, LW - 150, LD - 150, "grass"], [6775, 5775, LW - 150, 8775, "grass"], [150, 8775, 1350, 10500, "concrete"]],
        carport=[6700, 150, LW - 150, 5700], teras=[150, 6700],
        gables=[gable(1200, 6000)],
        flats=[dict(x0=2600, x1=6775, y0=5700, y1=8700, z=3650, sky=[3300, 6500, 4700, 7600])],
        ceilings=[[75, 2500, 6700, 5700]],
        accent=[1650, 3050], kisi=[4300, 5700], lamps=[2350, 5000],
        pots=[[1700, 2200, 160, 850], [3050, 2200, 150, 800]],
        rugs=[[1150, 3400, 2300, 4900]],
        tour=[['Gang', 8600, -3600, 0, 0], ['Teras', 6400, 1950, 90, 0.05], ['R. Keluarga', 3000, 5200, 125, -0.2], ['KT. Utama', 4500, 5100, -60, -0.2],
              ['Dapur + makan', 3200, 8200, -150, -0.2], ['Taman dalam', 2200, 6200, 160, -0.3], ['KM', 5700, 7000, 0, -0.25],
              ['Carport', 6900, 1000, -30, -0.1], ['Lahan tumbuh', 8000, 8000, 135, -0.1]],
        grid_x=[0, 2600, 3400, 5200, 6700, LW], grid_y=[0, 1500, 2500, 5700, 7300, 8700, LD],
        lab={'dapur': (3300, 6550)},
    ),
)

# ============================ T27 ============================
_t27_servis = box(150, 8775, LW - 150, LD - 150).union(box(6475, 5775, LW - 150, 8775)).union(box(2775, 7775, 6475, 8775))
t27 = dict(
    id="t27", name="Tipe 27 · inti mini", area=27, kt="1 KT + ruang serbaguna, KM, dapur, carport",
    desc="Hunian inti paling terjangkau; taman dalam tetap ada, sisa lahan untuk tumbuh.",
    walls=lot_walls(8700, 5700, (6500, 9750)) + [
        W("W-depan", (150, 2500), (6400, 2500), "house", [win(400, 1500, tag="J1"), door(1800, 2700, +1, tag="P1"), win(4400, 5900, tag="J2")]),
        W("W-kt-carport", (6400, 2500), (6400, 5700), "house", [win(3300, 4700, tag="J3")]),
        W("W-sb-kt", (3600, 2500), (3600, 5700), "house", [door(4800, 5600, +1, hinge="e", tag="P4")]),
        W("W-sb-taman", (150, 5700), (2700, 5700), "house", [slide(400, 2400)]),
        W("W-sb-dapur", (2700, 5700), (3600, 5700), "house", [door(2800, 3500, -1, tag="P3")]),
        W("W-kt-km", (3600, 5700), (6400, 5700)),
        W("W-taman-dapur", (2700, 5700), (2700, 7700), "house", [win(6000, 7200, tag="J4")]),
        W("W-dapur-km", (4900, 5700), (4900, 7700), "house", [door(6300, 7000, +1, head=2100, tag="P5")]),
        W("W-timur", (6400, 5700), (6400, 7700), "house", [win(6400, 7000, 1600, 2200, "J5")]),
        W("W-belakang", (2700, 7700), (6400, 7700), "house", [door(3300, 4100, +1, tag="P6")]),
        W("W-taman-blk", (150, 8700), (2700, 8700), "fence_mid", h=2400),
        W("W-taman-tim", (2700, 7775), (2700, 8700), "fence_mid", h=2400),
    ],
    rooms=[
        R("servis", "LAHAN TUMBUH", "luar", _t27_servis, -300, "Cadangan perluasan, jemur"),
        R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, 6400, 1500), -300, "Publik – dari gang"),
        R("carport", "CARPORT", "luar", box(6400, 150, 9850, 5700), -250, "Publik – mobil/motor"),
        R("teras", "TERAS", "publik", box(150, 1500, 6400, 2500), -150, "Publik – pintu utama P1"),
        R("rk", "R. SERBAGUNA", "semi", box(75, 2500, 3600, 5700), 0, "Tamu & keluarga – dari teras; pintu geser ke taman"),
        R("kt1", "KAMAR TIDUR", "privat", box(3600, 2500, 6400, 5700), 0, "Privat – dari ruang serbaguna"),
        R("taman", "TAMAN DALAM", "taman", box(75, 5700, 2700, 8700), -200, "Keluarga – dari ruang serbaguna"),
        R("dapur", "DAPUR", "servis", box(2700, 5700, 4900, 7700), 0, "Keluarga – dari ruang serbaguna; pintu belakang"),
        R("km", "KM/WC", "servis", box(4900, 5700, 6400, 7700), -30, "Keluarga – dari dapur"),
    ],
    furn=[
        F("sofa", 230, 3100, 800, 1900, 800, "e", "sofa"),
        F("table", 1450, 3550, 600, 1000, 420),
        F("cabinet", 3150, 3200, 350, 1200, 550, "w", "rak TV"),
        F("bed", 4700, 3300, 1600, 2000, 450, "s", "1600x2000"),
        F("wardrobe", 3700, 2650, 600, 560, 2100, "n"),
        F("counter", 2790, 6200, 600, 1200, 850, "e", "meja dapur"),
        F("fridge", 4225, 5800, 600, 450, 1700, "w", "kulkas"),
        F("toilet", 5900, 6950, 380, 600, 400, "w"),
        F("sink", 4990, 5850, 310, 450, 850, "e"),
        F("shower", 5700, 5800, 600, 800, 20, None, "shower"),
        F("washer", 4500, 7900, 600, 600, 850, "n", "mesin cuci"),
        F("tank", 8850, 9700, 900, 900, 1100, None, "tandon 550 L"),
        F("car", 7100, 450, 1750, 4400, 1500, "s", "mobil"),
    ],
    garden=dict(tree=(800, 7400, 700), pond=[(1500, 6100), (2500, 6100), (2500, 7000), (1500, 7000)],
                stones=[(1200, 6200), (900, 6700)], shrubs=[(300, 8300, 170), (2400, 8400, 190)],
                gravel=[150, 7950, 1300, 8625], sr=(2100, 8100)),
    site=common_site(
        floors=[[75, 2500, 6400, 5700], [2700, 5700, 6400, 7700]],
        taman=[75, 5700, 2700, 8700], build_end=7700, rear=dict(y0=8775, kind="tumbuh", label="lahan tumbuh"),
        yards=[[150, 8775, LW - 150, LD - 150, "grass"], [6475, 5775, LW - 150, 8775, "grass"], [2775, 7775, 6475, 8775, "concrete"]],
        carport=[6400, 150, LW - 150, 5700], teras=[150, 6400],
        gables=[gable(1200, 6000)],
        flats=[dict(x0=2700, x1=6475, y0=5700, y1=7700, z=3650, sky=None)],
        ceilings=[[75, 2500, 6400, 5700]],
        accent=[1550, 2950], kisi=[4500, 5800], lamps=[2250, 5000],
        pots=[[1600, 2200, 160, 850], [2950, 2200, 150, 800]],
        rugs=[[1150, 3300, 2300, 4800]],
        tour=[['Gang', 8300, -3600, 0, 0], ['Teras', 6100, 1950, 90, 0.05], ['R. Serbaguna', 3200, 5100, 125, -0.2], ['Kamar tidur', 4100, 5100, -60, -0.2],
              ['Taman dalam', 2300, 5200, -160, -0.3], ['Dapur', 3900, 7300, 180, -0.2], ['KM', 4500, 6600, -90, -0.2],
              ['Carport', 6600, 1000, -30, -0.1], ['Lahan tumbuh', 8000, 8000, 135, -0.1]],
        grid_x=[0, 2700, 3600, 4900, 6400, LW], grid_y=[0, 1500, 2500, 5700, 7700, 8700, LD],
        lab={'kt1': (4100, 2950), 'dapur': (3900, 7100)},
    ),
)

# ============================ T20: sangat sederhana (< Rp 200 jt) ============================
t20 = dict(
    id="t20", name="Tipe 22 · sangat sederhana", area=22, kt="1 KT + pojok sholat, ruang serbaguna, dapur + KM, parkir",
    desc="Rumah inti paling hemat (target < Rp 200 jt): ruang serbaguna, 1 kamar dengan pojok sholat, dapur + KM di belakang dekat jemur; sisa lahan untuk tambah kamar.",
    walls=lot_walls(6700, 2500, (6500, 9750)) + [
        W("W-depan", (150, 2500), (5400, 2500), "house", [win(400, 1500, tag="J1"), door(1800, 2700, +1, tag="P1"), win(3500, 4900, tag="J2")]),
        W("W-sb-kt", (2900, 2500), (2900, 6700), "house", [door(4100, 4900, +1, hinge="e", tag="P4"), door(5500, 6200, -1, head=2100, tag="P5")]),
        W("W-sb-dapur", (150, 5000), (2900, 5000), "house", [door(1900, 2700, +1, tag="P3")]),
        W("W-km-kt", (2900, 5400), (4300, 5400)),
        W("W-km-kt2", (4300, 5400), (4300, 6700)),
        W("W-timur", (5400, 2500), (5400, 6700), "house", [win(3100, 4500, tag="J3")]),
        W("W-belakang", (150, 6700), (5400, 6700), "house", [door(800, 1600, +1, tag="P6"), win(1900, 2700, 1100, 2200, "J6"), hwin(3200, 4000), win(4500, 5200, tag="J5")]),
    ],
    rooms=[
        R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, 5400, 1500), -300, "Publik – dari gang"),
        R("carport", "PARKIR", "luar", box(5400, 150, 9850, 6700), -250, "Publik – mobil/motor (rabat beton)"),
        R("teras", "TERAS", "publik", box(150, 1500, 5400, 2500), -150, "Publik – pintu utama P1"),
        R("rk", "R. SERBAGUNA", "semi", box(75, 2500, 2900, 5000), 0, "Tamu & keluarga – dari teras"),
        R("kt1", "KAMAR TIDUR", "privat", box(2900, 2500, 5400, 6700).difference(box(2900, 5400, 4300, 6700)), 0, "Privat – dari ruang serbaguna; pojok sholat"),
        R("dapur", "DAPUR", "servis", box(75, 5000, 2900, 6700), 0, "Keluarga – paling belakang, pintu ke jemur"),
        R("km", "KM/WC", "servis", box(2900, 5400, 4300, 6700), -30, "Keluarga – dari dapur"),
        R("taman", "TAMAN & JEMUR", "taman", box(150, 6700, 5400, 8900), -200, "Keluarga – langsung dari dapur"),
        R("servis", "CADANGAN TAMBAH KAMAR", "luar", box(150, 8900, LW - 150, LD - 150).union(box(5400, 6700, LW - 150, 8900)), -300, "Nanti – perluasan bertahap"),
    ],
    furn=[
        F("table", 600, 3300, 900, 600, 330, None, "meja lesehan"),
        F("bed", 3700, 2650, 1600, 2000, 450, "n", "1600x2000"),
        F("wardrobe", 4500, 6080, 800, 550, 2100, "s"),
        F("prayer", 4450, 4750, 850, 650, 20, "w", "pojok sholat"),
        F("counter", 150, 5400, 600, 1200, 850, "e", "meja dapur"),
        F("fridge", 1200, 5080, 600, 600, 1700, "n", "kulkas"),
        F("toilet", 3700, 6025, 380, 600, 400, "s"),
        F("sink", 3000, 6250, 450, 350, 850, "s"),
        F("shower", 2975, 5475, 650, 600, 20, None, "shower"),
        F("washer", 2000, 6900, 600, 600, 850, "n", "mesin cuci"),
        F("tank", 150, 7900, 900, 900, 1100, None, "tandon 550 L"),
        F("car", 7100, 450, 1750, 4400, 1500, "s", "mobil"),
    ],
    garden=dict(tree=(4900, 8400, 450), pond=[(3000, 8200), (3700, 8200), (3700, 8650), (3000, 8650)],
                stones=[], shrubs=[(300, 8700, 150)], gravel=[2200, 8500, 2900, 8800], sr=(8000, 9800)),
    site=common_site(
        floors=[[75, 2500, 5400, 6700]],
        taman=[150, 6775, 5400, 8900], build_end=6700, rear=dict(y0=8900, kind="tumbuh", label="cadangan tambah kamar"), simple=True,
        yards=[[150, 8900, LW - 150, LD - 150, "grass"], [5475, 6775, LW - 150, 8900, "grass"], [5475, 1500, LW - 150, 6775, "concrete"]],
        teras=[150, 5400],
        gables=[gable(1200, 7000, 150, 5550)],
        flats=[], ceilings=[[75, 2500, 5400, 6700]],
        accent=[1550, 2950], kisi=[3500, 4900], lamps=[1500, 4000],
        pots=[], rugs=[[300, 2900, 2600, 4700]],
        tour=[['Gang', 7000, -3600, 0, 0], ['Teras', 2600, 1950, 0, 0.05], ['R. Serbaguna', 2600, 2900, 0, -0.15], ['Kamar tidur', 3300, 4700, 180, -0.2],
              ['Dapur', 2500, 5400, 180, -0.2], ['Taman & jemur', 2600, 8500, 180, -0.15], ['Parkir', 6600, 1000, -30, -0.1]],
        grid_x=[0, 2900, 4300, 5400, LW], grid_y=[0, 1500, 2500, 5000, 5400, 6700, 8900, LD],
        lab={'kt1': (4200, 3400), 'dapur': (1500, 5900)},
    ),
)


def kolamify(d, deck, bridge, slide_tag=None):
    """Taman dalam → kolam ikan beratap kaca dengan dek kayu tempat sholat (kiblat ± 295°)."""
    st, g = d["site"], d["garden"]
    x0, y0, x1, y1 = st["taman"]
    g["pond"] = [(x0 + 175, y0 + 175), (x1 - 175, y0 + 175), (x1 - 175, y1 - 175), (x0 + 175, y1 - 175)]
    g["deck"] = dict(x0=deck[0], y0=deck[1], x1=deck[2], y1=deck[3], z=380, bridge=list(bridge), kiblat=295)
    g["tree"] = (900, LD - 700, 450); g["stones"] = []; g["gravel"] = [x0 + 75, y0 + 80, x0 + 700, y0 + 150]
    g["shrubs"] = [(x0 + 250, y0 + 120, 120), (x1 - 250, y1 - 120, 120)]; g["sr"] = (LW - 2000, LD - 600)
    st["kolam"] = True
    st["flats"] = [f for f in st["flats"]] + [dict(x0=x0 + 75, x1=x1, y0=y0, y1=y1, z=3650, sky=[x0 + 200, y0 + 150, x1 - 150, y1 - 150], kolam=True)]
    for r in d["rooms"]:
        if r["id"] == "taman":
            r["name"] = "KOLAM & TEMPAT SHOLAT"; r["access"] = "Keluarga – dek kayu di atas kolam, atap kaca"
    d["desc"] = d["desc"].replace("taman dalam", "kolam beratap kaca + dek sholat")
    d["name"] = d["name"].replace("taman dalam", "kolam & dek sholat")
    return d



import designs_wide as WD
INFO = dict(front_txt="GANG AKSES — SISI DEPAN 10 m MENGHADAP BARAT", north_deg=90, lot_txt="11 × 10 m",
            tapak="Lahan 11 × 10 m; muka 10 m ke gang di barat; utara & selatan menempel tetangga")
_Y, _R, _B = 2200, (4750, 7750, 10150), (3100, 6300)
t60 = WD.build_wide("t60", "Tipe 60 · carport", "2 KT, carport, ruang tamu/keluarga, kolam + dek sholat, jemur terbuka",
                    "Carport di depan; kolam beratap kaca + dek sholat diapit 2 kamar; dapur + makan di belakang membuka ke area jemur.",
                    LW, LD, INFO, _Y, _R, _B, front_b="carport")
t45 = WD.build_wide("t45", "Tipe 70 · 3 kamar", "3 KT, ruang tamu/keluarga, kolam + dek sholat, parkir motor",
                    "KT utama di depan; KT A & KT B mengapit kolam beratap kaca + dek sholat; dapur + makan di belakang dekat jemur.",
                    LW, LD, INFO, _Y, _R, _B, front_b="kt")
t36 = WD.build_wide("t36", "Tipe 70 · tamu terpisah", "2 KT, ruang tamu terpisah + R. keluarga, kolam + dek sholat, parkir motor",
                    "Tamu punya pintu & ruang sendiri; keluarga lewat pintu kedua; kolam + dek sholat menerangi 2 kamar; dapur dekat jemur.",
                    LW, LD, INFO, _Y, _R, _B, front_b="tamu")
t20 = WD.build_simple_wide("t20", "Tipe 21 · sangat sederhana", LW, LD, INFO, 3000, (2750, 4950), park_car=True, bx=7200)
DESIGNS = {d["id"]: d for d in (t60, t45, t36, t20)}


def finish(d):
    allw = unary_union([G.wall_rect(w) for w in d["walls"]])
    for r in d["rooms"]:
        r["clear"] = r["poly"].difference(allw)
        r["area"] = round(r["clear"].area / 1e6, 2)
    gross = unary_union([box(*f) for f in d["site"]["floors"]]).area / 1e6   # luas bangunan (as dinding luar)
    d["area"] = round(gross)
    d["area_net"] = round(sum(r["area"] for r in d["rooms"] if r["zone"] != "luar" and r["id"] not in ("teras", "taman", "servis")), 1)
    d["name"] = f"Tipe {d['area']} · " + d["name"].split(" · ", 1)[1]
    return d


for _d in DESIGNS.values():
    finish(_d)

if __name__ == "__main__":
    for d in DESIGNS.values():
        print(d["id"], "luas tertutup bersih", d["area"], [(r["name"], r["area"]) for r in d["rooms"]])
