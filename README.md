# DreamHouse — Rumah Taman Dalam 7 × 14 m

Web app pra-rancangan rumah satu lantai di lahan 7 × 14 m dengan taman dalam (courtyard) yang memisahkan zona tamu dan zona keluarga.

## Isi
- **Denah** — lembar sketsa arsitektur HD (A-01 denah, A-02 tampak & pagar, A-03 potongan) dan denah berwarna full furnished, dengan zoom/geser.
- **3D interaktif** (`3d.html`) — mode Maket (orbit, buka atap) dan mode Jelajah orang pertama (joystick/WASD, tur antarruang, peta mini, layar penuh).
- **RAB Jakarta Selatan** — rincian per item dari persiapan, galian & pondasi sampai taman (`data/rab.json`, `downloads/*.csv`).
- **Timelapse** (`timelapse.html`) — 9 tahap pembangunan selama ± 20 minggu dengan biaya per tahap dan kurva S.
- **Unduh** — file DXF (AutoCAD, mm), PNG HD, CSV RAB, dan 3D offline satu file.

## Menjalankan lokal
Situs statis tanpa build. Jalankan server lokal di folder ini, misalnya `python3 -m http.server`, lalu buka `http://localhost:8000`.

## Catatan
Semua gambar dan angka berstatus pra-rancangan (bukan gambar kerja). Harga satuan adalah perkiraan borongan Jakarta Selatan awal 2027; cek ulang dengan penawaran kontraktor, kondisi tapak, dan aturan PBG setempat.

## Struktur
- `index.html` — web app (tab Ringkasan, Denah, 3D, RAB, Timelapse, Unduh)
- `3d.html`, `timelapse.html` — halaman 3D (three.js r160, modul di `vendor/`)
- `img/`, `downloads/`, `data/rab.json` — gambar HD, file unduhan, data RAB
- `source/` — skrip Python/HTML pembangkit (geometri, DXF, diagram, RAB, template 3D)
