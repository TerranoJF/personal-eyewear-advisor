import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import AdvisorSession, Product
from ..schemas import ColorKey, FaceShapeKey, PreferencesIn, ProductOut, SessionOut, StyleKey

router = APIRouter(prefix="/api")

CATEGORIES = {
    "usage": ["harian", "kantor", "olahraga", "mengemudi", "layar"],
    "style": ["minimalis", "klasik", "modern", "vintage", "bold", "elegan"],
    "color": ["hitam", "tortoise", "emas", "perak", "cokelat", "transparan"],
    "face_shape": ["oval", "lonjong", "kotak", "bulat", "hati"],
    "budget": [
        {"name": "Standar", "min": 0, "max": 300000},
        {"name": "Menengah", "min": 300000, "max": 600000},
        {"name": "Premium", "min": 600000, "max": 1000000},
        {"name": "Eksklusif", "min": 1000000, "max": 2000000},
        {"name": "Bespoke", "min": 2000000, "max": None},
    ],
}


@router.get("/health")
def health():
    return {"status": "ok"}


@router.get("/categories")
def categories():
    return CATEGORIES


@router.get("/frames", response_model=list[ProductOut])
def list_frames(
    brand: str | None = None,
    style: StyleKey | None = None,
    face_shape: FaceShapeKey | None = None,
    color: ColorKey | None = None,
    min_price: int | None = Query(default=None, ge=0),
    max_price: int | None = Query(default=None, ge=0),
    db: Session = Depends(get_db),
):
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(422, "Harga minimum tidak boleh melebihi harga maksimum.")
    q = db.query(Product).filter(Product.status == "active")
    if brand:
        q = q.filter(Product.brand == brand)
    if style:
        q = q.filter(Product.style == style)
    if min_price is not None:
        q = q.filter(Product.price >= min_price)
    if max_price is not None:
        q = q.filter(Product.price <= max_price)
    if color:
        q = q.filter(Product.color == color)
    items = q.order_by(Product.popularity.desc(), Product.id).all()
    if face_shape:
        items = [p for p in items if face_shape in (p.face_shapes or [])]
    return items


@router.get("/frames/{frame_id}", response_model=ProductOut)
def get_frame(frame_id: int, db: Session = Depends(get_db)):
    p = db.get(Product, frame_id)
    if p is None or p.status != "active":
        raise HTTPException(404, "Produk tidak tersedia")
    return p


@router.post("/sessions", response_model=SessionOut)
def create_session(db: Session = Depends(get_db)):
    s = AdvisorSession(id=str(uuid.uuid4()))
    db.add(s)
    db.commit()
    return SessionOut(session_id=s.id)


@router.put("/sessions/{session_id}/preferences", status_code=204)
def save_preferences(session_id: str, data: PreferencesIn, db: Session = Depends(get_db)):
    s = db.get(AdvisorSession, session_id)
    if s is None:
        raise HTTPException(404, "Sesi tidak ditemukan")
    s.preferences = data.model_dump()
    db.commit()


@router.post("/recommendations")
def recommendations():
    # Face Analysis + Recommendation Engine belum diimplementasikan (tahap berikutnya).
    raise HTTPException(501, "Recommendation engine belum diimplementasikan")
