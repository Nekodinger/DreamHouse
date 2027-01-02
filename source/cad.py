"""Generate DXF sheets (A-01 Denah, A-02 Tampak & Pagar, A-03 Potongan) + PNG previews."""
import math
import ezdxf
from ezdxf import colors
from ezdxf.enums import TextEntityAlignment as TA
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.addons.drawing.config import Configuration, BackgroundPolicy, LineweightPolicy, ColorPolicy
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Polygon, MultiPolygon, box
import geom as G

OUT = "/home/claude/out"
import os
os.makedirs(OUT, exist_ok=True)


def new_doc(textsize):
    doc = ezdxf.new("R2018", setup=True)
    doc.header["$INSUNITS"] = 4  # mm
    doc.header["$MEASUREMENT"] = 1
    doc.styles.new("ARCH", dxfattribs={"font": "DejaVuSansCondensed.ttf"})
    doc.styles.new("ARCHB", dxfattribs={"font": "DejaVuSansCondensed-Bold.ttf"})
    L = doc.layers
    for name, col, lw, lt in [
        ("A-WALL", 7, 50, "CONTINUOUS"), ("A-WALL-HATCH", 250, 0, "CONTINUOUS"),
        ("A-FENCE", 8, 35, "CONTINUOUS"), ("A-DOOR", 7, 18, "CONTINUOUS"),
        ("A-GLAZ", 5, 18, "CONTINUOUS"), ("A-FURN", 8, 13, "CONTINUOUS"),
        ("A-PLNT", 3, 13, "CONTINUOUS"), ("A-HIDDEN", 8, 13, "DASHED"),
        ("A-TEXT", 7, 18, "CONTINUOUS"), ("A-DIMS", 7, 13, "CONTINUOUS"),
        ("A-ANNO", 1, 18, "CONTINUOUS"), ("A-GRID", 8, 9, "CENTER"),
        ("A-TTLB", 7, 35, "CONTINUOUS"), ("A-ELEV", 7, 25, "CONTINUOUS"),
        ("A-ELEV-FINE", 8, 13, "CONTINUOUS"), ("A-SECT", 7, 50, "CONTINUOUS"),
        ("A-GROUND", 7, 70, "CONTINUOUS"), ("A-HATCH", 8, 0, "CONTINUOUS"),
    ]:
        l = L.add(name, color=col, linetype=lt)
        l.dxf.lineweight = lw
    ds = doc.dimstyles.new("ARCH")
    ds.dxf.dimtxt = textsize
    ds.dxf.dimasz = textsize * 0.6
    ds.dxf.dimexo = textsize * 0.5
    ds.dxf.dimexe = textsize * 0.5
    ds.dxf.dimgap = textsize * 0.3
    ds.dxf.dimtad = 1
    ds.dxf.dimdec = 0
    ds.dxf.dimtxsty = "ARCH"
    ds.dxf.dimclrd = 7
    ds.dxf.dimclre = 7
    ds.dxf.dimclrt = 7
    ds.set_arrows(blk="ARCHTICK")
    doc.linetypes  # DASHED/CENTER exist with setup=True
    doc.header["$LTSCALE"] = 20
    return doc


def text(msp, s, x, y, h, layer="A-TEXT", align=TA.MIDDLE_CENTER, bold=False, color=None, rot=0):
    a = {"layer": layer, "height": h, "style": "ARCHB" if bold else "ARCH", "rotation": rot}
    if color is not None:
        a["color"] = color
    msp.add_text(s, dxfattribs=a).set_placement((x, y), align=align)


def rect(msp, x, y, w, h, layer, **kw):
    msp.add_lwpolyline([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], close=True,
                       dxfattribs={"layer": layer, **kw})


def hatch_geom(msp, g, layer, color=None, pattern=None, scale=1.0, true_color=None, outline_layer=None):
    polys = [g] if isinstance(g, Polygon) else list(getattr(g, "geoms", []))
    for p in polys:
        if p.is_empty or p.area < 1:
            continue
        attrs = {"layer": layer}
        if color is not None:
            attrs["color"] = color
        h = msp.add_hatch(dxfattribs=attrs)
        if true_color is not None:
            h.rgb = true_color
        if pattern:
            h.set_pattern_fill(pattern, scale=scale)
        h.paths.add_polyline_path(list(p.exterior.coords)[:-1], is_closed=True, flags=1)
        for hole in p.interiors:
            h.paths.add_polyline_path(list(hole.coords)[:-1], is_closed=True, flags=16)
        if outline_layer:
            msp.add_lwpolyline(list(p.exterior.coords), close=True, dxfattribs={"layer": outline_layer})
            for hole in p.interiors:
                msp.add_lwpolyline(list(hole.coords), close=True, dxfattribs={"layer": outline_layer})


def dim(msp, p1, p2, base, angle=0):
    d = msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angle, dimstyle="ARCH",
                           dxfattribs={"layer": "A-DIMS"})
    d.render()


def chain(msp, pts, base, angle):
    for a, b in zip(pts[:-1], pts[1:]):
        dim(msp, a, b, base, angle)


def render_png(doc, path, dpi=220, bbox=None):
    fig = plt.figure()
    ax = fig.add_axes([0, 0, 1, 1])
    ctx = RenderContext(doc)
    cfg = Configuration(background_policy=BackgroundPolicy.WHITE,
                        lineweight_policy=LineweightPolicy.ABSOLUTE,
                        color_policy=ColorPolicy.COLOR, lineweight_scaling=1.2,
                        min_lineweight=0.12)
    Frontend(ctx, MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace(), finalize=True)
    if bbox:
        ax.set_xlim(bbox[0], bbox[2]); ax.set_ylim(bbox[1], bbox[3])
    w, h = (bbox[2] - bbox[0]), (bbox[3] - bbox[1])
    fig.set_size_inches(12 * w / max(w, h) * (1.0 if h > w else 1.4), 12 * h / max(w, h) * (1.0 if h > w else 1.4))
    fig.savefig(path, dpi=dpi, facecolor="white")
    plt.close(fig)


PROJ_LOT = "11 × 10 m"


def title_block(msp, x, y, w, h, sheet, title, scale, th):
    rect(msp, x, y, w, h, "A-TTLB")
    rows = [("PROYEK", f"RUMAH TAMAN DALAM {PROJ_LOT}"), ("LOKASI", "Joglo, Kembangan, Jakarta Barat"), ("KLIEN", "M. Afta Jadid"),
            ("JUDUL", title), ("SKALA", scale), ("TANGGAL", "01-01-2027"),
            ("STATUS", "PRA-RANCANGAN (bukan gambar kerja)"), ("LEMBAR", sheet)]
    rh = h / len(rows)
    for i, (k, v) in enumerate(rows):
        yy = y + h - (i + 1) * rh
        msp.add_line((x, yy), (x + w, yy), dxfattribs={"layer": "A-TTLB"})
        text(msp, k, x + th * 0.6, yy + rh / 2, th * 0.7, align=TA.MIDDLE_LEFT)
        text(msp, v, x + w * 0.27, yy + rh / 2, th * (1.15 if k in ("JUDUL", "LEMBAR") else 0.9),
             align=TA.MIDDLE_LEFT, bold=k in ("JUDUL", "LEMBAR", "PROYEK"))
    msp.add_line((x + w * 0.25, y), (x + w * 0.25, y + h), dxfattribs={"layer": "A-TTLB"})


