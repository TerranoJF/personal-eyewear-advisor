# Backend — Personal Eyewear Advisor

Dokumentasi ini khusus untuk layanan backend. Backend menggunakan FastAPI, SQLAlchemy, dan SQLite; frontend Vue berada di folder `frontend/`.

## Status fitur

| Fitur | Status |
|---|---|
| Health check, kategori, katalog dan detail produk | Tersedia |
| Login admin dengan JWT | Tersedia |
| Login/pendaftaran pengguna melalui Google | Tersedia setelah `GOOGLE_CLIENT_ID` dikonfigurasi; akun baru otomatis berstatus Free |
| Midtrans Snap Sandbox | Checkout PRO Rp25.000 / 30 hari; PRO aktif setelah backend memverifikasi status Midtrans |
| Status masa aktif PRO | Masa premium disimpan sampai `premium_until` dan dapat diperpanjang dengan transaksi baru |
| CRUD produk, perubahan status, dan unggah/hapus foto produk | Tersedia |
| Sesi advisor dan penyimpanan preferensi | Tersedia |
| Kuota konsultasi Free | 2 konsultasi per bulan per ID anonim browser; backend menyimpan penghitung dan membatasi laju permintaan per IP |
| Analisis bentuk wajah otomatis | Kode dan paket model tersedia. Membutuhkan dependensi opsional `requirements-face.txt` dan file model pada server. Ketersediaan aktual bergantung pada konfigurasi environment. |
| Skor dan ranking rekomendasi | Dijalankan di frontend dari katalog aktif dan preferensi pengguna. Endpoint backend `POST /api/recommendations` belum menyediakan perhitungan dan mengembalikan HTTP 501. |

## Struktur

```text
backend/
├── app/
│   ├── routers/
│   │   ├── admin.py          # Login dan pengelolaan produk
│   │   ├── auth.py           # Login pengguna via Google dan profil akun
│   │   ├── face.py           # Status dan analisis wajah
│   │   └── public.py         # Health, kategori, katalog, sesi advisor
│   ├── main.py               # Aplikasi FastAPI, CORS, startup
│   ├── models.py             # Model SQLAlchemy
│   ├── schemas.py            # Validasi request/response
│   ├── images.py             # Validasi dan penyimpanan foto
│   ├── face_analysis.py      # Pembungkus model wajah opsional
│   └── seed_frames.json      # Data produk awal
├── face_model/               # Model wajah dan kode inferensi yang dilacak di repo
├── tests/
├── requirements.txt          # Dependensi backend inti
├── requirements-face.txt     # Dependensi analisis wajah opsional
├── requirements-dev.txt      # Dependensi pengujian
├── Dockerfile
└── fly.toml
```

## Prasyarat

- Python 3.11 direkomendasikan dan digunakan oleh Dockerfile.
- PowerShell di Windows atau terminal macOS/Linux.
- Untuk analisis wajah: Python 3.10–3.12, dependensi tambahan, dan file model hasil training.

## Menjalankan lokal

