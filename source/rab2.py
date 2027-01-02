import math
"""RAB per desain (t60/t45/t36/t27) x spesifikasi (standar/ekonomis/hemat) — Joglo, Kembangan, Jakarta Barat, awal 2027.
Volume dihitung dari geometri desain (designs.py). Harga satuan all-in (material + upah).
"""
import json, math, os
from designs import DESIGNS

SLOPE = math.tan(math.radians(30))
H_WALL = 3.5
JASA, CADANGAN = 0.08, 0.10
LOKASI = "Joglo, Kembangan, Jakarta Barat"
# Harga satuan awal disusun untuk Jakarta Selatan; disesuaikan ke Jakarta Barat dengan Indeks Kemahalan Konstruksi BPS 2025
IKK_JAKBAR, IKK_JAKSEL = 113.82, 112.28
REG = IKK_JAKBAR / IKK_JAKSEL
ACUAN = [
    dict(k="Indeks Kemahalan Konstruksi (BPS 2025)", v="Jakarta Barat 113,82 · Jakarta Selatan 112,28 → harga satuan × 1,014"),
    dict(k="Bata ringan (toko di Jakarta Barat)", v="± Rp 450 rb/m³"),
    dict(k="Bata merah", v="± Rp 1.000/biji"),
    dict(k="Pasir cor", v="± Rp 1,3 jt per colt"),
    dict(k="Semen Gresik MU-301 40 kg (Mar 2026)", v="Rp 60.400/sak"),
    dict(k="Semen Tiga Roda 50 kg · besi beton ulir 10 mm (Jakarta, Mei 2026)", v="± Rp 68.000/sak · ± Rp 12.800/kg"),
    dict(k="Patokan borongan rumah 1 lantai Jakarta (awal 2026)", v="± Rp 4,5 jt/m² bangunan (material standar + upah); RAB ini juga menghitung pagar, langsir, drainase, perabot, fondasi siap 2 lantai (rumah sederhana), jasa kontraktor & cadangan"),
    dict(k="UMP DKI Jakarta 2026", v="Rp 5.729.876/bulan"),
    dict(k="Kondisi tapak", v="Kaveling di belakang ruko, akses dari barat lewat gang → ada biaya langsir material"),
]

SPECS = {
    "standar": dict(label="Standar", desc="Granit 60×60, plafon gypsum, kusen aluminium & kayu engineered, taman lengkap"),
    "ekonomis": dict(label="Ekonomis", desc="Keramik 60×60, plafon PVC/gypsum, kusen aluminium standar, taman sederhana"),
    "hemat": dict(label="Hemat", desc="Keramik 40×40, plafon hanya ruang utama, kusen aluminium, finishing bertahap"),
}
# faktor harga satuan per bagian (spesifikasi material lebih sederhana)
FAC = {
    "standar": dict(),
    "ekonomis": dict(B=.97, D=.92, E=.86, H=.72, F=.78, G=.62, I=.72, J=.82, K=.82, L=.62, M=.5, N=.6),
    "hemat": dict(A=.75, B=.85, C=.9, D=.72, E=.65, H=.45, F=.62, G=.47, I=.45, J=.62, K=.58, L=.42, M=.28, N=.42),
}
RENAME = {
    "ekonomis": {"Granit 60×60 unpolished": "Keramik 60×60 (KW1)", "Plafon gypsum 9 mm rangka hollow": "Plafon PVC/gypsum rangka hollow",
                 "P1 pintu utama 2 daun kayu engineered + kusen": "P1 pintu utama kayu olahan + kusen aluminium",
                 "Plint granit": "Plint keramik", "Genteng metal pasir + nok": "Genteng metal polos + nok"},
    "hemat": {"Granit 60×60 unpolished": "Keramik 40×40", "Plafon gypsum 9 mm rangka hollow": "Plafon PVC ruang utama saja",
              "P1 pintu utama 2 daun kayu engineered + kusen": "P1 pintu utama panel + kusen aluminium",
              "Plint granit": "Plint keramik", "Genteng metal pasir + nok": "Seng gelombang/spandek + nok",
              "Cat eksterior weathershield": "Cat eksterior standar", "Pasangan bata ringan 10 cm": "Pasangan batako/bata ringan 10 cm",
              "Pagar depan h 1,8 m (pondasi, pilar, kisi komposit, pintu geser)": "Pagar depan sederhana (pilar + besi hollow, pintu geser)", "Insulasi aluminium foil + glasswool": "Insulasi aluminium foil"},
}