NORTH_DEG = 90   # lokasi Joglo: muka rumah menghadap barat → utara mengarah ke kiri gambar


def north_arrow(msp, cx, cy, r, deg=None):
    a = math.radians(NORTH_DEG if deg is None else deg)
    rot = lambda x, y: (cx + x * math.cos(a) - y * math.sin(a), cy + x * math.sin(a) + y * math.cos(a))
    msp.add_circle((cx, cy), r, dxfattribs={"layer": "A-ANNO", "color": 7})
    pts = [rot(0, r * 1.25), rot(-r * 0.45, -r * 0.7), rot(0, -r * 0.35), rot(r * 0.45, -r * 0.7)]
    h = msp.add_hatch(color=7, dxfattribs={"layer": "A-ANNO"})
    h.paths.add_polyline_path(pts[:3] + [pts[0]], is_closed=True)
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "A-ANNO", "color": 7})
    text(msp, "U", *rot(0, r * 1.75), r * 0.6, bold=True)


# ================= A-01 DENAH =================
def draw_openings(msp, w):
    t = w["t"] / 2
    o_h = G.orient(w) == "h"
    c = w["a"][1] if o_h else w["a"][0]

    def P(u, v):
        return (u, c + v) if o_h else (c + v, u)

    for o in w["openings"]:
        s, e = o["s"], o["e"]
        ty = o["type"]
        if ty in ("window", "highwin", "slide"):
            lay = "A-GLAZ"
            for v in (-t, t):
                msp.add_line(P(s, v), P(e, v), dxfattribs={"layer": "A-WALL" if ty != "highwin" else "A-HIDDEN"})
            msp.add_line(P(s, -t), P(s, t), dxfattribs={"layer": "A-WALL"})
            msp.add_line(P(e, -t), P(e, t), dxfattribs={"layer": "A-WALL"})
            if ty == "slide":
                m = (s + e) / 2
                msp.add_lwpolyline([P(s, -30), P(m + 60, -30), P(m + 60, -60), P(s, -60)], close=True, dxfattribs={"layer": lay})
                msp.add_lwpolyline([P(m - 60, 30), P(e, 30), P(e, 60), P(m - 60, 60)], close=True, dxfattribs={"layer": lay})
            elif ty == "highwin":
                msp.add_line(P(s, 0), P(e, 0), dxfattribs={"layer": "A-HIDDEN"})
            else:
                for v in (-15, 15):
                    msp.add_line(P(s, v), P(e, v), dxfattribs={"layer": lay})
        elif ty == "door":
            sg = o["swing"]
            leaves = o.get("leaves", 1)
            for v in (-t, t):
                pass
            hinges = [(s, e)] if leaves == 1 and o["hinge"] == "s" else [(e, s)] if leaves == 1 else [(s, (s + e) / 2), (e, (s + e) / 2)]
            for hu, ou in hinges:
                wdt = abs(ou - hu)
                H = P(hu, sg * t)
                leaf_end = P(hu, sg * (t + wdt))
                jamb = P(ou, sg * t)
                msp.add_line(H, leaf_end, dxfattribs={"layer": "A-DOOR", "lineweight": 35})
                a1 = math.degrees(math.atan2(leaf_end[1] - H[1], leaf_end[0] - H[0])) % 360
                a2 = math.degrees(math.atan2(jamb[1] - H[1], jamb[0] - H[0])) % 360
                if round((a1 + 90) % 360) == round(a2):
                    st, en = a1, a2
                else:
                    st, en = a2, a1
                msp.add_arc(H, wdt, st, en, dxfattribs={"layer": "A-DOOR"})
        elif ty == "gate":
            for v in (-t, t):
                msp.add_line(P(s, v), P(e, v), dxfattribs={"layer": "A-HIDDEN"})
            # sliding leaf parked position (behind left panel)
            msp.add_lwpolyline([P(s - (e - s), t + 40), P(s, t + 40), P(s, t + 90), P(s - (e - s), t + 90)], close=True,
                               dxfattribs={"layer": "A-HIDDEN"})
        if o.get("tag"):
            tu = (s + e) / 2
            off = -(t + 230) if ty != "gate" else (t + 320)
            if w["id"] in ("W-belakang",):
                off = (t + 230)
            xx, yy = P(tu, off)
            text(msp, o["tag"], xx, yy, 110, layer="A-ANNO", color=1)


def draw_furn(msp):
    for f in G.furn:
        x, y, w, d = f["x"], f["y"], f["w"], f["d"]
        k = f["k"]
        if k == "toilet":
            msp.add_ellipse(((x + w / 2), y + d * 0.55), major_axis=(0, d * 0.42), ratio=0.82, dxfattribs={"layer": "A-FURN"})
            rect(msp, x, y + d * 0.0, w, d * 0.18, "A-FURN") if False else None
            rect(msp, x, y - 0 + (0 if y < 6000 else 0), w, 150, "A-FURN")
            continue
        if k == "sink":
            rect(msp, x, y, w, d, "A-FURN")
            msp.add_ellipse((x + w / 2, y + d / 2), major_axis=(w * 0.32, 0), ratio=0.7, dxfattribs={"layer": "A-FURN"})
            continue
        if k == "car":
            msp.add_lwpolyline([(x + 80, y), (x + w - 80, y), (x + w, y + 300), (x + w, y + d - 300), (x + w - 80, y + d), (x + 80, y + d), (x, y + d - 300), (x, y + 300)], close=True, dxfattribs={"layer": "A-FURN"})
            rect(msp, x + 150, y + d * .22, w - 300, d * .5, "A-FURN"); text(msp, "mobil", x + w / 2, y + d / 2, 110, layer="A-FURN", rot=90)
            continue
        if k == "tank":
            msp.add_circle((x + w / 2, y + d / 2), w / 2, dxfattribs={"layer": "A-FURN"})
            msp.add_circle((x + w / 2, y + d / 2), w / 2 - 80, dxfattribs={"layer": "A-FURN"})
        else:
            rect(msp, x, y, w, d, "A-FURN")
        if k == "bed":
            if f.get("rot"):
                rect(msp, x + 60, y + 100, 450, d / 2 - 150, "A-FURN"); rect(msp, x + 60, y + d / 2 + 50, 450, d / 2 - 150, "A-FURN")
                msp.add_line((x + 800, y), (x + 800, y + d), dxfattribs={"layer": "A-FURN"})
            else:
                rect(msp, x + 100, y + d - 500, w - 200, 420, "A-FURN")
                msp.add_line((x, y + d - 800), (x + w, y + d - 800), dxfattribs={"layer": "A-FURN"})
        if k == "sofa":
            if f.get("back") == "s" or f.get("face") == "n":
                rect(msp, x, y, w, 200, "A-FURN")
                rect(msp, x, y, 180, d, "A-FURN"); rect(msp, x + w - 180, y, 180, d, "A-FURN")
            elif f.get("back") == "n" or f.get("face") == "s":
                rect(msp, x, y + d - 200, w, 200, "A-FURN")
                rect(msp, x, y, 180, d, "A-FURN"); rect(msp, x + w - 180, y, 180, d, "A-FURN")
            else:
                side = x + (w - 200) if x > 3000 else x
                rect(msp, side, y, 200, d, "A-FURN")
                rect(msp, x, y, w, 180, "A-FURN"); rect(msp, x, y + d - 180, w, 180, "A-FURN")
        if k == "chair":
            b = f.get("back", "e")
            if b == "e": rect(msp, x + w - 160, y, 160, d, "A-FURN")
            elif b == "w": rect(msp, x, y, 160, d, "A-FURN")
            elif b == "n": rect(msp, x, y + d - 160, w, 160, "A-FURN")
            else: rect(msp, x, y, w, 160, "A-FURN")
        if k == "wardrobe":
            msp.add_line((x, y), (x + w, y + d), dxfattribs={"layer": "A-FURN"})
            msp.add_line((x + w, y), (x, y + d), dxfattribs={"layer": "A-FURN"})
        if k == "counter" and "dapur" in f.get("label", ""):
            msp.add_circle((x + w / 2, y + 700), 110, dxfattribs={"layer": "A-FURN"})
            msp.add_circle((x + w / 2, y + 1050), 110, dxfattribs={"layer": "A-FURN"})
            rect(msp, x + 80, y + d - 650, w - 160, 480, "A-FURN")  # sink
        if k == "shower":
            msp.add_line((x, y), (x + w, y + d), dxfattribs={"layer": "A-FURN"})
            msp.add_circle((x + w - 150, y + d - 150), 60, dxfattribs={"layer": "A-FURN"})
        if f.get("label") and k in ("fridge", "washer", "tank", "counter", "cabinet", "desk"):
            lx, ly = x + w / 2, y + d / 2
            rot = 90 if d > w * 1.6 else 0
            text(msp, f["label"], lx, ly, 75, layer="A-FURN", rot=rot)