Di PowerShell:

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` sebelum menjalankan backend. Ganti `JWT_SECRET` dengan nilai acak yang kuat dan `ADMIN_PASSWORD` dengan password pribadi. Jangan commit `.env` atau membagikan secret.

Jalankan server dari folder `backend`:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Alamat lokal:

- Health check: <http://localhost:8000/api/health>
- Dokumentasi interaktif API: <http://localhost:8000/docs>

Saat startup, backend membuat tabel yang belum ada, membuat akun admin awal jika belum tersedia, dan memasukkan data produk seed hanya jika tabel produk kosong. Foto placeholder produk seed juga dibuat bila `SEED_PLACEHOLDERS=true`. Mengubah atau menghapus data di `seed_frames.json` tidak memperbarui katalog yang sudah ada; gunakan prosedur reset di bawah bila memang ingin mengganti seluruh katalog.

## Konfigurasi environment

Salin `.env.example` ke `.env` untuk pengembangan lokal. Untuk deployment, gunakan secrets/environment variables di penyedia hosting, bukan file `.env` di image.

| Variabel | Fungsi |
|---|---|
| `DATABASE_URL` | URL koneksi penyimpanan aplikasi. Lokal: `sqlite:///./app.db`. Fly: `sqlite:////data/app.db`. |
| `JWT_SECRET` | Kunci penandatangan JWT. Wajib diganti dengan nilai acak kuat. |
| `JWT_EXPIRE_MINUTES` | Lama berlaku token JWT admin dan akun pengguna dalam menit. |
| `GOOGLE_CLIENT_ID` | OAuth Web Client ID untuk memverifikasi Google ID token; sama dengan `VITE_GOOGLE_CLIENT_ID` di frontend. |
| `MIDTRANS_SERVER_KEY` | Server Key **Sandbox** untuk membuat Snap token dan memverifikasi status transaksi. Jangan taruh di frontend atau Git. |
| `ADMIN_EMAIL` | Email akun admin awal. |
| `ADMIN_PASSWORD` | Password akun admin awal. Wajib diganti. Akun dibuat hanya jika email tersebut belum ada di database. |
| `CORS_ORIGINS` | Daftar origin frontend yang diizinkan, dipisahkan koma tanpa slash akhir. Contoh: `http://localhost:5173`. |
| `UPLOAD_DIR` | Folder foto produk. Lokal: `uploads`; Fly: `/data/uploads`. |
| `IMAGE_MIN_WIDTH`, `IMAGE_MIN_HEIGHT` | Resolusi minimum foto produk; default `1200` × `900`. |
| `SEED_PLACEHOLDERS` | Membuat placeholder untuk produk seed yang belum memiliki foto. |
| `FACE_MODEL_DIR` | Folder `src/` dan `models/` untuk model wajah opsional. |
| `FACE_MIN_CONFIDENCE` | Ambang untuk menandai hasil analisis berkeyakinan rendah. |
| `FACE_PRELOAD` | Jika `true`, mencoba memuat model wajah saat startup. `false` menghindari preload, tetapi permintaan ke `/api/face/status` atau `/api/face/analyze` tetap memuat model secara lazy bila belum ada di memori. |

`JWT_SECRET` memiliki fallback pengembangan di kode dan `.env.example` menggunakan nilai contoh. Jangan gunakan fallback/contoh tersebut untuk deployment publik. Mengubah `ADMIN_PASSWORD` setelah akun dibuat tidak mengganti password di database; diperlukan perubahan kredensial admin yang tersimpan.

## Ringkasan API

Endpoint publik:

| Metode | Endpoint | Keterangan |
|---|---|---|
| `GET` | `/api/health` | Pemeriksaan layanan |
| `GET` | `/api/categories` | Pilihan kategori dan anggaran |
| `GET` | `/api/frames` | Produk aktif; filter opsional: `brand`, `style`, `face_shape`, `color`, `min_price`, `max_price`; nilai kategori dan rentang harga divalidasi. |
| `GET` | `/api/frames/{id}` | Detail produk aktif |
| `POST` | `/api/sessions` | Membuat sesi advisor anonim |
| `PUT` | `/api/sessions/{id}/preferences` | Menyimpan preferensi sesi |
| `POST` | `/api/auth/google` | Memverifikasi Google ID token, membuat akun pertama kali, lalu mengembalikan JWT aplikasi |
| `GET` | `/api/auth/me` | Mengambil profil dan status Free/PRO untuk JWT pengguna |
| `POST` | `/api/payments/midtrans/checkout` | Membuat order unik dan Snap token untuk akun yang sedang login |
| `POST` | `/api/payments/midtrans/notification` | Memverifikasi signature notifikasi dan status terbaru dari Midtrans sebelum mengaktifkan PRO |
| `POST` | `/api/payments/midtrans/orders/{order_id}/sync` | Memeriksa status order milik user yang login; dipakai frontend setelah Snap selesai |
| `GET` | `/api/free-usage?visitor_id=<uuid>` | Membaca kuota Free bulanan untuk ID anonim browser |
| `POST` | `/api/free-usage/consume` | Menggunakan satu konsultasi setelah rekomendasi berhasil dihitung; menolak setelah kuota habis |
| `GET` | `/api/face/status` | Status analisis wajah; periksa `available` pada JSON, bukan hanya HTTP 200 |
| `POST` | `/api/face/analyze` | Menganalisis satu foto; multipart field `file`, `session_id` opsional |
| `POST` | `/api/recommendations` | Belum diimplementasikan; mengembalikan HTTP 501 |

