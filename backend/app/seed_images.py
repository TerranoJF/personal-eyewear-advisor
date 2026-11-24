"""Isi gambar placeholder untuk produk seed yang belum punya foto.
Jalankan dari folder backend:  python -m app.seed_images"""
from dotenv import load_dotenv

load_dotenv()

from .db import Base, SessionLocal, engine  # noqa: E402
from . import models  # noqa: E402,F401
from .seed import fill_missing_images  # noqa: E402

if __name__ == "__main__":
    Base.metadata.create_all(engine)
    db = SessionLocal()
    try:
        print(f"{fill_missing_images(db)} foto placeholder dibuat.")
    finally:
        db.close()
