"""Lembar A-01 Denah untuk desain alternatif (Tipe 45/36/27) — memakai fungsi gambar cad.py."""
import math, sys
import ezdxf
from ezdxf.enums import TextEntityAlignment as TA
import geom as G
import cad as C
from cad import text, rect, hatch_geom, dim, chain, title_block, north_arrow, draw_openings, draw_furn, draw_garden, render_png, new_doc
from designs import DESIGNS

OUT = "/home/claude/out"
ACC = {"publik": "publik", "semi": "tamu & keluarga", "privat": "privat", "servis": "keluarga/servis", "taman": "keluarga", "luar": "luar"}


def use(d):
    G.walls, G.rooms, G.furn, G.garden, G.site = d["walls"], d["rooms"], d["furn"], d["garden"], d["site"]
    G._house = G.wall_polys(("house", "party"))
    G._fence = G.wall_polys(("fence_side", "fence_front", "fence_rear", "fence_mid"))


def A01(d):
    use(d); st = d["site"]; th = 190; LW, LD = st["lot"]
    C.NORTH_DEG = st.get("north_deg", 90); C.PROJ_LOT = st.get("lot_txt", "11 × 10 m")
    doc = new_doc(170); msp = doc.modelspace()
    RX = LW + 2600
    FX, FY = -3300, -4300
    FW, FH = RX + 9800 - FX, LD + 9200 - FY
    rect(msp, FX, FY, FW, FH, "A-TTLB"); rect(msp, FX + 750, FY + 750, FW - 1500, FH - 1500, "A-TTLB", lineweight=70)
    msp.add_lwpolyline([(0, 0), (LW, 0), (LW, LD), (0, LD)], close=True, dxfattribs={"layer": "A-GRID", "color": 1})
    for r in G.rooms:
        if r["zone"] == "luar":
            hatch_geom(msp, r["clear"], "A-HATCH", pattern="AR-SAND", scale=5, true_color=(200, 200, 200))
        if r["id"] == "teras":
            hatch_geom(msp, r["clear"], "A-HATCH", pattern="ANSI37", scale=60, true_color=(200, 200, 200))
        if r["id"] == "km":
            hatch_geom(msp, r["clear"], "A-HATCH", pattern="NET", scale=30, true_color=(190, 190, 190))
    hatch_geom(msp, G._house, "A-WALL-HATCH", true_color=(35, 35, 35), outline_layer="A-WALL")
    hatch_geom(msp, G._fence, "A-FENCE", true_color=(150, 150, 150), outline_layer="A-FENCE")
    for w in G.walls:
        draw_openings(msp, w)
    draw_furn(msp); draw_garden(msp)
    msp.add_line((150, 1500), (st.get("teras", [150, LW - 150])[1], 1500), dxfattribs={"layer": "A-WALL", "lineweight": 35})
    msp.add_line((150, 1200), (LW - 150, 1200), dxfattribs={"layer": "A-HIDDEN"})
    text(msp, "garis tritisan atap", 4000, 1080, 75, layer="A-FURN")
    # label ruang di titik kosong terbesar
    for r in G.rooms:
        if r["id"] in st.get("lab", {}):
            x, y = st["lab"][r["id"]]
        elif r["id"] == "halaman":
            x, y = (r["poly"].bounds[0] + r["poly"].bounds[2]) / 2 + 700, 1000
        elif r["id"] == "teras":
            x, y = (r["poly"].bounds[0] + r["poly"].bounds[2]) / 2, 2000
        elif r["id"] == "carport":
            x, y = (r["poly"].bounds[0] + r["poly"].bounds[2]) / 2, 5200
        elif r["id"] == "servis":
            x, y = 3500, (r["poly"].bounds[1] + r["poly"].bounds[3]) / 2 + 800
        else:
            free = r["clear"]
            for f in G.furn:
                from shapely.geometry import box
                free = free.difference(box(f["x"] - 80, f["y"] - 80, f["x"] + f["w"] + 80, f["y"] + f["d"] + 80))
            if r["id"] == "taman":
                from shapely.geometry import Polygon, Point
                free = free.difference(Polygon(G.garden["pond"]).buffer(150)).difference(Point(*G.garden["tree"][:2]).buffer(G.garden["tree"][2]))
            p = max(getattr(free, "geoms", [free]), key=lambda g: g.area) if not free.is_empty else r["clear"]
            c = p.centroid if p.contains(p.centroid) else p.representative_point(); x, y = c.x, c.y
        small = r["area"] < 4
        sz = th * (0.72 if small else 0.9)
        nm = r["name"].replace("R. KELUARGA + MAKAN", "R. KELUARGA").replace("R. KELUARGA / TAMU", "R. KELUARGA")
        text(msp, nm, x, y, sz, bold=True)
        lv = r["lvl"]; lvs = "±0.00" if lv == 0 else f"{lv/1000:+.2f}"
        text(msp, f"{r['area']:.2f} m²".replace(".", ","), x, y - sz * 1.35, th * 0.6)
        text(msp, lvs.replace(".", ","), x, y - sz * 2.35, th * 0.52, color=1)
    gx, gy = st["grid_x"], st["grid_y"]
    chain(msp, [(v, 0) for v in gx], (0, -900), 0); dim(msp, (0, 0), (LW, 0), (0, -1500), 0)
    chain(msp, [(0, v) for v in gy], (-900, 0), 90); dim(msp, (0, 0), (0, LD), (-1600, 0), 90)
    gate = [o for w in d["walls"] for o in w["openings"] if o["type"] == "gate"][0]
    for x in ((gate["s"] + gate["e"]) / 2,):
        msp.add_lwpolyline([(x, -350), (x, 1300)], dxfattribs={"layer": "A-ANNO", "color": 1})
        hh = msp.add_hatch(color=1, dxfattribs={"layer": "A-ANNO"}); hh.paths.add_polyline_path([(x - 90, 1150), (x + 90, 1150), (x, 1380)], is_closed=True)
    text(msp, "masuk (pintu pagar geser)", (gate["s"] + gate["e"]) / 2, -420, 100, layer="A-ANNO", color=1, align=TA.TOP_CENTER)
    text(msp, st.get("front_txt", "GANG AKSES — SISI DEPAN 10 m MENGHADAP BARAT"), LW / 2, -2300, 170, bold=True)
    if st.get("gang_txt"):
        text(msp, "GANG AKSES 1 m (SISI BARAT)", -2300, LD / 2, 150, bold=True, rot=90)
    text(msp, f"PAGAR DEPAN h 1,80 m  –  pintu geser {(gate['e'] - gate['s']) / 1000:.2f} m".replace(".", ","), LW / 2, -2650, 110)
    text(msp, "PAGAR BELAKANG h 2,20 m", LW / 2, LD + 350, 110)
    text(msp, "DENAH LANTAI", RX, LD + 7900, 600, bold=True, align=TA.MIDDLE_LEFT)
    text(msp, f"{d['name']} · lahan {st.get('lot_txt', '11 × 10 m')} · skala 1:100", RX, LD + 7150, 200, align=TA.MIDDLE_LEFT)
    text(msp, d["desc"][:95], RX, LD + 6750, 150, align=TA.MIDDLE_LEFT)
    north_arrow(msp, 1200, LD + 2600, 550)
    ty = LD + 6000; cols = [RX, RX + 3900, RX + 5300, RX + 6500, RX + 9300]
    text(msp, "TABEL RUANG (luas bersih, di dalam dinding)", RX, ty, 200, bold=True, align=TA.MIDDLE_LEFT); ty -= 450
    rh = 360; n = len(G.rooms)
    rect(msp, RX, ty - rh * (n + 2), cols[-1] - RX, rh * (n + 2), "A-TTLB")
    for i, h in enumerate(["RUANG", "LUAS m²", "PEIL", "AKSES"]):
        text(msp, h, cols[i] + 80, ty - rh / 2, 130, bold=True, align=TA.MIDDLE_LEFT)
    for j, r in enumerate(G.rooms):
        yy = ty - rh * (j + 1); msp.add_line((RX, yy), (cols[-1], yy), dxfattribs={"layer": "A-TTLB"})
        vals = [r["name"].title().replace("Kt.", "KT.").replace("Km/Wc", "KM/WC"), f"{r['area']:.2f}".replace(".", ","),
                ("±0,00" if r["lvl"] == 0 else f"{r['lvl']/1000:+.2f}".replace(".", ",")), ACC[r["zone"]]]
        for i, v in enumerate(vals):
            text(msp, v, cols[i] + 80, yy - rh / 2, 120, align=TA.MIDDLE_LEFT)
    yy = ty - rh * (n + 1); msp.add_line((RX, yy), (cols[-1], yy), dxfattribs={"layer": "A-TTLB"})
    text(msp, f"Lahan {LW * LD / 1e6:.2f} · bangunan ± {d['area']:.0f} m² · bersih {d['area_net']:.1f} m²".replace(".", ",", 1), RX + 80, yy - rh / 2, 120, bold=True, align=TA.MIDDLE_LEFT)
    for c in cols[1:-1]:
        msp.add_line((c, ty), (c, ty - rh * (n + 1)), dxfattribs={"layer": "A-TTLB"})
    ly = yy - rh - 700
    text(msp, "KETERANGAN", RX, ly, 200, bold=True, align=TA.MIDDLE_LEFT)
    tags = sorted({o["tag"] for w in G.walls for o in w["openings"] if o.get("tag")})
    desc = {"P1": "pintu utama", "P3": "pintu penghubung 80×240", "P4": "pintu kamar 80×240", "P5": "pintu KM 70×210 (PVC/alum.)",
            "P6": "pintu belakang/servis 80×240", "PG": "pintu geser kaca ke taman", "JA": "jendela atas (ambang 190)"}
    leg = [(k, desc[k]) for k in tags if k in desc] + [("J", "jendela aluminium + kaca 5 mm"), ("SR", "sumur resapan air hujan Ø 80"),
                                                     ("- - -", "garis tersembunyi / di atas bidang potong")]
    for i, (k, v) in enumerate(leg):
        yy2 = ly - 420 - i * 300
        text(msp, k, RX + 80, yy2, 120, layer="A-ANNO", color=1, bold=True, align=TA.MIDDLE_LEFT)
        text(msp, v, RX + 1100, yy2, 115, align=TA.MIDDLE_LEFT)
    yy2 -= 480
    for i, s in enumerate(["CATATAN:", "1. Ukuran dalam mm; as dinding kecuali dinyatakan lain.", "2. Peil ±0,00 = lantai dalam = +0,30 dari tanah halaman.",
                           "3. Dinding bata ringan 10 cm + plester/aci = 15 cm.", "4. Rumah tumbuh: sisa lahan belakang untuk perluasan." if st["rear"]["kind"] == "tumbuh" else "4. Dinding batas kaveling dicek di lapangan.",
                           "5. Gambar pra-rancangan; cek struktur oleh tenaga ahli."]):
        text(msp, s, RX, yy2 - i * 280, 115, bold=(i == 0), align=TA.MIDDLE_LEFT)
    title_block(msp, RX - 200, FY + 1000, FW - (RX - 200 - FX) - 1000, 3100, "A-01 / 01", "DENAH " + d["name"].split(" ·")[0].upper(), "1 : 100 (A3)", 230)
    doc.saveas(f"{OUT}/A-01_Denah_{d['id']}.dxf")
    render_png(doc, f"{OUT}/A-01_Denah_{d['id']}.png", dpi=300, bbox=(FX, FY, FX + FW, FY + FH))


if __name__ == "__main__":
    for k in (sys.argv[1:] or list(DESIGNS)):
        A01(DESIGNS[k]); print("A01", k)