Endpoint admin memerlukan header `Authorization: Bearer <token>`, kecuali login:

| Metode | Endpoint | Keterangan |
|---|---|---|
| `POST` | `/api/admin/login` | Login admin, menerima email dan password |
| `GET` | `/api/admin/frames` | Daftar semua produk; filter status opsional |
| `POST` | `/api/admin/frames` | Membuat produk |
| `PUT` | `/api/admin/frames/{id}` | Mengganti data produk |
| `PATCH` | `/api/admin/frames/{id}/status` | Mengubah status produk |
| `DELETE` | `/api/admin/frames/{id}` | Menghapus produk dan fotonya |
| `POST` | `/api/admin/frames/{id}/images/{slot}` | Unggah/ganti foto pada slot |
| `DELETE` | `/api/admin/frames/{id}/images/{slot}` | Hapus foto pada slot |

Slot foto yang tersedia: `front`, `side`, `worn`, `detail`. Produk hanya dapat berstatus `active` jika memiliki foto `front`. Lihat skema lengkap dan contoh request di `/docs`.

### Kuota Free dan batasannya

- ID anonim acak disimpan di `localStorage` browser; penghitung kuota disimpan backend dan berlaku gabungan untuk konsultasi unggah foto maupun pemilihan manual. Kuota direset pada pergantian bulan UTC.
- Menghapus data situs, memakai browser/perangkat lain, atau mengganti ID dapat membuat identitas baru. Ini batas pemakaian wajar untuk tahap awal, bukan identitas yang tahan manipulasi.
- Backend membatasi endpoint kuota hingga 30 permintaan per menit per IP sumber yang dilihat backend sebagai lapisan anti-spam. Hitungan IP hanya disimpan sementara di memori proses, tidak direkam di database; pengguna yang berbagi IP masih dapat terkena batas bersama. Di deployment, pastikan konfigurasi reverse proxy meneruskan IP dengan benar dan hanya mempercayai proxy yang dikenal.
- Mode frontend statis (`VITE_USE_API=false`) menyimpan kuota di `localStorage` saja dan mudah direset.
- Skor rekomendasi saat ini masih dihitung di frontend. Kuota backend mencegah alur UI normal setelah dua konsultasi, tetapi belum menjadi pengamanan kuat terhadap pengguna yang sengaja memodifikasi browser. Untuk penegakan premium yang kuat, pindahkan perhitungan rekomendasi ke backend sebelum menambahkan pembayaran.

## Validasi input

Validasi diterapkan pada backend meskipun frontend juga memeriksa sebagian input:

- Data produk harus memakai kategori dan status yang dikenal. SKU dinormalisasi ke huruf kapital; SKU, nama, dan brand wajib terisi.
- Harga harus lebih dari nol. Stok, ukuran, bobot, harga lama, dan popularitas tidak boleh negatif.
- Preferensi advisor harus memakai kategori yang dikenal, sedikitnya satu penggunaan yang tidak duplikat, dan budget pada rentang yang tersedia.
- URL pembelian menerima URL `http` atau `https` yang valid. Data varian memeriksa nama, kode warna, kategori, dan URL/path gambar.
- Foto produk maksimal 5 MB, berformat JPEG/PNG/WebP, serta memenuhi resolusi minimum yang dikonfigurasi. Produk aktif harus memiliki foto tampak depan.
- Filter katalog menolak kategori yang tidak dikenal, harga negatif, dan harga minimum yang lebih tinggi daripada harga maksimum.

## Database dan file

