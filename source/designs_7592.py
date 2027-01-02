"""Desain DreamHouse di lahan 7,5 × 9,2 m (69 m²), Joglo, Kembangan, Jakarta Barat.
Muka 7,5 m ke jalan/gang (diasumsikan), kiri-kanan menempel tembok tetangga. Satuan mm."""
import designs_wide as WD
from designs_1110 import finish

LW, LD = 7500, 9200
INFO = dict(front_txt="JALAN / GANG AKSES — SISI DEPAN 7,5 m", north_deg=0, lot_txt="7,5 × 9,2 m",
            tapak="Lahan 7,5 × 9,2 m; kiri-kanan menempel tembok tetangga; akses dari depan")
Y_T, ROWS, BANDS = 1800, (4100, 6600, 8975), (2500, 5000)

DESIGNS = {d["id"]: finish(d) for d in (
    WD.build_wide("n40", "Tipe 50 · 2 kamar lapang", "2 KT, ruang keluarga lapang, kolam + dek sholat, jemur terbuka",
                  "Ruang depan selebar rumah; kolam beratap kaca + dek sholat diapit 2 kamar; dapur di belakang membuka ke area jemur.",
                  LW, LD, INFO, Y_T, ROWS, BANDS, front_b="wide", dd_table=False),
    WD.build_wide("n45", "Tipe 50 · tamu terpisah", "2 KT, ruang tamu terpisah + R. keluarga, kolam + dek sholat",
                  "Tamu punya pintu & ruang sendiri di depan; keluarga lewat pintu kedua; kolam + dek sholat menerangi 2 kamar.",
                  LW, LD, INFO, Y_T, ROWS, BANDS, front_b="tamu", dd_table=False),
    WD.build_simple_wide("n20", "Tipe 24 · sangat sederhana", LW, LD, INFO, 3200, (2800, 5100)),
)}
