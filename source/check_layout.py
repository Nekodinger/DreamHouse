"""Cek tata letak: jalur lalu-lalang (orang Ø 44 cm), akses depan perabot, dan ayunan pintu."""
import sys, math
from shapely.geometry import box, Point, Polygon
from shapely.ops import unary_union
import geom as G
from designs import DESIGNS

R = 200  # radius badan orang (mm) → lebar lewat min 40 cm
FV = {"s": (0, -1), "n": (0, 1), "e": (1, 0), "w": (-1, 0)}
NOBLOCK = {"shower", "rug"}
MOVABLE = set()           # kursi bisa digeser, tidak dihitung menghalangi jalur
ACCESS = {"fridge", "washer", "counter", "wardrobe", "cabinet", "toilet", "sink", "desk"}


def obstacles(d, with_furn=True):
    ws = [w for w in d["walls"] if w["kind"] in ("house", "party", "fence_mid", "fence_side", "fence_front", "fence_rear")]
    u = unary_union([G.wall_rect(w) for w in ws])
    def half(o):   # pintu geser: hanya separuh yang terbuka
        if o["type"] != "slide": return o
        m = (o["s"] + o["e"]) / 2
        return dict(o, s=m + 60, e=o["e"]) if o.get("open") == "n" else dict(o, s=o["s"], e=m - 60)
    cuts = [G.opening_rect(w, half(o), pad=20) for w in ws for o in w["openings"] if o["type"] in ("door", "slide", "gate")]
    pots = [Point(p[0], p[1]).buffer(p[2]) for p in d["site"].get("pots", [])]
    u = u.difference(unary_union(cuts))
    pd = Polygon(d["garden"]["pond"]).buffer(60, join_style=2)
    dk = d["garden"].get("deck")
    if dk:
        pd = pd.difference(box(dk["x0"], dk["y0"], dk["x1"], dk["y1"]).union(box(*dk["bridge"]))).union(box(dk["x1"] - 480, dk["y1"] - 420, dk["x1"] - 80, dk["y1"] - 80))
    parts = [u] + pots + [pd, Point(*d["garden"]["tree"][:2]).buffer(150)]
    if with_furn:
        parts += [box(f["x"], f["y"], f["x"] + f["w"], f["y"] + f["d"]) for f in d["furn"] if f["k"] not in NOBLOCK | MOVABLE and f["h"] >= 100]
    return unary_union(parts)


def door_swings(d):
    out = []
    for w in d["walls"]:
        for o in w["openings"]:
            if o["type"] != "door": continue
            hz = w["a"][1] == w["b"][1]; c = w["a"][1] if hz else w["a"][0]; t = w["t"] / 2
            lv = o.get("leaves", 1); wd = (o["e"] - o["s"]) / lv
            hinges = [("s", o["s"]), ("e", o["e"])] if lv == 2 else [(o["hinge"], o["s"] if o["hinge"] == "s" else o["e"])]
            for hg, hu in hinges:
                sg = o["swing"]; v0 = c + sg * t
                # seperempat lingkaran: pusat engsel, radius wd, ke arah swing dan ke arah bukaan
                du = 1 if hg == "s" else -1
                pts = [(hu, v0)] + [(hu + du * wd * math.cos(a), v0 + sg * wd * math.sin(a)) for a in [i * math.pi / 2 / 12 for i in range(13)]]
                poly = Polygon([(p[0], p[1]) if hz else (p[1], p[0]) for p in pts])
                out.append((w["id"], o["tag"], poly))
    return out


