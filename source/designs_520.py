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


def build(id, name, kt, desc, front, rows, dd, grow=None, guest=False):
    """front: ('sep', y1) tamu+WC tamu+foyer terpisah | ('living', y1) ruang depan serbaguna.
    rows: [(kind, depth)] kind 'ktu' | 'kta' | 'rk'. Lalu DAPUR + MAKAN (dalam dd) paling belakang + KM pojok barat,
    pintu belakang langsung ke taman & jemuran. grow: panjang lahan tumbuh setelah taman (rumah tumbuh)."""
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
        rooms += [R("tamu", "R. TAMU", "publik", box(75, y_t, XL, y_f).difference(box(2200, y_f - 1400, XL, y_f)), 0, "Tamu – dari teras P1"),
                  R("wctamu", "WC TAMU", "publik", box(2200, y_f - 1400, XL, y_f), -30, "Tamu – dari ruang tamu"),
                  R("foyer", "FOYER", "semi", box(XL, y_t, XE, y_f), 0, "Keluarga – dari teras P2; P3 terkunci ke ruang tamu")]
        furn += [F("sofa", 230, 2900, 800, 1700, 800, "e", "sofa"),
                 F("toilet", 3050, y_f - 675, 380, 600, 400, "s"), F("sink", 2350, y_f - 425, 450, 350, 850, "s"),
                 F("cabinet", 4500, 3450, 300, 1200, 1000, "w", "rak sepatu")]
        tour += [['R. Tamu', 1800, 3000, 0, -0.15], ['Foyer', 4250, 3000, 0, -0.05]]
        lab["foyer"] = (4260, y_f - 900)
    else:
        rooms += [R("rk0", "R. TAMU/KELUARGA", "publik", box(75, y_t, XE, y_f), 0, "Semua – ruang depan serbaguna")]
        furn += [F("sofa", 230, 2800, 800, 1700, 800, "e", "sofa"), F("table", 1400, 3550, 500, 800, 420),
                 F("cabinet", 2300, y_f - 475, 1200, 400, 600, "s", "rak buku/TV")]
        tour += [['Ruang depan', 3300, 2900, 0, -0.15]]
    y = y_f; prev = "front"; nk = 0; seg_lor = None
    for kind, dep in rows:
        y0, y1 = y, y + dep
        if kind in ("ktu", "kta"):
            if prev != "rk0" or front[0] == "sep" or True:
                walls.append(W(f"W-{kind}{y0}-dpn", (150, y0), (XL, y0)))
            walls.append(W(f"W-lorong{y0}", (XL, y0), (XL, y1), "house", [door(y0 + 200, y0 + 1000, -1, hinge="s", tag="P4")]))
            gw.append(win(y0 + 500, y1 - 600, 900, 2300, "JG"))
            if kind == "ktu":
                rid, nm = "kt1", "KT. UTAMA"
                furn += [F("bed", 1250, y1 - 2150, 1600, 2000, 450, "s", "1600x2000"),
                         F("nightstand", 780, y1 - 475, 450, 400, 500, "s"), F("nightstand", 2900, y1 - 475, 450, 400, 500, "s"),
                         F("wardrobe", 150, y0 + 100, 600, 1100, 2100, "e")]
            else:
                nk += 1; rid, nm = f"kt{nk + 1}", "KT. ANAK" + (f" {nk}" if sum(1 for k, _ in rows if k == "kta") > 1 else "")
                furn += [F("bed", 150, y0 + 150, 1000, 2000, 450, "s", "1000x2000"),
                         F("desk", 1400, y0 + 100, 800, 500, 750, "n", "meja belajar"),
                         F("wardrobe", 2250, y1 - 630, 1200, 550, 2100, "s")]
            rooms.append(R(rid, nm, "privat", box(75, y0, XL, y1), 0, "Privat – dari lorong"))
            rooms.append(R(f"lor{y0}", "LORONG", "semi", box(XL, y0, XE, y1), 0, "Keluarga – jalur ke belakang"))
            lab[f"lor{y0}"] = (4260, (y0 + y1) / 2)
            tour.append([nm.title().replace("Kt.", "KT."), 3000, y1 - 300, 180, -0.15])
        else:   # ruang keluarga selebar rumah
            walls.append(W(f"W-rk{y0}-dpn", (150, y0), (XL, y0)))
            gw.append(win(y0 + 400, y1 - 400, 1100, 2300, "JG"))
            rooms.append(R("rk", "R. KELUARGA", "semi", box(75, y0, XE, y1), 0, "Keluarga – pusat rumah"))
            furn += [F("sofa", 230, y0 + 400, 800, 1900, 800, "e", "sofa"), F("table", 1400, y0 + 900, 500, 800, 420),
                     F("cabinet", 2600, y1 - 475, 900, 400, 600, "s", "rak TV")]
            tour.append(['R. Keluarga', 3200, y1 - 300, 180, -0.15])
        prev = kind; y = y1
    # dapur + makan + KM
    yk, yb = y, y + dd; yw = yk + 1800
    walls += [W("W-dapur-dpn", (150, yk), (XL, yk)),
              W("W-km-dapur", (1400, yk), (1400, yw), "house", [door(yk + 150, yk + 850, +1, hinge="s", head=2100, tag="P5")]),
              W("W-km-blk", (150, yw), (1400, yw)),
              W("W-belakang", (150, yb), (4850, yb), "house", [win(1600, 3300, 1100, 2200, "J6"), door(4080, 4830, +1, hinge="e", tag="P6")])]
    gw.append(hwin(yk + 300, yk + 1500, "JA"))
    rooms += [R("km", "KM", "servis", box(75, yk, 1400, yw), -30, "Keluarga – dari dapur"),
              R("dapur", "DAPUR + MAKAN", "servis", box(75, yk, XE, yb).difference(box(75, yk, 1400, yw)), 0,
                "Keluarga – paling belakang, pintu langsung ke taman & jemuran")]
    furn += [F("shower", 150, yk + 1000, 700, 725, 20, None, "shower"), F("toilet", 900, yw - 675, 380, 600, 400, "s"),
             F("sink", 150, yk + 150, 350, 450, 850, "e"),
             F("counter", 1500, yb - 675, 1900, 600, 850, "s", "meja dapur"), F("fridge", 3420, yb - 725, 620, 650, 1700, "s", "kulkas"),
             F("table", 2200, yk + 250, 900, 650, 750, None, "meja makan"),
             F("stool", 2250, yk + 950, 380, 380, 650), F("stool", 2700, yk + 950, 380, 380, 650),
             F("stool", 3130, yk + 380, 380, 380, 650)]
    tour += [['Dapur', 4250, yk + 300, 180, -0.2]]
    lab.update({"km": (780, yk + 500), "dapur": (2700, yb - 1050)})
    # taman + jemur (satu halaman kecil di belakang dapur)
    yt1 = LD - 150 if grow is None else yb + 75 + 2500
    gd = yt1 - yb
    rooms.append(R("taman", "TAMAN & JEMUR", "taman", box(150, yb, 4850, yt1), -200, "Keluarga – langsung dari dapur, jemur & cuci"))
    if grow is not None:
        rooms.append(R("servis", "LAHAN TUMBUH", "servis", box(150, yt1, 4850, LD - 150), -300, "Cadangan – nanti tambah kamar"))
    furn += [F("washer", 1300, yb + 150, 600, 600, 850, "n", "mesin cuci"),
             F("tank", 150, yt1 - 1000, 900, 900, 1100, None, "tandon 550 L")]
    tour += [['Taman & jemur', 2500, yt1 - 300, 180, -0.15]]
    # atap: pelana per ± 6 m, dipotong di batas ruang
    bnds = [y_f] + [y_f + sum(d for _, d in rows[:i + 1]) for i in range(len(rows))]
    L = yb + 300 - 1200; n = max(1, _m.ceil(L / 6200)); cuts = [1200]
    for i in range(1, n):
        tgt = 1200 + L * i / n; cuts.append(min(bnds, key=lambda b: abs(b - tgt)))
    cuts.append(yb + 300)
    gables = [gable(cuts[i], cuts[i + 1]) for i in range(len(cuts) - 1)]
    walls = lot_walls(yb, yb, GATE, gw) + walls
    d = dict(id=id, name=name, area=0, kt=kt, desc=desc, walls=walls, rooms=rooms, furn=furn,
             garden=dict(tree=(2700, yt1 - 450, 450), pond=[(3900, yt1 - 1000), (4650, yt1 - 1000), (4650, yt1 - 450), (3900, yt1 - 450)],
                         stones=[(3300, yt1 - 600)], shrubs=[(2300, yt1 - 250, 150), (4700, yb + 900, 150)],
                         gravel=[1200, yt1 - 500, 2300, yt1 - 75], sr=(3300, yt1 - 300)),
             site=gang_site(floors=[[75, y_t, XE, yb]], taman=[150, yb + 75, 4850, yt1], build_end=yb,
                            rear=dict(y0=yt1 if grow is not None else yb + 75, kind="tumbuh" if grow is not None else "servis",
                                      label="lahan tumbuh" if grow is not None else "taman & jemur"),
                            yards=[[150, yt1, 4850, LD - 150, "grass"]] if grow is not None else [],
                            gables=gables, flats=[], ceilings=[[75, y_t, XE, yb]],
                            accent=[3700, 4850] if front[0] == "sep" else [1700, 2850], kisi=[400, 1500] if front[0] == "sep" else [3200, 4500],
                            pots=[[1550, 2200, 150, 850], [3300 if front[0] == "sep" else 3000, 2200, 150, 800]],
                            rugs=[[1100, 2900, 2000, 4400]], tour=tour,
                            grid_x=[0, 1400, XL, LW], grid_y=sorted(set([0, 1500, y_t] + bnds + [yb, LD])),
                            lab=lab, guest=guest))
    return d


