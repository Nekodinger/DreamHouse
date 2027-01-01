import math
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, FancyArrowPatch, Circle, FancyBboxPatch, Rectangle
from shapely.geometry import Polygon, box
import geom as G

OUT = "/home/claude/out"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
INK = "#1d1d1b"
ZC = {"publik": "#E8B4A0", "semi": "#F3D98B", "privat": "#A9C6E8", "servis": "#C9C3B8", "taman": "#A8D5A2", "luar": "#EEEAE2"}


def poly_patches(ax, g, **kw):
    gs = [g] if isinstance(g, Polygon) else list(getattr(g, "geoms", []))
    for p in gs:
        ax.add_patch(MPoly(list(p.exterior.coords), closed=True, **kw))
        for h in p.interiors:
            ax.add_patch(MPoly(list(h.coords), closed=True, fc="white", ec="none"))


def base(ax, rooms_color=None, labels=True, alpha=1.0):
    for r in G.rooms:
        fc = rooms_color(r) if rooms_color else "#faf8f4"
        poly_patches(ax, r["poly"], fc=fc, ec="none", alpha=alpha)
    poly_patches(ax, G._fence, fc="#9a968f", ec="none")
    poly_patches(ax, G._house, fc=INK, ec="none")
    if labels:
        for r in G.rooms:
            c = r["poly"].representative_point() if r["id"] != "tamu" else box(75, 2500, 2000, 6000).centroid
            nm = r["name"].replace("R. KELUARGA + MAKAN", "R. KELUARGA").replace("HALAMAN ", "HLM. ")
            ax.text(c.x, c.y, nm, ha="center", va="center", fontsize=6.5, color=INK, weight="bold",
                    rotation=90 if r["id"] == "foyer" else 0)
    ax.set_xlim(-600, 7600); ax.set_ylim(-900, 14600)
    ax.set_aspect("equal"); ax.axis("off")


def arrow(ax, pts, color, lw=2.2, ls="-", head=True):
    xs, ys = zip(*pts)
    ax.plot(xs[:-1] + (xs[-1],), ys, color=color, lw=lw, ls=ls, solid_capstyle="round", zorder=5)
    if head:
        a = FancyArrowPatch(pts[-2], pts[-1], arrowstyle="-|>", mutation_scale=14, color=color, lw=lw, zorder=6)
        ax.add_patch(a)


def save(fig, name):
    fig.savefig(f"{OUT}/{name}", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# 1. ZONASI
def zonasi():
    fig, ax = plt.subplots(figsize=(4.2, 7.4))
    base(ax, rooms_color=lambda r: ZC[r["zone"]])
    hs = [("publik", "Publik (tamu)"), ("semi", "Semi-privat keluarga"), ("privat", "Privat (tidur)"),
          ("servis", "Servis"), ("taman", "Taman dalam (penyekat)")]
    for i, (k, t) in enumerate(hs):
        ax.add_patch(Rectangle((-500, -700 - i * 0), 1, 1, fc=ZC[k]))
    ax.text(3500, -650, "JALAN (S)", ha="center", fontsize=8, weight="bold")
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(fc=ZC[k], label=t) for k, t in hs], loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2, fontsize=7, frameon=False)
    save(fig, "D-zonasi.png")


# 2. SIRKULASI
def sirkulasi():
    fig, ax = plt.subplots(figsize=(4.2, 7.4))
    base(ax, rooms_color=lambda r: "#f7f4ee", alpha=1)
    arrow(ax, [(2500, -600), (2500, 2000), (2500, 3600), (1400, 4000)], "#C0392B")
    arrow(ax, [(1800, 4300), (2300, 5050), (2650, 5200)], "#C0392B", lw=1.6)
    arrow(ax, [(4000, -600), (4000, 2000), (3950, 5300), (3950, 6600), (3950, 9500), (2900, 9700)], "#1F5FA8")
    arrow(ax, [(3950, 9800), (3950, 11300)], "#1F5FA8", lw=1.6)
    arrow(ax, [(3950, 5400), (5000, 5400)], "#1F5FA8", lw=1.6)
    arrow(ax, [(3950, 7400), (3000, 7400), (2200, 7900)], "#1F5FA8", lw=1.4, ls="--")
    arrow(ax, [(5600, 10200), (5200, 11800), (5200, 13200)], "#2E8B57")
    arrow(ax, [(5800, 9800), (4900, 8000), (4150, 6000), (3900, 3600), (3000, 3300)], "#D68910", lw=1.6, ls=(0, (4, 2)))
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], color="#C0392B", lw=2.2, label="Tamu: teras → R. Tamu → WC tamu"),
          Line2D([], [], color="#1F5FA8", lw=2.2, label="Keluarga: foyer → R. Keluarga → hall/kamar"),
          Line2D([], [], color="#D68910", lw=1.6, ls="--", label="Tuan rumah menjamu (via pintu P3)"),
          Line2D([], [], color="#2E8B57", lw=2.2, label="Servis: dapur → cuci/jemur")]
    ax.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=1, fontsize=7, frameon=False)
    save(fig, "D-sirkulasi.png")


