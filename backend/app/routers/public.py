import time
import uuid
from collections import defaultdict
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import AdvisorSession, FreeUsage, Product
from ..schemas import ColorKey, FaceShapeKey, FreeUsageIn, FreeUsageOut, PreferencesIn, ProductOut, SessionOut, StyleKey

router = APIRouter(prefix="/api")
FREE_MONTHLY_LIMIT = 2
FREE_RATE_LIMIT = 30
FREE_RATE_WINDOW = 60
_free_requests: dict[str, list[float]] = defaultdict(list)


def _current_month() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m")


def _check_free_rate_limit(request: Request) -> None:
    ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    recent = [timestamp for timestamp in _free_requests[ip] if now - timestamp < FREE_RATE_WINDOW]
    if len(recent) >= FREE_RATE_LIMIT:
        _free_requests[ip] = recent
        raise HTTPException(429, "Terlalu banyak permintaan konsultasi. Coba lagi sebentar.")
    recent.append(now)
    _free_requests[ip] = recent


def _get_or_create_free_usage(visitor_id: str, month: str, db: Session) -> FreeUsage:
    usage = db.get(FreeUsage, visitor_id)
    if usage is None:
        usage = FreeUsage(visitor_id=visitor_id, month=month, used=0)
        db.add(usage)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            usage = db.get(FreeUsage, visitor_id)
            if usage is None:
                raise
            return usage
        db.refresh(usage)
        return usage

    if usage.month != month:
        db.query(FreeUsage).filter(FreeUsage.visitor_id == visitor_id, FreeUsage.month != month).update(
            {FreeUsage.month: month, FreeUsage.used: 0},
            synchronize_session=False,
        )
        db.commit()
        db.refresh(usage)
    return usage


def _free_usage_out(usage: FreeUsage) -> FreeUsageOut:
    return FreeUsageOut(
        month=usage.month,
        limit=FREE_MONTHLY_LIMIT,
        used=usage.used,
        remaining=max(0, FREE_MONTHLY_LIMIT - usage.used),
    )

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


@router.get("/free-usage", response_model=FreeUsageOut)
def get_free_usage(
    request: Request,
    visitor_id: uuid.UUID = Query(),
    db: Session = Depends(get_db),
):
    _check_free_rate_limit(request)
    usage = _get_or_create_free_usage(str(visitor_id), _current_month(), db)
    return _free_usage_out(usage)


@router.post("/free-usage/consume", response_model=FreeUsageOut)
def consume_free_usage(
    data: FreeUsageIn,
    request: Request,
    db: Session = Depends(get_db),
):
    _check_free_rate_limit(request)
    month = _current_month()
    visitor_id = str(data.visitor_id)
    _get_or_create_free_usage(visitor_id, month, db)

    updated = (
        db.query(FreeUsage)
        .filter(
            FreeUsage.visitor_id == visitor_id,
            FreeUsage.month == month,
            FreeUsage.used < FREE_MONTHLY_LIMIT,
        )
        .update({FreeUsage.used: FreeUsage.used + 1}, synchronize_session=False)
    )
    if not updated:
        db.rollback()
        raise HTTPException(429, "Kuota 2 konsultasi gratis bulan ini sudah habis.")
    db.commit()
    usage = db.get(FreeUsage, visitor_id)
    return _free_usage_out(usage)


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