def L_(w):
    (x1, y1), (x2, y2) = w["a"], w["b"]
    return abs(x2 - x1 + y2 - y1) / 1000


def rab(d, spec):
    st = d["site"]; BE = st["build_end"]; LW, LD = st.get("lot", [7000, 14000])
    hw = [w for w in d["walls"] if w["kind"] in ("house", "party")]
    L = sum(L_(w) for w in hw)
    ops = [o for w in hw for o in w["openings"]]
    open_area = sum((o["e"] - o["s"]) / 1000 * ((o.get("head", 2400) - (0 if o["type"] in ("door", "slide") else o.get("sill", 0))) / 1000) for o in ops)
    gable = 0
    for r in st["gables"]:
        span = (min(r["y1"], BE) - max(r["y0"], 1500)) / 1000
        rise = (r["eave_z"] + (r["y1"] - r["y0"]) / 2 * SLOPE - H_WALL * 1000) / 1000
        gable += 2 * .5 * span * rise
    wall_area = L * H_WALL - open_area + gable
    fence_mid = sum(L_(w) for w in d["walls"] if w["kind"] == "fence_mid")
    roof_area = sum((r["x1"] - r["x0"]) / 1000 * (r["y1"] - r["y0"]) / 1000 / math.cos(math.radians(30)) for r in st["gables"])
    flat = sum((f["x1"] - f["x0"]) * (f["y1"] - f["y0"]) / 1e6 for f in st["flats"])
    sky = sum((f["sky"][2] - f["sky"][0]) * (f["sky"][3] - f["sky"][1]) / 1e6 for f in st["flats"] if f.get("sky"))
    if spec == "hemat": sky = sum((f["sky"][2] - f["sky"][0]) * (f["sky"][3] - f["sky"][1]) / 1e6 for f in st["flats"] if f.get("sky") and f.get("kolam"))
    floor_in = sum((f[2] - f[0]) * (f[3] - f[1]) / 1e6 for f in st["floors"])
    ceil = sum((c[2] - c[0]) * (c[3] - c[1]) / 1e6 for c in st["ceilings"]) + 6.7 * 1.1
    if spec == "hemat": ceil *= .7
    win_area = sum((o["e"] - o["s"]) / 1000 * (o["head"] - o["sill"]) / 1000 for o in ops if o["type"] in ("window", "highwin"))
    cnt = lambda pred: sum(1 for o in ops if pred(o))
    n_p1 = cnt(lambda o: o["type"] == "door" and o["tag"] == "P1")
    n_p2 = cnt(lambda o: o["type"] == "door" and o["tag"] == "P2")
    n_p34 = cnt(lambda o: o["type"] == "door" and o["tag"] in ("P3", "P4"))
    n_p5 = cnt(lambda o: o["type"] == "door" and o["tag"] == "P5")
    n_p6 = cnt(lambda o: o["type"] == "door" and o["tag"] == "P6")
    n_pg = cnt(lambda o: o["type"] == "slide")
    p1_two = any(o.get("leaves") == 2 for o in ops if o.get("tag") == "P1")
    kms = [r for r in d["rooms"] if r["id"] in ("km", "wctamu")]
    km_area = sum(r["area"] for r in kms)
    km_wall = sum(2 * ((r["poly"].bounds[2] - r["poly"].bounds[0]) + (r["poly"].bounds[3] - r["poly"].bounds[1])) / 1000 for r in kms) * 1.6
    taman = next(r for r in d["rooms"] if r["id"] == "taman")["area"]
    tk = taman / 8.76
    servis = next((r for r in d["rooms"] if r["id"] == "servis"), {"area": 0})["area"]
    halaman = next(r for r in d["rooms"] if r["id"] == "halaman")["area"]
    carport = next((r["area"] for r in d["rooms"] if r["id"] == "carport"), 0)
    counter = sum(max(f["w"], f["d"]) / 1000 for f in d["furn"] if f["k"] == "counter" and "bar" not in (f.get("label") or ""))
    bar = sum(max(f["w"], f["d"]) / 1000 for f in d["furn"] if f["k"] == "counter" and "bar" in (f.get("label") or ""))
    n_main = max(4, round(L / 8)); n_prak = round(L / 3)
    if st.get("siap2"):   # grid kolom struktur untuk lantai 2: jarak maks ± 3,5 m
        fx0 = min(f[0] for f in st["floors"]); fx1 = max(f[2] for f in st["floors"]); fy0 = min(f[1] for f in st["floors"]); fy1 = max(f[3] for f in st["floors"])
        n_main = (math.ceil((fx1 - fx0) / 3500) + 1) * (math.ceil((fy1 - fy0) / 3500) + 1); n_prak = max(0, n_prak - n_main // 2)
    weeks = 20 if d["id"] == "t60" else max(11, round(20 * (d["area"] / 60) ** .62))
    nk = len(kms)
    S = [
        ("A", "Pekerjaan persiapan", 1, [
            ("Pembersihan lahan & pengukuran/pematokan", round(LW * LD / 1e6), "m²", 25_000),
            ("Bouwplank (papan patok)", round(2 * (LW / 1000 + (BE - 2500) / 1000) + 4), "m'", 75_000),
            ("Gudang material & direksi keet sementara", 1, "ls", 800_000 if st.get("simple") else (3_000_000 if weeks > 14 else 2_000_000)),
            ("Pagar seng proyek sisi gang", round(LW / 1000, 1), "m'", 350_000),
            (f"Air & listrik kerja ± {math.ceil(weeks / 4.3)} bulan", 1, "ls", round(3_000_000 * weeks / 20, -4)),
            ("Mobilisasi, angkut material gang & buang puing", 1, "ls", round(4_000_000 * (.6 + .4 * d["area"] / 60), -4)),
            ("Langsir material dari jalan ke kaveling (truk tidak bisa masuk gang, ± 30–50 m)", round(L * .55 + floor_in * .45 + roof_area * .05, 1), "m³", 85_000),
        ]),
        ("B", "Pekerjaan tanah & pondasi", 2, [
            ("Galian tanah pondasi 60×80 cm", round(L * .48, 1), "m³", 125_000),
            ("Urugan pasir bawah pondasi t = 5 cm", round(L * .03, 1), "m³", 480_000),
            ("Aanstamping batu kosong t = 15 cm", round(L * .09, 1), "m³", 700_000),
            ("Pondasi batu kali 1:4 (30/50 × 60)", round(L * .24, 1), "m³", 1_250_000),
            ("Pondasi footplat 100×100 t 30 cm di tiap kolom (SIAP 2 LANTAI)" if st.get("siap2") else "Pondasi footplat 60×60 di titik kolom utama",
             n_main if st.get("siap2") else (0 if st.get("simple") else n_main), "titik", 2_100_000 if st.get("siap2") else 1_100_000),
            ("Urugan tanah kembali & pemadatan", round(L * .16, 1), "m³", 90_000),
            ("Urugan tanah merah peninggian lantai t = 30 cm", round(floor_in * .3, 1), "m³", 300_000),
        ]),
        ("C", "Struktur beton bertulang (K-225)", 3, [
            ("Sloof 20/30 (siap 2 lantai)" if st.get("siap2") else "Sloof 15/20", round(L * (.06 if st.get("siap2") else .03), 2), "m³", 5_000_000),
            (f"Kolom utama 20/20 4D13 + stek tulangan ke lantai 2 ({n_main} titik)" if st.get("siap2") else f"Kolom utama 15/15 ({n_main} titik)",
             round(n_main * 3.5 * (.04 if st.get("siap2") else .0225), 2), "m³", 6_200_000 if st.get("siap2") else 5_500_000),
            ("Kolom praktis 13/13", round(n_prak * 3.5 * .0169, 2), "m³", 5_200_000),
            ("Ring balok 15/20", round(L * .03, 2), "m³", 5_200_000),
            ("Plat dak beton t = 10 cm", round(flat - sky, 1), "m²", 950_000),
            ("Waterproofing dak", round(flat, 1), "m²", 200_000),
        ]),
        ("D", "Dinding", 3, [
            ("Pasangan bata ringan 10 cm", round(wall_area, 1), "m²", 150_000),
            ("Plesteran + acian dua muka", round(2 * wall_area, 1), "m²", 82_000),
            ("Sudut, tali air & meja beton jendela", 1, "ls", round(3_500_000 * d["area"] / 60, -4)),
        ] + ([("Dinding pembatas taman bata + roster h 2,4 m", round(fence_mid, 1), "m'", 1_100_000)] if fence_mid else [])),
        ("E", "Atap", 4, [
            ("Rangka atap baja ringan + reng", round(roof_area, 1), "m²", 175_000),
            ("Genteng metal pasir + nok", round(roof_area, 1), "m²", 135_000),
            ("Insulasi aluminium foil + glasswool", round(roof_area, 1), "m²", 80_000),
            ("Lisplang GRC + finishing", round(sum(2 * (r["x1"] - r["x0"]) / 1000 for r in st["gables"]), 1), "m'", 120_000),
            ("Talang & pipa air hujan", 1, "ls", round(1_900_000 * len(st["gables"]), -4)),
        ] + ([("Atap kaca laminated 6+6 mm low-E + rangka hollow galvanis + louvre ventilasi" if st.get("kolam") else "Skylight kaca tempered/laminated + rangka", round(sky, 1), "m²", 1_450_000 if st.get("kolam") else 1_300_000)] if sky else [])),
        ("H", "Kusen, pintu & jendela", 5, [r for r in [
            ("P1 pintu utama 2 daun kayu engineered + kusen" if p1_two else "P1 pintu utama kayu engineered + kusen", n_p1, "unit", 6_500_000 if p1_two else 4_200_000),
            ("P2 pintu keluarga kayu", n_p2, "unit", 3_500_000),
            ("P3/P4 pintu HDF + kusen aluminium", n_p34, "unit", 2_400_000),
            ("P5 pintu KM/WC PVC/aluminium", n_p5, "unit", 1_500_000),
            ("P6 pintu servis aluminium + kaca", n_p6, "unit", 2_700_000),
            ("PG pintu geser kaca 2 daun ke taman", n_pg, "unit", 8_500_000),
            ("Jendela aluminium + kaca 5 mm", round(win_area, 1), "m²", 1_200_000),
            ("Kunci, engsel, handle, grendel", 1, "ls", round(3_500_000 * (n_p1 + n_p2 + n_p34 + n_p5 + n_p6) / 9, -4)),
            ("Kisi kayu depan jendela kamar", 1, "ls", round(1_560_000 * (st["kisi"][1] - st["kisi"][0]) / 1000, -4)),
        ] if r[1]]),
        ("F", "Plafon", 6, [
            ("Plafon gypsum 9 mm rangka hollow", round(ceil, 1), "m²", 175_000),
            ("List profil gypsum", round(ceil * 1.5), "m'", 35_000),
        ]),
        ("G", "Lantai & dinding keramik", 6, [
            ("Lantai kerja / rabat beton t = 7 cm", round(floor_in, 1), "m²", 125_000),
            ("Granit 60×60 unpolished", round(floor_in - km_area - 1, 1), "m²", 285_000),
            ("Keramik teras anti-slip", 6.2, "m²", 230_000),
            ("Keramik lantai KM" + (" & WC tamu" if nk > 1 else ""), round(km_area, 1), "m²", 240_000),
            ("Keramik dinding KM h 1,6 m", round(km_wall, 1), "m²", 250_000),
            ("Plint granit", round(L * 1.2), "m'", 45_000),
        ]),
        ("I", "Sanitasi & plumbing", 7, [
            ("Kloset duduk + shower spray", nk, "unit", 3_000_000),
            ("Wastafel + kran + sifon", nk, "unit", 1_300_000),
            ("Shower set, floor drain & aksesoris KM", 1, "ls", 2_200_000),
            ("Sink dapur + kran", 1, "unit", 2_200_000),
            ("Instalasi air bersih pipa PPR", 1, "ls", round(5_000_000 * (.5 + .5 * d["area"] / 60), -4)),
            ("Instalasi air kotor & bekas PVC 3–4\"", 1, "ls", round(6_000_000 * (.5 + .5 * d["area"] / 60), -4)),
            ("Septic tank biotech 1,2 m³ terpasang", 1, "unit", 6_000_000),
            ("Sumur resapan Ø 80 buis beton", 2 if d["area"] > 40 else 1, "unit", 2_700_000),
            ("Tandon 550 L + dudukan + pompa", 1, "ls", 4_200_000),
        ]),
        ("J", "Instalasi listrik", 7, [
            ("Titik lampu, saklar & stop kontak", round(floor_in * .47), "titik", 380_000),
            ("Panel MCB + grounding", 1, "ls", 2_800_000 if d["area"] > 40 else 2_000_000),
            ("Lampu downlight LED", round(floor_in * .3), "unit", 130_000),
            ("Pasang baru PLN " + ("2.200" if d["area"] > 40 else "1.300") + " VA (perkiraan)", 1, "ls", 2_800_000 if d["area"] > 40 else 1_900_000),
        ]),
        ("K", "Pengecatan", 7, [
            ("Cat dinding interior (dasar + 2 lapis)", round(wall_area * 1.3, 1), "m²", 40_000),
            ("Cat eksterior weathershield", round(wall_area * .7, 1), "m²", 60_000),
            ("Cat plafon", round(ceil, 1), "m²", 32_000),
        ]),
        ("L", "Pagar & halaman", 8, [
            ("Pagar depan h 1,8 m (pondasi, pilar, kisi komposit, pintu geser)", round((LW - 300) / 1000, 1), "m'", 2_400_000),
        ] + ([] if spec == "hemat" else [("Pagar belakang bata plester h 2,2 m + roster", round((LW - 300) / 1000, 1), "m'", 1_400_000)]) + [
            ("Paving jalur masuk & parkir (sisa halaman: tanah + rumput)" if st.get("simple") else "Paving halaman depan" + (" & rabat halaman belakang" if st["rear"]["kind"] == "servis" else ""),
             round(min(halaman, 12) if st.get("simple") else halaman + (servis if st["rear"]["kind"] == "servis" else 0), 1), "m²", 200_000),
        ] + ([("Urugan, rumput & jalur setapak lahan tumbuh", round(servis, 1), "m²", 55_000)] if st["rear"]["kind"] != "servis" else [])
          + ([("Carport: rabat beton bertulang t = 10 cm + nat", round(carport, 1), "m²", 260_000)] if carport else [])),
        ("M", "Taman & jemur sederhana", 8, [("Rumput gajah mini, tanaman pagar & tiang jemuran", 1, "ls", 1_600_000)]) if st.get("simple") else
        ("M", "Kolam ikan & tempat sholat" if st.get("kolam") else "Taman dalam", 8, ([
            ("Kolam ikan beton bertulang d 80 cm + waterproofing", round(taman * .85, 1), "m²", 1_150_000),
            ("Filter biologis + pompa sirkulasi + UV + overflow ke resapan", 1, "ls", 4_200_000),
            ("Dek kayu bengkirai tempat sholat + tiang besi galvanis + jembatan", round(DK_area(d), 1), "m²", 1_650_000),
            ("Rak mukena/Al-Qur'an + sajadah + lampu dek", 1, "ls", 1_200_000),
            ("Tanaman tepi kolam, koral & batu kali", 1, "ls", 1_800_000),
            ("Ikan koi/nila hias starter", 1, "ls", 600_000),
        ] if st.get("kolam") else [
            ("Tanah taman, rumput, pohon & tanaman", 1, "ls", round(4_800_000 * tk, -4)),
            ("Kolam kecil + pompa sirkulasi", 1, "ls", round(3_800_000 * (.7 + .3 * tk), -4)),
            ("Vertical garden + irigasi tetes", 1, "ls", round(3_200_000 * (TM_len(st) / 2.7), -4)),
            ("Koral & batu pijak", 1, "ls", round(1_300_000 * tk, -4)),
        ])),
        ] + ([("P", "Drainase & air hujan", 2, [
            ("Bak kontrol 40×40 + tutup (sambungan talang & air bekas)", 3, "unit", 550_000),
            ("Saringan lemak sederhana di bawah sink dapur", 1, "unit", 450_000),
            ("Saluran tepi halaman depan + grill ke saluran gang", round((LW - 300) / 1000, 1), "m'", 300_000),
        ])] if st.get("simple") else []) + ([("P", "Drainase & air hujan", 2, [
            ("Talang jurai/valley galvalum + pipa tegak PVC 4\" ke bak kontrol", round(2 * (yb_(d) - 1200) / 1000 * .6 + 8, 1), "m'", 165_000),
            ("Bak kontrol 40×40 + tutup besi (tiap belokan/pertemuan)", 5, "unit", 650_000),
            ("Grease trap dapur (bak penangkap lemak) sebelum saluran", 1, "unit", 1_400_000),
            ("Saluran U-ditch 20 + grill halaman depan & belakang, miring 1 % ke saluran gang", round(2 * (LW - 300) / 1000, 1), "m'", 420_000),
            ("Pipa air bekas (cuci piring, mesin cuci, KM) PVC 3\" miring 2 % ke bak kontrol", round((yb_(d) - 2500) / 1000 + 6, 1), "m'", 95_000),
            ("Floor drain anti-bau area jemur/cuci + teras", 3, "unit", 250_000),
        ])] if st.get("kolam") else []) + [
        ("N", "Dapur & penyelesaian", 9, [
            ("Meja dapur beton + top granit + kabinet bawah", round(counter, 1), "m'", 2_300_000),
        ] + ([("Meja bar / makan", round(bar, 1), "m'", 2_000_000)] if bar else []) + [
            ("Pembersihan akhir & serah terima", 1, "ls", round(1_800_000 * (.6 + .4 * d["area"] / 60), -4)),
        ]),
        ("O", "Perabot & furnitur", 10, furniture_items(d, spec)),
    ]
    fac, ren = FAC[spec], RENAME.get(spec, {})
    sections, sub = [], 0
    for code, name, stg, items in S:
        items = [it for it in items if it[1]]
        f = 1 if code == "O" else fac.get(code, 1)
        rows = [dict(u=ren.get(u, u), v=v, s=s, h=round(h * f * REG, -3), t=round(v * round(h * f * REG, -3))) for u, v, s, h in items]
        tot = sum(r["t"] for r in rows); sub += tot
        sections.append(dict(code=code, name=name, stage=stg, items=rows, total=tot))
    base = [(1, "Persiapan lahan", 0, 1), (2, "Galian & pondasi", 1, 3), (3, "Struktur & dinding", 3, 8), (4, "Rangka atap & genteng", 8, 10),
            (5, "Kusen, pintu & jendela", 10, 12), (6, "Plafon & lantai", 12, 15), (7, "Instalasi & pengecatan", 15, 17),
            (8, "Pagar, halaman & taman", 17, 19), (9, "Dapur & serah terima", 19, 20), (10, "Perabot & pindahan", 20, 21)]
    k = weeks / 20
    q2 = lambda v: round(v * k * 2) / 2
    stages = []
    for n, name, a, b in base:
        fis = sum(s["total"] for s in sections if s["stage"] == n)
        mark = CADANGAN if n == 10 else JASA + CADANGAN          # perabot dibeli sendiri: tanpa jasa kontraktor
        stages.append(dict(n=n, name=name, start=q2(a) if n < 10 else weeks, end=q2(b) if n < 9 else (weeks if n == 9 else weeks + 1),
                           fisik=fis, total=round(fis * (1 + mark)), furn=n == 10, secs=[s["code"] for s in sections if s["stage"] == n]))
    furn = sum(s["total"] for s in sections if s["code"] == "O")
    jasa, cad = round((sub - furn) * JASA), round(sub * CADANGAN)
    return dict(design=d["id"], spec=spec, title=f"{d['name']} · {SPECS[spec]['label']}", lokasi=LOKASI, acuan=ACUAN[:-1] + [dict(k="Kondisi tapak", v=d["site"].get("tapak", ACUAN[-1]["v"]))], ikk=round(REG, 4),
                basis=f"Perkiraan harga awal 2027 (material + upah), spesifikasi {SPECS[spec]['label'].lower()}",
                qty=dict(L=round(L, 1), wall_area=round(wall_area, 1), roof_area=round(roof_area, 1), floor_in=round(floor_in, 1), ceil_area=round(ceil, 1), win_area=round(win_area, 2)),
                sections=sections, subtotal=sub, jasa=jasa, jasa_pct=JASA, cadangan=cad, cadangan_pct=CADANGAN, total=sub + jasa + cad, furnitur=furn,
                luas_tertutup=d["area"], luas_teras=round(next(r["area"] for r in d["rooms"] if r["id"] == "teras"), 1), stages=stages, minggu=weeks + 1)


# harga perabot (Rp, perkiraan pasar Jabodetabek 2026/27): standar / ekonomis / hemat
PF = {
    "sofa3": ("Sofa 3 dudukan", (6_500_000, 3_500_000, 2_000_000)), "sofa2": ("Sofa 2 dudukan", (4_500_000, 2_500_000, 1_500_000)),
    "coffee": ("Meja tamu / meja kopi", (1_500_000, 800_000, 400_000)), "dining": ("Meja makan", (3_500_000, 2_000_000, 1_000_000)),
    "stool": ("Kursi makan / bar", (750_000, 400_000, 200_000)), "bed16": ("Ranjang 160×200 + kasur", (7_500_000, 4_500_000, 2_800_000)),
    "bed10": ("Ranjang 100×200 + kasur", (4_500_000, 2_800_000, 1_800_000)), "wardrobe": ("Lemari pakaian (per m lebar)", (4_500_000, 2_500_000, 1_500_000)),
    "night": ("Nakas", (1_200_000, 600_000, 300_000)), "desk": ("Meja belajar + kursi", (2_000_000, 1_200_000, 600_000)),
    "cabinet": ("Rak / bufet (per m)", (2_500_000, 1_400_000, 800_000)), "fridge": ("Kulkas 2 pintu", (6_500_000, 4_200_000, 2_800_000)),
    "washer": ("Mesin cuci", (4_500_000, 3_000_000, 2_200_000)), "tv": ("TV LED 43\"", (5_000_000, 3_500_000, 2_500_000)),
    "rug": ("Karpet", (1_200_000, 600_000, 300_000)), "curtain": ("Gorden + rel (per jendela)", (900_000, 500_000, 300_000)),
    "pot": ("Tanaman pot + pot keramik", (600_000, 400_000, 200_000)), "lamp": ("Lampu gantung/hias ruang utama", (1_500_000, 800_000, 350_000)),
}


def furniture_items(d, spec):
    i = ["standar", "ekonomis", "hemat"].index(spec)
    cnt = {}
    def add(k, q=1, label=None):
        key = (k, label); cnt[key] = cnt.get(key, 0) + q
    for f in d["furn"]:
        k, L = f["k"], (f.get("label") or "")
        if d["site"].get("simple") and k in ("fridge", "washer"): continue   # rumah sangat sederhana: kulkas & mesin cuci bawa dari rumah lama
        if k == "sofa": add("sofa3" if max(f["w"], f["d"]) >= 1600 else "sofa2")
        elif k == "table": add("dining" if f["h"] >= 700 else "coffee")
        elif k == "stool": add("stool")
        elif k == "bed": add("bed16" if min(f["w"], f["d"]) >= 1500 else "bed10")
        elif k == "wardrobe": add("wardrobe", round(max(f["w"], f["d"]) / 1000, 1))
        elif k == "nightstand": add("night")
        elif k == "desk": add("desk")
        elif k == "cabinet":
            add("cabinet", round(max(f["w"], f["d"]) / 1000, 1), L)
            if "TV" in L: add("tv")
        elif k == "fridge": add("fridge")
        elif k == "washer": add("washer")
    add("rug", len(d["site"].get("rugs", [])))
    add("pot", len(d["site"].get("pots", [])))
    add("curtain", sum(1 for w in d["walls"] if w["kind"] == "house" for o in w["openings"] if o["type"] == "window" and o.get("sill", 900) <= 1100))
    add("lamp", 2 if d["area"] > 40 else 1)
    rows = []
    for (k, label), q in cnt.items():
        if not q: continue
        name, prices = PF[k]
        if label and k == "cabinet": name = f"{label[0].upper() + label[1:]} (per m)"
        unit = "m" if k in ("wardrobe", "cabinet") else "unit"
        rows.append((name, q, unit, prices[i]))
    return rows


def DK_area(d):
    k = d["garden"].get("deck")
    if not k: return 0
    br = k["bridge"]
    return ((k["x1"] - k["x0"]) * (k["y1"] - k["y0"]) + (br[2] - br[0]) * (br[3] - br[1])) / 1e6


def yb_(d):
    return d["site"]["build_end"]


def TM_len(st):
    return (st["taman"][3] - st["taman"][1] - 300) / 1000


def room_out(r):
    b = r["poly"].bounds; p = r["clear"].representative_point() if not r["clear"].is_empty else r["poly"].representative_point()
    c = r["poly"].centroid
    x, y = (c.x, c.y) if r["poly"].contains(c) else (p.x, p.y)
    return dict(id=r["id"], name=r["name"], x=round(x), y=round(y), lvl=r["lvl"], area=r["area"], zone=r["zone"], b=[round(v) for v in b], akses=r["akses"])


def house_json(d):
    return dict(id=d["id"], name=d["name"], area=d["area"],
                walls=[{k: v for k, v in w.items()} for w in d["walls"]],
                rooms=[room_out(r) for r in d["rooms"]], furn=d["furn"], garden=d["garden"], site=d["site"])


if __name__ == "__main__":
    out = "/home/claude/dh/data"; os.makedirs(out, exist_ok=True)
    summary = []
    for d in DESIGNS.values():
        json.dump(house_json(d), open(f"{out}/house_{d['id']}.json", "w"), ensure_ascii=False)
        tots = {}
        for sp in SPECS:
            r = rab(d, sp)
            json.dump(r, open(f"{out}/rab_{d['id']}_{sp}.json", "w"), ensure_ascii=False)
            tots[sp] = dict(total=r["total"], bangun=r["subtotal"] - r["furnitur"], furn=r["furnitur"], minggu=r["minggu"],
                            stages=[[s["n"], s["name"], s["fisik"], 1 if s["furn"] else 0] for s in r["stages"]])
        summary.append(dict(id=d["id"], name=d["name"], area=d["area"], kt=d["kt"], desc=d["desc"], rab=tots,
                            rooms=[dict(name=r["name"], area=r["area"], zone=r["zone"], akses=r["akses"]) for r in d["rooms"]]))
        print(d["id"], {sp: round(v["total"] / 1e6, 1) for sp, v in tots.items()}, "minggu", tots["standar"]["minggu"])
    LOT = os.environ.get("DH_LOT", "520")
    for s in summary: s["lot"] = LOT
    try:
        old = [s for s in json.load(open(f"{out}/designs.json"))["designs"] if s.get("lot", "1110") != LOT]
    except Exception:
        old = []
    for s in old: s.setdefault("lot", "1110")
    allv = summary + old if LOT == "520" else old + summary
    json.dump(dict(specs=SPECS, lots={"520": "5 × 20 m", "1110": "11 × 10 m", "7592": "7,5 × 9,2 m"}, designs=allv), open(f"{out}/designs.json", "w"), ensure_ascii=False, indent=1)
