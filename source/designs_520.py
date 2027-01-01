"""Desain DreamHouse di lahan 5 × 20 m (100 m²), Joglo, Kembangan, Jakarta Barat.
Satuan mm. x = lebar lahan (0 = sisi barat/gang 1 m, 5000 = sisi timur), y = kedalaman dari muka rumah di selatan (0) ke utara (20000).
Muka 5 m menghadap selatan (ujung gang); dinding barat berbatasan gang sehingga boleh berjendela. Parkir motor di halaman depan.
"""
from shapely.geometry import box
from shapely.ops import unary_union
import geom as G

T = 150
LW, LD = 5000, 20000


def W(id, a, b, kind="house", openings=None, h=None):
    return dict(id=id, a=a, b=b, kind=kind, t=T, openings=openings or [], h=h)


def lot_walls(left_end, right_end, gate, gang_wins=()):
    """Dinding batas kiri/kanan (party) + pagar. gate = (s, e) pintu pagar geser."""
    XE = LW - 75
    gang_wins = list(gang_wins)
    return [
        W("W-pagar-samping-kiri-depan", (75, 75), (75, 1500), "fence_side", h=1800),
        W("W-kiri", (75, 1500), (75, left_end), "party", gang_wins),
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
    s = dict(lot=[LW, LD], lamps=[1500, 3500], ftree=[700, 800], motors=[3350, 4350], septic=[600, 250], teras=[150, LW - 150])
    s.update(kw)
    return s



XL = 3600          # dinding lorong (lorong x 3600–4925 sepanjang rumah, sisi timur)
XE = LW - 75


def block_H(y0, front_kind, kt_id="kt2", kt_name="KT. ANAK", big_bed=False):
    """Blok belakang: KT (barat, jendela gang) + KM + lorong servis → pintu belakang.
    KT dalam 2600, KM dalam 1500 di belakang KT sisi timur; ceruk barat (x 75–2100) tetap terbuka (area cuci beratap)."""
    yk, yb = y0 + 2600, y0 + 4100
    walls = [
        W("W-kt-depan", (150, y0), (XL, y0), "house", [hwin(600, 2900)] if front_kind == "taman" else []),
        W("W-lorong-blk", (XL, y0), (XL, yb), "house", [door(y0 + 200, y0 + 1000, -1, hinge="s", tag="P4"),
                                                        door(yk + 200, yk + 900, +1, head=2100, tag="P5")]),
        W("W-kt-blk", (150, yk), (XL, yk), "house", [win(500, 1800, 1050, 2200, "J5")]),
        W("W-km-ceruk", (2100, yk), (2100, yb), "house", [hwin(yk + 300, yk + 1200)]),
        W("W-belakang", (2100, yb), (4850, yb), "house", [hwin(2400, 3300), door(3950, 4700, +1, tag="P6")]),
    ]
    if front_kind == "rk":
        walls[0]["openings"] = []
    rooms = [
        R(kt_id, kt_name, "privat", box(75, y0, XL, yk), 0, "Privat – dari lorong"),
        R("km", "KM", "servis", box(2100, yk, XL, yb), -30, "Keluarga – dari lorong servis"),
        R("hall", "LORONG", "semi", box(XL, y0, XE, yb), 0, "Keluarga – ke KT, KM & pintu belakang"),
    ]
    if big_bed:
        bed = [F("bed", 230, y0 + 450, 2000, 1600, 450, "e", "1600x2000", rot=True),
               F("nightstand", 300, y0 + 2100, 450, 400, 500, "e")]
    else:
        bed = [F("bed", 150, y0 + 400, 1000, 2000, 450, "s", "1000x2000"),
               F("desk", 1400, y0 + 100, 800, 500, 750, "n", "meja belajar")]
    furn = bed + [
        F("wardrobe", 2250, yk - 630, 1200, 550, 2100, "s"),
        F("shower", 2175, yk + 75, 800, 850, 20, None, "shower"),
        F("toilet", 3050, yb - 675, 380, 600, 400, "s"),
        F("sink", 2200, yb - 425, 450, 350, 850, "s"),
        F("washer", 300, yk + 300, 600, 600, 850, "e", "mesin cuci"),
    ]
    return walls, rooms, furn, yk, yb


def gang_site(**kw):
    s = dict(lot=[LW, LD], lamps=[1500, 3500], ftree=[450, 1150], motors=[1150, 1950], septic=[2700, 700], teras=[150, LW - 150],
             front_txt="GANG AKSES — SISI DEPAN 5 m MENGHADAP SELATAN", north_deg=0, lot_txt="5 × 20 m",
             gang_txt="gang 1 m di sisi barat (dinding barat berjendela)",
             tapak="Lahan 5 × 20 m di belakang ruko; akses lewat gang 1 m di sisi barat → material dilangsir manual (gerobak)")
    s.update(kw)
    return s


GATE = (3300, 4850)

# ============================ L60: desain penuh ============================
def mk_l60():
    y_t, y_k, y_c, y_r = 2500, 5500, 8600, 10800
    y_h = 14000
    Hw, Hr, Hf, yk, yb = block_H(y_h, "rk")
    walls = lot_walls(yb, yb, GATE, [win(3000, 4900, 1100, 2300, "JG1"), win(6100, 7600, 900, 2300, "JG2"),
                                     win(11300, 13200, 1100, 2300, "JG3"), win(y_h + 700, y_h + 1900, 900, 2300, "JG4")]) + [
        W("W-depan", (150, y_t), (4850, y_t), "house", [win(400, 1500, tag="J1"), door(1800, 2700, +1, tag="P1"),
                                                         door(3850, 4650, +1, hinge="e", tag="P2")]),
        W("W-lorong", (XL, y_t), (XL, y_c), "house", [door(3000, 3800, +1, tag="P3"), door(7700, 8500, -1, hinge="e", tag="P4")]),
        W("W-wc-1", (2200, 4100), (2200, y_k), "house", [door(4250, 5050, -1, hinge="s", head=2100, tag="P5")]),
        W("W-wc-2", (2200, 4100), (XL, 4100)),
        W("W-tamu-ktu", (150, y_k), (XL, y_k)),
        W("W-ktu-taman", (150, y_c), (XL, y_c), "house", [hwin(500, 2900)]),
        W("W-taman-lorong", (XL, y_c), (XL, y_r), "house", [slide(8750, 10650)]),
        W("W-taman-rk", (150, y_r), (XL, y_r), "house", [slide(500, 3100, "n")]),
    ] + Hw
    rooms = [
        R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, 4850, 1500), -300, "Publik – dari gang, parkir 2 motor"),
        R("teras", "TERAS", "publik", box(150, 1500, 4850, 2500), -150, "Publik – pintu tamu P1 & pintu keluarga P2"),
        R("tamu", "R. TAMU", "publik", box(75, y_t, XL, y_k).difference(box(2200, 4100, XL, y_k)), 0, "Tamu – dari teras P1"),
        R("wctamu", "WC TAMU", "publik", box(2200, 4100, XL, y_k), -30, "Tamu – dari ruang tamu"),
        R("foyer", "FOYER", "semi", box(XL, y_t, XE, y_r), 0, "Keluarga – dari teras P2; P3 terkunci ke ruang tamu"),
        R("kt1", "KT. UTAMA", "privat", box(75, y_k, XL, y_c), 0, "Privat – dari lorong"),
        R("taman", "TAMAN DALAM", "taman", box(75, y_c, XL, y_r), -200, "Keluarga – pintu geser dari lorong & R. keluarga"),
        R("rk", "R. KELUARGA + MAKAN + DAPUR", "semi", box(75, y_r, XE, y_h), 0, "Keluarga – pusat rumah, menghadap taman dalam"),
    ] + Hr + [
        R("servis", "TAMAN BELAKANG & JEMUR", "servis", box(150, yb, 4850, LD - 150), -300, "Keluarga – jemur, tandon, tanaman"),
    ]
    furn = [
        F("sofa", 230, 2900, 800, 1700, 800, "e", "sofa"),
        F("toilet", 3050, 4825, 380, 600, 400, "s"),
        F("sink", 2350, 5075, 450, 350, 850, "s"),
        F("cabinet", 4500, 3450, 300, 1200, 1000, "w", "rak sepatu"),
        F("bed", 950, 5650, 1600, 2000, 450, "n", "1600x2000"),
        F("nightstand", 450, 5650, 450, 400, 500, "n"), F("nightstand", 2600, 5650, 450, 400, 500, "n"),
        F("wardrobe", 150, 7350, 600, 1100, 2100, "e"),
        F("sofa", 230, 11300, 800, 1900, 800, "e", "sofa"),
        F("table", 1400, 11900, 500, 800, 420),
        F("table", 2400, 11900, 1000, 800, 750, None, "meja makan"),
        F("stool", 2450, 11450, 380, 380, 650), F("stool", 2950, 11450, 380, 380, 650),
        F("stool", 2450, 12750, 380, 380, 650), F("stool", 2950, 12750, 380, 380, 650),
        F("fridge", 4200, 11450, 650, 650, 1700, "w", "kulkas"),
        F("counter", 4250, 12200, 600, 1600, 850, "w", "meja dapur"),
    ] + Hf + [
        F("tank", 3900, LD - 1050, 900, 900, 1100, None, "tandon 550 L"),
    ]
    return dict(
        id="l60", name="Tipe 65 · desain penuh", area=65, kt="2 KT + foyer keluarga, WC tamu, parkir 2 motor",
        desc="Tamu & keluarga terpisah lewat dua pintu; taman dalam di tengah; lorong timur sampai pintu belakang.",
        walls=walls, rooms=rooms, furn=furn,
        garden=dict(tree=(2950, 10250, 600), pond=[(300, 9000), (1500, 9000), (1500, 9950), (300, 9950)],
                    stones=[(1800, 9300), (2100, 9700), (2400, 10100)], shrubs=[(300, 10450, 170), (3300, 8900, 160)],
                    gravel=[150, 10150, 1700, 10725], sr=(1100, 10400)),
        site=gang_site(
            floors=[[75, y_t, XE, y_c], [XL, y_c, XE, y_r], [75, y_r, XE, yk], [2100, yk, XE, yb]],
            taman=[75, y_c, XL, y_r], build_end=yb, rear=dict(y0=yb + 75, kind="servis", label="taman belakang & jemur"),
            yards=[[150, yb + 75, 4850, LD - 150, "grass"], [150, yk + 75, 2025, yb + 75, "concrete"]],
            gables=[gable(1200, 8750), gable(10650, yb + 300)],
            flats=[dict(x0=XL, x1=4850, y0=y_c, y1=y_r, z=3650, sky=None)],
            ceilings=[[75, y_t, XE, y_c], [75, y_r, XE, yk], [2100, yk, XE, yb]],
            accent=[3700, 4850], kisi=[400, 1500],
            pots=[[1550, 2200, 150, 850], [3300, 2200, 150, 800]],
            rugs=[[1100, 11300, 2000, 12900], [1150, 3000, 2000, 4500]],
            tour=[['Gang', 2500, -3600, 0, 0], ['Teras', 2600, 1900, 0, 0.05], ['R. Tamu', 1800, 3000, 0, -0.15], ['Foyer', 4250, 3000, 0, -0.05],
                  ['Lorong', 4250, 8000, 0, -0.1], ['Taman dalam', 2600, 9400, 180, -0.3], ['R. Keluarga', 3200, 13500, 180, -0.15],
                  ['KT. Utama', 3000, 8200, 180, -0.15], ['KT. Anak', 3000, y_h + 1800, -90, -0.2], ['KM', 4250, yk + 500, 90, -0.2],
                  ['Taman belakang', 2500, LD - 600, 180, -0.1]],
            grid_x=[0, 2100, 2400, XL, LW], grid_y=[0, 1500, y_t, y_k, y_c, y_r, y_h, yk, yb, LD],
            lab={'foyer': (4260, 6300), 'hall': (4260, y_h + 2000), 'km': (2850, yk + 700), 'rk': (1900, 12450)}, guest=True,
        ),
    )