def check(d, verbose=True):
    LW, LD = d["site"]["lot"]
    lot = box(150, 150, LW - 150, LD - 150)
    obs = obstacles(d)
    free = lot.difference(obs.buffer(R, join_style=2))
    comps = list(getattr(free, "geoms", [free]))
    g = [o for w in d["walls"] for o in w["openings"] if o["type"] == "gate"][0]
    start = Point((g["s"] + g["e"]) / 2, 300)
    gz = box(g["s"], 0, g["e"], 600)
    near = [c for c in comps if c.intersects(gz)]
    main = max(near, key=lambda c: c.area) if near else min(comps, key=lambda c: c.distance(start))
    probs = []
    for r in d["rooms"]:
        if r["id"] in ("halaman", "carport"): continue
        if not r["clear"].intersects(main):
            probs.append(f"RUANG tak terjangkau: {r['name']}")
    for f in d["furn"]:
        if f["k"] not in ACCESS or "bar" in (f.get("label") or ""): continue
        cx, cy = f["x"] + f["w"] / 2, f["y"] + f["d"] / 2
        fx, fy = FV[f.get("face") or "s"]
        half = (f["d"] if fy else f["w"]) / 2
        p = Point(cx + fx * (half + R + 50), cy + fy * (half + R + 50))
        if not main.buffer(40).contains(p):
            probs.append(f"AKSES depan tertutup: {f['k']} {f.get('label') or ''} @({f['x']},{f['y']}) face {f.get('face')}")
    for f in d["furn"]:
        if f["k"] != "bed": continue
        b = box(f["x"], f["y"], f["x"] + f["w"], f["y"] + f["d"])
        sides = [Point(f["x"] - R - 60, f["y"] + f["d"] / 2), Point(f["x"] + f["w"] + R + 60, f["y"] + f["d"] / 2),
                 Point(f["x"] + f["w"] / 2, f["y"] - R - 60), Point(f["x"] + f["w"] / 2, f["y"] + f["d"] + R + 60)]
        if not any(main.buffer(40).contains(s) for s in sides):
            probs.append(f"AKSES ranjang tertutup @({f['x']},{f['y']})")
    tables = [box(f["x"], f["y"], f["x"] + f["w"], f["y"] + f["d"]) for f in d["furn"] if f["k"] == "table"]
    for f in d["furn"]:
        if f["k"] != "sofa": continue
        b = box(f["x"], f["y"], f["x"] + f["w"], f["y"] + f["d"])
        if not b.buffer(R + 60).intersects(main):
            probs.append(f"SOFA tak terjangkau @({f['x']},{f['y']})")
        for tb in tables:
            g = b.distance(tb)
            if g < 350 and b.buffer(600).intersects(tb):
                probs.append(f"MEJA terlalu mepet sofa ({g:.0f} mm, min 350) @({f['x']},{f['y']})")
    fb = unary_union([box(f["x"], f["y"], f["x"] + f["w"], f["y"] + f["d"]) for f in d["furn"] if f["k"] not in NOBLOCK])
    for wid, tag, poly in door_swings(d):
        a = poly.intersection(fb).area
        if a > 2000:
            probs.append(f"PINTU {tag} ({wid}) menabrak perabot ({a/1e4:.1f} dm²)")
    # perabot saling tumpang / menembus dinding
    walls = obstacles(d, with_furn=False)
    fl = [f for f in d["furn"] if f["k"] not in NOBLOCK]
    for i, f in enumerate(fl):
        bf = box(f["x"], f["y"], f["x"] + f["w"], f["y"] + f["d"])
        if bf.intersection(walls).area > 6000:
            probs.append(f"MENEMBUS DINDING: {f['k']} @({f['x']},{f['y']})")
        for g in fl[i + 1:]:
            if bf.intersection(box(g["x"], g["y"], g["x"] + g["w"], g["y"] + g["d"])).area > 500:
                probs.append(f"TUMPANG: {f['k']} & {g['k']} @({f['x']},{f['y']})")
    if verbose:
        print(d["id"], "OK" if not probs else f"{len(probs)} masalah")
        for p in probs: print("   -", p)
    return probs


if __name__ == "__main__":
    bad = 0
    for k in (sys.argv[1:] or DESIGNS):
        bad += len(check(DESIGNS[k]))
    sys.exit(1 if bad else 0)
