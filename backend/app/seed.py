import json
import re
import os
from datetime import datetime, timezone
from pathlib import Path

from . import images as imgs
from .db import SessionLocal
from .models import AdminUser, Product, ProductImage
from .placeholders import make_placeholder
from .security import hash_password


def _snake(k: str) -> str:
    return re.sub(r"([A-Z])", lambda m: "_" + m.group(1).lower(), k)


def load_seed_frames() -> list[dict]:
    path = Path(__file__).parent / "seed_frames.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    expected = set(Product.__table__.columns.keys()) - {"id"}

    for index, frame in enumerate(data):
        row = {_snake(key): value for key, value in frame.items() if key != "id"}
        missing = expected - row.keys()
        extra = row.keys() - expected
        if missing or extra:
            raise ValueError(
                f"Seed frame #{index + 1} ({frame.get('sku', 'SKU tidak diketahui')}) "
                f"tidak cocok dengan kolom products; kurang: {sorted(missing)}, "
                f"tidak dikenal: {sorted(extra)}"
            )
    return data


def fill_missing_images(db) -> int:
    """Beri gambar placeholder pada produk seed yang belum punya foto sama sekali. Kembalikan jumlah foto dibuat."""
    seed_skus = {d["sku"] for d in load_seed_frames()}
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
            data = load_seed_frames()
            cols = set(Product.__table__.columns.keys()) - {"id"}
            for d in data:
                row = {_snake(k): v for k, v in d.items() if k != "id"}
                if isinstance(row.get("submitted_at"), str):
                    submitted_at = datetime.fromisoformat(row["submitted_at"].replace("Z", "+00:00"))
                    row["submitted_at"] = submitted_at.astimezone(timezone.utc)
                db.add(Product(**{k: v for k, v in row.items() if k in cols}))
        db.commit()
        if os.getenv("SEED_PLACEHOLDERS", "true").lower() != "false":
            fill_missing_images(db)
    finally:
        db.close()
