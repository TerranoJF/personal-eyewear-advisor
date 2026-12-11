# Aset gambar frontend

Semua file di folder ini disajikan dari URL `/images/...`. Aset berikut sudah digunakan oleh antarmuka:

| File | Penggunaan |
|---|---|
| `hero-portrait.jpg` | Foto hero di halaman beranda |
| `frames/Minimalis.jpeg` | Gambar kategori gaya Minimalis |
| `frames/Klasik.jpeg` | Gambar kategori gaya Klasik |
| `frames/Modern.jpeg` | Gambar kategori gaya Modern |
| `frames/Vintage.jpeg` | Gambar kategori gaya Vintage |
| `frames/Bold.jpeg` | Gambar kategori gaya Bold |
| `frames/Elegan.jpeg` | Gambar kategori gaya Elegan |
| `models/oval 62.jpeg` | Contoh wajah Oval |
| `models/kotak 73.jpeg` | Contoh wajah Kotak |
| `models/lonjong 93.jpeg` | Contoh wajah Lonjong |

Nama file contoh wajah mengandung spasi; URL-nya di-encode oleh browser/aplikasi.

## Foto produk pada mode statis

Untuk menambahkan foto produk lokal, gunakan SKU produk dalam huruf kecil:

- `frames/<sku>.jpg` — foto utama.
- `frames/<sku>-2.jpg` — foto samping.
- `frames/<sku>-3.jpg` — foto saat dipakai.

Saat ini aset `frames/` yang ada adalah gambar kategori gaya, bukan foto produk per SKU. Jika foto SKU tidak ditemukan, komponen gambar akan menampilkan ilustrasi cadangan. Pada mode API, foto produk diunggah dan disajikan oleh backend.
