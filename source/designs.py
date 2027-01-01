"""Semua varian desain DreamHouse di lahan 7 x 14 m (satuan mm, x = timur, y = ke belakang).
t60 = desain utama (geom.py). t45 / t36 / t27 = varian hemat dengan konsep taman dalam.
Setiap desain: walls, rooms, furn, garden, site (atap, lantai, taman, tur, dll), meta.
"""
from shapely.geometry import box
from shapely.ops import unary_union
import geom as G

T = 150


def W(id, a, b, kind="house", openings=None, h=None):
    return dict(id=id, a=a, b=b, kind=kind, t=T, openings=openings or [], h=h)


def lot_walls(y_build_end, east_end=None, west_end=None):
    """Dinding batas + pagar yang sama untuk semua desain."""
    we = west_end or y_build_end
    ee = east_end or y_build_end
    return [
        W("W-pagar-samping-barat-depan", (75, 75), (75, 1500), "fence_side", h=1800),
        W("W-barat", (75, 1500), (75, we), "party"),
        W("W-pagar-samping-barat-blk", (75, we), (75, 13925), "fence_side", h=2200),
        W("W-pagar-samping-timur-depan", (6925, 75), (6925, 1500), "fence_side", h=1800),
        W("W-timur", (6925, 1500), (6925, ee), "party"),
        W("W-pagar-samping-timur-blk", (6925, ee), (6925, 13925), "fence_side", h=2200),
        W("PAGAR-DEPAN", (150, 75), (6850, 75), "fence_front", [dict(type="gate", s=3300, e=6000)], h=1800),
        W("PAGAR-BELAKANG", (150, 13925), (6850, 13925), "fence_rear", h=2200),
    ]


def win(s, e, sill=900, head=2400, tag="J"):
    return dict(type="window", s=s, e=e, sill=sill, head=head, tag=tag)


def door(s, e, swing, hinge="s", leaves=1, head=2400, tag="P"):
    return dict(type="door", s=s, e=e, leaves=leaves, swing=swing, hinge=hinge, head=head, tag=tag)


def R(id, name, zone, poly, lvl, akses):
    return dict(id=id, name=name, zone=zone, poly=poly, lvl=lvl, akses=akses)


def F(k, x, y, w, d, h, face=None, label=None, **kw):
    f = dict(k=k, x=x, y=y, w=w, d=d, h=h, mat="", **kw)
    if face: f["face"] = face
    if label: f["label"] = label
    return f


def gable(y0, y1, eave=3450):
    return dict(x0=150, x1=6850, y0=y0, y1=y1, ridge=(y0 + y1) / 2, eave_z=eave)


# ============================ T60 (desain utama) ============================
t60 = dict(
    id="t60", name="Tipe 60 · desain penuh", area=60.1, kt="2 KT + foyer keluarga, WC tamu",
    desc="Tamu & keluarga terpisah, taman dalam 8,8 m².",
    walls=G.walls, rooms=G.rooms, furn=G.furn, garden=dict(G.garden, gravel=[150, 8050, 900, 8925]),
    site=dict(
        floors=[[75, 2500, 6925, 6000], [3300, 6000, 6925, 9000], [75, 9000, 6925, 12500]],
        taman=[75, 6000, 3300, 9000], build_end=12500, rear=dict(y0=12575, kind="servis", label="halaman servis"),
        gables=[gable(1200, 6300), gable(8700, 12800)],
        flats=[dict(x0=3300, x1=6850, y0=6000, y1=9000, z=3650, sky=[4000, 6500, 6200, 8500])],
        ceilings=[[75, 2500, 6925, 6000], [75, 9000, 6925, 12500]],
        accent=[3225, 4675], kisi=[4900, 6700], lamps=[2500, 4000],
        pots=[[1750, 2250, 170, 900], [3300, 2200, 150, 800], [6650, 6080, 150, 1200]],
        rugs=[[4750, 6700, 5950, 8000], [1350, 2950, 3100, 3550]],
        tour=[['Jalan', 3500, -3600, 0, 0], ['Teras', 5900, 1650, 55, 0.05], ['R. Tamu', 700, 3350, -45, -0.2], ['Foyer', 3950, 2800, 0, -0.05],
              ['R. Keluarga', 5000, 7850, 105, -0.15], ['Taman dalam', 2650, 8600, 155, -0.28], ['Dapur', 4950, 9300, -65, -0.2],
              ['KT. Utama', 2750, 9650, 50, -0.15], ['KT. Anak', 4950, 5650, -150, -0.2], ['KM', 3950, 10250, 0, -0.25], ['Halaman servis', 1500, 13250, -90, -0.1]],
        grid_x=[0, 3300, 4600, 7000], grid_y=[0, 1500, 2500, 6000, 9000, 12500, 14000],
    ),
)

