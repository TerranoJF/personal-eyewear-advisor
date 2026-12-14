import time
from collections import defaultdict
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, HTTPException, Request, UploadFile
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..db import get_db
from .. import images as imgs
from ..models import AdminUser, Product, ProductImage
from ..schemas import LoginIn, ProductIn, ProductOut, ProductStatus, StatusIn, TokenOut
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


def _require_front(p: Product | None, status: str):
    """Produk hanya boleh aktif (tampil di toko) bila foto tampak depan sudah ada."""
    has_front = p is not None and any(i.slot == "front" for i in p.images)
    if status == "active" and not has_front:
        raise HTTPException(422, "Unggah foto tampak depan sebelum mengaktifkan produk")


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
def list_all(status: ProductStatus | None = None, db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    q = db.query(Product)
    if status:
        q = q.filter(Product.status == status)
    return q.order_by(Product.id).all()


@router.post("/frames", response_model=ProductOut, status_code=201)
def create(data: ProductIn, db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    _require_front(None, data.status)  # produk baru belum punya foto -> simpan sebagai draft dulu
    p = Product(**data.model_dump())
    if data.status == "pending":
        p.submitted_at = datetime.now(timezone.utc)
    db.add(p)
    _commit(db)
    db.refresh(p)
    return p


@router.put("/frames/{frame_id}", response_model=ProductOut)
def update(frame_id: int, data: ProductIn, db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    p = db.get(Product, frame_id)
    if p is None:
        raise HTTPException(404, "Produk tidak ditemukan")
    _require_front(p, data.status)
    if data.status == "pending" and p.submitted_at is None:
        p.submitted_at = datetime.now(timezone.utc)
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
    _require_front(p, data.status)
    if data.status == "pending" and p.submitted_at is None:
        p.submitted_at = datetime.now(timezone.utc)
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
    imgs.delete_product_dir(frame_id)


@router.post("/frames/{frame_id}/images/{slot}", response_model=ProductOut)
def upload_image(frame_id: int, slot: str, file: UploadFile = File(...), db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    """Unggah / ganti foto pada satu slot. Satu produk maksimal 4 foto (satu per slot)."""
    if slot not in imgs.SLOTS:
        raise HTTPException(404, f"Slot tidak dikenal. Pilihan: {', '.join(imgs.SLOTS)}")
    p = db.get(Product, frame_id)
    if p is None:
        raise HTTPException(404, "Produk tidak ditemukan")
    raw = file.file.read(imgs.MAX_BYTES + 1)
    try:
        img = imgs.process_upload(raw)
    except imgs.ImageError as e:
        raise HTTPException(e.status, str(e))
    path, thumb, w, h = imgs.store_image(p.id, slot, img)

    old = next((i for i in p.images if i.slot == slot), None)
    old_paths = (old.path, old.thumb_path) if old else ()
    if old:
        old.path, old.thumb_path, old.width, old.height = path, thumb, w, h
    else:
        p.images.append(ProductImage(slot=slot, position=imgs.SLOTS.index(slot), path=path, thumb_path=thumb, width=w, height=h))
    db.commit()
    imgs.delete_files(*old_paths)  # hapus file lama setelah database berhasil
    db.refresh(p)
    return p


@router.delete("/frames/{frame_id}/images/{slot}", response_model=ProductOut)
def delete_image(frame_id: int, slot: str, db: Session = Depends(get_db), _: AdminUser = Depends(current_admin)):
    p = db.get(Product, frame_id)
    if p is None:
        raise HTTPException(404, "Produk tidak ditemukan")
    img = next((i for i in p.images if i.slot == slot), None)
    if img is None:
        raise HTTPException(404, "Foto pada slot ini tidak ada")
    if slot == "front" and p.status == "active":
        raise HTTPException(422, "Foto tampak depan wajib untuk produk aktif. Nonaktifkan produk terlebih dahulu.")
    paths = (img.path, img.thumb_path)
    p.images.remove(img)
    db.commit()
    imgs.delete_files(*paths)
    db.refresh(p)
    return p