def draw_garden(msp):
    gd = G.garden
    cx, cy, r = gd["tree"]
    # grass hatch over taman
    taman = [r_ for r_ in G.rooms if r_["id"] == "taman"][0]["clear"]
    pond = Polygon(gd["pond"])
    hatch_geom(msp, taman.difference(pond.buffer(60)), "A-PLNT", pattern="GRASS", scale=12, true_color=(120, 180, 120))
    hatch_geom(msp, pond, "A-PLNT", true_color=(170, 210, 235))
    msp.add_lwpolyline(list(pond.exterior.coords), close=True, dxfattribs={"layer": "A-PLNT", "color": 5})
    msp.add_lwpolyline(list(pond.buffer(60, join_style=2).exterior.coords), close=True, dxfattribs={"layer": "A-PLNT", "color": 8})
    n = 14
    pts = [(cx + r * (1 + 0.12 * math.sin(i * 2.3)) * math.cos(2 * math.pi * i / n),
            cy + r * (1 + 0.12 * math.sin(i * 2.3)) * math.sin(2 * math.pi * i / n)) for i in range(n)]
    msp.add_spline(pts + pts[:1], dxfattribs={"layer": "A-PLNT", "color": 3})
    msp.add_circle((cx, cy), 80, dxfattribs={"layer": "A-PLNT", "color": 3})
    for i in range(6):
        a = i * math.pi / 3
        msp.add_line((cx, cy), (cx + r * 0.75 * math.cos(a), cy + r * 0.75 * math.sin(a)), dxfattribs={"layer": "A-PLNT", "color": 3})
    for (sx, sy) in gd["stones"]:
        rect(msp, sx - 250, sy - 200, 500, 400, "A-FURN")
    for (sx, sy, sr) in gd["shrubs"]:
        msp.add_circle((sx, sy), sr, dxfattribs={"layer": "A-PLNT", "color": 3})
    dk = gd.get("deck")
    if dk:
        msp.add_lwpolyline([(dk["x0"], dk["y0"]), (dk["x1"], dk["y0"]), (dk["x1"], dk["y1"]), (dk["x0"], dk["y1"])], close=True, dxfattribs={"layer": "A-FURN", "color": 30})
        br = dk["bridge"]; msp.add_lwpolyline([(br[0], br[1]), (br[2], br[1]), (br[2], br[3]), (br[0], br[3])], close=True, dxfattribs={"layer": "A-FURN", "color": 30})
        for i in range(1, int((dk["x1"] - dk["x0"]) / 150)):
            x = dk["x0"] + i * 150; msp.add_line((x, dk["y0"]), (x, dk["y1"]), dxfattribs={"layer": "A-FURN", "color": 8})
        text(msp, "DEK KAYU TEMPAT SHOLAT", (dk["x0"] + dk["x1"]) / 2, (dk["y0"] + dk["y1"]) / 2 + 120, 80, layer="A-FURN", color=30)
        text(msp, "arah kiblat ± 295°", (dk["x0"] + dk["x1"]) / 2, (dk["y0"] + dk["y1"]) / 2 - 80, 70, layer="A-FURN", color=3)
        text(msp, "kolam ikan · atap kaca", pond.bounds[2] - 500, pond.bounds[1] + 120, 70, layer="A-PLNT", color=5)
    else:
        text(msp, "kolam", pond.centroid.x, pond.centroid.y, 90, layer="A-PLNT", color=5)
    tb = taman.bounds
    text(msp, "vertical garden", 280, (tb[1] + tb[3]) / 2, 75, layer="A-PLNT", color=3, rot=90)
    # front yard & service yard items
    st = getattr(G, "site", None) or {}
    for mx in st.get("motors", [700, 1550]):
        rect(msp, mx - 350, 400, 700, 1100, "A-FURN"); text(msp, "motor", mx, 950, 70, layer="A-FURN", rot=90)
    ft = st.get("ftree", [6300, 800]); msp.add_circle(tuple(ft), 380, dxfattribs={"layer": "A-PLNT", "color": 3})
    sx, sy = st.get("septic", [2300, 450]); rect(msp, sx, sy, 800, 700, "A-HIDDEN"); text(msp, "septic biotech", sx + 400, sy + 350, 70, layer="A-FURN")
    msp.add_circle((900, 7600 - 700), 300, dxfattribs={"layer": "A-HIDDEN"}) if False else None
    msp.add_circle((2250, 8650 - 1350), 1, dxfattribs={"layer": "A-HIDDEN"}) if False else None
    # sumur resapan
    srx, sry = (2750, 8500) if G.garden.get("sr") is None else G.garden["sr"]
    msp.add_circle((srx, sry), 300, dxfattribs={"layer": "A-HIDDEN"})
    text(msp, "SR", srx, sry, 90, layer="A-ANNO", color=1)
    LW, LD = st.get("lot", [7000, 14000])
    msp.add_line((900, LD - 700), (LW * .55, LD - 700), dxfattribs={"layer": "A-HIDDEN"})
    text(msp, "jemuran", LW * .3, LD - 580, 80, layer="A-FURN")