# 3. BUBBLE
def bubble():
    fig, ax = plt.subplots(figsize=(6.6, 7.2))
    N = {"Jalan": (3.5, -0.6, "luar"), "Halaman": (3.5, 0.8, "luar"), "Teras": (3.5, 2.0, "publik"),
         "R. Tamu": (1.6, 3.6, "publik"), "WC Tamu": (0.3, 4.9, "publik"), "Foyer": (4.2, 3.8, "semi"),
         "KT. Anak": (6.2, 4.4, "privat"), "Taman\nDalam": (1.6, 7.0, "taman"), "R. Keluarga\n+ Makan": (4.6, 7.0, "semi"),
         "Dapur": (6.0, 9.4, "servis"), "Hall": (3.6, 9.3, "semi"), "KT. Utama": (1.4, 10.6, "privat"),
         "KM": (3.8, 11.2, "servis"), "Servis\n(cuci/jemur)": (5.6, 12.6, "servis")}
    size = {"R. Keluarga\n+ Makan": 0.95, "Taman\nDalam": 0.9, "KT. Utama": 0.85, "R. Tamu": 0.8, "Dapur": 0.7,
            "KT. Anak": 0.72, "Foyer": 0.55, "Hall": 0.45, "KM": 0.45, "WC Tamu": 0.42, "Teras": 0.55,
            "Halaman": 0.55, "Jalan": 0.5, "Servis\n(cuci/jemur)": 0.6}
    E = [("Jalan", "Halaman", 3, "k"), ("Halaman", "Teras", 3, "k"), ("Teras", "R. Tamu", 3, "r"), ("R. Tamu", "WC Tamu", 2, "r"),
         ("Teras", "Foyer", 3, "b"), ("Foyer", "KT. Anak", 2, "b"), ("Foyer", "R. Keluarga\n+ Makan", 3, "b"),
         ("R. Tamu", "Foyer", 1, "o"), ("R. Keluarga\n+ Makan", "Taman\nDalam", 3, "b"), ("R. Keluarga\n+ Makan", "Dapur", 3, "b"),
         ("R. Keluarga\n+ Makan", "Hall", 3, "b"), ("Hall", "KT. Utama", 2, "b"), ("Hall", "KM", 2, "b"),
         ("Dapur", "Servis\n(cuci/jemur)", 2, "g"), ("Taman\nDalam", "KT. Utama", 1, "v"), ("Taman\nDalam", "R. Tamu", 1, "v")]
    col = {"k": "#555", "r": "#C0392B", "b": "#1F5FA8", "o": "#D68910", "g": "#2E8B57", "v": "#6AA84F"}
    for a, b, w, c in E:
        (x1, y1, _), (x2, y2, _) = N[a], N[b]
        ls = "--" if c in ("o", "v") else "-"
        ax.plot([x1, x2], [y1, y2], color=col[c], lw=w * 1.6, ls=ls, zorder=1, alpha=0.9)
    for k, (x, y, z) in N.items():
        ax.add_patch(Circle((x, y), size[k], fc=ZC[z], ec=INK, lw=1, zorder=2))
        ax.text(x, y, k, ha="center", va="center", fontsize=7.5, weight="bold", zorder=3)
    # separation line
    ax.plot([-0.6, 7.4], [5.75, 5.75], color="#C0392B", lw=1, ls=":")
    ax.text(7.35, 5.9, "batas tamu", ha="right", fontsize=7, color="#C0392B")
    from matplotlib.lines import Line2D
    hs = [Line2D([], [], color="#555", lw=4, label="hubungan langsung (tebal = kuat)"),
          Line2D([], [], color="#D68910", lw=2, ls="--", label="terbatas / dikunci (P3)"),
          Line2D([], [], color="#6AA84F", lw=2, ls="--", label="hubungan visual / cahaya saja")]
    ax.legend(handles=hs, loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=1, fontsize=7.5, frameon=False)
    ax.set_xlim(-0.8, 7.6); ax.set_ylim(-1.3, 13.4); ax.set_aspect("equal"); ax.axis("off")
    save(fig, "D-bubble.png")


