"""Single source of truth: Rumah Taman Dalam 7x14 (satuan mm, x = timur, y = utara/belakang).
Lahan 0..7000 (lebar, sisi depan = selatan, y=0) x 0..14000 (panjang).
Peil ±0.00 = lantai dalam = +300 mm dari muka tanah halaman.
"""
import json
from shapely.geometry import box, Polygon
from shapely.ops import unary_union

T = 150  # tebal dinding bata ringan + plester
LOT_W, LOT_D = 7000, 14000
# grid as (centerline)
XW, X1, X2, XE = 75, 3300, 4600, 6925
YF, YA, YB, YKM, YR = 2500, 6000, 9000, 10700, 12500
Y_TERAS = 1500
FLOOR_Z = 300  # lantai dalam dari tanah

# ---------- WALLS ----------
# kind: house | fence_side | fence_front | fence_rear
# openings (global coordinate along wall axis): type door/window/highwin/slide/gate
def W(id, a, b, kind="house", openings=None, h=None):
    return dict(id=id, a=a, b=b, kind=kind, t=T, openings=openings or [], h=h)

walls = [
    # party walls (dinding batas kaveling)
    W("W-pagar-samping-barat-depan", (XW, 75), (XW, Y_TERAS), "fence_side", h=1800),
    W("W-barat", (XW, Y_TERAS), (XW, YR), "party"),
    W("W-pagar-samping-barat-blk", (XW, YR), (XW, 13925), "fence_side", h=2200),
    W("W-pagar-samping-timur-depan", (XE, 75), (XE, Y_TERAS), "fence_side", h=1800),
    W("W-timur", (XE, Y_TERAS), (XE, YR), "party"),
    W("W-pagar-samping-timur-blk", (XE, YR), (XE, 13925), "fence_side", h=2200),
    # pagar depan & belakang
    W("PAGAR-DEPAN", (150, 75), (6850, 75), "fence_front",
      [dict(type="gate", s=3300, e=6000)], h=1800),
    W("PAGAR-BELAKANG", (150, 13925), (6850, 13925), "fence_rear", h=2200),
    # dinding depan
    W("W-depan", (150, YF), (6850, YF), "house", [
        dict(type="window", s=350, e=1650, sill=900, head=2400, tag="J1"),
        dict(type="door", s=1900, e=3100, leaves=2, swing=+1, hinge="s", head=2400, tag="P1"),
        dict(type="door", s=3550, e=4450, leaves=1, swing=+1, hinge="e", head=2400, tag="P2"),
        dict(type="window", s=5000, e=6500, sill=900, head=2400, tag="J2"),
    ]),
    # R.tamu | taman (jendela atas saja -> privasi keluarga)
    W("W-tamu-taman", (150, YA), (X1, YA), "house", [
        dict(type="highwin", s=400, e=1800, sill=1900, head=2600, tag="JA"),
        dict(type="highwin", s=2350, e=2950, sill=1900, head=2400, tag="JA"),
    ]),
    W("W-kt2-rk", (X2, YA), (6850, YA), "house"),
    W("W-tamu-foyer", (X1, YF), (X1, YA), "house", [
        dict(type="door", s=2900, e=3700, leaves=1, swing=+1, hinge="s", head=2400, tag="P3"),
    ]),
    W("W-taman-rk", (X1, YA), (X1, YB), "house", [
        dict(type="slide", s=6150, e=8850, sill=0, head=2400, tag="PG", open="n"),
    ]),
    W("W-kt1-hall", (X1, YB), (X1, YR), "house", [
        dict(type="door", s=9300, e=10100, leaves=1, swing=-1, hinge="s", head=2400, tag="P4"),
    ]),
    W("W-foyer-kt2", (X2, YF), (X2, YA), "house", [
        dict(type="door", s=5000, e=5800, leaves=1, swing=+1, hinge="e", head=2400, tag="P4"),
    ]),
    W("W-taman-kt1", (150, YB), (X1, YB), "house", [
        dict(type="window", s=500, e=2600, sill=900, head=2400, tag="J3"),
    ]),
    W("W-hall-dapur", (X2, YB + 75), (X2, YR), "house"),
    W("W-hall-km", (X1, YKM), (X2, YKM), "house", [
        dict(type="door", s=3500, e=4200, leaves=1, swing=-1, hinge="s", head=2100, tag="P5"),
    ]),
    W("W-belakang", (150, YR), (6850, YR), "house", [
        dict(type="window", s=800, e=2400, sill=900, head=2400, tag="J4"),
        dict(type="window", s=3600, e=4300, sill=1600, head=2200, tag="J5"),
        dict(type="door", s=4800, e=5600, leaves=1, swing=-1, hinge="s", head=2400, tag="P6"),
        dict(type="window", s=5900, e=6700, sill=1050, head=2200, tag="J6"),
    ]),
    # WC tamu
    W("W-wc-1", (2000, 4500), (2000, YA), "house", [
        dict(type="door", s=4700, e=5400, leaves=1, swing=-1, hinge="e", head=2100, tag="P5"),
    ]),
    W("W-wc-2", (2000, 4500), (X1, 4500), "house"),
]


