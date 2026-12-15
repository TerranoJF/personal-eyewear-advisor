# Frontend — Eyewear Advisory

Frontend aplikasi Personal Eyewear Advisor dibuat dengan Vue 3, TypeScript, Vue Router, Tailwind CSS, dan Vite. Aplikasi dapat dijalankan dengan backend FastAPI atau dalam mode statis menggunakan data contoh.

## Menjalankan secara lokal

Prasyarat: Node.js 20 atau lebih baru.

```powershell
cd frontend
npm install
npm run dev
```

Buka <http://localhost:5173>. Secara default aplikasi menghubungi backend di `http://localhost:8000`.

### Mode statis

Untuk melihat UI tanpa menjalankan backend, buat `frontend/.env`:

```dotenv
VITE_USE_API=false
```

Atau gunakan PowerShell:

```powershell
"VITE_USE_API=false" | Out-File -Encoding ascii .env
```

Mode statis memuat katalog contoh dari `src/data/frames.json` dan menyimpan perubahan admin di `localStorage`. Login demo `admin@eyeframe.id` / `admin123` hanya simulasi lokal; jangan gunakan untuk produksi. Analisis wajah otomatis memerlukan backend, tetapi pengguna masih dapat memilih bentuk wajah dan memakai gambar contoh.

## Konfigurasi

Buat `frontend/.env` bila perlu mengubah nilai berikut:

| Variabel | Default | Keterangan |
|---|---|---|
| `VITE_API_BASE_URL` | `http://localhost:8000` | URL dasar backend FastAPI |
| `VITE_USE_API` | `true` | Gunakan API kecuali nilainya tepat `false` |
| `VITE_GOOGLE_CLIENT_ID` | kosong | Client ID OAuth Web Google Identity Services; bukan secret |
| `VITE_MIDTRANS_CLIENT_KEY` | kosong | Client Key Midtrans Snap Sandbox untuk menampilkan popup checkout |

Semua variabel `VITE_` masuk ke bundle frontend dan dapat dilihat pengguna. Jangan simpan secret atau kredensial di dalamnya.

## Testing frontend lokal dengan backend Fly.io

Frontend dapat dijalankan di komputer lokal sementara API tetap memakai backend Fly. Atur `frontend/.env` seperti berikut:

```dotenv
VITE_API_BASE_URL=https://backend-personal-eyewear-advisory.fly.dev
VITE_USE_API=true
VITE_GOOGLE_CLIENT_ID=CLIENT_ID_GOOGLE_YANG_SAMA_DENGAN_BACKEND
VITE_MIDTRANS_CLIENT_KEY=CLIENT_KEY_MIDTRANS_SANDBOX
```

Pastikan Fly mengizinkan origin Vite lokal. Jalankan dari terminal yang sudah login ke Fly:

```powershell
fly secrets set CORS_ORIGINS="http://localhost:5173" -a backend-personal-eyewear-advisory
```

Jika frontend dibuka melalui `http://127.0.0.1:5173`, tambahkan origin itu dengan pemisah koma. Daftarkan `http://localhost:5173` sebagai **Authorized JavaScript origin** pada Google OAuth Client ID. Setelah mengubah `.env`, mulai ulang `npm run dev`.

Client Key Midtrans Sandbox digunakan oleh frontend lokal; Server Key tetap hanya disimpan di Fly. Payment Notification URL Midtrans tetap mengarah ke endpoint backend Fly, jadi webhook tidak memerlukan tunnel lokal. Pesanan dan status akun tersimpan di database backend Fly.

## Perintah npm

| Perintah | Fungsi |
|---|---|
| `npm run dev` | Server pengembangan dengan hot reload |
| `npm test` | Menjalankan unit test Vitest untuk service, store, composable, dan validasi produk |
| `npm run build` | Memeriksa tipe dengan `vue-tsc`, lalu membuat build produksi di `dist/` |
| `npm run preview` | Menyajikan build yang sudah dibuat; jalankan `npm run build` terlebih dahulu |

Untuk menjalankan seluruh unit test dan build produksi:

```powershell
npm test
npm run build
```

## Halaman

| URL | Fungsi |
|---|---|
| `/` | Beranda dan produk pilihan |
| `/plans` | Perbandingan fitur Free dan PRO serta akses upgrade |
| `/advisor` | Bentuk wajah manual, foto/contoh opsional, dan preferensi rekomendasi |
| `/advisor/hasil` | Hasil rekomendasi dan rincian skor; ekspor PDF serta penyesuaian preferensi hanya untuk PRO |
| `/frames` | Katalog, pencarian, filter, dan pengurutan |
| `/frames/:id` | Detail frame |
| `/admin/login` | Login admin |
| `/admin` | Ringkasan admin |
| `/admin/products` | Kelola produk |
| `/admin/incoming` | Validasi produk masuk |