# ============================ L45: taman dalam ============================
def mk_l45():
    y_t, y_k, y_c, y_h = 2500, 6100, 9100, 11200
    Hw, Hr, Hf, yk, yb = block_H(y_h, "taman")
    walls = lot_walls(yb, yb, GATE, [win(3200, 5200, 1100, 2300, "JG1"), win(7300, 8700, 900, 2300, "JG2"),
                                     win(y_h + 700, y_h + 1900, 900, 2300, "JG3")]) + [
        W("W-depan", (150, y_t), (4850, y_t), "house", [win(400, 1500, tag="J1"), door(1800, 2700, +1, tag="P1"), win(3200, 4500, tag="J2")]),
        W("W-rk-ktu", (150, y_k), (XL, y_k)),
        W("W-lorong", (XL, y_k), (XL, y_c), "house", [door(6300, 7100, -1, hinge="s", tag="P3")]),
        W("W-ktu-taman", (150, y_c), (XL, y_c), "house", [hwin(500, 2900)]),
        W("W-taman-lorong", (XL, y_c), (XL, y_h), "house", [slide(9250, 11050)]),
    ] + Hw
    rooms = [
        R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, 4850, 1500), -300, "Publik – dari gang, parkir 2 motor"),
        R("teras", "TERAS", "publik", box(150, 1500, 4850, 2500), -150, "Publik – pintu utama P1"),
        R("rk", "R. TAMU/KELUARGA + DAPUR", "publik", box(75, y_t, XE, y_k), 0, "Semua – ruang depan serbaguna"),
        R("kt1", "KT. UTAMA", "privat", box(75, y_k, XL, y_c), 0, "Privat – dari lorong"),
        R("foyer", "LORONG", "semi", box(XL, y_k, XE, y_h), 0, "Keluarga – menghadap taman dalam"),
        R("taman", "TAMAN DALAM", "taman", box(75, y_c, XL, y_h), -200, "Keluarga – pintu geser dari lorong"),
    ] + Hr + [
        R("servis", "TAMAN BELAKANG & JEMUR", "servis", box(150, yb, 4850, LD - 150), -300, "Keluarga – taman, jemur, tandon"),
    ]
    furn = [
        F("sofa", 230, 2800, 800, 1700, 800, "e", "sofa"),
        F("table", 1400, 3550, 500, 800, 420),
        F("table", 2400, 3900, 1000, 800, 750, None, "meja makan"),
        F("stool", 2450, 3450, 380, 380, 650), F("stool", 2950, 3450, 380, 380, 650),
        F("stool", 2450, 4750, 380, 380, 650), F("stool", 2950, 4750, 380, 380, 650),
        F("fridge", 500, y_k - 725, 650, 650, 1700, "s", "kulkas"),
        F("counter", 1250, y_k - 675, 1900, 600, 850, "s", "meja dapur"),
        F("bed", 950, y_c - 2150, 1600, 2000, 450, "s", "1600x2000"),
        F("nightstand", 450, y_c - 475, 450, 400, 500, "s"), F("nightstand", 2600, y_c - 475, 450, 400, 500, "s"),
        F("wardrobe", 150, y_k + 100, 600, 1100, 2100, "e"),
    ] + Hf + [
        F("tank", 3900, LD - 1050, 900, 900, 1100, None, "tandon 550 L"),
    ]
    return dict(
        id="l45", name="Tipe 52 · taman dalam", area=52, kt="2 KT, ruang depan serbaguna, taman dalam, parkir 2 motor",
        desc="Ruang depan gabung tamu-keluarga-dapur; taman dalam di antara dua kamar; taman belakang luas untuk jemur.",
        walls=walls, rooms=rooms, furn=furn,
        garden=dict(tree=(2950, 10650, 600), pond=[(300, 9500), (1500, 9500), (1500, 10350), (300, 10350)],
                    stones=[(1800, 9800), (2200, 10200)], shrubs=[(300, 10850, 170), (3300, 9400, 160)],
                    gravel=[150, 10550, 1700, 11125], sr=(1100, 10800)),
        site=gang_site(
            floors=[[75, y_t, XE, y_c], [XL, y_c, XE, y_h], [75, y_h, XE, yk], [2100, yk, XE, yb]],
            taman=[75, y_c, XL, y_h], build_end=yb, rear=dict(y0=yb + 75, kind="servis", label="taman belakang & jemur"),
            yards=[[150, yb + 75, 4850, LD - 150, "grass"], [150, yk + 75, 2025, yb + 75, "concrete"]],
            gables=[gable(1200, 9250), gable(11050, yb + 300)],
            flats=[dict(x0=XL, x1=4850, y0=y_c, y1=y_h, z=3650, sky=None)],
            ceilings=[[75, y_t, XE, y_c], [75, y_h, XE, yk], [2100, yk, XE, yb]],
            accent=[1700, 2850], kisi=[3200, 4500],
            pots=[[1550, 2200, 150, 850], [3000, 2200, 150, 800]],
            rugs=[[1100, 2900, 2000, 4500]],
            tour=[['Gang', 2500, -3600, 0, 0], ['Teras', 2600, 1900, 0, 0.05], ['Ruang depan', 3300, 2900, 0, -0.15],
                  ['Lorong', 4250, 7000, 0, -0.1], ['Taman dalam', 2600, 9800, 180, -0.3], ['KT. Utama', 3000, 7500, 180, -0.15],
                  ['KT. Anak', 3000, y_h + 1800, -90, -0.2], ['KM', 4250, yk + 500, 90, -0.2], ['Taman belakang', 2500, LD - 600, 180, -0.1]],
            grid_x=[0, 2100, XL, LW], grid_y=[0, 1500, y_t, y_k, y_c, y_h, yk, yb, LD],
            lab={'foyer': (4260, 8000), 'hall': (4260, y_h + 2000), 'km': (2850, yk + 700), 'kt1': (1700, 7600)},
        ),
    )