- Database SQLite lokal: `backend/app.db`.
- `seed_frames.json` menyimpan data produk, bukan file gambar. Foto produk disimpan sebagai file di `UPLOAD_DIR/products/<product_id>/`; tabel `product_images` hanya menyimpan path relatif, slot, thumbnail, dan dimensi. Contoh: jika `UPLOAD_DIR=/data/uploads`, file produk dengan ID 1 berada di `/data/uploads/products/1/`. Jangan simpan binary/base64 gambar di tabel `products`.
- Foto produk seed yang belum memiliki foto akan mendapat placeholder jika `SEED_PLACEHOLDERS=true`; gambar asli diunggah lewat halaman admin dan menggantikan foto pada slot terkait.
- Foto produk yang diunggah dibatasi maksimal 5 MB, harus berupa JPEG/PNG/WebP, dan mengikuti resolusi minimum yang dikonfigurasi.
- Foto wajah hanya diproses di memori dan tidak disimpan oleh endpoint analisis.
- Di Fly, volume yang dipasang di `/data` dapat menyimpan database dan foto agar bertahan saat mesin restart atau deploy ulang. Pastikan `DATABASE_URL=sqlite:////data/app.db` dan `UPLOAD_DIR=/data/uploads` disetel di Fly; tanpa `UPLOAD_DIR` tersebut, file dapat masuk ke folder sementara container. Gunakan satu mesin untuk database SQLite ini; jangan menambah mesin backend tanpa strategi sinkronisasi database dan file.
- Skema file di volume cukup untuk deployment satu mesin. Jika nanti perlu beberapa mesin atau CDN, pindahkan file ke object storage S3-compatible dan simpan object key/path-nya di `product_images`.
- Backend membuat tabel yang belum ada saat startup; perubahan skema umum pada tabel yang sudah ada perlu ditangani secara terencana.

Script data:

```powershell
python -m app.seed_images          # mengisi foto placeholder yang belum ada
python -m app.migrate_lonjong      # menambah face shape lonjong pada data lama
python -m app.reset_db --confirm   # HAPUS semua tabel lalu muat ulang seed_frames.json
```

Jalankan dari folder `backend` dengan virtual environment aktif.
`reset_db` bersifat destruktif dan menghapus semua data database, termasuk produk, akun admin, sesi, serta metadata foto. Backup database dan pastikan target `DATABASE_URL` benar sebelum menjalankannya. Setelah reset, akun admin awal dibuat kembali dari `ADMIN_EMAIL` dan `ADMIN_PASSWORD`.

Reset hanya menghapus tabel database, **tidak menghapus file foto** di `UPLOAD_DIR`. File lama dapat tertinggal tanpa metadata (orphan); periksa dan bersihkan file tersebut secara terpisah hanya setelah memastikan backup dan target folder benar. Placeholder seed akan dibuat kembali saat `SEED_PLACEHOLDERS=true`. Seeder memvalidasi agar setiap objek di `seed_frames.json` memiliki semua kolom tabel `products`.

Contoh menjalankan reset lokal dari PowerShell:

```powershell
Set-Location backend
.\.venv\Scripts\python.exe -m app.reset_db --confirm
```

Untuk Fly, lakukan backup volume/database dan jadwalkan maintenance sebelum reset karena semua data di database produksi akan hilang. Setelah kode terbaru di-deploy dan target aplikasi dipastikan benar, perintah reset dapat dijalankan pada mesin Fly:

```powershell
fly ssh console -a backend-personal-eyewear-advisory -C "/app/.venv/bin/python -m app.reset_db --confirm"
```

Pastikan satu-satunya mesin backend menggunakan volume `/data` yang benar dan environment `DATABASE_URL` serta `UPLOAD_DIR` sesuai tabel konfigurasi sebelum menjalankan perintah tersebut.

## Analisis wajah otomatis

Fitur ini **tidak aktif hanya dengan menginstal dependensi inti**. Diperlukan:

