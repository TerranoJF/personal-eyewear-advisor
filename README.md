# Personal Eyewear Advisor (eyeframe)

Aplikasi web yang membantu pengguna menemukan frame kacamata yang cocok berdasarkan **foto wajah**, **bentuk wajah**, kebutuhan penggunaan, gaya, warna, dan anggaran. Repo ini berisi frontend, backend, dan dokumen rancangan dalam satu monorepo.

Panduan khusus backend: [`backend/README.md`](backend/README.md).

Acuan: [`docs/SRS.pdf`](docs/SRS.pdf) dan [`docs/SDD.pdf`](docs/SDD.pdf).

**Fitur utama**
- Advisor: unggah foto (galeri/kamera), bentuk wajah terdeteksi otomatis (5 kelas), isi preferensi, dapatkan rekomendasi + skor + alasan.
- Katalog frame dengan filter dan halaman detail (galeri foto, spesifikasi, tautan beli eksternal).
- Panel admin: login, kelola produk (CRUD), aktif/nonaktif, unggah foto per slot, validasi produk masuk dari optik/brand.
- Responsif untuk HP, tablet, dan PC.

---

## Daftar isi
1. [Status](#status)
2. [Arsitektur & struktur repo](#arsitektur--struktur-repo)
3. [Prasyarat](#prasyarat)
4. [Setup cepat](#setup-cepat)
5. [Konfigurasi (.env)](#konfigurasi-env)
6. [Model analisis wajah](#model-analisis-wajah)
7. [Halaman & alur](#halaman--alur)
8. [Ringkasan API](#ringkasan-api)
9. [Data & penyimpanan](#data--penyimpanan)
10. [Rekomendasi](#rekomendasi)
11. [Pengujian](#pengujian)
12. [Perintah yang sering dipakai](#perintah-yang-sering-dipakai)
13. [Troubleshooting](#troubleshooting)
14. [Keamanan & privasi](#keamanan--privasi)
15. [Cakupan terhadap SRS & rencana lanjutan](#cakupan-terhadap-srs--rencana-lanjutan)

---

## Status

| Bagian | Status |
|---|---|
| Frontend (semua halaman, responsif) | Selesai. Dua mode: **API** (default) atau **statis** (tanpa backend) |
| Backend: katalog, kategori, login admin (JWT), CRUD, status/validasi | Selesai, terhubung ke frontend, dites |
| Foto produk (4 slot per produk, upload + validasi + thumbnail) | Selesai, dites |
| Analisis bentuk wajah 5 kelas (MediaPipe + model hybrid) | Model dan kode inferensi tersedia di `backend/face_model/`. Docker backend memasang dependensinya; percobaan Fly 512 MB OOM saat model dimuat. Konfigurasi lokal dinaikkan ke 1 GB untuk percobaan berikutnya. |
| Skor rekomendasi | Dihitung di **frontend** (`services/recommend.ts`). Recommendation Engine di backend belum (`POST /api/recommendations` mengembalikan 501) |

---

## Arsitektur & struktur repo

```
Browser (Vue 3)  --REST/JSON-->  FastAPI  --> SQLite (app.db)
                                    |-------> uploads/        (foto produk)
                                    '-------> face_model/     (analisis wajah, di memori)
```

```
personal-eyewear-advisor/
├── docs/                         SRS & SDD
├── frontend/                     Vue 3 + Vite + TypeScript + Tailwind CSS
│   ├── public/images/            hero, contoh model wajah, foto produk (mode statis)
│   └── src/
│       ├── views/                halaman publik; views/admin/ untuk panel admin
│       ├── components/           ui/ layout/ product/ advisor/ admin/
│       ├── composables/          useAdvisor.ts   (state alur Advisor)
│       ├── services/             api.ts, auth.ts, face.ts, frameApi.ts, recommend.ts
│       ├── stores/               framesStore.ts  (data produk: API atau statis)
│       ├── data/                 categories.ts, format.ts, frames.json (data statis)
│       ├── router/ types/ assets/
│       └── App.vue, main.ts
└── backend/                      Python FastAPI + SQLAlchemy
    ├── app/
    │   ├── main.py               aplikasi, CORS, /media, preload model wajah
    │   ├── routers/              public.py  admin.py  face.py
    │   ├── models.py schemas.py db.py security.py
    │   ├── images.py             validasi & penyimpanan foto (produk + foto wajah pengguna)
    │   ├── placeholders.py       gambar placeholder untuk data seed
    │   ├── face_analysis.py      pembungkus model wajah (+ python -m app.face_analysis)
    │   ├── seed.py seed_frames.json seed_images.py migrate_lonjong.py
    ├── face_model/               model dan kode inferensi (lihat bagian Model analisis wajah)
    ├── tests/                    pytest (conftest.py, test_api.py, test_face.py)
    ├── requirements.txt          inti
    ├── requirements-face.txt     opsional: analisis wajah (mediapipe, torch, scikit-learn)
    ├── requirements-dev.txt      pytest
    └── .env.example
```

---

## Prasyarat

| Kebutuhan | Versi | Catatan |
|---|---|---|
| Node.js | LTS (20+) | untuk frontend dan tes unit. Cek: `node -v` |
| Python | **3.11** (3.10–3.12) | Hindari 3.13+: mediapipe 0.10.15 belum mendukung. Cek: `python --version` |
| Git | terbaru | opsional |
| Internet | sekali | mengunduh bobot EfficientNet (~20 MB) saat pertama memuat model wajah |

Tidak perlu Apache, PHP, MySQL, maupun XAMPP/Laragon. Database memakai SQLite (satu file).

---

## Setup cepat

Perintah di bawah memakai **PowerShell (Windows)**. Untuk macOS/Linux ganti: `py -3.11 -m venv .venv` → `python3.11 -m venv .venv`, `.venv\Scripts\activate` → `source .venv/bin/activate`, `copy` → `cp`.

### Mode A — Frontend saja (tanpa backend, untuk lihat tampilan)

```powershell
cd frontend
npm install
"VITE_USE_API=false" | Out-File -Encoding ascii .env
npm run dev          # http://localhost:5173
```
Data dari `src/data/frames.json` (tersimpan di localStorage). Login admin demo (palsu): `admin@eyeframe.id` / `admin123`. Analisis wajah otomatis tidak tersedia; bentuk wajah dipilih manual.

### Mode B — Penuh (frontend + backend)

**Terminal 1 — backend**
```powershell
cd backend
py -3.11 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```
Buka `backend\.env`, ganti `JWT_SECRET` (string acak panjang) dan `ADMIN_PASSWORD`. Lalu:
```powershell
uvicorn app.main:app --reload --port 8000
```
Dokumentasi API otomatis: http://localhost:8000/docs. Saat start, tabel, data contoh, dan foto placeholder dibuat otomatis.

**Terminal 2 — frontend**
```powershell
cd frontend
npm install
npm run dev          # http://localhost:5173
```
(`frontend/.env` tidak wajib: default-nya mode API ke `http://localhost:8000`.)

Login admin di `/admin/login` memakai `ADMIN_EMAIL` dan `ADMIN_PASSWORD` dari `backend/.env`.

### Mode C — Penuh + analisis wajah otomatis

Lakukan Mode B, lalu di venv backend:
```powershell
pip install -r requirements.txt -r requirements-face.txt   # besar (torch), tunggu sampai selesai
```
File model saat ini sudah tersedia di `backend/face_model/`. Jika menggantinya dengan hasil training lain, pertahankan struktur dan pra-pemrosesan yang sama. Lalu cek:
```powershell
python -m app.face_analysis --diagnose      # isi folder & hash file
python -m app.face_analysis                 # memuat model (pertama kali mengunduh bobot)
python -m app.face_analysis fotoku.jpg      # uji satu foto
```
Jalankan ulang backend. Cek `http://localhost:8000/api/face/status` → `{"available":true}`.

> Jika Mode B pernah dijalankan dengan versi lama dan muncul `no such column`, hapus `backend/app.db` lalu jalankan ulang (dibuat otomatis). Foto yang sudah diunggah ada di `backend/uploads/`.

---

## Konfigurasi (.env)

### `backend/.env` (salin dari `.env.example`)

| Variabel | Default | Fungsi |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./app.db` | Koneksi database |
| `JWT_SECRET` | — | **Wajib diganti.** Kunci penanda token admin |
| `JWT_EXPIRE_MINUTES` | `120` | Masa berlaku token admin |
| `ADMIN_EMAIL` / `ADMIN_PASSWORD` | `admin@eyeframe.id` / — | Akun admin awal (dibuat saat pertama start) |
| `CORS_ORIGINS` | `http://localhost:5173` | Alamat frontend yang boleh memanggil API (pisahkan dengan koma) |
| `UPLOAD_DIR` | `uploads` | Folder foto produk |
| `IMAGE_MIN_WIDTH` / `IMAGE_MIN_HEIGHT` | `1200` / `900` | Resolusi minimum foto produk |
| `SEED_PLACEHOLDERS` | `true` | Beri foto placeholder pada produk seed yang belum punya foto |
| `FACE_MODEL_DIR` | `face_model` | Folder berisi `src/` dan `models/` hasil training |
| `FACE_MIN_CONFIDENCE` | `0.5` | Di bawah ini hasil ditandai "keyakinan rendah" (tidak ditolak) |
| `FACE_PRELOAD` | `true` | Muat model wajah di latar belakang saat server start |

### `frontend/.env` (opsional, salin dari `.env.example`)

| Variabel | Default | Fungsi |
|---|---|---|
| `VITE_API_BASE_URL` | `http://localhost:8000` | Alamat backend |
| `VITE_USE_API` | `true` | `false` = mode statis tanpa backend |

Jangan menaruh secret di `frontend/.env` (semua variabel `VITE_` terlihat di browser). File `.env` sudah ada di `.gitignore`.

---

## Model analisis wajah

File model dan kode inferensi saat ini tersedia di `backend/face_model/`. Jangan mengubah isi paket tanpa memastikan pra-pemrosesannya tetap identik dengan saat training:

```
backend/face_model/
├── src/
│   ├── config.py  face_utils.py  embedding.py  predictor.py
└── models/
    ├── face_shape_model.joblib
    ├── face_landmarker_v2_with_blendshapes.task
    └── selection.json                 (arsip, tidak dibaca aplikasi)
```

- **Cara kerja:** foto → landmark MediaPipe → luruskan kepala → crop 224 → fitur kontur + embedding EfficientNet-B0 → ensambel hybrid → 5 kelas.
- **Kelas → istilah aplikasi:** Heart → `hati`, Oblong → `lonjong`, Oval → `oval`, Round → `bulat`, Square → `kotak`.
- **Respons** memuat bentuk wajah, keyakinan, probabilitas, `ambiguous`/`runner_up` (dua kelas hampir seimbang), dan `warnings` (saran kualitas foto: menoleh, mulut terbuka, dst.).
- **Penolakan** (HTTP 422): wajah tidak terdeteksi, lebih dari satu wajah, wajah terlalu kecil/menoleh jauh, foto terlalu kecil.
- **Jika model belum ada atau gagal dimuat:** API tetap hidup (HTTP 503 pada `/api/face/analyze`) dan frontend jatuh kembali ke pilihan bentuk wajah manual.
- **Versi dipatok** di `requirements-face.txt`. `scikit-learn` harus sama dengan saat training (file `.joblib` adalah pickle).
- **Keamanan:** file `.joblib` adalah pickle; hanya muat file buatan sendiri.
- **Catatan akurasi:** file model mencatat akurasi ±79% dan macro-F1 ±79% pada data uji (5 kelas). Karena itu pengguna selalu bisa mengoreksi bentuk wajah secara manual.
- Rincian dan pemecahan masalah ada di [`backend/face_model/README.md`](backend/face_model/README.md).

---

## Halaman & alur

| Rute | Halaman |
|---|---|
| `/` | Beranda (hero, cara kerja, koleksi pilihan, simulator) |
| `/advisor` | Konsultasi: foto → preferensi (penggunaan, gaya, warna, anggaran) |
| `/advisor/hasil` | Hasil: rekomendasi utama, rincian 5 parameter, alternatif, eksplorasi skenario, cetak/simpan PDF |
| `/frames`, `/frames/:id` | Katalog + filter, detail produk |
| `/admin/login` | Login operator |
| `/admin` | Ringkasan katalog |
| `/admin/products` | Kelola produk: CRUD, aktif/nonaktif, unggah foto, unduh CSV |
| `/admin/incoming` | Validasi produk masuk dari optik/brand (checklist → terbitkan / tandai revisi) |

**Alur Advisor:** pilih/ambil foto → validasi di browser → dikirim ke `/api/face/analyze` (bentuk wajah terisi otomatis, bisa dikoreksi) → isi preferensi → skor dihitung → hasil + alasan. Mengubah preferensi di halaman hasil menghitung ulang **tanpa unggah ulang foto**.

---

## Ringkasan API

Dokumentasi interaktif lengkap: `http://localhost:8000/docs`.

**Publik**

| Metode | Rute | Keterangan |
|---|---|---|
| GET | `/api/health` | Cek hidup |
| GET | `/api/categories` | Opsi penggunaan, gaya, warna, bentuk wajah, anggaran |
| GET | `/api/frames` | Produk **aktif**. Filter: `brand`, `style`, `face_shape`, `color`, `min_price`, `max_price` |
| GET | `/api/frames/{id}` | Detail produk aktif (404 jika tidak aktif) |
| POST | `/api/sessions` | Buat sesi advisor anonim |
| PUT | `/api/sessions/{id}/preferences` | Simpan preferensi ke sesi |
| GET | `/api/face/status` | Apakah analisis wajah tersedia |
| POST | `/api/face/analyze` | Form: `file` (+ `session_id` opsional). Foto tidak disimpan |
| POST | `/api/recommendations` | Belum diimplementasikan (501) |
| GET | `/media/...` | File foto produk |

**Admin** (header `Authorization: Bearer <token>`, kecuali login)

| Metode | Rute | Keterangan |
|---|---|---|
| POST | `/api/admin/login` | `{email, password}` → token. Dibatasi 5 gagal / 5 menit per IP |
| GET | `/api/admin/frames` | Semua status (`?status=pending` dst.) |
| POST | `/api/admin/frames` | Tambah produk (status `active` ditolak bila belum ada foto depan) |
| PUT | `/api/admin/frames/{id}` | Ubah produk |
| PATCH | `/api/admin/frames/{id}/status` | `{status, revision_note?}` |
| DELETE | `/api/admin/frames/{id}` | Hapus produk + semua fotonya |
| POST | `/api/admin/frames/{id}/images/{slot}` | Unggah/ganti foto. `slot`: `front`, `side`, `worn`, `detail` |
| DELETE | `/api/admin/frames/{id}/images/{slot}` | Hapus foto |

Kode status yang dipakai: `401` tidak terautentikasi, `404` tidak ditemukan, `409` SKU ganda, `413` file terlalu besar, `422` data/foto tidak valid, `503` layanan analisis wajah tidak tersedia.

---

## Data & penyimpanan

**Database** (`backend/app.db`, SQLite): `products`, `product_images`, `admin_users`, `advisor_session`. Saat startup, backend menghapus tabel legacy `analytics_events` jika masih ada. Untuk mereset: hentikan backend, hapus `app.db`, jalankan ulang.

**Status produk:** `active` (tampil di toko), `inactive`, `pending` (menunggu validasi), `revision`.

**Foto produk**
- Disimpan sebagai **file di disk**: `backend/uploads/products/<id_produk>/<slot>-<token>.jpg` (+ versi `-sm.jpg` 640 px). Database hanya menyimpan path-nya.
- **4 slot, satu foto per slot → maksimal 4 foto per produk:** `front` (Tampak depan, **wajib** untuk produk aktif), `side` (Samping bridge), `worn` (Saat dipakai), `detail` (Detail material).
- Aturan unggah: JPG/PNG/WebP (dicek dari isi file), maks 5 MB, minimal 1200×900 px (disarankan 1600×1200). EXIF dibuang, sisi terpanjang diperkecil ke 2000 px.
- Di galeri detail, foto tampil berurutan depan → samping → dipakai → detail (hanya yang ada). Kartu dan daftar memakai thumbnail foto depan.
- Cara mengisi: admin → Kelola Produk → ikon pensil → bagian **Foto produk**. Produk baru disimpan sebagai draft dulu, unggah foto, baru diaktifkan.
- Data seed otomatis diberi foto **placeholder**; ganti dengan foto asli lewat admin.
- `backend/uploads/` ada di `.gitignore`. **Backup folder ini** saat deploy.

**Foto wajah pengguna:** diproses di memori dan dibuang; tidak ditulis ke disk. Yang dicatat di sesi hanya bentuk wajah dan keyakinan.

**Aset desain statis** (bukan data produk) di `frontend/public/images/`: `hero-portrait.jpg`, `models/oval.jpg`, `models/kotak.jpg`, dan foto produk untuk mode statis (`frames/<sku>.jpg`). Daftar lengkap ada di `frontend/public/images/README.md`.

**Migrasi bentuk wajah "lonjong"** (untuk database lama yang dibuat sebelum kelas ke-5 ada):
```powershell
python -m app.migrate_lonjong       # aman dijalankan berulang
```
Aturan awal: frame yang cocok untuk oval dianggap cocok untuk lonjong. Sesuaikan per produk di admin.

---

## Rekomendasi

Skor 0–100 per frame, dihitung di `frontend/src/services/recommend.ts` dengan bobot sesuai SRS:

| Komponen | Bobot |
|---|---|
| Kecocokan bentuk wajah | 30% |
| Gaya | 25% |
| Penggunaan | 20% |
| Anggaran | 15% |
| Warna | 10% |

Hanya produk berstatus `active` yang direkomendasikan. Hasil disertai alasan per parameter (explainability, NFR-12). Rencana: memindahkan perhitungan ini ke Recommendation Engine di backend.

---

## Pengujian

**Backend** (33 tes, tidak butuh torch/mediapipe karena model ditiru):
```powershell
cd backend
pip install -r requirements-dev.txt
pytest
```
Mencakup: login & token, CRUD, status, filter, kategori API, upload/ganti/hapus foto, validasi file, aturan "aktif wajib foto depan", sesi & preferensi, pembungkus analisis wajah, deteksi file model yang salah salin, dan status endpoint rekomendasi.

**Frontend** (tes unit, cek tipe, dan build):
```powershell
cd frontend
npm test
npm run build
```

Pengujian dengan model wajah **asli** dilakukan manual: `python -m app.face_analysis fotoku.jpg`.

---

## Perintah yang sering dipakai

| Tujuan | Perintah |
|---|---|
| Jalankan backend | `uvicorn app.main:app --reload --port 8000` (dari `backend`, venv aktif) |
| Jalankan frontend | `npm run dev` (dari `frontend`) |
| Build frontend | `npm run build` |
| Tes backend | `pytest` (dari `backend`) |
| Cek model wajah | `python -m app.face_analysis` / `--diagnose` / `fotoku.jpg` |
| Isi foto placeholder yang kurang | `python -m app.seed_images` |
| Migrasi bentuk wajah lonjong | `python -m app.migrate_lonjong` |
| Reset database | hapus `backend/app.db`, jalankan ulang backend |
| Docs API | http://localhost:8000/docs |

---

## Troubleshooting

| Gejala | Penyebab / solusi |
|---|---|
| `uvicorn` tidak dikenali | Venv belum aktif (tidak ada `(.venv)` di prompt): `.venv\Scripts\activate` |
| `running scripts is disabled` saat activate | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `pip install` gagal di mediapipe/scikit-learn | Python di venv bukan 3.11 (cek `python --version`); buat ulang venv dengan `py -3.11 -m venv .venv` |
| `no such column ...` saat backend start | Skema database lama: hapus `backend/app.db`, jalankan ulang |
| Halaman menampilkan "Data belum bisa dimuat" | Backend mati, atau `VITE_API_BASE_URL` salah |
| Request ke API gagal (CORS) di browser | Frontend jalan di port selain 5173: tambahkan ke `CORS_ORIGINS` di `backend/.env`, restart backend |
| Foto produk tidak muncul | Backend belum jalan / `SEED_PLACEHOLDERS=false`: jalankan `python -m app.seed_images`, atau unggah foto lewat admin |
| Login admin ditolak | Pakai `ADMIN_EMAIL`/`ADMIN_PASSWORD` dari `backend/.env` (akun dibuat saat pertama start; mengubah `.env` setelah itu tidak mengganti akun yang sudah ada, hapus `app.db` untuk mengulang). `admin123` hanya untuk mode statis |
| `/api/face/status` → `available:false` | Baca kolom `reason`. Biasanya folder `face_model` belum lengkap atau paket belum terpasang |
| `Isi folder face_model salah ...` | File model tertukar/salah salin: salin ulang dari paket training, cek `python -m app.face_analysis --diagnose` |
| `Gagal memuat backbone CNN` | Tidak ada internet saat pertama kali mengunduh bobot EfficientNet; sambungkan lalu ulangi |
| `InconsistentVersionWarning` saat memuat model | Versi scikit-learn berbeda dari saat training |
| Kamera tidak terbuka | Izin kamera ditolak atau butuh `localhost`/HTTPS. Gunakan tombol cadangan "Pilih atau ambil lewat berkas" |
| `Operation cancelled by user` saat pip | Instalasi terhenti di tengah (Ctrl+C / terminal tertutup); ulangi `pip install` |

---

## Keamanan & privasi

- Ganti `JWT_SECRET` dan `ADMIN_PASSWORD` default. Jangan commit `.env`.
- Token admin disimpan di `sessionStorage` (hilang saat tab ditutup). Endpoint admin dilindungi di **backend**; proteksi route di frontend hanya untuk UX.
- Password admin disimpan sebagai hash bcrypt. Login dibatasi 5 percobaan gagal per 5 menit per IP (di memori; reset saat server restart).
- Foto wajah pengguna tidak disimpan (FR-15). Analytics tidak memuat foto/identitas.
- File model `.joblib` adalah pickle: hanya dari sumber tepercaya. Periksa lisensi model/data sebelum mempublikasikan repo.
- Produksi: pakai HTTPS, batasi `CORS_ORIGINS` ke domain frontend, dan pertimbangkan penyimpanan objek/volume persisten untuk `uploads/`.

---

## Cakupan terhadap SRS & rencana lanjutan

| UC | Use case | Status |
|---|---|---|
| UC-01 | Unggah foto wajah (+ pre-check wajah) | Selesai |
| UC-02 | Isi preferensi | Selesai (tersimpan ke sesi) |
| UC-03 | Dapatkan rekomendasi | Selesai (skor di frontend) |
| UC-04 | Eksplorasi alternatif | Selesai (tanpa unggah ulang foto) |
| UC-05 / UC-06 | Katalog / detail produk | Selesai |
| UC-07 | Login admin | Selesai (JWT) |
| UC-08 / UC-09 | CRUD / aktif-nonaktif produk | Selesai |
| UC-10 | Validasi produk masuk | Selesai |

**Rencana lanjutan**
1. Recommendation Engine di backend (pindahkan `services/recommend.ts`) dan aktifkan `POST /api/recommendations`.
2. Uji dengan PostgreSQL (`DATABASE_URL` + driver `psycopg`) dan deployment terpisah frontend/backend.
3. Tes frontend otomatis dan pipeline CI.

---

Dibuat untuk tugas mata kuliah IPPL. Penulis: Terrano Jazil Fadiatmoko (11241082).