# ============================ L36: ringkas 2 KT ============================
def mk_l36():
    y_t, y_k, y_h = 2500, 5700, 8500
    Hw, Hr, Hf, yk, yb = block_H(y_h, "ktu")
    yt1 = yb + 3600
    walls = lot_walls(yb, yb, GATE, [win(3000, 5000, 1100, 2300, "JG1"), win(6700, 7900, 900, 2300, "JG2"),
                                     win(y_h + 700, y_h + 1900, 900, 2300, "JG3")]) + [
        W("W-depan", (150, y_t), (4850, y_t), "house", [win(400, 1500, tag="J1"), door(1800, 2700, +1, tag="P1"), win(3200, 4500, tag="J2")]),
        W("W-rk-ktu", (150, y_k), (XL, y_k)),
        W("W-lorong", (XL, y_k), (XL, y_h), "house", [door(5900, 6700, -1, hinge="s", tag="P3")]),
    ] + Hw
    rooms = [
        R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, 4850, 1500), -300, "Publik – dari gang, parkir 2 motor"),
        R("teras", "TERAS", "publik", box(150, 1500, 4850, 2500), -150, "Publik – pintu utama P1"),
        R("rk", "R. TAMU/KELUARGA + DAPUR", "publik", box(75, y_t, XE, y_k), 0, "Semua – ruang depan serbaguna"),
        R("kt1", "KT. UTAMA", "privat", box(75, y_k, XL, y_h), 0, "Privat – dari lorong"),
        R("foyer", "LORONG", "semi", box(XL, y_k, XE, y_h), 0, "Keluarga – ke kamar & belakang"),
    ] + Hr + [
        R("taman", "TAMAN BELAKANG", "taman", box(150, yb, 4850, yt1), -200, "Keluarga – dari pintu belakang"),
        R("servis", "AREA JEMUR & LAHAN TUMBUH", "servis", box(150, yt1, 4850, LD - 150), -300, "Keluarga – jemur, tandon, cadangan ruang"),
    ]
    furn = [
        F("sofa", 230, 2800, 800, 1700, 800, "e", "sofa"),
        F("table", 1400, 3550, 500, 800, 420),
        F("table", 2400, 3700, 900, 700, 750, None, "meja makan"),
        F("stool", 2450, 3280, 380, 380, 650), F("stool", 2900, 3280, 380, 380, 650),
        F("fridge", 500, y_k - 725, 650, 650, 1700, "s", "kulkas"),
        F("counter", 1250, y_k - 675, 1900, 600, 850, "s", "meja dapur"),
        F("bed", 1250, y_h - 2150, 1600, 2000, 450, "s", "1600x2000"),
        F("nightstand", 780, y_h - 475, 450, 400, 500, "s"), F("nightstand", 2900, y_h - 475, 450, 400, 500, "s"),
        F("wardrobe", 150, y_k + 100, 600, 1100, 2100, "e"),
    ] + Hf + [
        F("tank", 3900, LD - 1050, 900, 900, 1100, None, "tandon 550 L"),
    ]
    return dict(
        id="l36", name="Tipe 46 · ringkas", area=46, kt="2 KT, ruang depan serbaguna, taman belakang, parkir 2 motor",
        desc="Tanpa taman dalam: rumah ringkas 2 kamar; taman belakang + jemur menyatu, sisa lahan untuk tumbuh.",
        walls=walls, rooms=rooms, furn=furn,
        garden=dict(tree=(900, yb + 2600, 650), pond=[(2600, yb + 900), (3800, yb + 900), (3800, yb + 1800), (2600, yb + 1800)],
                    stones=[(2200, yb + 2300), (2700, yb + 2600)], shrubs=[(350, yb + 600, 180), (4500, yb + 3200, 180)],
                    gravel=[150, yb + 3000, 1700, yt1 - 75], sr=(1800, yb + 1200)),
        site=gang_site(
            floors=[[75, y_t, XE, yk], [2100, yk, XE, yb]],
            taman=[150, yb + 75, 4850, yt1], build_end=yb, rear=dict(y0=yt1, kind="tumbuh", label="jemur & lahan tumbuh"),
            yards=[[150, yt1, 4850, LD - 150, "grass"], [150, yk + 75, 2025, yb + 75, "concrete"]],
            gables=[gable(1200, 7100), gable(7100, yb + 300)],
            flats=[],
            ceilings=[[75, y_t, XE, yk], [2100, yk, XE, yb]],
            accent=[1700, 2850], kisi=[3200, 4500],
            pots=[[1550, 2200, 150, 850], [3000, 2200, 150, 800]],
            rugs=[[1100, 2900, 2000, 4500]],
            tour=[['Gang', 2500, -3600, 0, 0], ['Teras', 2600, 1900, 0, 0.05], ['Ruang depan', 3300, 2900, 0, -0.15],
                  ['Lorong', 4250, 6000, 0, -0.1], ['KT. Utama', 3000, 6200, 180, -0.15], ['KT. Anak', 3000, y_h + 1800, -90, -0.2],
                  ['KM', 4250, yk + 500, 90, -0.2], ['Taman belakang', 2500, yb + 2800, 180, -0.2], ['Lahan tumbuh', 2500, LD - 600, 180, -0.1]],
            grid_x=[0, 2100, XL, LW], grid_y=[0, 1500, y_t, y_k, y_h, yk, yb, LD],
            lab={'foyer': (4260, 7000), 'hall': (4260, y_h + 2000), 'km': (2850, yk + 700), 'kt1': (1700, 7000)},
        ),
    )