1. Dependensi dari `requirements-face.txt`.
2. File hasil training yang tersedia di `face_model/src/` dan `face_model/models/`.
3. Versi `scikit-learn` yang cocok dengan versi saat file `.joblib` dibuat.

Instal dependensi opsional di virtual environment:

```powershell
python -m pip install -r requirements.txt -r requirements-face.txt
```

Tanpa dependensi atau file model, `/api/face/status` melaporkan analisis tidak tersedia dan frontend dapat memakai pemilihan bentuk wajah manual. `Dockerfile` memasang dependensi Python dan library sistem yang dibutuhkan OpenCV. Konfigurasi Fly saat ini meminta VM 1 GB untuk menjalankan model pada CPU; konfigurasi lebih besar dapat menambah biaya. Ketersediaan aktual bergantung pada status deployment.

Dengan `FACE_PRELOAD=false`, server tidak memuat model saat startup. Permintaan pertama ke `/api/face/status` atau `/api/face/analyze` memuat model; bobot EfficientNet diunduh pertama kali ke `/data/torch`. `fly.toml` mengarahkan `TORCH_HOME` ke lokasi persisten tersebut. Model tetap berada di RAM selama proses berjalan, tetapi Fly dapat menghentikan mesin saat idle. Setelah mesin aktif kembali, model perlu dimuat ulang dari cache; karena itu permintaan pertama bisa lebih lambat.

## Deploy ke Fly.io

Konfigurasi Fly berada di `backend/fly.toml`. Dockerfile memasang dependensi analisis wajah dan library runtime OpenCV, lalu menjalankan Uvicorn pada `0.0.0.0:8000`. Jalankan perintah Fly dari folder `backend`. Image berisi dependensi model yang besar; ukuran image di disk berbeda dari kebutuhan RAM saat model dimuat.

Secrets aplikasi harus disetel di Fly. Contoh berikut memakai domain deploy saat ini; ganti kredensial dengan nilai kuat dan jangan menyimpannya di Git:

```powershell
fly secrets set `
  DATABASE_URL="sqlite:////data/app.db" `
  UPLOAD_DIR="/data/uploads" `
  FACE_PRELOAD="false" `
  GOOGLE_CLIENT_ID="CLIENT_ID_DARI_GOOGLE_CLOUD" `
  MIDTRANS_SERVER_KEY="SB-Mid-server-KEY_DARI_MAP_SANDBOX" `
  ADMIN_EMAIL="admin@eyeframe.id" `
  JWT_SECRET="GANTI_DENGAN_SECRET_ACAK_PANJANG" `
  ADMIN_PASSWORD="GANTI_DENGAN_PASSWORD_KUAT" `
  CORS_ORIGINS="http://localhost:5173"
```

Volume `data` dipasang di `/data` oleh `fly.toml`. Untuk deploy satu mesin:

```powershell
fly deploy --ha=false
```

Konfigurasi VM pada `fly.toml` menggunakan 1 GB RAM. Untuk mengubahnya tanpa membangun ulang image:

```powershell
fly scale memory 1024 --app backend-personal-eyewear-advisory
```

Periksa status API dan model:

```powershell
Invoke-RestMethod https://backend-personal-eyewear-advisory.fly.dev/api/health
Invoke-RestMethod https://backend-personal-eyewear-advisory.fly.dev/api/face/status
```

Health check yang mengembalikan `{"status":"ok"}` memastikan API merespons. Endpoint status wajah mengembalikan HTTP 200 meskipun model tidak tersedia; hasilnya harus diperiksa pada `available` dan `reason`. Pemanggilan status dapat memuat model dan melakukan unduhan bobot pertama kali.

Untuk testing dengan frontend lokal, izinkan origin Vite melalui `CORS_ORIGINS` (default `http://localhost:5173`). Perbarui nilai Fly jika origin berbeda:

```powershell
fly secrets set CORS_ORIGINS="http://localhost:5173" -a backend-personal-eyewear-advisory
```

Jika frontend di-deploy ke domain lain, cantumkan juga origin tersebut dengan pemisah koma. `VITE_API_BASE_URL` adalah konfigurasi frontend dan harus diarahkan ke URL backend Fly.