# ============================ T45 ============================
t45_walls = lot_walls(10800) + [
    W("W-depan", (150, 2500), (6850, 2500), "house", [win(400, 1600, tag="J1"), door(1900, 3100, +1, leaves=2, tag="P1"), win(4300, 5800, tag="J2")]),
    W("W-tamu-kt1", (3300, 2500), (3300, 5500)),
    W("W-tamu-taman", (150, 5500), (2400, 5500), "house", [dict(type="highwin", s=450, e=2000, sill=1900, head=2600, tag="JA")]),
    W("W-tamu-rk", (2400, 5500), (3300, 5500), "house", [door(2450, 3250, +1, tag="P3")]),
    W("W-kt1-rk", (3300, 5500), (6850, 5500), "house", [door(5600, 6400, -1, hinge="e", tag="P4")]),
    W("W-taman-rk", (2400, 5500), (2400, 8300), "house", [dict(type="slide", s=5650, e=8150, sill=0, head=2400, tag="PG", open="n")]),
    W("W-taman-kt2", (150, 8300), (2400, 8300), "house", [win(450, 2000, tag="J3")]),
    W("W-rk-kt2", (2400, 8300), (3300, 8300), "house", [door(2450, 3250, +1, tag="P4")]),
    W("W-rk-km", (3300, 8300), (4800, 8300), "house", [door(3550, 4250, +1, head=2100, tag="P5")]),
    W("W-kt2-km", (3300, 8300), (3300, 10800)),
    W("W-km-dapur", (4800, 8375), (4800, 10800)),
    W("W-belakang", (150, 10800), (6850, 10800), "house", [win(800, 2400, tag="J4"), win(3700, 4400, 1600, 2200, "J5"),
                                                          door(5000, 5800, -1, tag="P6"), win(6000, 6700, 1050, 2200, "J6")]),
]
t45 = dict(
    id="t45", name="Tipe 45 · taman dalam", area=45.0, kt="2 KT, ruang tamu, R. keluarga + dapur",
    desc="Lebih ringkas: tamu diterima di ruang tamu depan, taman mini di tengah, halaman belakang untuk perluasan.",
    walls=t45_walls,
    rooms=[
        R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, 6850, 1500), -300, "Publik – dari jalan, parkir motor"),
        R("teras", "TERAS", "publik", box(150, 1500, 6850, 2500), -150, "Publik – pintu utama P1"),
        R("tamu", "R. TAMU", "publik", box(75, 2500, 3300, 5500), 0, "Tamu – dari teras; P3 ke R. keluarga"),
        R("kt1", "KT. UTAMA", "privat", box(3300, 2500, 6925, 5500), 0, "Privat – dari R. keluarga"),
        R("taman", "TAMAN DALAM", "taman", box(75, 5500, 2400, 8300), -200, "Keluarga – pintu geser dari R. keluarga"),
        R("rk", "R. KELUARGA + MAKAN", "semi", box(2400, 5500, 6925, 8300), 0, "Keluarga – pusat rumah, terbuka ke dapur"),
        R("kt2", "KT. ANAK", "privat", box(75, 8300, 3300, 10800), 0, "Privat – dari R. keluarga"),
        R("km", "KM/WC", "servis", box(3300, 8300, 4800, 10800), -30, "Keluarga – dari R. keluarga"),
        R("dapur", "DAPUR", "servis", box(4800, 8300, 6925, 10800), 0, "Keluarga – terbuka ke R. keluarga; pintu ke belakang"),
        R("servis", "HALAMAN BELAKANG", "servis", box(150, 10800, 6850, 13850), -300, "Keluarga – jemur, tandon; cadangan perluasan"),
    ],
    furn=[
        F("cabinet", 250, 2650, 1300, 350, 700, "n", "bufet"),
        F("sofa", 230, 3450, 800, 1900, 800, "e", "sofa"),
        F("table", 1450, 3900, 600, 1000, 420),
        F("wardrobe", 3400, 2600, 560, 1800, 2100, "e"),
        F("bed", 4800, 2900, 2000, 1600, 450, "w", "1600x2000", rot=True),
        F("nightstand", 6400, 2620, 400, 250, 500, "w"),
        F("cabinet", 3650, 5600, 1100, 350, 550, "n", "rak TV"),
        F("sofa", 3300, 6900, 1800, 780, 800, "s", "sofa"),
        F("table", 5650, 6700, 1100, 800, 750, None, "meja makan"),
        F("stool", 5750, 6250, 380, 380, 650), F("stool", 6300, 6250, 380, 380, 650),
        F("stool", 5750, 7550, 380, 380, 650), F("stool", 6300, 7550, 380, 380, 650),
        F("counter", 6250, 8600, 600, 2050, 850, "w", "meja dapur"),
        F("fridge", 4900, 8450, 650, 650, 1700, "e", "kulkas"),
        F("bed", 230, 8700, 1000, 2000, 450, "s", "1000x2000"),
        F("desk", 1500, 10150, 900, 500, 750, "s", "meja belajar"),
        F("wardrobe", 2670, 9200, 555, 900, 2100, "w"),
        F("toilet", 4300, 9400, 380, 600, 400, "w"),
        F("sink", 3390, 9150, 310, 450, 850, "e"),
        F("shower", 3390, 9950, 800, 770, 20, None, "shower"),
        F("washer", 5900, 11000, 600, 600, 850, "n", "mesin cuci"),
        F("tank", 250, 11100, 900, 900, 1100, None, "tandon 550 L"),
    ],
    garden=dict(tree=(850, 7500, 650), pond=[(1450, 5750), (2250, 5750), (2250, 6650), (1450, 6650)],
                stones=[(1900, 7200), (1500, 7750)], shrubs=[(330, 5800, 190), (330, 6300, 160)], gravel=[150, 7750, 800, 8225], sr=(2000, 8000)),
    site=dict(
        floors=[[75, 2500, 6925, 5500], [2400, 5500, 6925, 8300], [75, 8300, 6925, 10800]],
        taman=[75, 5500, 2400, 8300], build_end=10800, rear=dict(y0=10875, kind="servis", label="halaman belakang"),
        gables=[gable(1200, 5800), gable(8000, 11100)],
        flats=[dict(x0=2400, x1=6850, y0=5500, y1=8300, z=3650, sky=[3300, 6000, 5800, 7800])],
        ceilings=[[75, 2500, 6925, 5500], [75, 8300, 6925, 10800]],
        accent=[1650, 3300], kisi=[4200, 5900], lamps=[2500, 5000],
        pots=[[1700, 2200, 160, 850], [3450, 2200, 150, 800], [6700, 5760, 150, 1200]],
        rugs=[[3450, 6050, 4950, 6800]],
        tour=[['Jalan', 3500, -3600, 0, 0], ['Teras', 5900, 1650, 55, 0.05], ['R. Tamu', 2800, 5000, 140, -0.2], ['R. Keluarga', 2900, 7600, -120, -0.15],
              ['Taman dalam', 1900, 8000, 160, -0.3], ['Dapur', 5870, 8900, 20, -0.2], ['KT. Utama', 3700, 5000, -110, -0.2],
              ['KT. Anak', 1500, 9100, 30, -0.2], ['KM', 4050, 8000, 0, -0.25], ['Halaman belakang', 3300, 12200, 180, -0.1]],
        grid_x=[0, 2400, 3300, 4800, 7000], grid_y=[0, 1500, 2500, 5500, 8300, 10800, 14000],
    ),
)