# ============================ L27: 1 KT minimal ============================
def mk_l27():
    y_t, y_h = 2500, 5800
    Hw, Hr, Hf, yk, yb = block_H(y_h, "rk", kt_id="kt1", kt_name="KT. UTAMA", big_bed=True)
    yt1 = yb + 3600
    walls = lot_walls(yb, yb, GATE, [win(3000, 5000, 1100, 2300, "JG1"), win(y_h + 700, y_h + 1900, 900, 2300, "JG2")]) + [
        W("W-depan", (150, y_t), (4850, y_t), "house", [win(400, 1500, tag="J1"), door(1800, 2700, +1, tag="P1"), win(3200, 4500, tag="J2")]),
    ] + Hw
    rooms = [
        R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, 4850, 1500), -300, "Publik – dari gang, parkir 2 motor"),
        R("teras", "TERAS", "publik", box(150, 1500, 4850, 2500), -150, "Publik – pintu utama P1"),
        R("rk", "R. SERBAGUNA + DAPUR", "publik", box(75, y_t, XE, y_h), 0, "Semua – tamu, keluarga, makan, masak"),
    ] + Hr + [
        R("taman", "TAMAN BELAKANG", "taman", box(150, yb, 4850, yt1), -200, "Keluarga – dari pintu belakang"),
        R("servis", "JEMUR & LAHAN TUMBUH", "servis", box(150, yt1, 4850, LD - 150), -300, "Keluarga – jemur, cadangan tambah kamar"),
    ]
    furn = [
        F("sofa", 230, 2800, 800, 1700, 800, "e", "sofa"),
        F("table", 1400, 3550, 500, 800, 420),
        F("table", 2400, 3800, 900, 700, 750, None, "meja makan"),
        F("stool", 2450, 3380, 380, 380, 650), F("stool", 2900, 3380, 380, 380, 650),
        F("fridge", 500, y_h - 725, 650, 650, 1700, "s", "kulkas"),
        F("counter", 1250, y_h - 675, 1900, 600, 850, "s", "meja dapur"),
    ] + Hf + [
        F("tank", 3900, LD - 1050, 900, 900, 1100, None, "tandon 550 L"),
    ]
    return dict(
        id="l27", name="Tipe 33 · tumbuh", area=33, kt="1 KT, ruang serbaguna, taman belakang, parkir 2 motor",
        desc="Rumah inti 1 kamar yang bisa tumbuh ke belakang; taman + jemur menyatu di belakang.",
        walls=walls, rooms=rooms, furn=furn,
        garden=dict(tree=(900, yb + 2600, 650), pond=[(2600, yb + 900), (3800, yb + 900), (3800, yb + 1800), (2600, yb + 1800)],
                    stones=[(2200, yb + 2300), (2700, yb + 2600)], shrubs=[(350, yb + 600, 180), (4500, yb + 3200, 180)],
                    gravel=[150, yb + 3000, 1700, yt1 - 75], sr=(1800, yb + 1200)),
        site=gang_site(
            floors=[[75, y_t, XE, yk], [2100, yk, XE, yb]],
            taman=[150, yb + 75, 4850, yt1], build_end=yb, rear=dict(y0=yt1, kind="tumbuh", label="jemur & lahan tumbuh"),
            yards=[[150, yt1, 4850, LD - 150, "grass"], [150, yk + 75, 2025, yb + 75, "concrete"]],
            gables=[gable(1200, 5900), gable(5700, yb + 300)],
            flats=[],
            ceilings=[[75, y_t, XE, yk], [2100, yk, XE, yb]],
            accent=[1700, 2850], kisi=[3200, 4500],
            pots=[[1550, 2200, 150, 850], [3000, 2200, 150, 800]],
            rugs=[[1100, 2900, 2000, 4500]],
            tour=[['Gang', 2500, -3600, 0, 0], ['Teras', 2600, 1900, 0, 0.05], ['Ruang serbaguna', 3300, 2900, 0, -0.15],
                  ['KT. Utama', 3000, y_h + 1800, -90, -0.2], ['KM', 4250, yk + 500, 90, -0.2], ['Taman belakang', 2500, yb + 2800, 180, -0.2],
                  ['Lahan tumbuh', 2500, LD - 600, 180, -0.1]],
            grid_x=[0, 2100, XL, LW], grid_y=[0, 1500, y_t, y_h, yk, yb, LD],
            lab={'hall': (4260, y_h + 2000), 'km': (2850, yk + 700)},
        ),
    )


DESIGNS = {d["id"]: d for d in (mk_l60(), mk_l45(), mk_l36(), mk_l27())}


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
