import time
from collections import defaultdict

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import AdminUser, Product
from ..schemas import LoginIn, ProductIn, ProductOut, StatusIn, TokenOut
from ..security import create_token, current_admin, verify_password

router = APIRouter(prefix="/api/admin")

_fails: dict[str, list[float]] = defaultdict(list)
MAX_FAILS, WINDOW = 5, 300  # 5 gagal / 5 menit


def _commit(db: Session):
    """Commit; SKU yang sudah dipakai produk lain dijawab 409 (bukan error 500)."""
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "SKU sudah digunakan produk lain")


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, request: Request, db: Session = Depends(get_db)):
    ip = request.client.host if request.client else "unknown"
    now = time.time()
    _fails[ip] = [t for t in _fails[ip] if now - t < WINDOW]
    if len(_fails[ip]) >= MAX_FAILS:
        raise HTTPException(429, "Terlalu banyak percobaan. Coba lagi beberapa menit lagi.")
    admin = db.query(AdminUser).filter_by(email=data.email, is_active=True).first()
    if admin is None or not verify_password(data.password, admin.password_hash):
        _fails[ip].append(now)
        raise HTTPException(401, "Email atau password salah")
    return TokenOut(access_token=create_token(admin.email))


@router.get("/frames", response_model=list[ProductOut])
def list_all(status: str | None = None, db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    q = db.query(Product)
    if status:
        q = q.filter(Product.status == status)
    return q.order_by(Product.id).all()


@router.post("/frames", response_model=ProductOut, status_code=201)
def create(data: ProductIn, db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    p = Product(**data.model_dump())
    db.add(p)
    _commit(db)
    db.refresh(p)
    return p


@router.put("/frames/{frame_id}", response_model=ProductOut)
def update(frame_id: int, data: ProductIn, db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    p = db.get(Product, frame_id)
    if p is None:
        raise HTTPException(404, "Produk tidak ditemukan")
    for k, v in data.model_dump().items():
        setattr(p, k, v)
    _commit(db)
    db.refresh(p)
    return p


@router.patch("/frames/{frame_id}/status", response_model=ProductOut)
def set_status(frame_id: int, data: StatusIn, db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    p = db.get(Product, frame_id)
    if p is None:
        raise HTTPException(404, "Produk tidak ditemukan")
    p.status = data.status
    if data.revision_note is not None:
        p.revision_note = data.revision_note
    db.commit()
    db.refresh(p)
    return p


@router.delete("/frames/{frame_id}", status_code=204)
def delete(frame_id: int, db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    p = db.get(Product, frame_id)
    if p is None:
        raise HTTPException(404, "Produk tidak ditemukan")
    db.delete(p)
    db.commit()