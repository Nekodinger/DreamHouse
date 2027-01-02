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
GATE = (3300, 4850)
import math as _m


def gang_site(**kw):
    s = dict(lot=[LW, LD], lamps=[1500, 3500], ftree=[450, 1150], motors=[1150, 1950], septic=[2700, 700], teras=[150, LW - 150],
             front_txt="GANG AKSES — SISI DEPAN 5 m MENGHADAP SELATAN", north_deg=0, lot_txt="5 × 20 m",
             gang_txt="gang 1 m di sisi barat (dinding barat berjendela)",
             tapak="Lahan 5 × 20 m di belakang ruko; akses lewat gang 1 m di sisi barat → material dilangsir manual (gerobak)")
    s.update(kw)
    return s


KIBLAT = 295   # arah kiblat dari Jakarta ± 295° (barat laut-barat)


def build(id, name, kt, desc, front, rows, dd, simple=False):
    """front: ('sep', y1) tamu+WC tamu+foyer terpisah | ('living', y1) ruang depan serbaguna.
    rows: [(kind, depth)] kind 'ktu' | 'kta' | 'rk' | 'kolam' (kolam ikan beratap kaca + dek kayu tempat sholat,
    diapit dua kamar yang mendapat cahaya siang dari atap kaca).
    Lalu DAPUR + MAKAN paling belakang + KM pojok barat, pintu belakang ke area jemur & cuci."""
    y_t, y_f = 2500, front[1]
    walls = [W("W-depan", (150, y_t), (4850, y_t), "house",
               [win(400, 1500, tag="J1"), door(1800, 2700, +1, tag="P1")] +
               ([door(3850, 4650, +1, hinge="e", tag="P2")] if front[0] == "sep" else [win(3200, 4500, tag="J2")]))]
    rooms = [R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, 4850, 1500), -300, "Publik – dari gang, parkir 2 motor"),
             R("teras", "TERAS", "publik", box(150, 1500, 4850, 2500), -150,
               "Publik – pintu tamu P1 & pintu keluarga P2" if front[0] == "sep" else "Publik – pintu utama P1")]
    furn = []
    gw = [win(2900, y_f - 500, 1100, 2300, "JG")]
    tour = [['Gang', 2500, -3600, 0, 0], ['Teras', 2600, 1900, 0, 0.05]]
    lab = {}
    if front[0] == "sep":
        walls += [W("W-lorong-dpn", (XL, y_t), (XL, y_f), "house", [door(3000, 3800, +1, tag="P3")]),
                  W("W-wc-1", (2200, y_f - 1400), (2200, y_f), "house", [door(y_f - 1250, y_f - 450, -1, hinge="s", head=2100, tag="P5")]),
                  W("W-wc-2", (2200, y_f - 1400), (XL, y_f - 1400))]
        rooms += [R("tamu", "R. TAMU", "publik", box(75, y_t, XL, y_f).difference(box(2200, y_f - 1400, XL, y_f)), 0, "Tamu – dari teras P1, tidak masuk area keluarga"),
                  R("wctamu", "WC TAMU", "publik", box(2200, y_f - 1400, XL, y_f), -30, "Tamu – dari ruang tamu"),
                  R("foyer", "FOYER", "semi", box(XL, y_t, XE, y_f), 0, "Keluarga – dari teras P2; P3 terkunci ke ruang tamu")]
        furn += [F("sofa", 230, 2900, 800, 1700, 800, "e", "sofa"),
                 F("toilet", 3050, y_f - 675, 380, 600, 400, "s"), F("sink", 2350, y_f - 425, 450, 350, 850, "s"),
                 F("cabinet", 4500, 3450, 300, 1200, 1000, "w", "rak sepatu")]
        tour += [['R. Tamu', 1800, 3000, 0, -0.15], ['Foyer', 4250, 3000, 0, -0.05]]
        lab["foyer"] = (4260, y_f - 900)
    else:
        rooms += [R("rk0", "R. TAMU/KELUARGA", "publik", box(75, y_t, XE, y_f), 0, "Semua – ruang depan; tamu cukup sampai sini")]
        furn += ([F("table", 700, 3500, 900, 600, 330, None, "meja lesehan")] if simple else
                 [F("sofa", 230, 2800, 800, 1700, 800, "e", "sofa"), F("table", 1400, 3550, 500, 800, 420),
                  F("cabinet", 2300, y_f - 475, 1200, 400, 600, "s", "rak buku/TV")])
        tour += [['Ruang depan', 3300, 2900, 0, -0.15]]
    y = y_f; nk = 0; kol = None; bnds = [y_f]
    nkta = sum(1 for k, _ in rows if k == "kta")
    kinds = [k for k, _ in rows]
    for ri, (kind, dep) in enumerate(rows):
        y0, y1 = y, y + dep
        after_kol = ri > 0 and kinds[ri - 1] == "kolam"
        before_kol = ri + 1 < len(kinds) and kinds[ri + 1] == "kolam"
        glaze = [win(450, 3250, 1000, 2400, "JK")]          # kaca ke kolam (cahaya siang ke kamar)
        if kind == "kolam":
            kol = (y0, y1)
            walls.append(W(f"W-kolam{y0}-dpn", (150, y0), (XL, y0), "house", glaze))
            walls.append(W(f"W-kolam-lorong", (XL, y0), (XL, y1), "house", [slide(y0 + 250, y1 - 50)]))
            rooms.append(R("taman", "KOLAM & TEMPAT SHOLAT", "taman", box(75, y0, XL, y1), -200,
                           "Keluarga – dek kayu di atas kolam, atap kaca; dari lorong"))
            rooms.append(R(f"lor{y0}", "LORONG", "semi", box(XL, y0, XE, y1), 0, "Keluarga – dinding kaca ke kolam"))
            lab[f"lor{y0}"] = (4260, (y0 + y1) / 2)
            tour.append(['Dek sholat', 4250, y0 + 850, 90, -0.3])
        elif kind in ("ktu", "kta"):
            walls.append(W(f"W-{kind}{y0}-dpn", (150, y0), (XL, y0), "house", glaze if after_kol else []))
            dy = (y1 - 1000, y1 - 200) if before_kol else (y0 + 200, y0 + 1000)
            walls.append(W(f"W-lorong{y0}", (XL, y0), (XL, y1), "house", [door(*dy, -1, hinge="s", tag="P4")]))
            gw.append(win(y0 + 500, y1 - 600, 900, 2300, "JG"))
            if kind == "ktu":
                rid, nm = "kt1", "KT. UTAMA"
                if simple:
                    furn += [F("bed", 230, y0 + 100, 2000, 1600, 450, "e", "1600x2000", rot=True),
                             F("wardrobe", 2300, y1 - 580, 1200, 500, 2100, "s"),
                             F("prayer", 2350, y0 + 1100, 1100, 700, 20, "w", "pojok sholat")]
                elif before_kol:   # kepala ranjang di dinding selatan, kaki menghadap kaca kolam
                    furn += [F("bed", 230, y0 + 550, 2000, 1600, 450, "e", "1600x2000", rot=True),
                             F("nightstand", 230, y0 + 100, 400, 420, 500, "e"), F("nightstand", 230, y0 + 2180, 400, 420, 500, "e"),
                             F("wardrobe", 2300, y0 + 80, 1200, 550, 2100, "n")]
                else:
                    furn += [F("bed", 1250, y1 - 2150, 1600, 2000, 450, "s", "1600x2000"),
                             F("nightstand", 780, y1 - 475, 450, 400, 500, "s"), F("nightstand", 2900, y1 - 475, 450, 400, 500, "s"),
                             F("wardrobe", 150, y0 + 100, 600, 1100, 2100, "e")]
            else:
                nk += 1; rid, nm = f"kt{nk + 1}", "KT. ANAK" + (f" {nk}" if nkta > 1 else "")
                furn += [F("bed", 150, y0 + 150, 1000, 2000, 450, "s", "1000x2000"),
                         F("desk", 1400, y0 + 100, 800, 500, 750, "n", "meja belajar"),
                         F("wardrobe", 2250, y1 - 630, 1200, 550, 2100, "s")]
            rooms.append(R(rid, nm, "privat", box(75, y0, XL, y1), 0, "Privat – dari lorong" + (", cahaya dari kolam" if after_kol or before_kol else "")))
            rooms.append(R(f"lor{y0}", "LORONG", "semi", box(XL, y0, XE, y1), 0, "Keluarga – jalur ke belakang"))
            lab[f"lor{y0}"] = (4260, (y0 + y1) / 2)
            tour.append([nm.title().replace("Kt.", "KT."), 3000, (y1 - 300) if not before_kol else (y0 + 2300), 180 if not before_kol else 0, -0.15])
        else:   # ruang keluarga selebar rumah
            walls.append(W(f"W-rk{y0}-dpn", (150, y0), (XL, y0), "house", glaze if after_kol else []))
            gw.append(win(y0 + 400, y1 - 400, 1100, 2300, "JG"))
            rooms.append(R("rk", "R. KELUARGA", "semi", box(75, y0, XE, y1), 0, "Keluarga – pusat rumah"))
            furn += [F("sofa", 230, y0 + 400, 800, 1900, 800, "e", "sofa"), F("table", 1400, y0 + 900, 500, 800, 420),
                     F("cabinet", 2600, y1 - 475, 900, 400, 600, "s", "rak TV")]
            tour.append(['R. Keluarga', 3200, y1 - 300, 180, -0.15])
        y = y1; bnds.append(y1)
    # dapur + makan + KM (paling belakang: asap & panas langsung keluar ke belakang)
    yk, yb = y, y + dd; yw = yk + 1800
    walls += [W("W-dapur-dpn", (150, yk), (XL, yk)),
              W("W-km-dapur", (1400, yk), (1400, yw), "house", [door(yk + 150, yk + 850, +1, hinge="s", head=2100, tag="P5")]),
              W("W-km-blk", (150, yw), (1400, yw)),
              W("W-belakang", (150, yb), (4850, yb), "house", [win(1600, 3300, 1100, 2200, "J6"), door(4080, 4830, +1, hinge="e", tag="P6")])]
    gw.append(hwin(yk + 300, yk + 1500, "JA"))
    rooms += [R("km", "KM", "servis", box(75, yk, 1400, yw), -30, "Keluarga – dari dapur"),
              R("dapur", "DAPUR" if simple else "DAPUR + MAKAN", "servis", box(75, yk, XE, yb).difference(box(75, yk, 1400, yw)), 0,
                "Keluarga – paling belakang, asap & panas langsung keluar; pintu ke jemur")]
    furn += [F("shower", 150, yk + 1000, 700, 725, 20, None, "shower"), F("toilet", 900, yw - 675, 380, 600, 400, "s"),
             F("sink", 150, yk + 150, 350, 450, 850, "e"),
             F("counter", 1500, yb - 675, 1900, 600, 850, "s", "meja dapur"), F("fridge", 3420, yb - 725, 620, 650, 1700, "s", "kulkas"),
             ] + ([] if simple else [F("table", 2200, yk + 250, 900, 650, 750, None, "meja makan"),
             F("stool", 2250, yk + 950, 380, 380, 650), F("stool", 2700, yk + 950, 380, 380, 650),
             F("stool", 3130, yk + 380, 380, 380, 650)])
    tour += [['Dapur', 4250, yk + 300, 180, -0.2]]
    lab.update({"km": (780, yk + 500), "dapur": (2700, yb - 1050)})
    # area jemur & cuci (sisa lahan belakang, secukupnya)
    if simple:
        yt1 = yb + 75 + 2200
        rooms.append(R("taman", "TAMAN & JEMUR", "taman", box(150, yb, 4850, yt1), -200, "Keluarga – langsung dari dapur"))
        rooms.append(R("servis", "CADANGAN TAMBAH KAMAR", "servis", box(150, yt1, 4850, LD - 150), -300, "Nanti – perluasan bertahap"))
    else:
        rooms.append(R("servis", "JEMUR & CUCI", "servis", box(150, yb, 4850, LD - 150), -300, "Keluarga – langsung dari dapur"))
    furn += [F("washer", 1300, yb + 150, 600, 600, 850, "n", "mesin cuci"),
             F("tank", 150, (yb + 1300) if simple else (LD - 1050), 900, 900, 1100, None, "tandon 550 L")]
    tour += [['Jemur & cuci', 2500, LD - 400, 180, -0.15]]
    # atap pelana per ± 6 m, kolam beratap kaca (dak tepi + kaca laminated, louvre di sisi)
    def segs(a, b):
        L = b - a; n = max(1, _m.ceil(L / 6200)); cuts = [a]
        inner = [v for v in bnds if a + 1500 < v < b - 1500]
        for i in range(1, n):
            tgt = a + L * i / n; cuts.append(min(inner, key=lambda v: abs(v - tgt)) if inner else tgt)
        return cuts + [b]
    if kol:
        cs = segs(1200, kol[0] + 150); cs2 = segs(kol[1] - 150, yb + 300)
        gables = [gable(cs[i], cs[i + 1]) for i in range(len(cs) - 1)] + [gable(cs2[i], cs2[i + 1]) for i in range(len(cs2) - 1)]
        flats = [dict(x0=150, x1=4850, y0=kol[0], y1=kol[1], z=3650, sky=[300, kol[0] + 120, 4700, kol[1] - 120], kolam=True)]
        floors = [[75, y_t, XE, kol[0]], [XL, kol[0], XE, kol[1]], [75, kol[1], XE, yb]]
        ceil = [[75, y_t, XE, kol[0]], [75, kol[1], XE, yb]]
        k0, k1 = kol; m = k0 + 850
        garden = dict(tree=(4550, LD - 450, 300), pond=[(250, k0 + 200), (3450, k0 + 200), (3450, k1 - 200), (250, k1 - 200)],
                      deck=dict(x0=450, x1=2450, y0=k0 + 380, y1=k1 - 380, z=380, bridge=[2450, k0 + 500, 3600, k0 + 1200], kiblat=KIBLAT),
                      stones=[], shrubs=[(300, k0 + 150, 130), (3350, k1 - 150, 130)],
                      gravel=[150, k0 + 75, 900, k0 + 140], sr=(3300, LD - 500))
    else:
        cs = segs(1200, yb + 300); gables = [gable(cs[i], cs[i + 1]) for i in range(len(cs) - 1)]
        flats, floors, ceil = [], [[75, y_t, XE, yb]], [[75, y_t, XE, yb]]
        garden = dict(tree=(4450, yt1 - 500, 350), pond=[(3000, yt1 - 700), (3700, yt1 - 700), (3700, yt1 - 250), (3000, yt1 - 250)],
                      stones=[], shrubs=[(2600, yt1 - 250, 140)], gravel=[2200, yt1 - 300, 2900, yt1 - 80], sr=(2500, yt1 - 500))
    walls = lot_walls(yb, yb, GATE, gw) + walls
    d = dict(id=id, name=name, area=0, kt=kt, desc=desc, walls=walls, rooms=rooms, furn=furn, garden=garden,
             site=gang_site(floors=floors, taman=[75, kol[0], XL, kol[1]] if kol else [150, yb + 75, 4850, yt1], build_end=yb,
                            kolam=bool(kol), simple=simple,
                            rear=dict(y0=yb + 75, kind="servis", label="jemur & cuci") if kol else dict(y0=yt1, kind="tumbuh", label="cadangan tambah kamar"),
                            yards=[[150, yb + 75, 4850, LD - 150, "concrete"]] if kol else [[150, yt1, 4850, LD - 150, "grass"]],
                            gables=gables, flats=flats, ceilings=ceil,
                            accent=[3700, 4850] if front[0] == "sep" else [1700, 2850], kisi=[400, 1500] if front[0] == "sep" else [3200, 4500],
                            pots=[] if simple else [[1550, 2200, 150, 850], [3300 if front[0] == "sep" else 3000, 2200, 150, 800]],
                            rugs=[[700, 2900, 2500, 4500]] if simple else [[1100, 2900, 2000, 4400]], tour=tour,
                            grid_x=[0, 1400, XL, LW], grid_y=sorted(set([0, 1500, y_t] + bnds + [yb, LD])),
                            lab=lab, guest=front[0] == "sep"))
    return d


