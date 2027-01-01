"""RAB (Rencana Anggaran Biaya) Rumah Taman Dalam 7x14 — harga satuan perkiraan Jakarta Selatan, awal 2027.
Volume dihitung dari geometri (geom.py). Harga satuan = material + upah (all-in), spesifikasi standar.
"""
import json, math
import geom as G

H_WALL = 3.5  # m, dari tanah s/d ring balok
house_walls = [w for w in G.walls if w["kind"] in ("house", "party")]


def length(w):
    (x1, y1), (x2, y2) = w["a"], w["b"]
    return abs(x2 - x1 + y2 - y1) / 1000


L = sum(length(w) for w in house_walls)                     # m' as dinding bangunan
open_area = sum((o["e"] - o["s"]) / 1000 * ((o.get("head", 2400) - (0 if o["type"] in ("door", "slide") else o.get("sill", 0))) / 1000)
                for w in house_walls for o in w["openings"])
# dinding gunungan (di atas ring balok) pada dinding batas kiri & kanan
gable = 0
for k in ("front", "rear"):
    r = G.roof[k]
    span = (min(r["y1"], 12500) - max(r["y0"], 1500)) / 1000
    rise = (G.roof_z(r["ridge"]) - 3500) / 1000
    gable += 2 * 0.5 * span * rise
wall_area = L * H_WALL - open_area + gable
party_len = sum(length(w) for w in house_walls if w["kind"] == "party")
plaster_area = 2 * wall_area                                   # dua muka
roof_area = 0
for k in ("front", "rear"):
    r = G.roof[k]
    roof_area += 6.7 * (r["y1"] - r["y0"]) / 1000 / math.cos(math.radians(30))
floor_in = 7 * 10 - 3.225 * 3.0                                # lantai dalam (tanpa taman)
ceil_area = (6.85 * 3.5) * 2 + 6.7 * 1.1                        # blok depan + belakang + teras
win_area = sum((o["e"] - o["s"]) / 1000 * (o["head"] - o["sill"]) / 1000
               for w in house_walls for o in w["openings"] if o["type"] in ("window", "highwin"))

q = dict(L=round(L, 1), wall_area=round(wall_area, 1), roof_area=round(roof_area, 1), floor_in=round(floor_in, 1),
         ceil_area=round(ceil_area, 1), win_area=round(win_area, 2), open_area=round(open_area, 1))

