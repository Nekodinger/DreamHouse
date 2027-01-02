"""Pembangun desain untuk lahan lebar (muka lebar, kiri-kanan tembok tetangga): 11 × 10 m dan 7,5 × 9,2 m.

Konsep (tiap lahan): halaman + teras di depan; baris depan = ruang tamu/keluarga (+ carport / KT utama / ruang tamu
terpisah di pita kanan); baris tengah = KT A | KOLAM IKAN beratap kaca + dek kayu tempat sholat (+ jalur jalan di tepi
kolam) | KT B — kedua kamar mendapat cahaya siang langsung dari kolam; baris belakang = dapur + makan + KM, pintu ke
area jemur terbuka (pita kanan) sehingga asap & panas langsung keluar.
Rumah sangat sederhana: blok memanjang selebar lahan di TENGAH kedalaman lahan (cahaya & udara dari depan dan
belakang), fondasi siap 2 lantai.
Satuan mm; x = lebar (0 = kiri), y = kedalaman dari muka (0).
"""
from shapely.geometry import box
import math as _m

T = 150
KIBLAT = 295


def W(id, a, b, kind="house", openings=None, h=None):
    return dict(id=id, a=a, b=b, kind=kind, t=T, openings=openings or [], h=h)


def win(s, e, sill=900, head=2400, tag="J"):
    return dict(type="window", s=s, e=e, sill=sill, head=head, tag=tag)


def hwin(s, e, tag="JA"):
    return dict(type="highwin", s=s, e=e, sill=1900, head=2600, tag=tag)


def door(s, e, swing, hinge="s", leaves=1, head=2400, tag="P"):
    return dict(type="door", s=s, e=e, leaves=leaves, swing=swing, hinge=hinge, head=head, tag=tag)


def R(id, name, zone, poly, lvl, akses):
    return dict(id=id, name=name, zone=zone, poly=poly, lvl=lvl, akses=akses)


def F(k, x, y, w, d, h, face=None, label=None, **kw):
    f = dict(k=k, x=x, y=y, w=w, d=d, h=h, mat="", **kw)
    if face: f["face"] = face
    if label: f["label"] = label
    return f


def gable(y0, y1, x0, x1, eave=3450):
    return dict(x0=x0, x1=x1, y0=y0, y1=y1, ridge=(y0 + y1) / 2, eave_z=eave)


def lot_walls(LW, LD, end, gate, start=1100, right_party=True):
    XE = LW - 75
    right = [W("W-pagar-samping-kanan-depan", (XE, 75), (XE, start), "fence_side", h=1800),
             W("W-kanan", (XE, start), (XE, end), "party"),
             W("W-pagar-samping-kanan-blk", (XE, end), (XE, LD - 75), "fence_side", h=2200)] if right_party else \
            [W("W-pagar-samping-kanan", (XE, 75), (XE, LD - 75), "fence_side", h=2200)]
    return [
        W("W-pagar-samping-kiri-depan", (75, 75), (75, start), "fence_side", h=1800),
        W("W-kiri", (75, start), (75, end), "party"),
        W("W-pagar-samping-kiri-blk", (75, end), (75, LD - 75), "fence_side", h=2200)] + right + [
        W("PAGAR-DEPAN", (150, 75), (LW - 150, 75), "fence_front", [dict(type="gate", s=gate[0], e=gate[1])], h=1800),
        W("PAGAR-BELAKANG", (150, LD - 75), (LW - 150, LD - 75), "fence_rear", h=2200),
    ]


def site(LW, LD, lotinfo, **kw):
    s = dict(lot=[LW, LD], lamps=[LW * .3, LW * .7], ftree=[450, 700], motors=[], septic=[LW - 2200, 500], **lotinfo)
    s.update(kw)
    return s