def orient(w):
    (x1, y1), (x2, y2) = w["a"], w["b"]
    return "h" if y1 == y2 else "v"


def wall_rect(w):
    (x1, y1), (x2, y2) = w["a"], w["b"]
    t = w["t"] / 2
    if orient(w) == "h":
        return box(min(x1, x2) - t, y1 - t, max(x1, x2) + t, y1 + t)
    return box(x1 - t, min(y1, y2) - t, x1 + t, max(y1, y2) + t)


def opening_rect(w, o, pad=2):
    t = w["t"] / 2 + pad
    if orient(w) == "h":
        y = w["a"][1]
        return box(o["s"], y - t, o["e"], y + t)
    x = w["a"][0]
    return box(x - t, o["s"], x + t, o["e"])


def wall_polys(kinds):
    ws = [w for w in walls if w["kind"] in kinds]
    u = unary_union([wall_rect(w) for w in ws])
    cuts = [opening_rect(w, o) for w in ws for o in w["openings"] if o["type"] != "highwin"]
    if cuts:
        u = u.difference(unary_union(cuts))
    return u


HOUSE_KINDS = ("house", "party")
FENCE_KINDS = ("fence_side", "fence_front", "fence_rear")

# ---------- ROOMS ----------
rooms = [
    # name, zone, polygon (grid), floor level (mm rel ±0.00), akses
    dict(id="halaman", name="HALAMAN DEPAN", zone="luar", poly=box(150, 150, 6850, Y_TERAS), lvl=-300,
         akses="Publik – dari jalan lewat pagar (parkir motor, taman kecil, bak kontrol septic)"),
    dict(id="teras", name="TERAS", zone="publik", poly=box(150, Y_TERAS, 6850, YF), lvl=-150,
         akses="Publik – tamu & keluarga; membagi dua pintu: P1 (tamu) dan P2 (keluarga)"),
    dict(id="tamu", name="R. TAMU", zone="publik", poly=box(XW, YF, X1, YA).difference(box(2000, 4500, X1, YA)), lvl=0,
         akses="TAMU – satu-satunya ruang tamu; pintu P3 ke foyer dikunci, hanya tuan rumah"),
    dict(id="wctamu", name="WC TAMU", zone="publik", poly=box(2000, 4500, X1, YA), lvl=-30,
         akses="TAMU – hanya dari R. Tamu"),
    dict(id="foyer", name="FOYER KELUARGA", zone="semi", poly=box(X1, YF, X2, YA), lvl=0,
         akses="Keluarga – pintu P2 dari teras; rak sepatu; penghubung ke R. Tamu (P3)"),
    dict(id="kt2", name="KT. ANAK", zone="privat", poly=box(X2, YF, XE, YA), lvl=0,
         akses="Privat – dari foyer keluarga"),
    dict(id="taman", name="TAMAN DALAM", zone="taman", poly=box(XW, YA, X1, YB), lvl=-200,
         akses="Keluarga – dari R. Keluarga (pintu geser kaca); dilihat KT. Utama; R. Tamu hanya dapat cahaya"),
    dict(id="rk", name="R. KELUARGA + MAKAN", zone="semi", poly=box(X1, YA, XE, YB), lvl=0,
         akses="Keluarga – pusat rumah; terbuka ke dapur & taman"),
    dict(id="kt1", name="KT. UTAMA", zone="privat", poly=box(XW, YB, X1, YR), lvl=0,
         akses="Privat – dari hall; jendela ke taman & halaman servis"),
    dict(id="hall", name="HALL", zone="semi", poly=box(X1, YB, X2, YKM), lvl=0,
         akses="Keluarga – antara R. Keluarga, KT. Utama, KM"),
    dict(id="km", name="KM/WC", zone="servis", poly=box(X1, YKM, X2, YR), lvl=-30,
         akses="Keluarga – dari hall"),
    dict(id="dapur", name="DAPUR", zone="servis", poly=box(X2, YB, XE, YR), lvl=0,
         akses="Keluarga – terbuka ke R. Keluarga; pintu P6 ke halaman servis"),
    dict(id="servis", name="HALAMAN SERVIS", zone="servis", poly=box(150, YR, 6850, 13850), lvl=-300,
         akses="Keluarga – cuci & jemur, tandon, unit AC luar; dari dapur"),
]

_house = wall_polys(HOUSE_KINDS)
_fence = wall_polys(FENCE_KINDS)
_allw = unary_union([wall_rect(w) for w in walls])
for r in rooms:
    r["clear"] = r["poly"].difference(_allw)
    r["area"] = round(r["clear"].area / 1e6, 2)

