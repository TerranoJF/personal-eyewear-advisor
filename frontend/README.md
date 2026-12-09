# eyeframe Advisory — Front End

Aplikasi web **toko kacamata dengan rekomendasi frame berdasarkan bentuk wajah**.
Pengguna mengunggah foto (atau mengambil lewat kamera), memilih gaya, kebutuhan, warna, dan anggaran. Sistem lalu memberi peringkat frame beserta alasan dan rincian skornya. Ada juga panel admin untuk operator toko mengelola katalog.

- **Nama paket:** `personal-eyewear-advisor-frontend` v0.1.0
- **Bahasa antarmuka:** Indonesia (`<html lang="id">`)
- **Backend:** terpisah (FastAPI, `http://localhost:8000`). Front end ini juga bisa berjalan **tanpa backend** (mode statis).

---

## Daftar Isi

1. [Teknologi](#1-teknologi)
2. [Cara Menjalankan](#2-cara-menjalankan)
3. [Mode API vs Mode Statis](#3-mode-api-vs-mode-statis)
4. [Struktur Folder](#4-struktur-folder)
5. [Peta Halaman (Routing)](#5-peta-halaman-routing)
6. [Daftar Komponen](#6-daftar-komponen)
7. [Alur Data & State](#7-alur-data--state)
8. [Mesin Rekomendasi](#8-mesin-rekomendasi)
9. [Autentikasi Admin](#9-autentikasi-admin)
10. [Endpoint Backend yang Dipakai](#10-endpoint-backend-yang-dipakai)
11. [Styling & Desain](#11-styling--desain)
12. [Aset Gambar & Ikon](#12-aset-gambar--ikon)
13. [Responsif & Aksesibilitas](#13-responsif--aksesibilitas)
14. [Kesesuaian dengan Requirement Tugas](#14-kesesuaian-dengan-requirement-tugas)
15. [Masalah yang Diketahui & Saran](#15-masalah-yang-diketahui--saran)

---

## 1. Teknologi

| Bagian | Yang dipakai |
|---|---|
| Framework | **Vue 3.5** dengan `<script setup>` (Composition API) |
| Bahasa | **TypeScript 5.6** (mode `strict`) |
| Routing | **Vue Router 4.5** (history mode, lazy-load per halaman) |
| Styling | **Tailwind CSS 3.4** lewat npm + PostCSS + Autoprefixer |
| Build tool | **Vite 6** dengan alias `@` → `src/` |
| Type-check | `vue-tsc` |
| State | Tanpa Pinia/Vuex. Memakai *composable* dan `ref/reactive` level modul |
| HTTP | `fetch` bawaan, dibungkus fungsi `api()` |
| Font | Google Fonts: Newsreader (judul), Plus Jakarta Sans (teks), IBM Plex Mono (angka/tag) |

Hanya ada **dua dependensi runtime**: `vue` dan `vue-router`.

---

## 2. Cara Menjalankan

Prasyarat: Node.js 18+ (disarankan 20+).

```bash
npm install
cp .env.example .env     # lalu sesuaikan, lihat bagian 3
npm run dev              # server dev Vite
npm run build            # type-check + build produksi ke dist/
npm run preview          # pratinjau hasil build
```

| Script | Fungsi |
|---|---|
| `dev` | Menjalankan Vite dev server dengan hot reload |
| `build` | `vue-tsc --noEmit && vite build` |
| `preview` | Menyajikan folder `dist/` secara lokal |

> **Penting:** `npm run build` saat ini gagal di langkah `vue-tsc` karena satu baris di `tsconfig.json`. Lihat [bagian 15](#15-masalah-yang-diketahui--saran) untuk perbaikannya.

---

## 3. Mode API vs Mode Statis

Aplikasi punya dua mode yang dipilih lewat file `.env`.

| Variabel | Default | Arti |
|---|---|---|
| `VITE_API_BASE_URL` | `http://localhost:8000` | Alamat backend FastAPI |
| `VITE_USE_API` | `true` (aktif kecuali bernilai `false`) | `false` = mode statis |

Variabel berawalan `VITE_` **terekspos ke browser**, jadi jangan simpan rahasia di sana.

### Mode API (`VITE_USE_API=true`)
- Katalog diambil dari backend (`/api/frames`).
- Login admin memakai JWT dari backend.
- Foto wajah dianalisis otomatis oleh backend (bentuk wajah, tingkat keyakinan, peringatan kualitas foto).
- Foto produk diunggah ke backend dan ditampilkan lewat URL `/media/...`.
- Sesi anonim dan preferensi pengguna dicatat ke backend.

### Mode Statis (`VITE_USE_API=false`)
- Katalog dari `src/data/frames.json` (14 produk contoh: 10 aktif, 3 pending, 1 nonaktif).
- Perubahan admin disimpan di **`localStorage`** (kunci `pea_frames_v2`).
- Login admin **palsu** (hanya untuk tes tampilan, tidak aman): `admin@eyeframe.id` / `admin123`.
- Analisis wajah otomatis tidak ada. Pengguna memilih bentuk wajah manual atau memakai model contoh (Oval / Kotak).
- Cocok untuk demo atau penilaian tanpa menjalankan backend.

---

## 4. Struktur Folder

```
front end/
├── index.html                 # Titik masuk HTML, memuat font dan #app
├── package.json
├── vite.config.ts             # Plugin Vue + alias '@'
├── tailwind.config.js         # Token desain (warna, font, bayangan)
├── postcss.config.js
├── tsconfig.json
├── .env / .env.example        # Konfigurasi mode API
├── public/images/             # Foto statis (hero, model, frame) — lihat bagian 12
└── src/
    ├── main.ts                # Membuat app, memasang router, menangani sesi admin kedaluwarsa
    ├── App.vue                # Kerangka: Navbar + RouterView + Footer
    ├── env.d.ts
    ├── assets/main.css        # Directive Tailwind + kelas komponen kustom
    ├── router/index.ts        # Daftar route + navigation guard
    ├── views/                 # Satu file = satu halaman
    │   ├── HomeView.vue
    │   ├── AdvisorView.vue
    │   ├── AdvisorResultsView.vue
    │   ├── FramesView.vue
    │   ├── ProductDetailView.vue
    │   ├── AdminLoginView.vue
    │   ├── NotFoundView.vue
    │   └── admin/
    │       ├── AdminLayoutView.vue
    │       ├── AdminOverviewView.vue
    │       ├── AdminProductsView.vue
    │       └── AdminIncomingView.vue
    ├── components/
    │   ├── layout/            # AppNavbar, AppFooter
    │   ├── ui/                # Komponen dasar yang dipakai ulang
    │   ├── product/           # Kartu dan form produk
    │   ├── advisor/           # Unggah foto dan kamera
    │   └── admin/             # Slot foto produk
    ├── composables/useAdvisor.ts   # State & logika alur konsultasi
    ├── stores/framesStore.ts       # Data katalog + operasi CRUD
    ├── services/                   # Lapisan akses data & logika
    │   ├── api.ts                  # Pembungkus fetch + error handling
    │   ├── auth.ts                 # Login/logout admin
    │   ├── face.ts                 # Analisis wajah
    │   ├── frameApi.ts             # Konversi camelCase ⇄ snake_case
    │   └── recommend.ts            # Mesin skor rekomendasi
    ├── data/
    │   ├── categories.ts           # Daftar bentuk wajah, gaya, penggunaan, warna, anggaran
    │   ├── format.ts               # Format rupiah + helper gambar produk
    │   └── frames.json             # Data contoh (mode statis)
    └── types/index.ts              # Semua tipe TypeScript
```

---

## 5. Peta Halaman (Routing)

Semua halaman dimuat **lazy** (`() => import(...)`), sehingga tiap halaman menjadi *chunk* terpisah.

### Halaman publik

| URL | Nama route | View | Fungsi |
|---|---|---|---|
| `/` | `home` | `HomeView` | Beranda: hero, cara kerja 3 langkah, alasan memilih, simulasi cepat, produk unggulan |
| `/advisor` | `advisor` | `AdvisorView` | Form konsultasi: foto wajah + preferensi |
| `/advisor/hasil` | `advisor-results` | `AdvisorResultsView` | Hasil peringkat, rincian skor, eksplorasi skenario |
| `/frames` | `frames` | `FramesView` | Katalog dengan pencarian, filter, pengurutan |
| `/frames/:id` | `frame-detail` | `ProductDetailView` | Detail produk (`props: true`, `id` dikirim sebagai prop) |
| `/*` | `not-found` | `NotFoundView` | Halaman 404 |

### Halaman admin

| URL | Nama route | View | Fungsi |
|---|---|---|---|
| `/admin/login` | `admin-login` | `AdminLoginView` | Form login operator |
| `/admin` | `admin` | `AdminOverviewView` | Ringkasan: jumlah produk per status |
| `/admin/products` | `admin-products` | `AdminProductsView` | Tabel produk, ubah, hapus, aktif/nonaktif |
| `/admin/incoming` | `admin-incoming` | `AdminIncomingView` | Validasi produk masuk dari optik/brand |

Route admin memakai `AdminLayoutView` sebagai induk (*nested routes*).

### Navigation guard (`router.beforeEach`)

1. Masuk ke route ber-`meta.admin` tanpa login → diarahkan ke `admin-login`.
2. Membuka `admin-login` saat sudah login → diarahkan ke `admin`.
3. Membuka `advisor-results` saat belum ada hasil → diarahkan ke `advisor`.

### `meta.bare`
Route admin dan login bertanda `bare: true`. `App.vue` membaca ini untuk **menyembunyikan Navbar dan Footer publik** di halaman admin, karena admin punya sidebar sendiri.

---

## 6. Daftar Komponen

Ada **16 komponen** di `src/components/`, ditambah 10 view dan 1 layout admin.

### Layout
| Komponen | Fungsi |
|---|---|
| `AppNavbar` | Header lengket (*sticky*). Menu desktop, tombol hamburger untuk mobile, tombol CTA "Temukan Frame Sesuai Wajah" |
| `AppFooter` | Alamat toko, tautan navigasi, kebijakan privasi, tautan login admin |

### UI dasar (dipakai ulang di mana-mana)
| Komponen | Fungsi |
|---|---|
| `BaseButton` | Tombol dengan 6 varian (primary, secondary, peach, outline, ghost, danger) dan 3 ukuran. Otomatis menjadi `RouterLink`, `<a>`, atau `<button>` tergantung prop `to`/`href` |
| `AppIcon` | Ikon SVG inline (sekitar 24 ikon), dipilih lewat prop `name` |
| `BrandLogo` | Logo teks "eyeframe" dengan akhiran opsional |
| `SmartImage` | Menampilkan foto; jika file tidak ada, otomatis jatuh ke ilustrasi kacamata |
| `LoadingState` | Tampilan saat memuat |
| `EmptyState` | Tampilan saat hasil kosong |
| `ErrorState` | Pesan error dengan tombol "Coba lagi" (`role="alert"`) |

### Produk
| Komponen | Fungsi |
|---|---|
| `FrameCard` | Kartu produk di katalog |
| `FeaturedCard` | Kartu produk unggulan di beranda |
| `GlassesArt` | Ilustrasi SVG kacamata per bentuk (round, square, rectangle, cat-eye, aviator, geometric) |
| `ProductFormModal` | Modal form tambah/ubah produk dengan validasi |

### Advisor
| Komponen | Fungsi |
|---|---|
| `PhotoDropzone` | Area seret-dan-lepas / pilih file foto |
| `CameraCapture` | Modal kamera (`getUserMedia`), mengambil satu foto diam |

### Admin
| Komponen | Fungsi |
|---|---|
| `ProductImageSlots` | Empat slot foto produk: tampak depan (wajib), samping, saat dipakai, detail |

---

## 7. Alur Data & State

Tidak ada library state management. Dua modul memegang state global, keduanya memakai pola **singleton level modul**: `ref`/`reactive` dideklarasikan di luar fungsi, sehingga semua komponen berbagi data yang sama.

### `useFrames()` — `stores/framesStore.ts`
Menyimpan daftar frame dan semua operasinya.

- **Data:** `frames`, `loading`, `error`
- **Turunan (computed):** `publicFrames` (status aktif), `catalog`, `brands`, `byStatus(s)`, `getById(id)`
- **Membaca:** `loadPublic()`, `loadAdmin()`, `fetchOne(id)`
- **Mengubah (admin):** `add`, `update`, `remove`, `setStatus`, `uploadImage`, `removeImage`
- **Statis saja:** `reset()` mengembalikan ke data contoh

Status produk: `active`, `inactive`, `pending`, `revision`.

### `useAdvisor()` — `composables/useAdvisor.ts`
Menyimpan seluruh alur konsultasi. State **bertahan saat berpindah halaman** (Advisor ⇄ Hasil).

- **Input pengguna:** foto, model contoh, bentuk wajah, penggunaan (boleh lebih dari satu), gaya, warna, anggaran
- **Progres (computed):** `photoDone`, `prefsDone`, `complete`, `progress` (persen), `stepsDone`, `profile`
- **Analisis wajah:** `setPhoto(url, file)` memicu `analyze()` ke backend. Hasilnya: bentuk wajah, tingkat keyakinan, peringatan, dan kelas kedua terdekat
- **Penanganan kegagalan analisis:**
  - Error 4xx (misalnya tidak ada wajah atau lebih dari satu wajah): foto dibuang, pengguna diminta foto lain
  - Layanan mati atau error lain: pengguna diminta memilih bentuk wajah manual
- **Token analisis:** `analysisToken` mencegah hasil analisis lama menimpa foto yang sudah diganti
- **Koreksi manual:** `chooseShape()` menimpa hasil otomatis
- **Hitung:** `calculate()` memuat katalog terbaru, menjalankan `recommend()`, mengisi `results`, dan menyimpan sesi ke backend (gagal pun tidak mengganggu hasil)

### Alur lengkap sebuah konsultasi

```
AdvisorView
  ├─ pilih/unggah foto ──► setPhoto ──► POST /api/face/analyze ──► bentuk wajah
  ├─ pilih penggunaan, gaya, warna, anggaran
  └─ klik submit ──► calculate()
        ├─ loadPublic()               (katalog aktif terbaru)
        ├─ recommend(frames, prefs)   (hitung skor, urutkan)
        └─ syncSession()              (catat ke backend, opsional)
              │
              ▼
AdvisorResultsView ◄── membaca results & prefs dari useAdvisor
```

---

## 8. Mesin Rekomendasi

File: `services/recommend.ts`. Perhitungan berjalan **di sisi klien** (di kode ada catatan bahwa nantinya akan dipindah ke backend).

### Bobot (total 100)

| Parameter | Bobot |
|---|---|
| Bentuk wajah | 30 |
| Gaya | 25 |
| Penggunaan | 20 |
| Anggaran | 15 |
| Warna | 10 |

### Cara tiap parameter dinilai (rasio 0–1, lalu dikali bobot)

| Parameter | Aturan |
|---|---|
| **Bentuk wajah** | 1 jika frame cocok untuk bentuk wajah pengguna, selain itu 0,35 |
| **Gaya** | 1 jika sama persis; 0,6 jika gaya berdekatan (mis. minimalis ↔ modern); selain itu 0,3 |
| **Penggunaan** | Jumlah penggunaan yang cocok dibagi jumlah yang dipilih, minimal 0,2. Jika tidak ada yang dipilih, 0,5 |
| **Anggaran** | 1 jika dalam rentang; 0,75 jika di bawah rentang; di atas rentang berkurang proporsional sampai 0 |
| **Warna** | 1 jika sama; 0,6 jika berdekatan (tortoise ↔ cokelat, emas ↔ perak); selain itu 0,3 |

**Skor akhir** = jumlah (rasio × bobot), dibulatkan satu desimal, maksimum 100.

### Fungsi utama
- `scoreFrame(frame, prefs)` → skor, rincian per parameter, dan maksimal 3 alasan teks
- `recommend(frames, prefs)` → hanya frame berstatus `active`, diurutkan dari skor tertinggi
- `partDetails(rec, prefs)` → rincian lima parameter untuk halaman hasil (*explainability*: pengguna bisa melihat mengapa sebuah frame mendapat skor tertentu)

### Kategori anggaran (`data/categories.ts`)
Tersedia beberapa tingkat, misalnya "Eksklusif" (Rp1–2 juta) dan "Bespoke" (> Rp2 juta).

---

## 9. Autentikasi Admin

File: `services/auth.ts`.

| | Mode API | Mode Statis |
|---|---|---|
| Login | `POST /api/admin/login` → menerima `access_token` (JWT) | Dicocokkan ke kredensial demo di kode |
| Penyimpanan | `sessionStorage` kunci `pea_admin_token` | `sessionStorage` kunci `pea_admin_mock` |
| Masa berlaku | Hilang saat tab ditutup | Hilang saat tab ditutup |

**Sesi kedaluwarsa:** `api()` mengirim header `Authorization: Bearer <token>` pada permintaan admin. Jika server membalas **401**, ia memicu event `pea:unauthorized`. `main.ts` mendengarkan event itu, menjalankan `logout()`, lalu mengarahkan ke halaman login.

---

## 10. Endpoint Backend yang Dipakai

Semua dipanggil lewat `api()` di `services/api.ts`.

| Metode | Endpoint | Dipakai untuk | Auth |
|---|---|---|---|
| GET | `/api/frames` | Daftar produk aktif | — |
| GET | `/api/frames/{id}` | Detail satu produk aktif (404 → "tidak ditemukan") | — |
| POST | `/api/face/analyze` | Analisis foto wajah (`multipart`, field `file` + `session_id`) | — |
| POST | `/api/sessions` | Membuat sesi anonim | — |
| PUT | `/api/sessions/{id}/preferences` | Menyimpan preferensi | — |
| POST | `/api/admin/login` | Login admin | — |
| GET | `/api/admin/frames` | Semua produk (semua status) | Bearer |
| POST | `/api/admin/frames` | Tambah produk | Bearer |
| PUT | `/api/admin/frames/{id}` | Ubah produk | Bearer |
| DELETE | `/api/admin/frames/{id}` | Hapus produk | Bearer |
| PATCH | `/api/admin/frames/{id}/status` | Ubah status + catatan revisi | Bearer |
| POST | `/api/admin/frames/{id}/images/{slot}` | Unggah foto slot | Bearer |
| DELETE | `/api/admin/frames/{id}/images/{slot}` | Hapus foto slot | Bearer |

### Penanganan error `api()`
- Server tidak terjangkau → `ApiError(0, "Tidak dapat terhubung ke server …")`
- Respons gagal → membaca `detail` dari FastAPI (teks biasa atau array validasi 422) dan melempar `ApiError` dengan status + pesan
- Respons 204 → mengembalikan `undefined`
- `FormData` → `Content-Type` dibiarkan diisi browser (supaya boundary benar)

### Konversi nama field
Backend memakai `snake_case` (`lens_mm`), front end memakai `camelCase` (`lensMm`). Konversi hanya dilakukan di `services/frameApi.ts` (`fromApi` / `toApi`). Nilai `null` dari backend dibuang agar cocok dengan field opsional, dan URL foto relatif (`/media/...`) diberi awalan alamat server.

---

## 11. Styling & Desain

Seluruh styling memakai **Tailwind CSS (npm)** lewat `src/assets/main.css`.

### Token desain (`tailwind.config.js`)

| Token | Nilai |
|---|---|
| Warna | `canvas #FAF9F6`, `sand #F3F2EE`, `stone #E8E6E0`, `line #E9E7E2`, `ink #0B0B0B`, `muted #6B6A66`, `brown #7A5A3F`, `peach #FCD9BE`, `sage #DDE9D6`, `danger #B3261E` |
| Font | `display` (Newsreader), `sans` (Plus Jakarta Sans), `mono` (IBM Plex Mono) |
| Bayangan | `shadow-card` |

### Kelas kustom (`@layer components`)

| Kelas | Fungsi |
|---|---|
| `.container-page` | Wadah lebar maks 1200px dengan padding responsif |
| `.eyebrow` | Label kecil huruf kapital berwarna cokelat |
| `.caps` | Teks kecil huruf kapital abu-abu |
| `.panel` | Kartu putih bersudut membulat dengan bayangan |
| `.field` | Gaya input form |
| `.label` | Gaya label form |
| `.chip` / `.chip-on` | Pilihan berbentuk pil (normal / terpilih) |
| `.tag` | Label mono kecil |

Judul `h1–h3` otomatis memakai font display. Fokus keyboard diberi garis cokelat. Pengaturan `prefers-reduced-motion` mematikan animasi, dan saat dicetak header/footer disembunyikan.

---

## 12. Aset Gambar & Ikon

### Ikon
Ikon tidak memakai Font Awesome, tetapi **SVG inline** lewat `AppIcon.vue` (sekitar 24 ikon: kamera, kacamata/wajah, panah, pencarian, kunci, pengiriman, dan lainnya). Ditambah ilustrasi kacamata SVG di `GlassesArt.vue` untuk 6 bentuk frame.

### Foto
Foto diletakkan di `public/images/` dan dilayani sebagai `/images/...`:

| File | Dipakai di |
|---|---|
| `hero-portrait.jpg` | Hero beranda |
| `models/oval.jpg`, `models/kotak.jpg` | Model contoh di halaman Advisor |
| `frames/<sku>.jpg` | Foto utama frame (SKU huruf kecil) |
| `frames/<sku>-2.jpg`, `<sku>-3.jpg` | Galeri detail (samping, saat dipakai) |

> **Saat ini folder `public/images/frames/` dan `models/` kosong.** Aplikasi tetap berjalan karena `SmartImage` otomatis menampilkan ilustrasi SVG sebagai cadangan. Dalam mode API, foto produk berasal dari backend.

---

## 13. Responsif & Aksesibilitas

### Responsif
- Mobile-first dengan breakpoint Tailwind `sm:`, `md:`, `lg:`
- Navbar: menu horizontal di `md` ke atas, tombol hamburger dengan panel lipat di bawahnya
- Admin: sidebar tetap di `lg` ke atas (`lg:grid-cols-[272px_1fr]`), disembunyikan di layar kecil
- Modal form tampil seperti *bottom sheet* di mobile dan terpusat di layar lebar
- Tata letak halaman memakai `flex` dan `grid`; satu-satunya `<table>` ada di daftar produk admin (data tabular, bukan layout utama)

### Aksesibilitas
- Tautan "Lewati ke konten" (*skip link*) di `App.vue`
- `aria-label` pada navigasi dan tombol ikon, `aria-expanded` pada hamburger
- Modal memakai `role="dialog"` / `role="alertdialog"` dan `aria-modal`
- Toggle status produk memakai `role="switch"` + `aria-checked`
- Pesan error memakai `role="alert"`
- Label form terhubung dengan `for`/`id`

---

## 14. Kesesuaian dengan Requirement Tugas

| Komponen | Minimum | Kondisi project | Status |
|---|---|---|---|
| Framework | Vue 3 (Composition API) | Vue 3.5, semua file memakai `<script setup>` | ✅ Sesuai |
| Styling | Tailwind CSS (CDN/npm) | Tailwind 3.4 via npm + PostCSS | ✅ Sesuai |
| Routing | Vue Router, min. 5 halaman | 10 route (5 publik + login + 3 admin + 404), lazy-load | ✅ Sesuai |
| Komponen | Min. 8 terpisah, termasuk header, footer, isi | 16 komponen, termasuk `AppNavbar` (header), `AppFooter`, dan komponen isi | ✅ Sesuai |
| Navigasi | Navbar berfungsi penuh | `RouterLink` aktif/nonaktif, menu mobile, guard route | ✅ Sesuai |
| Responsif | Mobile, tablet, desktop | Breakpoint `sm/md/lg` dipakai di semua halaman | ✅ Sesuai |
| Interaktivitas | Min. 2 fitur interaktif | Form login, form produk (modal + validasi), modal kamera, modal hapus, filter/cari/urut katalog, galeri produk, toggle status, simulasi bentuk wajah | ✅ Sesuai |
| Asset visual | Min. 3 gambar/ikon | ~24 ikon SVG + ilustrasi kacamata SVG | ✅ Sesuai (lihat catatan) |
| Layout | `flex`/`grid`, tanpa `<table>` untuk layout utama | `flex`/`grid` di semua halaman; `<table>` hanya untuk data produk di admin | ✅ Sesuai |

**Kesimpulan:** semua 9 komponen wajib terpenuhi. Catatan:
- *Asset visual*: persyaratan terpenuhi lewat ikon SVG. Tetapi foto lokal belum ada di `public/images/`, sehingga tampilan memakai ilustrasi cadangan.
- *Tabel*: `<table>` di `AdminProductsView` aman selama penilai membacanya sebagai tabel data. Jika ingin benar-benar bebas `<table>`, bisa diganti `grid`.

---

## 15. Masalah yang Diketahui & Saran

### 1. `npm run build` gagal (perlu diperbaiki)
`tsconfig.json` berisi `"ignoreDeprecations": "6.0"`, padahal TypeScript yang terpasang `~5.6.3`. Hasilnya:

```
tsconfig.json(14,27): error TS5103: Invalid value for '--ignoreDeprecations'.
```

Karena script `build` menjalankan `vue-tsc` lebih dulu, build berhenti. **Perbaikan:** hapus baris `"ignoreDeprecations": "6.0"` dari `tsconfig.json`. (`npx vite build` saja sudah berhasil, 92 modul, tanpa error.)

### 2. `.env` bernilai `VITE_USE_API=true`
Tanpa backend yang menyala di `localhost:8000`, halaman beranda, katalog, dan detail akan menampilkan pesan error "Tidak dapat terhubung ke server". Untuk demo atau pengumpulan tugas tanpa backend, ubah menjadi `VITE_USE_API=false`.

### 3. Foto lokal belum ada
Isi `public/images/` sesuai tabel di [bagian 12](#12-aset-gambar--ikon) agar tampilan tidak memakai ilustrasi cadangan.

### 4. Kredensial demo ada di kode
`DEMO` di `services/auth.ts` hanya dipakai di mode statis dan memang ditandai tidak aman. Jangan dipakai di produksi.

### 5. Rekomendasi dihitung di klien
Sesuai catatan di kode, logika `recommend.ts` direncanakan pindah ke backend. Selama masih di klien, siapa pun dapat melihat bobot dan aturannya.

### 6. Ketergantungan font eksternal
Font dimuat dari Google Fonts. Tanpa internet, tampilan jatuh ke font cadangan (Georgia / system-ui).