# (kode, nama bagian, tahap timelapse, [ (uraian, volume, satuan, harga satuan) ])
S = [
 ("A", "Pekerjaan persiapan", 1, [
   ("Pembersihan lahan & pengukuran/pematokan", 98, "m²", 25_000),
   ("Bouwplank (papan patok)", 38, "m'", 75_000),
   ("Gudang material & direksi keet sementara", 1, "ls", 3_000_000),
   ("Pagar seng proyek sisi jalan", 7, "m'", 350_000),
   ("Air & listrik kerja ± 5 bulan", 1, "ls", 3_000_000),
   ("Mobilisasi, angkut material gang & buang puing", 1, "ls", 4_000_000),
 ]),
 ("B", "Pekerjaan tanah & pondasi", 2, [
   ("Galian tanah pondasi 60×80 cm", round(L * 0.6 * 0.8, 1), "m³", 125_000),
   ("Urugan pasir bawah pondasi t = 5 cm", round(L * 0.6 * 0.05, 1), "m³", 480_000),
   ("Aanstamping batu kosong t = 15 cm", round(L * 0.6 * 0.15, 1), "m³", 700_000),
   ("Pondasi batu kali 1:4 (30/50 × 60)", round(L * 0.24, 1), "m³", 1_250_000),
   ("Pondasi footplat 60×60 di titik kolom utama", 8, "titik", 1_100_000),
   ("Urugan tanah kembali & pemadatan", round(L * 0.6 * 0.8 / 3, 1), "m³", 90_000),
   ("Urugan tanah merah peninggian lantai t = 30 cm", round(floor_in * 0.3, 1), "m³", 300_000),
 ]),
 ("C", "Struktur beton bertulang (K-225)", 3, [
   ("Sloof 15/20", round(L * 0.03, 2), "m³", 5_000_000),
   ("Kolom utama 15/15 (8 titik)", round(8 * 3.5 * 0.0225, 2), "m³", 5_500_000),
   ("Kolom praktis 13/13", round(22 * 3.5 * 0.0169, 2), "m³", 5_200_000),
   ("Ring balok 15/20", round(L * 0.03, 2), "m³", 5_200_000),
   ("Plat dak ruang keluarga t = 10 cm", 6.7, "m²", 950_000),
   ("Waterproofing dak", 11.1, "m²", 200_000),
 ]),
 ("D", "Dinding", 3, [
   ("Pasangan bata ringan 10 cm", round(wall_area, 1), "m²", 150_000),
   ("Plesteran + acian dua muka", round(plaster_area, 1), "m²", 82_000),
   ("Sudut, tali air & meja beton jendela", 1, "ls", 3_500_000),
 ]),
 ("E", "Atap", 4, [
   ("Rangka atap baja ringan + reng", round(roof_area, 1), "m²", 175_000),
   ("Genteng metal pasir + nok", round(roof_area, 1), "m²", 135_000),
   ("Insulasi aluminium foil + glasswool", round(roof_area, 1), "m²", 80_000),
   ("Lisplang GRC + finishing", 26.8, "m'", 120_000),
   ("Talang & pipa air hujan", 1, "ls", 3_800_000),
   ("Skylight kaca tempered/laminated + rangka", 4.4, "m²", 1_300_000),
 ]),
 ("H", "Kusen, pintu & jendela", 5, [
   ("P1 pintu utama 2 daun kayu engineered + kusen", 1, "unit", 6_500_000),
   ("P2 pintu keluarga kayu", 1, "unit", 3_500_000),
   ("P3/P4 pintu HDF + kusen aluminium", 3, "unit", 2_400_000),
   ("P5 pintu KM/WC PVC/aluminium", 2, "unit", 1_500_000),
   ("P6 pintu servis aluminium + kaca", 1, "unit", 2_700_000),
   ("PG pintu geser kaca 2 daun 270×240 ke taman", 1, "unit", 8_500_000),
   ("Jendela aluminium + kaca 5 mm", round(win_area, 1), "m²", 1_200_000),
   ("Kunci, engsel, handle, grendel", 1, "ls", 3_500_000),
   ("Kisi kayu depan KT. Anak", 1, "ls", 2_800_000),
 ]),
 ("F", "Plafon", 6, [
   ("Plafon gypsum 9 mm rangka hollow", round(ceil_area, 1), "m²", 175_000),
   ("List profil gypsum", 95, "m'", 35_000),
 ]),
 ("G", "Lantai & dinding keramik", 6, [
   ("Lantai kerja / rabat beton t = 7 cm", round(floor_in, 1), "m²", 125_000),
   ("Granit 60×60 unpolished", round(floor_in - 4, 1), "m²", 285_000),
   ("Keramik teras anti-slip", 6.2, "m²", 230_000),
   ("Keramik lantai KM & WC tamu", 3.5, "m²", 240_000),
   ("Keramik dinding KM & WC h 1,6 m", 17, "m²", 250_000),
   ("Plint granit", 80, "m'", 45_000),
 ]),
 ("I", "Sanitasi & plumbing", 7, [
   ("Kloset duduk + shower spray", 2, "unit", 3_000_000),
   ("Wastafel + kran + sifon", 2, "unit", 1_300_000),
   ("Shower set, floor drain & aksesoris KM", 1, "ls", 2_200_000),
   ("Sink dapur + kran", 1, "unit", 2_200_000),
   ("Instalasi air bersih pipa PPR", 1, "ls", 5_000_000),
   ("Instalasi air kotor & bekas PVC 3–4\"", 1, "ls", 6_000_000),
   ("Septic tank biotech 1,2 m³ terpasang", 1, "unit", 6_000_000),
   ("Sumur resapan Ø 80 buis beton", 2, "unit", 2_700_000),
   ("Tandon 550 L + dudukan + pompa", 1, "ls", 4_200_000),
 ]),
 ("J", "Instalasi listrik", 7, [
   ("Titik lampu, saklar & stop kontak", 28, "titik", 380_000),
   ("Panel MCB 6 grup + grounding", 1, "ls", 2_800_000),
   ("Lampu downlight LED", 18, "unit", 130_000),
   ("Pasang baru PLN 2.200 VA (perkiraan)", 1, "ls", 2_800_000),
 ]),
 ("K", "Pengecatan", 7, [
   ("Cat dinding interior (dasar + 2 lapis)", round(wall_area * 1.3, 1), "m²", 40_000),
   ("Cat eksterior weathershield", round(wall_area * 0.7, 1), "m²", 60_000),
   ("Cat plafon", round(ceil_area, 1), "m²", 32_000),
 ]),
 ("L", "Pagar & halaman", 8, [
   ("Pagar depan h 1,8 m (pondasi, pilar, kisi komposit, pintu geser)", 6.7, "m'", 2_400_000),
   ("Pagar belakang bata plester h 2,2 m + roster", 6.7, "m'", 1_400_000),
   ("Paving halaman depan & rabat halaman servis", 17.6, "m²", 200_000),
 ]),
 ("M", "Taman dalam", 8, [
   ("Tanah taman, rumput, pohon & tanaman", 1, "ls", 4_800_000),
   ("Kolam kecil + pompa sirkulasi", 1, "ls", 3_800_000),
   ("Vertical garden + irigasi tetes", 1, "ls", 3_200_000),
   ("Koral & batu pijak", 1, "ls", 1_300_000),
 ]),
 ("N", "Dapur & penyelesaian", 9, [
   ("Meja dapur beton + top granit + kabinet bawah", 3.4, "m'", 2_300_000),
   ("Meja bar / makan", 1.4, "m'", 2_000_000),
   ("Pembersihan akhir & serah terima", 1, "ls", 1_800_000),
 ]),
]