# ---------- FURNITURE (plan 2D + 3D height) ----------
# rect: x,y,w,d,h(3D), mat, label
furn = [
    # R. tamu (area depan pintu P1 dibiarkan kosong ± 1,2 m)
    dict(face="n", k="cabinet", x=250, y=2650, w=1300, d=350, h=700, mat="wood", label="bufet"),
    dict(face="s", k="sofa", x=1300, y=3600, w=1850, d=780, h=800, mat="fabric", label="sofa 3 dudukan", back="n"),
    # WC tamu
    dict(face="s", k="toilet", x=2800, y=5325, w=380, d=600, h=400, mat="ceramic"),
    dict(face="s", k="sink", x=2150, y=5575, w=450, d=350, h=850, mat="ceramic"),
    # foyer
    dict(face="e", k="cabinet", x=3390, y=4000, w=300, d=1700, h=1000, mat="wood", label="rak sepatu"),
    # KT anak
    dict(face="s", k="bed", x=5800, y=2650, w=1000, d=2000, h=450, mat="bed", label="1000x2000"),
    dict(face="e", k="wardrobe", x=4700, y=2600, w=550, d=1200, h=2100, mat="wood"),
    dict(face="e", k="desk", x=4700, y=4100, w=500, d=900, h=750, mat="wood", label="meja belajar"),
    # R. keluarga
    dict(face="w", k="sofa", x=6050, y=6250, w=800, d=1700, h=800, mat="fabric", label="sofa"),
    dict(k="table", x=5250, y=6700, w=450, d=800, h=420, mat="wood"),
    dict(face="n", k="cabinet", x=4650, y=6100, w=500, d=350, h=900, mat="wood", label="rak buku"),
    dict(face="s", k="counter", x=5450, y=8550, w=1400, d=450, h=1050, mat="stone", label="meja bar / makan"),
    dict(k="stool", x=5700, y=8050, w=380, d=380, h=650, mat="wood"),
    dict(k="stool", x=6300, y=8050, w=380, d=380, h=650, mat="wood"),
    # dapur
    dict(face="w", k="counter", x=6250, y=9600, w=600, d=2750, h=850, mat="stone", label="meja dapur"),
    dict(face="s", k="counter", x=5650, y=11800, w=600, d=600, h=850, mat="stone"),
    dict(face="s", k="fridge", x=5550, y=9650, w=650, d=650, h=1700, mat="metal", label="kulkas"),
    # KT utama
    dict(face="e", k="bed", x=150, y=9900, w=2000, d=1600, h=450, mat="bed", label="1600x2000", rot=True),
    dict(face="e", k="nightstand", x=150, y=9450, w=450, d=400, h=500, mat="wood"),
    dict(face="e", k="nightstand", x=150, y=11550, w=450, d=400, h=500, mat="wood"),
    dict(face="w", k="wardrobe", x=2650, y=10350, w=560, d=1800, h=2100, mat="wood"),
    # KM
    dict(face="w", k="toilet", x=4140, y=11750, w=380, d=600, h=400, mat="ceramic"),
    dict(k="shower", x=3390, y=11700, w=710, d=720, h=20, mat="tile", label="shower"),
    dict(face="e", k="sink", x=3390, y=10850, w=310, d=450, h=850, mat="ceramic"),
    # servis
    dict(face="n", k="washer", x=5900, y=12700, w=600, d=600, h=850, mat="metal", label="mesin cuci"),
    dict(k="tank", x=250, y=12700, w=900, d=900, h=1100, mat="tank", label="tandon 550 L"),
]

# taman elements
garden = dict(
    tree=(950, 8050, 800),  # cx, cy, canopy radius
    pond=[(1900, 6300), (3050, 6300), (3050, 7500), (2550, 7500), (2550, 7000), (1900, 7000)],
    stones=[(2750, 7950), (2150, 8150), (1600, 8550)],
    shrubs=[(350, 6350, 200), (330, 6800, 170)],
)

# ---------- ROOF / HEIGHTS ----------
SLOPE = 0.5774  # tan 30°
EAVE_Z = 3450 + FLOOR_Z - 300  # z dari tanah (eave 3.45 m dari tanah = +3.15 dari ±0.00)
roof = dict(
    front=dict(y0=1200, y1=6300, ridge=3750, eave_z=3450),
    rear=dict(y0=8700, y1=12800, ridge=10750, eave_z=3450),
    mid=dict(x0=X1, x1=6850, y0=YA, y1=YB, z=3650),
    slope=SLOPE,
)


def roof_z(y):
    for k in ("front", "rear"):
        r = roof[k]
        if r["y0"] <= y <= r["y1"]:
            half = (r["y1"] - r["y0"]) / 2
            return r["eave_z"] + (half - abs(y - r["ridge"])) * SLOPE
    return None


if __name__ == "__main__":
    for r in rooms:
        print(f'{r["name"]:22s} {r["area"]:6.2f} m2')
    print("ridge front", roof_z(3750), "ridge rear", roof_z(10750), "z@6000", roof_z(6000), "z@9000", roof_z(9000))