DESIGNS = {d["id"]: d for d in (
    build("l60", "Tipe 76 · desain penuh", "3 KT + foyer keluarga, WC tamu, parkir 2 motor",
          "Tamu & keluarga terpisah lewat dua pintu; 3 kamar; dapur + makan paling belakang, langsung ke taman & jemuran.",
          ("sep", 5200), [("ktu", 2900), ("rk", 2600), ("kta", 2300), ("kta", 2300)], 2700, guest=True),
    build("l45", "Tipe 74 · 3 kamar", "3 KT, ruang depan serbaguna, parkir 2 motor",
          "Bangunan memenuhi lahan: 3 kamar lapang berjendela ke gang; dapur + makan paling belakang menghadap taman & jemuran.",
          ("living", 5900), [("ktu", 3200), ("kta", 2800), ("kta", 2800)], 3000),
    build("l36", "Tipe 74 · 2 kamar + R. keluarga", "2 KT, ruang tamu + R. keluarga terpisah, parkir 2 motor",
          "Bangunan memenuhi lahan: ruang tamu di depan, R. keluarga di tengah, 2 kamar; dapur + makan di belakang dekat jemuran.",
          ("living", 5700), [("ktu", 3200), ("rk", 3100), ("kta", 2800)], 3000),
    build("l27", "Tipe 43 · tumbuh", "1 KT, ruang serbaguna, parkir 2 motor",
          "Rumah inti tahap 1: ruang depan, 1 kamar, dapur + makan; taman & jemur di belakang dapur, sisa lahan untuk tambah kamar nanti.",
          ("living", 5500), [("ktu", 3000)], 2800, grow=True),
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