def sheet_A01():
    th = 190  # text base (1:75 → ~2.5 mm)
    doc = new_doc(170)
    msp = doc.modelspace()
    # frame A3 portrait at 1:75
    FX, FY, FW, FH = -3300, -6800, 22275, 31500
    rect(msp, FX, FY, FW, FH, "A-TTLB")
    rect(msp, FX + 750, FY + 750, FW - 1500, FH - 1500, "A-TTLB", lineweight=70)
    # lot line
    msp.add_lwpolyline([(0, 0), (7000, 0), (7000, 14000), (0, 14000)], close=True,
                       dxfattribs={"layer": "A-GRID", "color": 1})
    # floor hatches (light)
    for r in G.rooms:
        if r["zone"] in ("luar",) or r["id"] in ("servis",):
            hatch_geom(msp, r["clear"], "A-HATCH", pattern="AR-SAND", scale=5, true_color=(200, 200, 200))
        if r["id"] == "teras":
            hatch_geom(msp, r["clear"], "A-HATCH", pattern="ANSI37", scale=60, true_color=(200, 200, 200))
        if r["id"] in ("km", "wctamu"):
            hatch_geom(msp, r["clear"], "A-HATCH", pattern="NET", scale=30, true_color=(190, 190, 190))
    # walls
    hatch_geom(msp, G._house, "A-WALL-HATCH", true_color=(35, 35, 35), outline_layer="A-WALL")
    hatch_geom(msp, G._fence, "A-FENCE", true_color=(150, 150, 150), outline_layer="A-FENCE")
    for w in G.walls:
        draw_openings(msp, w)
    draw_furn(msp)
    draw_garden(msp)
    # teras edge + step
    msp.add_line((150, G.Y_TERAS), (6850, G.Y_TERAS), dxfattribs={"layer": "A-WALL", "lineweight": 35})
    msp.add_line((150, 1200), (6850, 1200), dxfattribs={"layer": "A-HIDDEN"})
    text(msp, "garis tritisan atap", 5300, 1080, 75, layer="A-FURN")
    msp.add_lwpolyline([(150, 6300), (3225, 6300)], dxfattribs={"layer": "A-HIDDEN"})
    msp.add_lwpolyline([(150, 8700), (3225, 8700)], dxfattribs={"layer": "A-HIDDEN"})
    text(msp, "tritisan", 2000, 6230 + 10, 65, layer="A-FURN") if False else None
    # room labels
    lab_pos = {"halaman": (5300, 1050), "teras": (3500, 2000), "tamu": (1300, 4550), "wctamu": (2650, 4950),
               "foyer": (3950, 4300), "kt2": (5550, 5550), "taman": (1250, 6800), "rk": (4500, 7750),
               "kt1": (1150, 12100), "hall": (3950, 9850), "km": (3950, 11200), "dapur": (5500, 10500),
               "servis": (3300, 13650)}
    for r in G.rooms:
        x, y = lab_pos[r["id"]]
        rot = 90 if r["id"] == "foyer" else 0
        nm = r["name"]
        if r["id"] == "rk":
            nm = "R. KELUARGA"
        sz = th * (0.75 if r["id"] in ("hall", "km", "wctamu") else 0.95)
        if rot:
            text(msp, nm, x, y, sz, bold=True, rot=90)
            text(msp, f"{r['area']:.2f} m²  ±0.00".replace(".", ",", 1), x + 260, y, th * 0.6, rot=90)
            continue
        text(msp, nm, x, y, sz, bold=True)
        if r["id"] == "rk":
            text(msp, "+ MAKAN", x, y - sz * 1.3, sz * 0.8, bold=True)
            y -= sz * 1.1
        lv = r["lvl"]
        lvs = "±0.00" if lv == 0 else f"{lv/1000:+.2f}"
        text(msp, f"{r['area']:.2f} m²".replace(".", ","), x, y - sz * 1.35, th * 0.62)
        text(msp, lvs.replace(".", ","), x, y - sz * 2.35, th * 0.55, color=1)
    # level symbol note
    # dims
    S = 1.0
    chain(msp, [(0, 0), (3300, 0), (4600, 0), (7000, 0)], (0, -900), 0)
    dim(msp, (0, 0), (7000, 0), (0, -1500), 0)
    chain(msp, [(0, 0), (0, 1500), (0, 2500), (0, 6000), (0, 9000), (0, 12500), (0, 14000)], (-900, 0), 90)
    dim(msp, (0, 0), (0, 14000), (-1600, 0), 90)
    chain(msp, [(7000, 2500), (7000, 4500), (7000, 6000), (7000, 9000), (7000, 10700), (7000, 12500)], (7900, 0), 90)
    chain(msp, [(0, 14000), (2000, 14000), (3300, 14000), (4600, 14000), (7000, 14000)], (0, 14800), 0)
    # section mark A-A at x=1700
    for (yy, a) in ((-3300, 270), (15800, 90)):
        msp.add_circle((1700, yy), 300, dxfattribs={"layer": "A-ANNO", "color": 7})
        text(msp, "A", 1700, yy, 260, bold=True)
        tri = [(1700 - 300, yy), (1700 - 650, yy), (1700 - 300, yy + (250 if a == 90 else -250))]
        hh = msp.add_hatch(color=7, dxfattribs={"layer": "A-ANNO"})
        hh.paths.add_polyline_path([(1700 - 300, yy - 0), (1700 - 700, yy), (1700 - 300, yy + 280)] if a == 90 else [(1700 - 300, yy), (1700 - 700, yy), (1700 - 300, yy - 280)], is_closed=True)
    msp.add_line((1700, -3000), (1700, 15500), dxfattribs={"layer": "A-GRID", "color": 1, "linetype": "DASHDOT"})
    # entry arrows
    for (x, lab) in ((2500, "masuk TAMU"), (4000, "masuk KELUARGA")):
        msp.add_lwpolyline([(x, -350), (x, 1300)], dxfattribs={"layer": "A-ANNO", "color": 1})
        hh = msp.add_hatch(color=1, dxfattribs={"layer": "A-ANNO"})
        hh.paths.add_polyline_path([(x - 90, 1150), (x + 90, 1150), (x, 1380)], is_closed=True)
    text(msp, "masuk tamu", 2500, -420, 100, layer="A-ANNO", color=1, align=TA.TOP_CENTER)
    text(msp, "masuk keluarga", 4500, -420, 100, layer="A-ANNO", color=1, align=TA.TOP_CENTER)
    text(msp, "JALAN / GANG AKSES — SISI DEPAN MENGHADAP BARAT", 3500, -2300, 170, bold=True)
    text(msp, "PAGAR DEPAN h 1,80 m  –  pintu geser 2,70 m", 3500, -2650, 110)
    text(msp, "PAGAR BELAKANG h 2,20 m", 3500, 14220 + 1000, 110)

    # ---------- right column ----------
    RX = 9400
    text(msp, "DENAH LANTAI", -1700, 21900, 600, bold=True, align=TA.MIDDLE_LEFT)
    text(msp, "Rumah Taman Dalam 7 × 14 m — satu lantai, skala 1:75 (A3)", -1700, 21150, 200, align=TA.MIDDLE_LEFT)
    text(msp, "Konsep: taman dalam sebagai inti & penyekat zona tamu | zona keluarga", -1700, 20750, 160, align=TA.MIDDLE_LEFT)
    north_arrow(msp, 6600, 18500, 550)
    # room schedule table
    ty = 23200
    cols = [RX, RX + 3900, RX + 5300, RX + 6500, RX + 8400]
    text(msp, "TABEL RUANG (luas bersih, di dalam dinding)", RX, ty, 200, bold=True, align=TA.MIDDLE_LEFT)
    ty -= 450
    hdr = ["RUANG", "LUAS m²", "PEIL", "AKSES"]
    rh = 360
    rect(msp, RX, ty - rh * (len(G.rooms) + 2), cols[-1] - RX, rh * (len(G.rooms) + 2), "A-TTLB")
    for i, hname in enumerate(hdr):
        text(msp, hname, cols[i] + 80, ty - rh / 2, 130, bold=True, align=TA.MIDDLE_LEFT)
    access_short = {"halaman": "publik", "teras": "publik", "tamu": "TAMU", "wctamu": "TAMU", "foyer": "keluarga",
                    "kt2": "privat", "taman": "keluarga", "rk": "keluarga", "kt1": "privat", "hall": "keluarga",
                    "km": "keluarga", "dapur": "keluarga/servis", "servis": "servis"}
    tot = 0
    for j, r in enumerate(G.rooms):
        yy = ty - rh * (j + 1)
        msp.add_line((RX, yy), (cols[-1], yy), dxfattribs={"layer": "A-TTLB"})
        vals = [r["name"].title().replace("Kt.", "KT.").replace("Km/Wc", "KM/WC").replace("Wc", "WC").replace("R.", "R."),
                f"{r['area']:.2f}".replace(".", ","),
                ("±0,00" if r["lvl"] == 0 else f"{r['lvl']/1000:+.2f}".replace(".", ",")), access_short[r["id"]]]
        for i, v in enumerate(vals):
            text(msp, v, cols[i] + 80, yy - rh / 2, 120, align=TA.MIDDLE_LEFT,
                 color=1 if (i == 3 and v == "TAMU") else None)
    yy = ty - rh * (len(G.rooms) + 1)
    msp.add_line((RX, yy), (cols[-1], yy), dxfattribs={"layer": "A-TTLB"})
    text(msp, "Lahan 98,00 · bangunan tertutup ± 60 + teras 7 · KDB ± 68 %", RX + 80, yy - rh / 2, 120, bold=True, align=TA.MIDDLE_LEFT)
    for c in cols[1:-1]:
        msp.add_line((c, ty), (c, ty - rh * (len(G.rooms) + 1)), dxfattribs={"layer": "A-TTLB"})
    # legend
    ly = yy - rh - 700
    text(msp, "KETERANGAN", RX, ly, 200, bold=True, align=TA.MIDDLE_LEFT)
    leg = [("P1", "pintu utama tamu 2 daun 120×240 (kayu)"), ("P2", "pintu keluarga 90×240"),
           ("P3", "pintu penghubung tamu–foyer 80×240 (kunci)"), ("P4", "pintu kamar 80×240"),
           ("P5", "pintu KM/WC 70×210 (PVC/alum.)"), ("P6", "pintu servis 80×240"),
           ("PG", "pintu geser kaca 2 daun 270×240 ke taman"),
           ("J1–J4", "jendela alum. ambang 90, tinggi atas 240"), ("J5/J6", "jendela KM / dapur, ambang 160 / 105"),
           ("JA", "jendela atas (ambang 190) – cahaya tanpa pandangan"), ("SR", "sumur resapan air hujan Ø 80"),
           ("- - -", "garis tersembunyi / di atas bidang potong")]
    for i, (k, v) in enumerate(leg):
        yy2 = ly - 420 - i * 300
        text(msp, k, RX + 80, yy2, 120, layer="A-ANNO", color=1, bold=True, align=TA.MIDDLE_LEFT)
        text(msp, v, RX + 1100, yy2, 115, align=TA.MIDDLE_LEFT)
    yy2 -= 480
    notes = ["CATATAN:", "1. Ukuran dalam mm; as dinding kecuali dinyatakan lain.",
             "2. Peil ±0,00 = lantai dalam = +0,30 dari tanah halaman.",
             "3. Dinding bata ringan 10 cm + plester/aci = 15 cm.",
             "4. Dinding batas kaveling dicek kepemilikannya di lapangan.",
             "5. Gambar pra-rancangan; cek struktur oleh tenaga ahli."]
    for i, n in enumerate(notes):
        text(msp, n, RX, yy2 - i * 280, 115, bold=(i == 0), align=TA.MIDDLE_LEFT)
    title_block(msp, RX - 200, FY + 1000, FW - (RX - 200 - FX) - 1000, 3100, "A-01 / 03", "DENAH LANTAI", "1 : 75 (A3)", 230)
    path = f"{OUT}/A-01_Denah.dxf"
    doc.saveas(path)
    render_png(doc, f"{OUT}/A-01_Denah.png", dpi=300, bbox=(FX, FY, FX + FW, FY + FH))
    return doc