# 4. OPSI TAMAN
def mini(ax, title, garden_rects, rooms, verdict, color):
    ax.add_patch(Rectangle((0, 0), 7, 14, fc="#faf8f4", ec=INK, lw=1.5))
    for (x, y, w, h, t, z) in rooms:
        ax.add_patch(Rectangle((x, y), w, h, fc=ZC[z], ec=INK, lw=0.8))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=6.3)
    for (x, y, w, h) in garden_rects:
        ax.add_patch(Rectangle((x, y), w, h, fc=ZC["taman"], ec="#3d7a35", lw=1.2, hatch="...."))
        ax.text(x + w / 2, y + h / 2, "TAMAN", ha="center", va="center", fontsize=7, weight="bold", color="#2d5a27")
    ax.set_title(title, fontsize=9, weight="bold", pad=4)
    ax.text(3.5, -1.0, verdict, ha="center", va="top", fontsize=7.2, color=color, wrap=True)
    ax.set_xlim(-0.3, 7.3); ax.set_ylim(-3.2, 14.3); ax.set_aspect("equal"); ax.axis("off")


def opsi():
    fig, axs = plt.subplots(1, 3, figsize=(8.4, 6.6))
    common_front = [(0, 0, 7, 1.5, "halaman", "luar"), (0, 1.5, 7, 1.0, "teras", "publik")]
    mini(axs[0], "A · Taman TENGAH",
         [(0, 6, 3.3, 3)],
         common_front + [(0, 2.5, 3.3, 3.5, "R. Tamu", "publik"), (3.3, 2.5, 1.3, 3.5, "foyer", "semi"), (4.6, 2.5, 2.4, 3.5, "KT2", "privat"),
                         (3.3, 6, 3.7, 3, "R. Kel.", "semi"), (0, 9, 3.3, 3.5, "KT1", "privat"), (3.3, 9, 1.3, 3.5, "hall\nKM", "servis"),
                         (4.6, 9, 2.4, 3.5, "Dapur", "servis"), (0, 12.5, 7, 1.5, "servis", "servis")],
         "✔ DIREKOMENDASIKAN\npenyekat tamu–keluarga,\ncahaya ke 3 ruang, ventilasi silang", "#2E7D32")
    mini(axs[1], "B · Taman POJOK depan",
         [(0, 2.5, 2.6, 3.0)],
         common_front + [(2.6, 2.5, 2.2, 3.0, "R. Tamu", "publik"), (4.8, 2.5, 2.2, 3.0, "foyer", "semi"),
                         (0, 5.5, 7, 3.5, "R. Kel. + Makan", "semi"), (0, 9, 3.5, 3.5, "KT1", "privat"), (3.5, 9, 3.5, 2, "KT2", "privat"),
                         (3.5, 11, 1.5, 1.5, "KM", "servis"), (5, 11, 2, 1.5, "Dapur", "servis"), (0, 12.5, 7, 1.5, "servis", "servis")],
         "✘ taman dekat jalan = bising,\ndilihat tamu; tengah rumah\ntetap gelap & pengap", "#B03A2E")
    mini(axs[2], "C · Taman TENGAH-BELAKANG",
         [(2.0, 9.5, 3.0, 3.0)],
         common_front + [(0, 2.5, 3.5, 3.5, "R. Tamu", "publik"), (3.5, 2.5, 3.5, 3.5, "foyer +\nKT2", "privat"),
                         (0, 6, 7, 3.5, "R. Kel. + Dapur", "semi"), (0, 9.5, 2.0, 3.0, "KT1", "privat"), (5.0, 9.5, 2.0, 3.0, "KM", "servis"),
                         (0, 12.5, 7, 1.5, "servis", "servis")],
         "± tenang & privat, tapi ruang\ntengah tanpa cahaya langsung;\nkamar sempit (2 m)", "#B9770E")
    save(fig, "D-opsi.png")


