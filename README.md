# Personal Eyewear Advisor (eyeframe)

Aplikasi web rekomendasi frame kacamata (monorepo). Acuan: `docs/SRS.pdf` dan `docs/SDD.pdf`.

```
frontend/  Vue 3 + Vite + TypeScript + Tailwind CSS + Vue Router
backend/   Python FastAPI + SQLAlchemy (SQLite dev, PostgreSQL deploy)
docs/      SRS & SDD
```

## Status

| Bagian | Status |
|---|---|
| Frontend: slicing desain Figma, responsif HP/tablet/PC | Selesai, memakai **data statis** (`frontend/src/data/frames.json`) |
| Backend: katalog, kategori, login admin (JWT), CRUD, status/validasi | Siap & dites, **belum dihubungkan** ke FE |
| Face Analysis & Recommendation Engine di backend | Belum (`POST /api/recommendations` mengembalikan 501) |
| Skor rekomendasi di FE | Sementara, sisi klien, bobot sesuai SRS. Bentuk wajah dipilih manual |
| Foto produk/model | Slot gambar, isi file di `frontend/public/images` (lihat README di sana) |

## Frontend

```bash
cd frontend
npm install
npm run dev        # http://localhost:5173
npm run build      # cek type + build produksi
```

Login admin demo (palsu, hanya tes tampilan): `admin@eyeframe.id` / `admin123`.
Data CRUD admin tersimpan di localStorage; "Reset data contoh" mengembalikan data awal.

### Halaman

Publik: `/` Beranda · `/advisor` Konsultasi (foto + preferensi) · `/advisor/hasil` Hasil rekomendasi ·
`/frames` Katalog · `/frames/:id` Detail.
Admin: `/admin/login` · `/admin` Ringkasan · `/admin/products` Kelola Produk (CRUD, aktif/nonaktif, unduh CSV) ·
`/admin/incoming` Validasi Produk Masuk (UC-10).

### Struktur komponen

`components/ui` (BaseButton, AppIcon, SmartImage, BrandLogo, ...) · `components/layout` (Navbar, Footer) ·
`components/product` (FrameCard, FeaturedCard, ProductFormModal, GlassesArt) · `components/advisor` (PhotoDropzone) ·
`composables/useAdvisor.ts` (state Advisor) · `services/recommend.ts` (skor berbobot) · `stores/framesStore.ts` (data statis).
Token desain: `tailwind.config.js` dan `src/assets/main.css`.

## Backend (opsional)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env     # ganti JWT_SECRET dan ADMIN_PASSWORD
uvicorn app.main:app --reload --port 8000
```

Dokumentasi API: http://localhost:8000/docs. Tabel dan data awal dibuat otomatis saat start.

## Langkah berikutnya

1. Ganti `stores/framesStore.ts` dan `services/auth.ts` dengan panggilan `services/api.ts`.
2. Endpoint upload foto + validasi + pre-check wajah.
3. Face Analysis dan Recommendation Engine di backend, lalu pindahkan `services/recommend.ts`.