# ================= A-02 TAMPAK & PAGAR =================
def elev_rect(msp, x, z, w, h, layer="A-ELEV", **kw):
    rect(msp, x, z, w, h, layer, **kw)


def slats(msp, x0, x1, z0, z1, slat=100, gap=20, layer="A-ELEV-FINE", ox=0, oz=0):
    x0 += ox; x1 += ox; z0 += oz; z1 += oz
    z = z0
    while z + slat <= z1 + 1:
        rect(msp, x0, z, x1 - x0, slat, layer)
        z += slat + gap


def level_mark(msp, x, z, label, th=110, below=False):
    msp.add_lwpolyline([(x - 120, z + 200), (x, z), (x + 120, z + 200), (x - 120, z + 200)], dxfattribs={"layer": "A-ANNO", "color": 7})
    msp.add_line((x, z), (x + 900, z), dxfattribs={"layer": "A-ANNO", "color": 7})
    text(msp, label, x + 150, z + (-170 if below else 260), th, align=TA.MIDDLE_LEFT)


def tampak_depan(msp, ox, oz):
    def R(x, z, w, h, layer="A-ELEV", **kw):
        rect(msp, ox + x, oz + z, w, h, layer, **kw)

    msp.add_line((ox - 700, oz), (ox + 7700, oz), dxfattribs={"layer": "A-GROUND"})
    rz = G.roof_z(G.roof["front"]["ridge"])
    # party/gable walls
    for x in (0, 6850):
        R(x, 0, 150, rz + 100)
    # roof band (lisplang + genteng)
    eave = G.roof["front"]["eave_z"]
    R(150, eave - 200, 6700, 200)  # lisplang
    hatch_geom(msp, box(ox + 150, oz + eave, ox + 6850, oz + rz), "A-HATCH", pattern="AR-RROOF", scale=12, color=8)
    R(150, eave, 6700, rz - eave)
    R(150, rz, 6700, 60)
    text(msp, "atap genteng metal pasir / beton flat, kemiringan 30°", ox + 3500, oz + (eave + rz) / 2, 120, color=7)
    # teras ceiling line & front wall (behind) - visible 300..eave-200
    msp.add_line((ox + 150, oz + 150), (ox + 6850, oz + 150), dxfattribs={"layer": "A-ELEV"})
    R(150, 0, 6700, 150, "A-ELEV-FINE")
    hatch_geom(msp, box(ox + 150, oz, ox + 6850, oz + 150), "A-HATCH", pattern="ANSI37", scale=30, color=8)
    # stone accent on foyer wall x 3300-4600 (exclude door)
    acc = box(ox + 3300, oz + 300, ox + 4600, oz + eave - 200).difference(box(ox + 3550, oz + 300, ox + 4450, oz + 2700))
    hatch_geom(msp, acc, "A-HATCH", pattern="AR-BRSTD", scale=3, color=8)
    text(msp, "aksen batu alam", ox + 3950, oz + 3000, 85)
    ff = 300
    for w in G.walls:
        if w["id"] != "W-depan":
            continue
        for o in w["openings"]:
            s, e = o["s"], o["e"]
            if o["type"] == "window":
                z0, z1 = ff + o["sill"], ff + o["head"]
                R(s, z0, e - s, z1 - z0)
                R(s + 50, z0 + 50, e - s - 100, z1 - z0 - 100, "A-ELEV-FINE")
                m = (s + e) / 2
                msp.add_line((ox + m, oz + z0 + 50), (ox + m, oz + z1 - 50), dxfattribs={"layer": "A-ELEV-FINE"})
                msp.add_line((ox + s + 50, oz + z1 - 450), (ox + e - 50, oz + z1 - 450), dxfattribs={"layer": "A-ELEV-FINE"})
                text(msp, o["tag"], ox + m, oz + z0 - 150, 100, layer="A-ANNO", color=1)
            if o["type"] == "door":
                z1 = ff + o["head"]
                R(s, ff, e - s, z1 - ff)
                if o.get("leaves", 1) == 2:
                    m = (s + e) / 2
                    msp.add_line((ox + m, oz + ff), (ox + m, oz + z1 - 300), dxfattribs={"layer": "A-ELEV-FINE"})
                msp.add_line((ox + s, oz + z1 - 300), (ox + e, oz + z1 - 300), dxfattribs={"layer": "A-ELEV-FINE"})
                # vertical grooves
                n = int((e - s) / 150)
                for i in range(1, n):
                    xx = s + i * (e - s) / n
                    msp.add_line((ox + xx, oz + ff + 100), (ox + xx, oz + z1 - 400), dxfattribs={"layer": "A-ELEV-FINE", "color": 9})
                text(msp, o["tag"], ox + (s + e) / 2, oz + z1 + 120, 100, layer="A-ANNO", color=1)
    # kisi kayu screen at KT2 window
    for i in range(12):
        xx = 4900 + i * 150
        R(xx, 1050, 50, 1850, "A-ELEV-FINE")
    text(msp, "kisi-kisi kayu (privasi KT. Anak)", ox + 5750, oz + 3050, 85)
    # lamp
    msp.add_circle((ox + 3250, oz + 2750), 60, dxfattribs={"layer": "A-ELEV-FINE"})
    # dims
    dim(msp, (ox, oz), (ox + 7000, oz), (ox, oz - 700), 0)
    chain(msp, [(ox + 7000, oz), (ox + 7000, oz + 300), (ox + 7000, oz + 2700), (ox + 7000, oz + eave), (ox + 7000, oz + rz)], (ox + 7800, oz), 90)
    level_mark(msp, ox - 1500, oz, "-0,30 tanah", below=True)
    level_mark(msp, ox - 1500, oz + 300, "±0,00 lantai")
    level_mark(msp, ox - 1500, oz + eave, f"+{(eave-300)/1000:.2f} tritisan".replace(".", ","))
    level_mark(msp, ox - 1500, oz + rz, f"+{(rz-300)/1000:.2f} bubungan".replace(".", ","))
    text(msp, "TAMPAK DEPAN", ox + 3500, oz - 1500, 300, bold=True)
    text(msp, "skala 1:75 · pagar depan tidak digambar agar fasad terbaca", ox + 3500, oz - 1900, 130)