def mk_l20():
    """Rumah sangat sederhana 5 × 20: blok 4,85 × 5,3 m di TENGAH lahan (cahaya & udara dari depan dan belakang),
    fondasi siap 2 lantai. Depan: R. serbaguna; belakang: KT (jendela ke gang) | dapur + KM (pintu ke taman & jemur)."""
    import designs_wide as WD
    depth = 5400; y0 = round((LD - depth) / 2 / 50) * 50; yk = y0 + 2500; y1 = y0 + depth
    xk, xm, ym = 2600, 3450, yk + 1600
    lw = WD.lot_walls(LW, LD, y1, (LW - 1700, LW - 300), start=y0)
    for w in lw:
        if w["id"] == "W-kiri": w["openings"] = [win(y0 + 700, yk - 700, 1000, 2300, "JG1")]
    walls = lw + [
        W("W-depan", (150, y0), (4850, y0), "house", [win(500, 1600, tag="J1"), door(1900, 2700, +1, tag="P1"), win(3300, 4300, tag="J2")]),
        W("W-sb-blk", (150, yk), (4850, yk), "house", [door(1750, 2500, +1, hinge="e", tag="P4"), door(xk + 80, xm - 80, +1, tag="P3")]),
        W("W-kt-dapur", (xk, yk), (xk, y1)),
        W("W-km-dapur", (xm, yk), (xm, ym), "house", [door(yk + 700, ym - 80, -1, head=2100, tag="P5")]),
        W("W-km-blk", (xm, ym), (4850, ym)),
        W("W-belakang", (150, y1), (4850, y1), "house", [win(500, 1700, tag="J4"), door(xk + 150, xk + 900, +1, tag="P6"), win(3300, 4500, 1100, 2200, "J6")]),
    ]
    rooms = [
        R("halaman", "HALAMAN DEPAN + PARKIR", "luar", box(150, 150, 4850, y0 - 900), -300, "Publik – parkir motor, taman depan, cahaya"),
        R("teras", "TERAS", "publik", box(150, y0 - 900, 4850, y0), -150, "Publik – pintu utama"),
        R("rk", "R. SERBAGUNA", "semi", box(75, y0, XE, yk), 0, "Tamu & keluarga – jendela depan & gang"),
        R("kt1", "KAMAR TIDUR", "privat", box(75, yk, xk, y1), 0, "Privat – dari serbaguna; pojok sholat"),
        R("km", "KM/WC", "servis", box(xm, yk, XE, ym), -30, "Keluarga – dari dapur"),
        R("dapur", "DAPUR", "servis", box(xk, yk, XE, y1).difference(box(xm, yk, XE, ym)), 0, "Keluarga – pintu belakang ke taman & jemur"),
        R("taman", "TAMAN & JEMUR", "taman", box(150, y1, 4850, LD - 150), -200, "Keluarga – cahaya & udara belakang; cadangan tambah ruang"),
    ]
    furn = [
        F("table", 700, y0 + 900, 900, 600, 330, None, "meja lesehan"),
        F("bed", 150, y1 - 2075, 1600, 2000, 450, "s", "1600x2000"),
        F("wardrobe", 1800, y1 - 630, 700, 550, 2100, "s"),
        F("prayer", 1800, yk + 850, 650, 1050, 20, "w", "pojok sholat"),
        F("toilet", XE - 75 - 600, ym - 455, 600, 380, 400, "w"), F("sink", xm + 100, yk + 100, 450, 400, 850, "n"),
        F("shower", XE - 75 - 600, yk + 75, 600, 700, 20, None, "shower"),
        F("counter", xm + 100, y1 - 675, XE - 75 - xm - 100, 600, 850, "s", "meja dapur"),
        F("fridge", XE - 75 - 600, yk - 725, 600, 650, 1700, "s", "kulkas"),
        F("washer", 4100, y1 + 200, 600, 600, 850, "n", "mesin cuci"),
        F("tank", 150, LD - 1050, 900, 900, 1100, None, "tandon 550 L"),
    ]
    d = dict(id="l20", name="Tipe 26 · sangat sederhana", area=0, kt="1 KT + pojok sholat, ruang serbaguna, dapur + KM, parkir motor",
             desc="Rumah inti paling hemat (< Rp 200 jt): blok di tengah lahan sehingga cahaya & udara masuk dari depan, belakang dan jendela gang; "
                  "fondasi footplat + sloof + kolom 20/20 sudah disiapkan untuk lantai 2.",
             walls=walls, rooms=rooms, furn=furn,
             garden=dict(tree=(4350, LD - 900, 450), pond=[(2000, LD - 1100), (2800, LD - 1100), (2800, LD - 650), (2000, LD - 650)],
                         stones=[], shrubs=[(700, y0 - 1400, 160)], gravel=[3000, LD - 800, 3700, LD - 300], sr=(3300, 700)),
             site=gang_site(floors=[[75, y0, XE, y1]], taman=[150, y1 + 75, 4850, LD - 150], build_end=y1, simple=True, siap2=True,
                            rear=dict(y0=y1 + 75, kind="taman", label="taman & jemur"), yards=[], teras=[150, 4850],
                            motors=[1150, 1950], gables=[gable(y0 - 1000, yk + 150), gable(yk - 150, y1 + 400)], flats=[], ceilings=[[75, y0, XE, y1]],
                            accent=[1800, 2800], kisi=[3100, 4400], pots=[], rugs=[[300, y0 + 300, 2600, yk - 300]],
                            tour=[['Gang', 2500, -3600, 0, 0], ['Teras', 2300, y0 - 450, 0, 0.05], ['R. Serbaguna', 3500, y0 + 300, 0, -0.15],
                                  ['Kamar tidur', 2200, yk + 300, 180, -0.2], ['Dapur', 3200, yk + 300, 0, -0.2], ['Taman & jemur', 2500, LD - 400, 180, -0.15]],
                            grid_x=[0, xk, xm, LW], grid_y=[0, y0 - 900, y0, yk, ym, y1, LD], lab={}))
    return d