def build_wide(id, name, kt, desc, LW, LD, lotinfo, y_t, rows, bands, front_b="carport", dd_table=True):
    """rows = (y1, y2, yb): batas baris depan/tengah/belakang. bands = (xa, xb): KT A | kolam+jalur | KT B."""
    y1, y2, yb = rows
    xa, xb = bands
    XE = LW - 75
    xw = xb - 1000                      # jalur jalan di tepi kolam (xw..xb)
    carport = front_b == "carport"
    walls, rooms, furn = [], [], []
    yhal = y_t - 800                    # teras dalam 0,8–1 m
    # ---------- depan ----------
    fw = [win(500, 1600, tag="J1"), door(2100, 2900, +1, tag="P1" if front_b != "tamu" else "P2")]
    if front_b in ("kt", "wide"):
        fw.append(win(xb + 500, XE - 500, tag="J2"))
    elif front_b == "tamu":
        fw.append(door(xb + 300, xb + 1100, +1, tag="P1")); fw.append(win(xb + 1400, XE - 350, tag="J2"))
    walls.append(W("W-depan", (150, y_t), (xb if carport else LW - 150, y_t), "house", fw))
    if carport:
        walls.append(W("W-rk-carport", (xb, y_t), (xb, y1), "house", [win(y_t + 500, y1 - 500, tag="J3")]))
    elif front_b == "kt":
        walls.append(W("W-rk-ktu", (xb, y_t), (xb, y1), "house", [door(y1 - 950, y1 - 150, +1, hinge="e", tag="P4")]))
    elif front_b == "tamu":
        walls.append(W("W-rk-tamu", (xb, y_t), (xb, y1), "house", [door(y1 - 950, y1 - 150, -1, hinge="e", tag="P3")]))
    rooms += [R("halaman", "HALAMAN DEPAN", "luar", box(150, 150, xb if carport else LW - 150, yhal), -300, "Publik – dari jalan/gang"),
              R("teras", "TERAS", "publik", box(150, yhal, xb if carport else LW - 150, y_t), -150, "Publik – pintu utama")]
    rooms.append(R("rk0", "R. KELUARGA" if front_b == "tamu" else "R. TAMU/KELUARGA", "semi" if front_b == "tamu" else "publik",
                   box(75, y_t, XE if front_b == "wide" else xb, y1), 0, "Keluarga – pintu P2" if front_b == "tamu" else "Semua – tamu cukup sampai sini"))
    furn += [F("sofa", 230, y_t + 250, 800, min(1900, y1 - y_t - 500), 800, "e", "sofa"),
             F("table", 1400, y_t + 700, 500, 800, 420), F("cabinet", xa + 250, y1 - 475, 1100, 400, 600, "s", "rak TV")]
    if carport:
        rooms.append(R("carport", "CARPORT", "luar", box(xb, 150, LW - 150, y1), -250, "Publik – mobil/motor"))
        furn.append(F("car", xb + (LW - 150 - xb - 1750) / 2, 230, 1750, min(4400, y1 - 75 - 250), 1500, "s", "mobil"))
    elif front_b == "kt":
        rooms.append(R("kt1", "KT. UTAMA", "privat", box(xb, y_t, XE, y1), 0, "Privat – dari ruang keluarga"))
        bw = XE - 75 - xb - 75
        furn += [F("bed", XE - 75 - 2000, y_t + 250, 2000, 1600, 450, "w", "1600x2000", rot=True)] if bw >= 2900 else \
                [F("bed", XE - 75 - 1600, y_t + 100, 1600, 2000, 450, "n", "1600x2000")]
        furn.append(F("wardrobe", xb + 80, y_t + 80, 550, 1000, 2100, "e"))
    elif front_b == "tamu":
        rooms.append(R("tamu", "R. TAMU", "publik", box(xb, y_t, XE, y1), 0, "Tamu – pintu sendiri P1, tidak masuk area keluarga"))
        furn += [F("sofa", XE - 75 - 800, y_t + 250, 800, min(1700, y1 - y_t - 500), 800, "w", "sofa")]
        if XE - xb >= 3000: furn.append(F("table", XE - 75 - 800 - 850, y_t + 900, 450, 700, 420))
    # ---------- tengah: KT A | kolam + dek sholat + jalur | KT B ----------
    walls += [W("W-rk-kta", (150, y1), (xa, y1), "house", [door(xa - 950, xa - 150, +1, hinge="e", tag="P4") if xa - 150 >= 2800 else door(xa - 800, xa - 100, +1, hinge="e", tag="P4")]),
              W("W-rk-kolam", (xa, y1), (xb, y1), "house", [win(xa + 150, xw - 150, 450, 2400, "JK"), door(xw + 100, xb - 100, +1, tag="P5")]),
              W("W-kta-kolam", (xa, y1), (xa, y2), "house", [win(y1 + 300, y2 - 300, 900, 2400, "JK")]),
              W("W-ktb-jalur", (xb, y1), (xb, y2), "house", [door(y1 + 150, y1 + 950, +1, tag="P4"), win(y1 + 1250, y2 - 250, 900, 2400, "JK")])]
    if not carport:
        walls.append(W("W-ktu-ktb", (xb, y1), (LW - 150, y1)))
    else:
        walls.append(W("W-carport-ktb", (xb, y1), (LW - 150, y1), "house", [win(xb + 500, XE - 500, tag="J4")]))
    rooms += [R("kt2", "KT. A", "privat", box(75, y1, xa, y2), 0, "Privat – dari ruang keluarga; cahaya dari kolam"),
              R("taman", "KOLAM & TEMPAT SHOLAT", "taman", box(xa, y1, xw, y2), -200, "Keluarga – dek kayu di atas kolam, atap kaca"),
              R("jalur", "JALUR", "semi", box(xw, y1, xb, y2), 0, "Keluarga – tepi kolam, ke dapur"),
              R("kt3", "KT. B", "privat", box(xb, y1, XE, y2), 0, "Privat – dari jalur tepi kolam; cahaya dari kolam")]
    # KT A
    wa = xa - 150
    if wa >= 2800:
        furn += [F("bed", 230, y1 + 1100, 2000, 1600, 450, "e", "1600x2000", rot=True), F("wardrobe", 150, y1 + 80, 1100, 500, 2100, "n")]
    else:
        furn += [F("bed", 150, y2 - 2075, 1500, 2000, 450, "s", "1500x2000"), F("wardrobe", 1750, y2 - 630, xa - 75 - 1750 - 20, 550, 2100, "s")]
    # KT B
    wb = XE - xb - 150
    if wb >= 2800:
        furn += [F("bed", XE - 75 - 2000, y1 + 900, 2000, 1600, 450, "w", "1600x2000", rot=True), F("wardrobe", xb + 80, y2 - 630, 1100, 550, 2100, "s")]
    else:
        furn += [F("bed", XE - 75 - 1000, y2 - 2075, 1000, 2000, 450, "s", "1000x2000"), F("desk", xb + 250, y2 - 580, 700, 500, 750, "s", "meja belajar")]
    # ---------- belakang: dapur + makan + KM | jemur terbuka ----------
    yk = y2; dd = yb - yk; yw = yk + 1800
    walls += [W("W-kta-dapur", (150, y2), (xa, y2)),
              W("W-kolam-dapur", (xa, y2), (xb, y2), "house", [win(xa + 150, xw - 150, 450, 2400, "JK"), door(xw + 100, xb - 100, +1, tag="P5")]),
              W("W-ktb-jemur", (xb, y2), (LW - 150, y2), "house", [win(xb + 400, XE - 400, tag="J5")]),
              W("W-km-dapur", (1400, yk), (1400, yw), "house", [door(yk + 150, yk + 850, +1, hinge="s", head=2100, tag="P5")]),
              W("W-km-blk", (150, yw), (1400, yw)),
              W("W-dapur-jemur", (xb, yk), (xb, yb), "house", [door(yb - 950, yb - 150, +1, hinge="e", tag="P6")]),
              W("W-belakang", (150, yb), (xb, yb), "house", [win(1600, 3200, 1100, 2200, "J6"), hwin(300, 1250)])]
    rooms += [R("km", "KM", "servis", box(75, yk, 1400, yw), -30, "Keluarga – dari dapur"),
              R("dapur", "DAPUR + MAKAN" if dd_table else "DAPUR", "servis", box(75, yk, xb, yb).difference(box(75, yk, 1400, yw)), 0,
                "Keluarga – paling belakang, pintu ke area jemur terbuka"),
              R("servis", "JEMUR & CUCI (TERBUKA)", "servis", box(xb, y2, LW - 150, LD - 150).union(box(150, yb, LW - 150, LD - 150)), -300,
                "Keluarga – dari dapur; cahaya & udara ke dapur dan KT B")]
    furn += [F("shower", 150, yk + 1000, 700, 725, 20, None, "shower"), F("toilet", 900, yw - 675, 380, 600, 400, "s"),
             F("sink", 150, yk + 150, 350, 450, 850, "e"),
             F("counter", 1500, yb - 675, 1700, 600, 850, "s", "meja dapur"), F("fridge", xw - 700, yb - 725, 620, 650, 1700, "s", "kulkas")]
    if dd_table:
        furn += [F("table", xa + 100, yk + 250, 800, 600, 750, None, "meja makan"),
                 F("stool", xa + 150, yk + 900, 380, 380, 650), F("stool", xa + 550, yk + 900, 380, 380, 650)]
    furn += [F("washer", xb + 200, y2 + 200, 600, 600, 850, "e", "mesin cuci"), F("tank", XE - 75 - 900, LD - 1050, 900, 900, 1100, None, "tandon 550 L")]
    # ---------- kolam, atap, lantai ----------
    m = y1 + 350
    garden = dict(tree=(XE - 600, y2 + 700, 350), pond=[(xa + 150, y1 + 150), (xw - 100, y1 + 150), (xw - 100, y2 - 150), (xa + 150, y2 - 150)],
                  deck=dict(x0=xa + 200, x1=xw - 300, y0=y1 + 350, y1=y2 - 350, z=380, bridge=[xw - 300, m + 150, xw, m + 850], kiblat=KIBLAT),
                  stones=[], shrubs=[(xa + 250, y2 - 250, 110)], gravel=[xa + 80, y1 + 80, xa + 600, y1 + 140], sr=(LW / 2, 700))
    floors = [[75, y_t, xb if carport else XE, y1], [75, y1, xa, y2], [xw, y1, XE, y2], [75, y2, xb, yb]]
    ceil = [[75, y_t, xb if carport else XE, y1], [75, y1, xa, y2], [xb, y1, XE, y2], [75, y2, xb, yb]]
    gables = [gable(1200, y1 + 150, 150, LW - 150), gable(y1 - 150, y2 + 150, 150, xa + 75), gable(y1 - 150, y2 + 150, xb - 75, LW - 150),
              gable(y2 - 150, yb + 300, 150, xb + 75)]
    flats = [dict(x0=xa, x1=xb, y0=y1, y1=y2, z=3650, sky=[xa + 120, y1 + 120, xb - 120, y2 - 120], kolam=True)]
    gate = (xb + 200, LW - 300) if carport else (LW - 1700, LW - 300)
    d = dict(id=id, name=name, area=0, kt=kt, desc=desc, walls=lot_walls(LW, LD, yb, gate) + walls, rooms=rooms, furn=furn, garden=garden,
             site=site(LW, LD, lotinfo, floors=floors, taman=[xa, y1, xw, y2], build_end=yb, kolam=True,
                       rear=dict(y0=yb + 75, kind="servis", label="jemur & cuci"),
                       yards=[[xb + 75, y2 + 75, LW - 150, yb + 75, "concrete"], [150, yb + 75, LW - 150, LD - 150, "concrete"]],
                       carport=[xb, 150, LW - 150, y1] if carport else None, teras=[150, xb if carport else LW - 150],
                       motors=[] if carport else [900, 1700], gables=gables, flats=flats, ceilings=ceil,
                       accent=[1700, 2700], kisi=[500, 1500], pots=[[1600, y_t - 250, 140, 800]], rugs=[[1100, y_t + 250, 2000, y1 - 300]],
                       tour=[['Jalan', LW / 2, -3600, 0, 0], ['Teras', 2200, y_t - 350, 0, 0.05], ['Ruang depan', xa, y_t + 300, 0, -0.15],
                             ['Dek sholat', xb - 500, y1 + 600, -90, -0.3], ['KT. A', xa - 400, y1 + 400, 0, -0.2], ['KT. B', xb + 400, y1 + 400, 0, -0.2],
                             ['Dapur', xw + 500, yk + 400, 180, -0.2], ['Jemur & cuci', XE - 600, yb - 300, 180, -0.15]],
                       grid_x=[0, 1400, xa, xw, xb, LW], grid_y=[0, yhal, y_t, y1, y2, yb, LD],
                       lab={'jalur': ((xw + xb) / 2, y1 + 1500), 'km': (720, yk + 500), 'dapur': (xa - 200, yb - 900)},
                       guest=front_b == "tamu"))
    if not carport: d["site"].pop("carport")
    return d


