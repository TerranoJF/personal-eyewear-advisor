import json
import re
import os
from pathlib import Path

from . import images as imgs
from .db import SessionLocal
from .models import AdminUser, Product, ProductImage
from .placeholders import make_placeholder
from .security import hash_password


def _snake(k: str) -> str:
    return re.sub(r"([A-Z])", lambda m: "_" + m.group(1).lower(), k)


def fill_missing_images(db) -> int:
    """Beri gambar placeholder pada produk seed yang belum punya foto sama sekali. Kembalikan jumlah foto dibuat."""
    seed_skus = {d["sku"] for d in json.loads((Path(__file__).parent / "seed_frames.json").read_text(encoding="utf-8"))}
    made = 0
    for p in db.query(Product).filter(Product.sku.in_(seed_skus)).all():
        if p.images:
            continue
        for slot in imgs.SLOTS:
            path, thumb, w, h = imgs.store_image(p.id, slot, make_placeholder(p.name, p.shape, p.color, slot))
            p.images.append(ProductImage(slot=slot, position=imgs.SLOTS.index(slot), path=path, thumb_path=thumb, width=w, height=h))
            made += 1
    db.commit()
    return made


def run():
    db = SessionLocal()
    try:
        email = os.getenv("ADMIN_EMAIL", "admin@eyeframe.id")
        password = os.getenv("ADMIN_PASSWORD", "admin123")
        if not db.query(AdminUser).filter_by(email=email).first():
            db.add(AdminUser(email=email, password_hash=hash_password(password)))
        if db.query(Product).count() == 0:
            data = json.loads((Path(__file__).parent / "seed_frames.json").read_text(encoding="utf-8"))
            cols = set(Product.__table__.columns.keys()) - {"id"}
            for d in data:
                row = {_snake(k): v for k, v in d.items() if k != "id"}
                db.add(Product(**{k: v for k, v in row.items() if k in cols}))
        db.commit()
        if os.getenv("SEED_PLACEHOLDERS", "true").lower() != "false":
            fill_missing_images(db)
    finally:
        db.close()
