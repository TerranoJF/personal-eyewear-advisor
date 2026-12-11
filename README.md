# Personal Eyewear Advisor

Aplikasi web untuk menjelajahi frame kacamata dan mendapatkan rekomendasi berdasarkan bentuk wajah, gaya, aktivitas, warna, dan anggaran. Repository ini berisi frontend Vue, backend FastAPI, serta paket model analisis wajah.

## Fitur

- Katalog frame, filter, pengurutan, dan halaman detail produk.
- Advisor dengan pilihan preferensi, skor rekomendasi, dan penjelasan kecocokan.
- Analisis bentuk wajah otomatis melalui backend; bentuk wajah juga dapat dipilih manual.
- Panel admin untuk mengelola produk, foto, status, dan validasi produk masuk.
- Frontend dapat dijalankan sendiri menggunakan data lokal.

## Struktur repository

```text
frontend/                 Vue 3, TypeScript, Vite, dan Tailwind CSS
backend/                  FastAPI, SQLAlchemy, SQLite, dan API
backend/face_model/       Paket inferensi analisis bentuk wajah
docs/                     Dokumen proyek
```

Panduan komponen: [frontend/README.md](frontend/README.md) · [backend/README.md](backend/README.md) · [backend/face_model/README.md](backend/face_model/README.md)

## Prasyarat

- Node.js 20 atau lebih baru untuk frontend.
- Python 3.11 direkomendasikan untuk backend.
- PowerShell untuk contoh perintah Windows di bawah.

## Menjalankan frontend saja

Mode ini menggunakan data contoh dan tidak memerlukan backend:

```powershell
cd frontend
npm install
"VITE_USE_API=false" | Out-File -Encoding ascii .env
npm run dev
```

Buka <http://localhost:5173>. Pada mode statis, perubahan data admin disimpan di `localStorage`; login demo `admin@eyeframe.id` / `admin123` hanya untuk pratinjau dan bukan autentikasi sungguhan.

## Menjalankan aplikasi lengkap

### Backend

```powershell
cd backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `backend/.env`, terutama `JWT_SECRET` dan `ADMIN_PASSWORD`, lalu jalankan dari folder `backend`:

```powershell
uvicorn app.main:app --reload --port 8000
```

API: <http://localhost:8000/docs> · Health check: <http://localhost:8000/api/health>

### Frontend

Di terminal lain:

```powershell
cd frontend
npm install
npm run dev
```

Secara default frontend menggunakan API di `http://localhost:8000`. Konfigurasikan alamat API atau mode lokal melalui `frontend/.env`; lihat [panduan frontend](frontend/README.md).

## Analisis wajah

Dependensi analisis wajah dipisahkan dari dependensi backend inti. Untuk memasangnya di virtual environment backend:

```powershell
python -m pip install -r requirements.txt -r requirements-face.txt
```

Model inferensi berada di `backend/face_model/`. Bobot EfficientNet dapat diunduh saat model pertama kali dimuat, sehingga proses awal memerlukan akses internet. Detail konfigurasi dan diagnosis ada di [backend/face_model/README.md](backend/face_model/README.md).

## Build dan deploy

Build frontend:

```powershell
cd frontend
npm run build
npm run preview
```

Build menghasilkan `frontend/dist/`; `preview` menyajikan hasil build tersebut secara lokal. Konfigurasi Netlify ada di [frontend/netlify.toml](frontend/netlify.toml); base directory `/frontend` diatur pada pengaturan site Netlify. Konfigurasi backend Fly.io ada di [backend/fly.toml](backend/fly.toml), dengan langkah operasional di [backend/README.md](backend/README.md).

## Catatan data dan privasi

- Foto produk disimpan backend di folder `UPLOAD_DIR` dan path-nya dicatat di database.
- Foto wajah pengguna diproses di memori untuk analisis dan tidak disimpan sebagai file.
- Jangan commit file `.env` atau memasukkan secret ke variabel frontend berawalan `VITE_`; nilai tersebut dikirim ke browser.
- Endpoint backend `POST /api/recommendations` belum diimplementasikan. Skor rekomendasi saat ini dihitung di frontend.
