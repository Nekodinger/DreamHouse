# DreamHouse — Rumah Taman Dalam 5 × 20 m / 11 × 10 m

Web app pra-rancangan rumah satu lantai dengan tiga pilihan lahan: **5 × 20 m** (default; muka 5 m ke selatan, gang 1 m di sisi barat), **11 × 10 m**, atau **7,5 × 9,2 m**. Alurnya **budget dulu**: pengguna memilih ukuran lahan, memasukkan budget, aplikasi merekomendasikan desain dan spesifikasi yang cukup, lalu semua fitur menyesuaikan desain itu.

## Alur
1. **Masukkan budget** (opsi swakelola dan cadangan 10 %).
2. **Pilih desain**: lahan 5 × 20 m → Tipe 67 (tamu terpisah), Tipe 68 (3 kamar), Tipe 69 (2 kamar + R. keluarga), Tipe 66 (2 kamar lapang) — semuanya dengan kolam ikan beratap kaca + dek kayu tempat sholat di tengah, dapur paling belakang, parkir 2 motor — dan Tipe 33 sangat sederhana (< Rp 200 jt, pojok sholat di kamar); lahan 11 × 10 m → Tipe 54, 49, 34, 28 dengan carport, kini juga dengan kolam beratap kaca + dek sholat, plus Tipe 22 sangat sederhana (< Rp 200 jt); masing-masing dalam spesifikasi standar, ekonomis, atau hemat.
3. **Ringkasan, Denah, 3D, RAB, Budget & kontak, Timelapse, Unduh** semuanya mengikuti pilihan itu. Pilihan tersimpan di browser dan bisa diubah lewat chip di header.

## Data
- `data/designs.json` — ringkasan semua desain dan total RAB per spesifikasi.
- `data/house_<tipe>.json` — geometri desain (dinding, bukaan, ruang, perabot, taman, atap) untuk 3D dan timelapse.
- `data/rab_<tipe>_<spesifikasi>.json` — RAB Jakarta Barat (Joglo) per item, per tahap, dan jadwal minggu.
- `3d.html?d=<tipe>` dan `timelapse.html?d=<tipe>&s=<spesifikasi>&b=<budget rupiah>`.

## Menjalankan lokal
Situs statis tanpa build. Jalankan `python3 -m http.server` di folder ini, lalu buka `http://localhost:8000`.

## Catatan
Semua gambar dan angka berstatus pra-rancangan (bukan gambar kerja). Lokasi: Joglo, Kembangan, Jakarta Barat (muka rumah menghadap barat). Harga satuan adalah perkiraan borongan awal 2027 yang disesuaikan dengan Indeks Kemahalan Konstruksi BPS Jakarta Barat plus biaya langsir gang. Kontak kontraktor dan toko material diambil dari sumber publik dan perlu dicek ulang; minta penawaran tertulis dari beberapa pihak sebelum memutuskan.


### Fitur 3D
- Tombol **💡 Lampu**: ON = simulasi malam (lampu plafon, lampu dinding, sorot fasad, lampu kolam & dek sholat), OFF = siang.
- Pencahayaan siang memakai HDRI *Venice Sunset* (Poly Haven, CC0); tekstur kayu dek & karbon jok dari repo contoh three.js.
- Motor skuter & mobil dibuat dengan geometri prosedural (profil diekstrusi + dihaluskan) dan cat clearcoat.
- Lembar **U-01 Utilitas**: air hujan, air bekas, air kotor, aliran udara & cahaya siang.

### Lahan lebar (11 × 10 & 7,5 × 9,2)
Pola: ruang depan → KT A | kolam ikan beratap kaca + dek sholat + jalur | KT B → dapur + KM, pintu ke area jemur terbuka. Rumah sangat sederhana (< Rp 200 jt) di tengah lahan dengan fondasi siap 2 lantai.
