from datetime import datetime, timezone
from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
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
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    revision_note: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Foto produk (maks 4, satu per slot). Ikut terhapus saat produk dihapus.
    images: Mapped[list["ProductImage"]] = relationship(
        back_populates="product", cascade="all, delete-orphan", order_by="ProductImage.position", lazy="selectin"
    )


class ProductImage(Base):
    """Metadata foto produk. File aslinya ada di disk (lihat app/images.py), di sini hanya path-nya."""
    __tablename__ = "product_images"
    __table_args__ = (UniqueConstraint("product_id", "slot", name="uq_product_slot"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    product_id: Mapped[int] = mapped_column(ForeignKey("products.id", ondelete="CASCADE"), index=True)
    slot: Mapped[str] = mapped_column(String(10))  # front | side | worn | detail
    position: Mapped[int] = mapped_column(Integer, default=0)  # urutan tampil
    path: Mapped[str] = mapped_column(String(200))
    thumb_path: Mapped[str] = mapped_column(String(200))
    width: Mapped[int] = mapped_column(Integer, default=0)
    height: Mapped[int] = mapped_column(Integer, default=0)
    product: Mapped["Product"] = relationship(back_populates="images")

    @property
    def url(self) -> str:
        return f"/media/{self.path}"

    @property
    def thumb_url(self) -> str:
        return f"/media/{self.thumb_path}"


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


class FreeUsage(Base):
    __tablename__ = "free_usage"
    visitor_id: Mapped[str] = mapped_column(String(36), primary_key=True)
    month: Mapped[str] = mapped_column(String(7), index=True)
    used: Mapped[int] = mapped_column(Integer, default=0)


class UserAccount(Base):
    __tablename__ = "user_accounts"
    id: Mapped[int] = mapped_column(primary_key=True)
    google_sub: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(320), index=True)
    name: Mapped[str] = mapped_column(String(200))
    picture: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    premium_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class PaymentOrder(Base):
    __tablename__ = "payment_orders"
    id: Mapped[int] = mapped_column(primary_key=True)
    order_id: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("user_accounts.id"), index=True)
    amount: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(30), default="pending", index=True)
    midtrans_transaction_id: Mapped[str | None] = mapped_column(String(100), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=_now)
    paid_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