STAGES = [
    (1, "Persiapan lahan", 0, 1), (2, "Galian & pondasi", 1, 3), (3, "Struktur & dinding", 3, 8),
    (4, "Rangka atap & genteng", 8, 10), (5, "Kusen, pintu & jendela", 10, 12), (6, "Plafon & lantai", 12, 15),
    (7, "Instalasi & pengecatan", 15, 17), (8, "Pagar, halaman & taman", 17, 19), (9, "Dapur & serah terima", 19, 20),
]
JASA = 0.08      # manajemen proyek & keuntungan kontraktor
CADANGAN = 0.10  # biaya tak terduga

sections = []
sub = 0
for code, name, st, items in S:
    rows = [dict(u=u, v=v, s=s, h=h, t=round(v * h)) for u, v, s, h in items]
    tot = sum(r["t"] for r in rows)
    sub += tot
    sections.append(dict(code=code, name=name, stage=st, items=rows, total=tot))

stages = []
for n, name, a, b in STAGES:
    fis = sum(s["total"] for s in sections if s["stage"] == n)
    stages.append(dict(n=n, name=name, start=a, end=b, fisik=fis,
                       total=round(fis * (1 + JASA + CADANGAN)), secs=[s["code"] for s in sections if s["stage"] == n]))
jasa = round(sub * JASA)
cad = round(sub * CADANGAN)
total = sub + jasa + cad
out = dict(lokasi="Jakarta Selatan", basis="Perkiraan harga awal 2027 (material + upah), spesifikasi standar",
           qty=q, sections=sections, subtotal=sub, jasa=jasa, jasa_pct=JASA, cadangan=cad, cadangan_pct=CADANGAN,
           total=total, luas_tertutup=60.1, luas_teras=7.0, stages=stages, minggu=20)
if __name__ == "__main__":
    json.dump(out, open("/home/claude/rab.json", "w"), ensure_ascii=False)
    print(q)
    for s in sections:
        print(f'{s["code"]} {s["name"]:32s} {s["total"]/1e6:7.1f} jt')
    print(f"subtotal {sub/1e6:.1f}  jasa {jasa/1e6:.1f}  cadangan {cad/1e6:.1f}  TOTAL {total/1e6:.1f} jt  per m2 tertutup {sub/60.1/1e6:.2f}")
    for s in stages:
        print(s["n"], s["name"], s["start"], s["end"], round(s["total"] / 1e6, 1))
