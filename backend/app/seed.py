import json
import re
import os
from pathlib import Path

from .db import SessionLocal
from .models import AdminUser, Product
from .security import hash_password


def _snake(k: str) -> str:
    return re.sub(r"([A-Z])", lambda m: "_" + m.group(1).lower(), k)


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
    finally:
        db.close()