def pagar_depan(msp, ox, oz):
    def R(x, z, w, h, layer="A-ELEV", **kw):
        rect(msp, ox + x, oz + z, w, h, layer, **kw)
    msp.add_line((ox - 500, oz), (ox + 7500, oz), dxfattribs={"layer": "A-GROUND"})
    # pillars
    R(150, 0, 300, 1800); R(150 - 30, 1800, 360, 100)
    R(6000, 0, 850, 1800); R(6000 - 30, 1800, 910, 100)
    hatch_geom(msp, box(ox + 150, oz, ox + 450, oz + 1800), "A-HATCH", pattern="AR-BRSTD", scale=2, color=8)
    # utility pillar items
    R(6150, 1000, 550, 500, "A-ELEV-FINE"); text(msp, "meteran PLN", ox + 6425, oz + 1250, 65)
    R(6200, 1550, 450, 180, "A-ELEV-FINE"); text(msp, "No. 07", ox + 6425, oz + 1640, 80, bold=True)
    R(6200, 450, 450, 380, "A-ELEV-FINE"); text(msp, "surat", ox + 6425, oz + 640, 65)
    msp.add_circle((ox + 6425, oz + 1950), 70, dxfattribs={"layer": "A-ELEV-FINE"})
    # fixed panel 450-3300: base wall 500 + slats
    R(450, 0, 2850, 500)
    hatch_geom(msp, box(ox + 450, oz, ox + 3300, oz + 500), "A-HATCH", pattern="AR-SAND", scale=4, true_color=(185, 185, 185))
    R(450, 500, 2850, 1300)
    for x in (450, 1400, 2350, 3250):
        R(x, 500, 50, 1300, "A-ELEV-FINE")
    slats(msp, 500, 3250, 540, 1760, ox=ox, oz=oz)
    # gate 3300-6000 (sliding)
    R(3300, 50, 2700, 1700)
    R(3340, 90, 2620, 1620, "A-ELEV-FINE")
    slats(msp, 3340, 5960, 130, 1690, ox=ox, oz=oz)
    msp.add_line((ox + 3300, oz + 50), (ox + 6000, oz + 50), dxfattribs={"layer": "A-ELEV"})
    msp.add_circle((ox + 3550, oz + 50), 40, dxfattribs={"layer": "A-ELEV"})
    msp.add_circle((ox + 5750, oz + 50), 40, dxfattribs={"layer": "A-ELEV"})
    # arrow for sliding direction
    msp.add_line((ox + 5400, oz + 2050), (ox + 3900, oz + 2050), dxfattribs={"layer": "A-ANNO", "color": 1})
    h = msp.add_hatch(color=1, dxfattribs={"layer": "A-ANNO"})
    h.paths.add_polyline_path([(ox + 3900, oz + 2120), (ox + 3900, oz + 1980), (ox + 3720, oz + 2050)], is_closed=True)
    text(msp, "pintu geser ke kiri (di balik panel tetap)", ox + 4650, oz + 2200, 85, layer="A-ANNO", color=1)
    text(msp, "kisi kayu komposit 100 mm, celah 20 mm", ox + 1875, oz + 1950, 85)
    text(msp, "dinding bawah bata plester h 50 cm", ox + 1875, oz + 250, 80)
    dim(msp, (ox + 150, oz), (ox + 450, oz), (ox, oz - 450), 0)
    dim(msp, (ox + 450, oz), (ox + 3300, oz), (ox, oz - 450), 0)
    dim(msp, (ox + 3300, oz), (ox + 6000, oz), (ox, oz - 450), 0)
    dim(msp, (ox + 6000, oz), (ox + 6850, oz), (ox, oz - 450), 0)
    dim(msp, (ox + 150, oz), (ox + 6850, oz), (ox, oz - 900), 0)
    chain(msp, [(ox + 150, oz), (ox + 150, oz + 500), (ox + 150, oz + 1800), (ox + 150, oz + 1900)], (ox - 500, oz), 90)
    text(msp, "PAGAR DEPAN (tampak dari jalan)", ox + 3500, oz - 1500, 240, bold=True)
    text(msp, "tinggi 1,80 m · semi-transparan: udara & cahaya masuk, pandangan tersaring", ox + 3500, oz - 1850, 120)


