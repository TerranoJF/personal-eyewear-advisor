from datetime import datetime, timezone
from sqlalchemy import JSON, Boolean, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from .db import Base


def _now():
    return datetime.now(timezone.utc)


class Product(Base):
    __tablename__ = "products"
    id: Mapped[int] = mapped_column(primary_key=True)
    sku: Mapped[str] = mapped_column(String(40), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    brand: Mapped[str] = mapped_column(String(80), index=True)
    origin: Mapped[str] = mapped_column(String(80), default="")
    material: Mapped[str] = mapped_column(String(80), default="")
    subtitle: Mapped[str] = mapped_column(String(160), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    price: Mapped[int] = mapped_column(Integer)
    old_price: Mapped[int | None] = mapped_column(Integer, nullable=True)
    shape: Mapped[str] = mapped_column(String(30))
    shape_label: Mapped[str] = mapped_column(String(40), default="")
    style: Mapped[str] = mapped_column(String(30), index=True)
    usage: Mapped[list] = mapped_column(JSON, default=list)
    color: Mapped[str] = mapped_column(String(30))
    color_name: Mapped[str] = mapped_column(String(60), default="")
    face_shapes: Mapped[list] = mapped_column(JSON, default=list)
    lens_mm: Mapped[int] = mapped_column(Integer, default=0)
    bridge_mm: Mapped[int] = mapped_column(Integer, default=0)
    temple_mm: Mapped[int] = mapped_column(Integer, default=0)
    weight_g: Mapped[float] = mapped_column(Float, default=0)
    stock: Mapped[int] = mapped_column(Integer, default=0)
    bridge_type: Mapped[str] = mapped_column(String(80), default="")
    lens_type: Mapped[str] = mapped_column(String(80), default="")
    # active | inactive | pending | revision  (publik hanya melihat 'active')
    status: Mapped[str] = mapped_column(String(12), default="active", index=True)
    badge: Mapped[str | None] = mapped_column(String(80), nullable=True)
    featured: Mapped[bool] = mapped_column(Boolean, default=False)
    popularity: Mapped[int] = mapped_column(Integer, default=0)
    purchase_url: Mapped[str | None] = mapped_column(String(500), nullable=True)
    variants: Mapped[list | None] = mapped_column(JSON, nullable=True)
    # data kiriman optik/brand (UC-10)
    code: Mapped[str | None] = mapped_column(String(30), nullable=True)
    kind: Mapped[str | None] = mapped_column(String(10), nullable=True)
    submitted_by: Mapped[str | None] = mapped_column(String(120), nullable=True)
    submitted_ago: Mapped[str | None] = mapped_column(String(40), nullable=True)
    revision_note: Mapped[str | None] = mapped_column(Text, nullable=True)


class AdminUser(Base):
    __tablename__ = "admin_users"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(160), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)


class AdvisorSession(Base):
    __tablename__ = "advisor_session"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    preferences: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    face_attrs: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class AnalyticsEvent(Base):
    """Opsional (UC-11). Tidak menyimpan foto/identitas."""
    __tablename__ = "analytics_events"
    id: Mapped[int] = mapped_column(primary_key=True)
    session_id: Mapped[str] = mapped_column(String(36), index=True)
    event_type: Mapped[str] = mapped_column(String(40))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
