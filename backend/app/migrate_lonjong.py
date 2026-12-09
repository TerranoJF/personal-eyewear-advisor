"""Tambahkan bentuk wajah 'lonjong' pada produk yang sudah ada di database (yang cocok untuk 'oval').
Aman dijalankan berulang kali. Dari folder backend:  python -m app.migrate_lonjong

Aturan awal: frame yang cocok untuk wajah oval juga dianggap cocok untuk lonjong. Ini asumsi awal;
sesuaikan per produk lewat panel admin (Kelola Produk -> Ubah -> Cocok untuk bentuk wajah)."""
from dotenv import load_dotenv

load_dotenv()

from . import models  # noqa: E402,F401
from .db import SessionLocal  # noqa: E402
from .models import Product  # noqa: E402

if __name__ == "__main__":
    db = SessionLocal()
    try:
        n = 0
        for p in db.query(Product).all():
            shapes = list(p.face_shapes or [])
            if "oval" in shapes and "lonjong" not in shapes:
                p.face_shapes = shapes + ["lonjong"]  # assign ulang agar perubahan kolom JSON terdeteksi
                n += 1
        db.commit()
        print(f"{n} produk diperbarui.")
    finally:
        db.close()