def pagar_belakang(msp, ox, oz):
    def R(x, z, w, h, layer="A-ELEV", **kw):
        rect(msp, ox + x, oz + z, w, h, layer, **kw)
    msp.add_line((ox - 500, oz), (ox + 7500, oz), dxfattribs={"layer": "A-GROUND"})
    R(150, 0, 6700, 2200)
    R(150 - 30, 2200, 6760, 60)
    for x in (150, 3350, 6550):
        R(x, 0, 300, 2200, "A-ELEV")
    # roster band
    for seg in ((450, 3350), (3650, 6550)):
        R(seg[0], 1650, seg[1] - seg[0], 300, "A-ELEV-FINE")
        n = int((seg[1] - seg[0]) / 200)
        for i in range(n):
            xx = seg[0] + 20 + i * (seg[1] - seg[0]) / n
            msp.add_circle((ox + xx + 80, oz + 1800), 60, dxfattribs={"layer": "A-ELEV-FINE"})
    hatch_geom(msp, box(ox + 450, oz, ox + 3350, oz + 1650), "A-HATCH", pattern="AR-SAND", scale=7, true_color=(185, 185, 185))
    hatch_geom(msp, box(ox + 3650, oz, ox + 6550, oz + 1650), "A-HATCH", pattern="AR-SAND", scale=7, true_color=(185, 185, 185))
    text(msp, "roster beton (lubang angin) h 30 cm", ox + 3500, oz + 2450, 90)
    text(msp, "bata ringan plester-aci, cat eksterior", ox + 1900, oz + 900, 90)
    dim(msp, (ox + 150, oz), (ox + 3500, oz), (ox, oz - 450), 0)
    dim(msp, (ox + 3500, oz), (ox + 6850, oz), (ox, oz - 450), 0)
    chain(msp, [(ox + 6850, oz), (ox + 6850, oz + 1650), (ox + 6850, oz + 1950), (ox + 6850, oz + 2260)], (ox + 7500, oz), 90)
    text(msp, "PAGAR BELAKANG (tampak dari halaman servis)", ox + 3500, oz - 1200, 240, bold=True)
    text(msp, "tinggi 2,20 m · masif untuk privasi & keamanan, roster untuk aliran udara", ox + 3500, oz - 1550, 120)


def detail_pagar(msp, ox, oz):
    def P(pts, layer="A-SECT"):
        msp.add_lwpolyline([(ox + x, oz + z) for x, z in pts], close=True, dxfattribs={"layer": layer})
    msp.add_line((ox - 600, oz), (ox + 1100, oz), dxfattribs={"layer": "A-GROUND"})
    P([(-300, -700), (450, -700), (300, -150), (0, -150)])  # pondasi batu kali
    hatch_geom(msp, Polygon([(ox - 300, oz - 700), (ox + 450, oz - 700), (ox + 300, oz - 150), (ox + 0, oz - 150)]), "A-HATCH", pattern="AR-CONC", scale=1.5, color=8)
    P([(0, -150), (150, -150), (150, 50), (0, 50)])  # sloof
    hatch_geom(msp, box(ox, oz - 150, ox + 150, oz + 50), "A-HATCH", pattern="ANSI31", scale=10, color=8)
    P([(0, 50), (150, 50), (150, 500), (0, 500)])
    hatch_geom(msp, box(ox, oz + 50, ox + 150, oz + 500), "A-HATCH", pattern="ANSI31", scale=20, color=8)
    P([(50, 500), (100, 500), (100, 1800), (50, 1800)])  # hollow post
    z = 540
    while z < 1760:
        P([(100, z), (125, z), (125, z + 100), (100, z + 100)], "A-ELEV-FINE")
        z += 120
    for (z, lab) in ((-425, "pondasi batu kali 30/75 × 55"), (-50, "sloof 15/20 beton bertulang"),
                     (275, "dinding bata plester 15 cm"), (1150, "rangka hollow 50×100 + kisi komposit")):
        msp.add_line((ox + 160, oz + z), (ox + 600, oz + z), dxfattribs={"layer": "A-ANNO", "color": 7})
        text(msp, lab, ox + 650, oz + z, 80, align=TA.MIDDLE_LEFT)
    text(msp, "DETAIL POTONGAN PAGAR DEPAN", ox + 700, oz - 1200, 200, bold=True)
    text(msp, "indikatif, tanpa skala", ox + 700, oz - 1500, 100)


def sheet_A02():
    doc = new_doc(120)
    msp = doc.modelspace()
    FX, FY, FW, FH = -3200, -3500, 31500, 22275  # A3 landscape at 1:75
    rect(msp, FX, FY, FW, FH, "A-TTLB")
    rect(msp, FX + 600, FY + 600, FW - 1200, FH - 1200, "A-TTLB", lineweight=70)
    tampak_depan(msp, 0, 10500)
    pagar_depan(msp, 0, 3300)
    pagar_belakang(msp, 12500, 11500)
    detail_pagar(msp, 12300, 3600)
    text(msp, 'TAMPAK, PAGAR & DETAIL', 21000, 17200, 420, bold=True)
    text(msp, 'ukuran dalam mm · tinggi diukur dari muka tanah halaman (-0,30)', 21000, 16650, 150)
    title_block(msp, 18600, FY + 900, FW - (18600 - FX) - 900, 4200, "A-02 / 03", "TAMPAK DEPAN & PAGAR", "1 : 75 (A3)", 180)
    doc.saveas(f"{OUT}/A-02_Tampak_Pagar.dxf")
    render_png(doc, f"{OUT}/A-02_Tampak_Pagar.png", dpi=300, bbox=(FX, FY, FX + FW, FY + FH))