def build_simple_wide(id, name, LW, LD, lotinfo, depth, cols, park_car=False, bx=None):
    """Blok memanjang selebar lahan di tengah kedalaman: KT | R. serbaguna | dapur (+ KM di belakang).
    cols = (x1, x2): batas KT/serbaguna dan serbaguna/dapur. Fondasi siap 2 lantai."""
    XE = bx or LW - 75                 # dinding kanan rumah (bila < lebar lahan: sisa jadi jalur parkir/samping)
    side = XE < LW - 75
    y0 = round((LD - depth) / 2 / 50) * 50; y1 = y0 + depth
    x1, x2 = cols
    ykm = y1 - 1500                     # KM di belakang pita dapur
    xkm = max(x2 + 900, XE - 1450)
    walls = [W("W-depan", (150, y0), (XE if side else LW - 150, y0), "house", [win(700, x1 - 700, tag="J1"), door(x1 + 500, x1 + 1300, +1, tag="P1"),
                                                             win(x1 + 1600, x2 - 300, tag="J2"), win(x2 + 400, min(XE - 400, x2 + 1400), tag="J3")]),
             W("W-kt-sb", (x1, y0), (x1, y1), "house", [door(y1 - 950, y1 - 150, +1, hinge="e", tag="P4")]),
             W("W-sb-dapur", (x2, y0), (x2, y1), "house", [door(y1 - 1050, y1 - 250, +1, hinge="e", tag="P3")]),
             W("W-km-dapur", (xkm, ykm), (XE if side else LW - 150, ykm)),
             W("W-km-dapur2", (xkm, ykm), (xkm, y1), "house", [door(max(ykm + 250, y1 - 800), y1 - 100, -1, head=2100, tag="P5")]),
             W("W-belakang", (150, y1), (XE if side else LW - 150, y1), "house", [win(700, x1 - 700, tag="J4"), win(x1 + 500, x2 - 500, tag="J5"),
                                                                  door(x2 + 150, x2 + 950, +1, tag="P6"), hwin(xkm + 200, XE - 200)])]
    if side:
        walls.append(W("W-samping-rumah", (XE, y0), (XE, y1), "house", [win(y0 + 400, ykm - 300, tag="J7")]))
    yf = y0
    rooms = [R("halaman", "HALAMAN DEPAN + PARKIR", "luar", box(150, 150, LW - 150, yf - 900), -300, "Publik – parkir, cahaya & udara depan"),
             R("teras", "TERAS", "publik", box(150, yf - 900, LW - 150, yf), -150, "Publik – pintu utama"),
             R("kt1", "KAMAR TIDUR", "privat", box(75, y0, x1, y1), 0, "Privat – dari serbaguna; pojok sholat"),
             R("rk", "R. SERBAGUNA", "semi", box(x1, y0, x2, y1), 0, "Tamu & keluarga – jendela depan & belakang"),
             R("dapur", "DAPUR", "servis", box(x2, y0, XE, y1).difference(box(xkm, ykm, XE, y1)), 0, "Keluarga – pintu belakang ke jemur"),
             R("km", "KM/WC", "servis", box(xkm, ykm, XE, y1), -30, "Keluarga – dari dapur"),
             R("taman", "TAMAN & JEMUR", "taman", box(150, y1, LW - 150, LD - 150), -200, "Keluarga – cahaya & udara belakang, jemur, cadangan tambah ruang")]
    furn = [F("bed", 150, y0 + 150, 1600, 2000, 450, "n", "1600x2000"),
            F("prayer", 150 + 1700, y0 + 150, min(700, x1 - 75 - 1850), 1100, 20, "w", "pojok sholat"),
            F("wardrobe", 1850, y1 - 580, min(1000, x1 - 75 - 1850 - 20), 500, 2100, "s") if depth >= 3300 else F("wardrobe", 150, y0 + 2250, 550, y1 - 75 - y0 - 2250 - 20, 2100, "e"),
            F("table", x1 + 250, y0 + 1300, 900, 600, 330, None, "meja lesehan"),
            F("counter", XE - 675, y0 + 100, 600, min(1500, ykm - y0 - 250), 850, "w", "meja dapur"),
            F("fridge", x2 + 100, y0 + 100, 600, 600, 1700, "n", "kulkas"),
            F("toilet", XE - 75 - 600, y1 - 75 - 480, 600, 380, 400, "w"),
            F("sink", xkm + 150, ykm + 100, 350, 400, 850, "e"),
            F("washer", x2 + 1100, y1 + 200, 600, 600, 850, "n", "mesin cuci"),
            F("tank", 150, LD - 1050, 900, 900, 1100, None, "tandon 550 L")]
    if park_car:
        furn.append(F("car", (XE + LW - 150) / 2 - 875, 250, 1750, 4400, 1500, "s", "mobil") if side else F("car", LW - 150 - 4600, 250, 4400, 1750, 1500, "e", "mobil", rot=True))
    garden = dict(tree=(LW - 900, LD - 900, 450), pond=[(LW / 2 - 450, LD - 1000), (LW / 2 + 350, LD - 1000), (LW / 2 + 350, LD - 550), (LW / 2 - 450, LD - 550)],
                  stones=[], shrubs=[(1300, LD - 400, 150)], gravel=[LW / 2 + 500, LD - 700, LW / 2 + 1200, LD - 300], sr=(LW - 1500, 700))
    rooms[0] = R("halaman", "HALAMAN DEPAN + PARKIR", "luar", box(150, 150, XE if side else LW - 150, yf - 900), -300, "Publik – parkir, cahaya & udara depan")
    rooms[1] = R("teras", "TERAS", "publik", box(150, yf - 900, XE if side else LW - 150, yf), -150, "Publik – pintu utama")
    if side: rooms.append(R("carport", "PARKIR SAMPING", "luar", box(XE, 150, LW - 150, y1), -250, "Publik – mobil/motor (rabat beton, tanpa atap)"))
    d = dict(id=id, name=name, area=0, kt="1 KT + pojok sholat, ruang serbaguna, dapur + KM" + (", parkir mobil" if park_car else ", parkir motor"),
             desc="Rumah inti paling hemat (< Rp 200 jt): blok memanjang di tengah lahan sehingga tiap ruang dapat cahaya & udara dari depan dan "
                  "belakang; fondasi footplat + sloof + kolom 20/20 sudah disiapkan untuk lantai 2.",
             walls=lot_walls(LW, LD, y1, (LW - 3300, LW - 300) if park_car else (LW - 1700, LW - 300), start=y0, right_party=not side) + walls, rooms=rooms, furn=furn, garden=garden,
             site=site(LW, LD, lotinfo, floors=[[75, y0, XE, y1]], taman=[150, y1 + 75, LW - 150, LD - 150], build_end=y1, simple=True, siap2=True,
                       carport=[XE, 150, LW - 150, y1] if side else None,
                       rear=dict(y0=y1 + 75, kind="taman", label="taman & jemur"), yards=[], teras=[150, XE if side else LW - 150],
                       teras_x=None, motors=[] if park_car else [900, 1700], gables=[gable(y0 - 1000, y1 + 400, 150, XE + 150 if side else LW - 150)], flats=[], ceilings=[[75, y0, XE, y1]],
                       accent=[x1 + 400, x1 + 1400], kisi=[500, x1 - 500], pots=[], rugs=[[x1 + 150, y0 + 250, x2 - 150, y1 - 250]],
                       tour=[['Jalan', LW / 2, -3600, 0, 0], ['Teras', x1 + 900, y0 - 450, 0, 0.05], ['R. Serbaguna', x1 + 900, y0 + 300, 0, -0.15],
                             ['Kamar tidur', x1 - 400, y0 + 300, -90, -0.2], ['Dapur', x2 + 400, y0 + 300, 90, -0.2], ['Taman & jemur', LW / 2, LD - 400, 180, -0.15]],
                       grid_x=[0, x1, x2, xkm, LW], grid_y=[0, y0 - 900, y0, ykm, y1, LD],
                       lab={}))
    if not side: d["site"].pop("carport")
    d["site"].pop("teras_x", None)
    return d