DESIGNS = {d["id"]: d for d in (
    build("l60", "Tipe 80 · tamu terpisah", "2 KT + R. keluarga, foyer keluarga, WC tamu, kolam + tempat sholat",
          "Tamu berhenti di ruang tamu depan (pintu sendiri + WC tamu); keluarga lewat foyer. Kolam berdek sholat beratap kaca menerangi 2 kamar.",
          ("sep", 5100), [("ktu", 2900), ("kolam", 2500), ("kta", 2500), ("rk", 2500)], 2700),
    build("l45", "Tipe 80 · 3 kamar", "3 KT, ruang depan serbaguna, kolam + tempat sholat",
          "Tiga kamar; kolam berdek sholat beratap kaca di antara KT utama dan KT anak; dapur paling belakang.",
          ("living", 5300), [("ktu", 2900), ("kolam", 2400), ("kta", 2500), ("kta", 2400)], 2700),
    build("l36", "Tipe 80 · 2 kamar + R. keluarga", "2 KT, ruang tamu depan + R. keluarga belakang, kolam + tempat sholat",
          "Ruang tamu di depan, R. keluarga dekat dapur; kolam berdek sholat beratap kaca menerangi kedua kamar.",
          ("living", 5400), [("ktu", 2900), ("kolam", 2500), ("kta", 2600), ("rk", 2500)], 2600),
    build("l27", "Tipe 80 · 2 kamar lapang", "2 KT lapang, ruang depan luas, kolam + tempat sholat",
          "Paling sederhana: 2 kamar lapang mengapit kolam berdek sholat; ruang depan luas; dapur + makan lega di belakang.",
          ("living", 5900), [("ktu", 3300), ("kolam", 2700), ("kta", 3000)], 3100),
    mk_l20(),
)}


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