# 5. IKLIM (cahaya & udara)
def iklim():
    fig, ax = plt.subplots(figsize=(4.6, 7.6))
    base(ax, rooms_color=lambda r: "#f7f4ee")
    # sun path arc (lat ~6°S): sun passes near zenith, north side Apr–Aug, south side Oct–Feb
    import numpy as np
    t = np.linspace(0, math.pi, 50)
    # lokasi Joglo: muka rumah menghadap BARAT → matahari terbit di belakang (atas), terbenam di depan (bawah)
    ax.plot(3500 - 1500 * np.sin(t), 7000 + 7300 * np.cos(t), color="#E67E22", lw=1.5, ls="--")
    ax.plot(3500 + 1500 * np.sin(t), 7000 + 7300 * np.cos(t), color="#F5B041", lw=1.2, ls=":")
    ax.text(3500, 14020, "T (terbit)", fontsize=6.5, color="#E67E22", ha="center", bbox=dict(fc="white", ec="none", pad=1))
    ax.text(5600, -350, "B (terbenam) — sore\nmenyinari fasad depan", fontsize=6.3, color="#C0392B", ha="center")
    ax.text(1250, 11200, "Apr–Agu\ncondong\nke UTARA", fontsize=6.3, color="#E67E22", ha="center")
    ax.text(5750, 11200, "Okt–Feb\ncondong\nke SELATAN", fontsize=6.3, color="#B9770E", ha="center")
    ax.annotate("U", xy=(250, 13350), xytext=(1150, 13350), fontsize=9, weight="bold", ha="center", va="center",
                arrowprops=dict(arrowstyle="-|>", color="#1d1d1b", lw=1.4))
    # wind arrows
    for x in (1200, 2500, 4000, 5600):
        arrow(ax, [(x, -700), (x, 1800)], "#2E86C1", lw=1.6)
    arrow(ax, [(1400, 3200), (1400, 5700), (1500, 7400)], "#2E86C1", lw=1.4)
    arrow(ax, [(3900, 3000), (3900, 6800), (3000, 7500)], "#2E86C1", lw=1.4)
    arrow(ax, [(1700, 9300), (1700, 12000), (1700, 14300)], "#2E86C1", lw=1.4, ls="--")
    arrow(ax, [(5800, 9500), (5400, 12400), (5400, 14300)], "#2E86C1", lw=1.4, ls="--")
    for y in (6900, 7800):
        ax.annotate("", xy=(1700, y + 900), xytext=(1700, y), arrowprops=dict(arrowstyle="-|>", color="#C0392B", lw=1.3))
    ax.text(1850, 7700, "efek\ncerobong", fontsize=6.5, color="#C0392B", ha="left")
    ax.text(3500, -880, "angin masuk dari depan/barat (pagar semi-transparan)", ha="center", fontsize=7, color="#2E86C1")
    ax.text(3500, 14450, "keluar ke halaman servis / roster pagar", ha="center", fontsize=7, color="#2E86C1")
    save(fig, "D-iklim.png")


# 6. AKUSTIK
def akustik():
    fig, ax = plt.subplots(figsize=(8.4, 2.9))
    layers = [("Jalan", 1.0, "#d5d5d5", "±65–70 dBA"), ("Pagar +\ntanaman", 1.5, "#c7dcc0", "−3…5"),
              ("Halaman\n1,5 m", 1.2, "#EEEAE2", "jarak"), ("Teras", 1.0, ZC["publik"], ""),
              ("R. Tamu", 2.0, ZC["publik"], "aktivitas tamu"), ("dinding\n+JA", 0.8, "#555", ""),
              ("TAMAN\nDALAM 3 m", 2.2, ZC["taman"], "penyangga"), ("dinding\n+jendela", 0.8, "#555", ""),
              ("KT. Utama", 2.0, ZC["privat"], "target ±35–40 dBA")]
    x = 0
    for name, w, c, note in layers:
        ax.add_patch(Rectangle((x, 0), w, 2, fc=c, ec="white", lw=1.5))
        ax.text(x + w / 2, 1.0, name, ha="center", va="center", fontsize=7.5, weight="bold",
                color="white" if c == "#555" else INK) if c != "#555" else ax.text(x + w / 2, 1.0, name, ha="center", va="center", fontsize=6, color="white")
        ax.text(x + w / 2, -0.35, note, ha="center", va="center", fontsize=6.5, color="#555")
        x += w
    xs = [0, 2.5, 3.7, 4.7, 6.7, 7.5, 9.7, 10.5, 12.5]
    ys = [3.5, 3.15, 2.95, 2.9, 2.75, 2.35, 2.15, 1.95, 1.8]
    ax.plot(xs, [y + 0.1 for y in ys], color="#C0392B", lw=2)
    ax.text(12.55, 2.0, "tingkat\nkebisingan\n(ilustratif)", fontsize=6.5, color="#C0392B", va="bottom")
    ax.set_xlim(-0.2, 13.6); ax.set_ylim(-0.7, 3.9); ax.axis("off")
    save(fig, "D-akustik.png")


if __name__ == "__main__":
    zonasi(); sirkulasi(); bubble(); opsi(); iklim(); akustik()
    print("ok")