# ============================ T36 ============================
t36_walls = lot_walls(8500) + [
    W("W-depan", (150, 2500), (6850, 2500), "house", [win(400, 1600, tag="J1"), door(1900, 2800, +1, tag="P1"), win(4400, 5900, tag="J2")]),
    W("W-rk-kt1", (3600, 2500), (3600, 5500), "house", [door(4500, 5300, +1, hinge="e", tag="P4")]),
    W("W-rk-taman", (150, 5500), (2800, 5500), "house", [win(450, 2350, tag="J3")]),
    W("W-kt1-dapur", (3600, 5500), (6850, 5500)),
    W("W-taman-dapur", (2800, 5500), (2800, 8500), "house", [dict(type="slide", s=5650, e=8350, sill=0, head=2400, tag="PG", open="n")]),
    W("W-dapur-km", (5300, 7000), (6850, 7000), "house", [door(5500, 6200, +1, head=2100, tag="P5")]),
    W("W-km", (5300, 7000), (5300, 8500)),
    W("W-belakang", (2800, 8500), (6850, 8500), "house", [door(3000, 3800, +1, tag="P6"), win(4100, 5000, 1050, 2200, "J6"), win(5700, 6400, 1600, 2200, "J5")]),
    W("W-taman-blk", (150, 8500), (2800, 8500), "fence_mid", h=2400),
]
t36 = dict(
    id="t36", name="Tipe 36 · rumah tumbuh", area=36.0, kt="1 KT + R. keluarga/tamu, dapur-makan",
    desc="Inti rumah dulu: taman dalam tetap ada, lahan belakang disiapkan untuk KT 2 nanti.",
    walls=t36_walls,
    rooms=[
        R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, 6850, 1500), -300, "Publik – dari jalan, parkir motor"),
        R("teras", "TERAS", "publik", box(150, 1500, 6850, 2500), -150, "Publik – pintu utama P1"),
        R("rk", "R. KELUARGA / TAMU", "semi", box(75, 2500, 3600, 5500), 0, "Tamu & keluarga – dari teras"),
        R("kt1", "KT. UTAMA", "privat", box(3600, 2500, 6925, 5500), 0, "Privat – dari R. keluarga"),
        R("taman", "TAMAN DALAM", "taman", box(75, 5500, 2800, 8500), -200, "Keluarga – pintu geser dari dapur-makan"),
        R("dapur", "DAPUR + MAKAN", "servis", box(2800, 5500, 6925, 8500).difference(box(5300, 7000, 6925, 8500)), 0, "Keluarga – terbuka ke R. keluarga"),
        R("km", "KM/WC", "servis", box(5300, 7000, 6925, 8500), -30, "Keluarga – dari dapur"),
        R("servis", "LAHAN TUMBUH", "luar", box(150, 8575, 6850, 13850), -300, "Cadangan KT 2 / taman belakang, jemur"),
    ],
    furn=[
        F("sofa", 230, 3200, 800, 1900, 800, "e", "sofa"),
        F("table", 1450, 3650, 600, 1000, 420),
        F("cabinet", 3150, 2650, 350, 1200, 550, "w", "rak TV"),
        F("bed", 4800, 3700, 2000, 1600, 450, "w", "1600x2000", rot=True),
        F("wardrobe", 3700, 2600, 560, 1700, 2100, "e"),
        F("nightstand", 6400, 3250, 400, 400, 500, "w"),
        F("fridge", 3650, 5600, 650, 650, 1700, "n", "kulkas"),
        F("counter", 4350, 5600, 2450, 600, 850, "n", "meja dapur"),
        F("table", 3900, 7250, 1200, 700, 750, None, "meja makan"),
        F("stool", 4000, 6820, 380, 380, 650), F("stool", 4600, 6820, 380, 380, 650),
        F("stool", 4000, 7980, 380, 380, 650), F("stool", 4600, 7980, 380, 380, 650),
        F("toilet", 6450, 7150, 380, 600, 400, "w"),
        F("sink", 5500, 8000, 450, 350, 850, "s"),
        F("shower", 6100, 7850, 730, 560, 20, None, "shower"),
        F("washer", 4300, 8700, 600, 600, 850, "n", "mesin cuci"),
        F("tank", 5800, 9000, 900, 900, 1100, None, "tandon 550 L"),
    ],
    garden=dict(tree=(850, 7700, 700), pond=[(1650, 5750), (2600, 5750), (2600, 6700), (1650, 6700)],
                stones=[(2250, 7250), (1800, 7750)], shrubs=[(330, 5800, 190), (330, 6300, 160)], gravel=[150, 7900, 800, 8425], sr=(2400, 8150)),
    site=dict(
        floors=[[75, 2500, 6925, 5500], [2800, 5500, 6925, 8500]],
        taman=[75, 5500, 2800, 8500], build_end=8500, rear=dict(y0=8575, kind="tumbuh", label="lahan tumbuh"),
        gables=[gable(1200, 5800)],
        flats=[dict(x0=2800, x1=6850, y0=5500, y1=8500, z=3650, sky=[3200, 6200, 4800, 7800])],
        ceilings=[[75, 2500, 6925, 5500]],
        accent=[1650, 3050], kisi=[4300, 6000], lamps=[2350, 5000],
        pots=[[1700, 2200, 160, 850], [3050, 2200, 150, 800]],
        rugs=[[1150, 3400, 2100, 4900]],
        tour=[['Jalan', 3500, -3600, 0, 0], ['Teras', 5900, 1650, 55, 0.05], ['R. Keluarga', 3100, 5100, 125, -0.2], ['KT. Utama', 4580, 3000, -60, -0.2],
              ['Dapur + makan', 3300, 7900, -140, -0.2], ['Taman dalam', 2100, 8100, 170, -0.3], ['KM', 5900, 6600, 0, -0.25], ['Lahan tumbuh', 3500, 11500, 180, -0.1]],
        grid_x=[0, 2800, 3600, 5300, 7000], lab={'dapur': (5050, 6650)}, grid_y=[0, 1500, 2500, 5500, 7000, 8500, 14000],
    ),
)