# ================= A-03 POTONGAN A-A =================
def sheet_A03():
    doc = new_doc(140)
    msp = doc.modelspace()
    FX, FY, FW, FH = -2500, -3500, 20500, 12300
    rect(msp, FX, FY, FW, FH, "A-TTLB")
    rect(msp, FX + 500, FY + 500, FW - 1000, FH - 1000, "A-TTLB", lineweight=70)

    def cut(y0, y1, z0, z1, pat="ANSI31", sc=25):
        g = box(y0, z0, y1, z1)
        hatch_geom(msp, g, "A-HATCH", pattern=pat, scale=sc, color=8, outline_layer="A-SECT")

    # ground
    msp.add_line((-1000, 0), (15000, 0), dxfattribs={"layer": "A-GROUND"})
    # front fence y=0..150
    cut(0, 150, -150, 500); msp.add_lwpolyline([(50, 500), (100, 500), (100, 1800), (50, 1800)], close=True, dxfattribs={"layer": "A-SECT"})
    # teras slab
    cut(1500, 2500, 0, 150, "AR-CONC", 1)
    # interior floors
    for (a, b) in ((2575, 5925), (9075, 12425)):
        cut(a, b, 150, 300, "AR-CONC", 1)
    # taman soil
    hatch_geom(msp, box(6075, 0, 8925, 100), "A-HATCH", pattern="EARTH", scale=10, color=3, outline_layer="A-SECT")
    # walls cut (front 2500, mid 6000, 9000, rear 12500) with openings at x=1700
    def wall_cut(y, openings):
        zs = [0]
        segs = []
        cur = 0
        for (z0, z1) in openings:
            segs.append((cur, z0)); cur = z1
        segs.append((cur, 3500))
        for z0, z1 in segs:
            cut(y - 75, y + 75, z0, z1, "ANSI31", 15)
        for z0, z1 in openings:
            msp.add_line((y - 20, z0), (y - 20, z1), dxfattribs={"layer": "A-GLAZ"})
            msp.add_line((y + 20, z0), (y + 20, z1), dxfattribs={"layer": "A-GLAZ"})
        # ring balok
        cut(y - 75, y + 75, 3300, 3500, "ANSI37", 8)
        # footing
        msp.add_lwpolyline([(y - 350, -750), (y + 350, -750), (y + 200, -200), (y - 200, -200)], close=True, dxfattribs={"layer": "A-SECT"})
        hatch_geom(msp, Polygon([(y - 350, -750), (y + 350, -750), (y + 200, -200), (y - 200, -200)]), "A-HATCH", pattern="AR-CONC", scale=1, color=8)
        cut(y - 100, y + 100, -200, 0, "ANSI37", 8)

    wall_cut(2500, [])
    wall_cut(6000, [(2200, 2900)])
    wall_cut(9000, [(1200, 2700)])
    wall_cut(12500, [(1200, 2700)])
    # west party wall beyond (elevation) - light outline
    prof = [(1500, 0), (1500, G.roof_z(1500) + 100), (3750, G.roof_z(3750) + 100), (6000, G.roof_z(6000) + 100), (6000, 3850),
            (9000, 3850), (9000, G.roof_z(9000) + 100), (10750, G.roof_z(10750) + 100), (12500, G.roof_z(12500) + 100), (12500, 0)]
    msp.add_lwpolyline(prof, dxfattribs={"layer": "A-ELEV-FINE"})
    text(msp, "dinding batas barat (di belakang bidang potong) + vertical garden", 7500, 4050, 90, color=3)
    # rear fence
    cut(13850, 14000, -150, 2200, "ANSI31", 15)
    # roofs
    for k in ("front", "rear"):
        r = G.roof[k]
        y0, y1, yr = r["y0"], r["y1"], r["ridge"]
        z0 = r["eave_z"]; zr = G.roof_z(yr)
        for ya, yb in ((y0, yr), (yr, y1)):
            za, zb = G.roof_z(ya), G.roof_z(yb)
            msp.add_lwpolyline([(ya, za), (yb, zb), (yb, zb + 120), (ya, za + 120)], close=True, dxfattribs={"layer": "A-SECT"})
            hatch_geom(msp, Polygon([(ya, za), (yb, zb), (yb, zb + 120), (ya, za + 120)]), "A-HATCH", true_color=(90, 90, 90))
        # truss indication
        msp.add_line((y0 + 300, z0 + 173), (y1 - 300, z0 + 173), dxfattribs={"layer": "A-ELEV-FINE"})
        msp.add_line((yr, z0 + 173), (yr, zr), dxfattribs={"layer": "A-ELEV-FINE"})
        for t in (0.33, 0.66):
            for sgn in (-1, 1):
                yy = yr + sgn * (yr - y0) * t
                msp.add_line((yy, z0 + 173), (yy, G.roof_z(yy)), dxfattribs={"layer": "A-ELEV-FINE"})
        # lisplang
        for ye in (y0, y1):
            msp.add_lwpolyline([(ye - 20, z0 - 200), (ye + 20, z0 - 200), (ye + 20, z0 + 50), (ye - 20, z0 + 50)], close=True, dxfattribs={"layer": "A-SECT"})
    # ceilings
    for (a, b) in ((1500, 2425), (2575, 5925), (9075, 12425)):
        msp.add_line((a, 3300), (b, 3300), dxfattribs={"layer": "A-HIDDEN"})
    # sky arrows (light into taman)
    for yy in (6800, 7500, 8200):
        msp.add_line((yy - 600, 5600), (yy, 4300), dxfattribs={"layer": "A-ANNO", "color": 30})
    text(msp, "cahaya & hujan masuk ke taman (terbuka ke langit)", 7500, 5800, 100, color=30)
    # hot air out arrows (stack)
    text(msp, "udara panas naik, keluar lewat JA ke taman", 4250, 2600, 85, color=5)
    # tree in taman
    msp.add_line((7500, 100), (7500, 2200), dxfattribs={"layer": "A-PLNT", "color": 3})
    msp.add_circle((7500, 2700), 700, dxfattribs={"layer": "A-PLNT", "color": 3})
    # furniture silhouettes
    rect(msp, 2700, 300, 800, 800, "A-FURN"); rect(msp, 9500, 300, 2000, 450, "A-FURN")
    # labels
    for (y, lab) in ((750, "HALAMAN"), (2000, "TERAS"), (4250, "R. TAMU"), (7500, "TAMAN DALAM"), (10750, "KT. UTAMA"), (13200, "SERVIS")):
        text(msp, lab, y, -1100 if lab in () else 1500 if lab in ("R. TAMU", "KT. UTAMA") else 600, 150, bold=True)
    # levels
    level_mark(msp, -1800, 0, "-0,30 tanah", below=True)
    level_mark(msp, -1800, 300, "±0,00")
    level_mark(msp, -1800, 3300, "+3,00 plafon", below=True)
    level_mark(msp, -1800, 3450, "+3,15 tritisan")
    level_mark(msp, -1800, G.roof_z(3750), f"+{(G.roof_z(3750)-300)/1000:.2f} bubungan".replace(".", ","))
    chain(msp, [(0, 0), (1500, 0), (2500, 0), (6000, 0), (9000, 0), (12500, 0), (14000, 0)], (0, -1300), 0)
    text(msp, "POTONGAN A–A (memanjang, melihat ke barat)", 6000, -2400, 300, bold=True)
    text(msp, "skala 1:75 · taman dalam menjadi sumber cahaya, ventilasi silang & peredam antara zona tamu dan zona tidur", 6000, -2800, 120)
    title_block(msp, 13000, 5300, 4700, 2900, "A-03 / 03", "POTONGAN A–A", "1 : 75 (A3)", 150)
    doc.saveas(f"{OUT}/A-03_Potongan.dxf")
    render_png(doc, f"{OUT}/A-03_Potongan.png", dpi=300, bbox=(FX, FY, FX + FW, FY + FH))


if __name__ == "__main__":
    sheet_A01()
    sheet_A02()
    sheet_A03()
    print("ok")
