# DreamHouse — Rumah Taman Dalam 10 × 11 m

Web app pra-rancangan rumah satu lantai di lahan 10 × 11 m dengan taman dalam (courtyard). Alurnya **budget dulu**: pengguna memasukkan budget, aplikasi merekomendasikan desain dan spesifikasi yang cukup, lalu semua fitur menyesuaikan desain itu.

## Alur
1. **Masukkan budget** (opsi swakelola dan cadangan 10 %).
2. **Pilih desain**: Tipe 54 (desain penuh), Tipe 49, Tipe 34 (rumah tumbuh), Tipe 28 (inti mini), semuanya dengan carport, masing-masing dalam spesifikasi standar, ekonomis, atau hemat.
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