# ============================ T27 ============================
t27_walls = lot_walls(8500, east_end=7500) + [
    W("W-depan", (150, 2500), (6850, 2500), "house", [win(400, 1600, tag="J1"), door(1900, 2800, +1, tag="P1"), win(5000, 6400, tag="J2")]),
    W("W-sb-kt", (4300, 2500), (4300, 5500), "house", [door(4500, 5300, +1, hinge="e", tag="P4")]),
    W("W-sb-taman", (150, 5500), (3400, 5500), "house", [dict(type="slide", s=650, e=3150, sill=0, head=2400, tag="PG")]),
    W("W-sb-dapur", (3400, 5500), (4300, 5500), "house", [door(3500, 4250, -1, tag="P3")]),
    W("W-kt-km", (4300, 5500), (6850, 5500)),
    W("W-taman-dapur", (3400, 5500), (3400, 7500), "house", [win(5900, 7100, tag="J3")]),
    W("W-dapur-km", (5300, 5500), (5300, 7500), "house", [door(6100, 6800, +1, head=2100, tag="P5")]),
    W("W-belakang", (3400, 7500), (6850, 7500), "house", [door(4000, 4800, +1, tag="P6"), win(5700, 6400, 1600, 2200, "J5")]),
    W("W-taman-blk", (150, 8500), (3400, 8500), "fence_mid", h=2400),
    W("W-taman-tim", (3400, 7575), (3400, 8500), "fence_mid", h=2400),
]
t27 = dict(
    id="t27", name="Tipe 27 · inti mini", area=27.0, kt="1 KT + ruang serbaguna, KM, dapur",
    desc="Hunian inti paling terjangkau; taman dalam terbesar, sisa lahan untuk tumbuh.",
    walls=t27_walls,
    rooms=[
        R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, 6850, 1500), -300, "Publik – dari jalan, parkir motor"),
        R("teras", "TERAS", "publik", box(150, 1500, 6850, 2500), -150, "Publik – pintu utama P1"),
        R("rk", "R. SERBAGUNA", "semi", box(75, 2500, 4300, 5500), 0, "Tamu & keluarga – dari teras; pintu geser ke taman"),
        R("kt1", "KAMAR TIDUR", "privat", box(4300, 2500, 6925, 5500), 0, "Privat – dari ruang serbaguna"),
        R("taman", "TAMAN DALAM", "taman", box(75, 5500, 3400, 8500), -200, "Keluarga – dari ruang serbaguna"),
        R("dapur", "DAPUR", "servis", box(3400, 5500, 5300, 7500), 0, "Keluarga – dari ruang serbaguna; pintu ke belakang"),
        R("km", "KM/WC", "servis", box(5300, 5500, 6925, 7500), -30, "Keluarga – dari dapur"),
        R("servis", "LAHAN TUMBUH", "luar", box(150, 8575, 6850, 13850), -300, "Cadangan perluasan, jemur"),
    ],
    furn=[
        F("sofa", 230, 3100, 800, 1900, 800, "e", "sofa"),
        F("table", 1450, 3550, 600, 1000, 420),
        F("cabinet", 3850, 2650, 350, 1150, 550, "w", "rak TV"),
        F("bed", 5250, 3400, 1600, 2000, 450, "s", "1600x2000"),
        F("wardrobe", 4400, 2600, 600, 560, 2100, "n"),
        F("counter", 3490, 6250, 600, 1100, 850, "e", "meja dapur"),
        F("fridge", 4600, 6820, 600, 600, 1700, "w", "kulkas"),
        F("toilet", 6450, 6700, 380, 600, 400, "w"),
        F("sink", 5400, 5650, 350, 450, 850, "e"),
        F("shower", 6000, 5600, 850, 800, 20, None, "shower"),
        F("washer", 5000, 7650, 600, 600, 850, "w", "mesin cuci"),
        F("tank", 5700, 8750, 900, 900, 1100, None, "tandon 550 L"),
    ],
    garden=dict(tree=(850, 7700, 750), pond=[(2250, 5800), (3200, 5800), (3200, 6800), (2250, 6800)],
                stones=[(1900, 6600), (1500, 7200)], shrubs=[(330, 5800, 190), (330, 6400, 160), (3100, 8200, 210)], gravel=[150, 7900, 800, 8425], sr=(2200, 8100)),
    site=dict(
        floors=[[75, 2500, 6925, 5500], [3400, 5500, 6925, 7500]],
        taman=[75, 5500, 3400, 8500], build_end=7500, rear=dict(y0=8575, kind="tumbuh", label="lahan tumbuh"),
        gables=[gable(1200, 5800)],
        flats=[dict(x0=3400, x1=6850, y0=5500, y1=7500, z=3650, sky=None)],
        ceilings=[[75, 2500, 6925, 5500]],
        accent=[1650, 3050], kisi=[4900, 6500], lamps=[2350, 5500],
        pots=[[1700, 2200, 160, 850], [3050, 2200, 150, 800]],
        rugs=[[1150, 3300, 2100, 4800]],
        tour=[['Jalan', 3500, -3600, 0, 0], ['Teras', 5900, 1650, 55, 0.05], ['R. Serbaguna', 3750, 5000, 125, -0.2], ['Kamar tidur', 4700, 3500, -60, -0.2],
              ['Taman dalam', 2600, 8000, 165, -0.3], ['Dapur', 4320, 7600, 180, -0.2], ['KM', 4700, 6500, -90, -0.2], ['Lahan tumbuh', 3500, 11500, 180, -0.1]],
        grid_x=[0, 3400, 4300, 5300, 7000], lab={'kt1': (5900, 3050), 'dapur': (4350, 7100)}, grid_y=[0, 1500, 2500, 5500, 7500, 8500, 14000],
    ),
)

DESIGNS = {d["id"]: d for d in (t60, t45, t36, t27)}


def finish(d):
    """Hitung luas bersih ruang (dipotong dinding)."""
    allw = unary_union([G.wall_rect(w) for w in d["walls"]])
    for r in d["rooms"]:
        r["clear"] = r["poly"].difference(allw)
        r["area"] = round(r["clear"].area / 1e6, 2)
    return d


for _d in DESIGNS.values():
    finish(_d)

if __name__ == "__main__":
    for d in DESIGNS.values():
        enclosed = sum(r["area"] for r in d["rooms"] if r["zone"] not in ("luar", "taman") and r["id"] not in ("teras", "halaman", "servis"))
        print(d["id"], "ruang tertutup bersih", round(enclosed, 1), [(r["name"], r["area"]) for r in d["rooms"]])