## Pengujian

Tes backend dijalankan dari folder `backend`:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

Jalankan tes backend dengan `python -m pytest -q`. Cakupannya meliputi API publik/admin, autentikasi dan pembatasan percobaan login, validasi payload dan filter, operasi foto, sesi advisor, serta pembungkus analisis wajah. Test analisis otomatis memakai predictor tiruan dan tidak mengukur akurasi model asli.

Untuk test dan build frontend, lihat [README frontend](../frontend/README.md).

## Batasan dan catatan operasional

- Akun pengguna baru dibuat otomatis dari Google ID token terverifikasi; data profil minimum (ID Google, nama, email, foto profil) disimpan di database. Tabel baru dibuat saat startup; tidak perlu reset database.
- Atur `GOOGLE_CLIENT_ID` di Fly dan `VITE_GOOGLE_CLIENT_ID` di frontend. Daftarkan origin lokal dan production di Google Cloud Console → OAuth Client ID → Authorized JavaScript origins. Client ID boleh publik; jangan pernah memasukkan client secret ke variabel `VITE_`.
- Sesi user memakai JWT di `sessionStorage`; logout menghapus token dari browser. Token yang sudah disalin tetap berlaku sampai kedaluwarsa sesuai `JWT_EXPIRE_MINUTES`.
- Akun baru berstatus Free. Status PRO diturunkan dari waktu `premium_until`; pembayaran sandbox dapat mengaktifkan masa 30 hari dan memperpanjang masa aktif yang masih berjalan.
- Paket sandbox saat ini ditetapkan di backend seharga Rp25.000 untuk 30 hari. Set `MIDTRANS_SERVER_KEY` di Fly dan `VITE_MIDTRANS_CLIENT_KEY` di `frontend/.env` menggunakan **Sandbox API keys**. Server Key hanya backend; Client Key boleh digunakan frontend.
- Di Midtrans MAP Sandbox → Settings → Configuration, atur **Payment Notification URL** menjadi `https://backend-personal-eyewear-advisory.fly.dev/api/payments/midtrans/notification`. Karena backend Fly dapat diakses melalui HTTPS, webhook tetap diterima saat frontend berjalan lokal dan tidak memerlukan tunnel.
- Popup Snap hanya memberi pengalaman UI. Backend mengaktifkan PRO setelah signature notifikasi tervalidasi, memeriksa status melalui Get Status API, serta mencocokkan order dan nominal. Endpoint sync login membantu status muncul langsung setelah callback; jika gateway masih pending, frontend mencoba ulang sampai 30 detik.
- Order ID dibuat unik server-side. Notifikasi idempotent: event berulang tidak menambah masa PRO berkali-kali. Masa 30 hari baru ditambahkan setelah pembayaran terkonfirmasi; jika PRO masih aktif, masa baru ditambahkan setelah expiry yang ada.
- Penguncian penyesuaian preferensi saat ini diterapkan di UI; mesin rekomendasi masih berjalan di frontend. Sebelum pembayaran nyata, pindahkan pemeriksaan paket dan kalkulasi ke backend agar penguncian tidak dapat dilewati dengan memodifikasi browser.
- Jika log menunjukkan `Out of memory: Killed process`, ukuran RAM mesin tidak cukup. Percobaan 512 MB pernah OOM; konfigurasi saat ini 1 GB. Pertimbangkan 2 GB jika OOM berulang dan cek biaya sebelum mengubah ukuran.
- Jika log menunjukkan `libGL.so.1` hilang, deploy image yang dibangun dari Dockerfile terbaru; image tersebut memasang `libgl1` dan library OpenCV runtime.
- Pembatas percobaan login berada di memori proses, sehingga akan reset saat proses restart.
- Untuk error deploy Fly, lihat log dengan `fly logs -a backend-personal-eyewear-advisory`.
- Jangan memasukkan secret ke `frontend/.env`: variabel `VITE_` dimasukkan ke bundle browser dan bersifat publik.