Halaman dimuat secara lazy melalui Vue Router. Dropdown bersama memakai `BaseSelect`; layout admin menyesuaikan ukuran layar dan sidebar desktop dapat dibuka atau ditutup.
Panel akun Free/PRO ada di kanan atas navigasi. Login dan pendaftaran pengguna memakai Google; akun dibuat otomatis pada login pertama. Akun Free dapat membuka checkout Snap Sandbox PRO Rp25.000/30 hari setelah Client Key frontend dan Server Key backend dikonfigurasi.
Perbandingan paket tersedia di halaman `/plans`, tautan navbar, dan panel akun. Halaman Home menampilkan ringkasan paket; fitur PRO yang terkunci di halaman hasil membuka modal penjelas dengan tautan ke perbandingan.

## Alur data

- `src/stores/framesStore.ts` mengelola katalog dan operasi produk. Mode API membaca/menulis melalui backend; mode statis memakai `localStorage`.
- `src/composables/useAdvisor.ts` menyimpan preferensi dan hasil alur Advisor.
- `src/services/freeUsage.ts` mengelola kuota Free dua konsultasi per bulan; mode API memakai penghitung backend dan mode statis menyimpan kuota lokal.
- `src/services/userAuth.ts` mengelola sesi akun Google dan status Free/PRO dari backend.
- `src/services/face.ts` mengirim foto ke endpoint analisis wajah backend.
- `src/services/recommend.ts` menghitung peringkat rekomendasi di frontend.
- `src/services/frameApi.ts` menyesuaikan nama field frontend dan backend.

Laporan PDF PRO dibuat melalui dialog cetak browser. Laporan berformat A4, berisi profil preferensi, frame pilihan, alasan rekomendasi, rincian skor, dan hingga tiga alternatif.

Bobot skor saat ini: bentuk wajah 30%, gaya 25%, penggunaan 20%, anggaran 15%, dan warna 10%. Perhitungan deterministik serta ranking dijalankan di frontend; backend menyediakan katalog produk dan analisis wajah.

Form produk memvalidasi field wajib, rentang harga/stok/ukuran/bobot, pilihan penggunaan dan bentuk wajah, URL pembelian, serta data varian sebelum mengirim perubahan. Backend tetap melakukan validasi ulang ketika mode API digunakan.

## Aset gambar

Aset yang dipakai langsung oleh UI berada di `public/images/`: foto hero, enam gambar kategori gaya, dan tiga gambar contoh wajah. Lihat [public/images/README.md](public/images/README.md) untuk daftar nama dan penggunaannya.

Untuk foto produk pada mode statis, frontend mencari `public/images/frames/<sku>.jpg`, lalu file tambahan `-2.jpg` dan `-3.jpg`. Foto produk per SKU belum termasuk dalam aset saat ini, sehingga gambar cadangan dapat tampil di katalog. Dalam mode API, foto produk berasal dari backend.

## Build dan Netlify (opsional)

```powershell
npm run build
npm run preview
```

`frontend/netlify.toml` mengatur perintah build `npm run build`, folder publish `dist`, dan fallback SPA ke `index.html`. Atur Base directory ke `frontend` pada konfigurasi site Netlify.

Di Site configuration → Environment variables, atur:

| Variabel | Nilai produksi |
|---|---|
| `VITE_API_BASE_URL` | URL backend, misalnya `https://backend-personal-eyewear-advisory.fly.dev` |
| `VITE_USE_API` | `true` |
| `VITE_GOOGLE_CLIENT_ID` | Client ID OAuth Web yang sama dengan konfigurasi backend |
| `VITE_MIDTRANS_CLIENT_KEY` | Client Key Midtrans Sandbox |

Setelah mengubah environment variable, deploy ulang agar nilainya masuk ke bundle. Pastikan `CORS_ORIGINS` di backend mengizinkan origin Netlify, misalnya `https://personal-eyewear-advisor.netlify.app`. Jangan menambahkan slash di akhir URL origin.

Untuk login Google, buat OAuth Client ID bertipe Web application di Google Cloud Console dan daftarkan origin frontend lokal serta produksi sebagai Authorized JavaScript origins. Atur Client ID yang sama sebagai `VITE_GOOGLE_CLIENT_ID` di Netlify dan `GOOGLE_CLIENT_ID` di backend. Jangan menaruh client secret di frontend. Frontend statis tanpa backend tidak mendukung login Google.

Untuk checkout Sandbox di Netlify, gunakan Client Key di Netlify (`VITE_MIDTRANS_CLIENT_KEY`) dan Server Key di Fly (`MIDTRANS_SERVER_KEY`); jangan pernah memasukkan Server Key ke frontend. Paket PRO saat ini ditetapkan di backend seharga Rp25.000 untuk 30 hari. Di Midtrans MAP Sandbox → **Settings → Configuration**, atur **Payment Notification URL** menjadi `https://backend-personal-eyewear-advisory.fly.dev/api/payments/midtrans/notification`. Status PRO hanya aktif setelah backend memverifikasi pembayaran.

Jika frontend tidak bisa mengakses API, periksa URL di `VITE_API_BASE_URL`, `CORS_ORIGINS` backend, lalu buka `/api/health` pada domain backend. Nilai default frontend adalah `http://localhost:8000`, jadi jangan mengandalkan nilai default untuk deployment Netlify.
