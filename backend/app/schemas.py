from datetime import datetime, timedelta, timezone
from typing import Literal
from urllib.parse import urlsplit
from uuid import UUID

from pydantic import BaseModel, ConfigDict, EmailStr, Field, ValidationError, computed_field, field_validator

FaceShapeKey = Literal["oval", "lonjong", "kotak", "bulat", "hati"]
FrameShapeKey = Literal["round", "square", "rectangle", "cat-eye", "aviator", "geometric"]
StyleKey = Literal["minimalis", "klasik", "modern", "vintage", "bold", "elegan"]
UsageKey = Literal["harian", "kantor", "olahraga", "mengemudi", "layar"]
ColorKey = Literal["hitam", "tortoise", "emas", "perak", "cokelat", "transparan"]
ProductStatus = Literal["active", "inactive", "pending", "revision"]


def format_submitted_ago(value: datetime | None, now: datetime | None = None) -> str | None:
    if value is None:
        return None
    current = now or datetime.now(timezone.utc)
    if value.tzinfo is None:
        value = value.replace(tzinfo=timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)

    elapsed = max(0, int((current - value).total_seconds()))
    if elapsed < 60:
        return "Baru saja"
    if elapsed < 3600:
        return f"{elapsed // 60} Menit lalu"
    if elapsed < 86400:
        return f"{elapsed // 3600} Jam lalu"
    if elapsed < 30 * 86400:
        return f"{elapsed // 86400} Hari lalu"
    if elapsed < 365 * 86400:
        return f"{elapsed // (30 * 86400)} Bulan lalu"
    return f"{elapsed // (365 * 86400)} Tahun lalu"


def _is_http_url(value: str) -> bool:
    try:
        parsed = urlsplit(value)
        valid = (
            parsed.scheme in {"http", "https"}
            and parsed.hostname is not None
            and not any(character.isspace() for character in value)
        )
        parsed.port
        return valid
    except ValueError:
        return False


class VariantIn(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, populate_by_name=True)

    name: str = Field(min_length=1, max_length=80)
    hex: str = Field(pattern=r"^#[0-9A-Fa-f]{6}$")
    color: ColorKey | None = None
    image_url: str | None = Field(default=None, alias="imageUrl", max_length=500)

    @field_validator("image_url")
    @classmethod
    def validate_image_url(cls, value: str | None) -> str | None:
        if value is None or value == "":
            return None
        if value.startswith("/") and not value.startswith("//"):
            return value
        if _is_http_url(value):
            return value
        raise ValueError("URL foto varian harus berupa URL http(s) atau path lokal.")


class ProductBase(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    sku: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=120)
    brand: str = Field(min_length=1, max_length=80)
    origin: str = Field(default="", max_length=80)
    material: str = Field(default="", max_length=80)
    subtitle: str = Field(default="", max_length=160)
    description: str = ""
    price: int = Field(gt=0)
    old_price: int | None = Field(default=None, ge=0)
    shape: FrameShapeKey
    shape_label: str = Field(default="", max_length=40)
    style: StyleKey
    usage: list[UsageKey] = Field(min_length=1)
    color: ColorKey
    color_name: str = Field(default="", max_length=60)
    face_shapes: list[FaceShapeKey] = Field(min_length=1)
    lens_mm: int = Field(default=0, ge=0)
    bridge_mm: int = Field(default=0, ge=0)
    temple_mm: int = Field(default=0, ge=0)
    weight_g: float = Field(default=0, ge=0)
    stock: int = Field(default=0, ge=0)
    bridge_type: str = Field(default="", max_length=80)
    lens_type: str = Field(default="", max_length=80)
    status: ProductStatus = "active"
    badge: str | None = Field(default=None, max_length=80)
    featured: bool = False
    popularity: int = Field(default=0, ge=0)
    purchase_url: str | None = Field(default=None, max_length=500)
    variants: list[dict] | None = None
    code: str | None = Field(default=None, max_length=30)
    kind: str | None = Field(default=None, max_length=10)
    submitted_by: str | None = Field(default=None, max_length=120)
    revision_note: str | None = None

    @field_validator("sku")
    @classmethod
    def normalize_sku(cls, value: str) -> str:
        return value.upper()

    @field_validator("purchase_url")
    @classmethod
    def validate_purchase_url(cls, value: str | None) -> str | None:
        if value is None or value == "":
            return None
        if not _is_http_url(value):
            raise ValueError("Tautan pembelian harus menggunakan URL http atau https yang valid.")
        return value

    @field_validator("variants", mode="before")
    @classmethod
    def validate_variants(cls, value: object) -> object:
        if value is None or not isinstance(value, list):
            return value
        variants = []
        for item in value:
            try:
                variant = VariantIn.model_validate(item)
            except ValidationError as exc:
                raise ValueError("Data varian produk tidak valid.") from exc
            variants.append(variant.model_dump(by_alias=True, exclude_none=True))
        return variants

class ProductIn(ProductBase):
    pass


class ImageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    slot: Literal["front", "side", "worn", "detail"]
    url: str
    thumb_url: str
    width: int = 0
    height: int = 0


class ProductOut(ProductBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    images: list[ImageOut] = []  # sudah terurut: front, side, worn, detail
    submitted_at: datetime | None = None

    @computed_field
    @property
    def submitted_ago(self) -> str | None:
        return format_submitted_ago(self.submitted_at)


class StatusIn(BaseModel):
    status: ProductStatus
    revision_note: str | None = None


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class SessionOut(BaseModel):
    session_id: str


class FreeUsageIn(BaseModel):
    visitor_id: UUID


class FreeUsageOut(BaseModel):
    month: str
    limit: int
    used: int
    remaining: int


class GoogleLoginIn(BaseModel):
    credential: str = Field(min_length=1, max_length=8192)


class UserAccountOut(BaseModel):
    id: int
    name: str
    email: EmailStr
    picture: str | None = None
    plan: Literal["free", "pro"]
    premium_until: datetime | None = None


class GoogleLoginOut(BaseModel):
    access_token: str
    user: UserAccountOut


class PaymentCheckoutOut(BaseModel):
    order_id: str
    snap_token: str
    amount: int
    duration_days: int


class PreferencesIn(BaseModel):
    """Preferensi advisor yang disimpan pada advisor_session (UC-02)."""
    face_shape: FaceShapeKey
    usages: list[UsageKey] = Field(min_length=1)
    style: StyleKey
    color: ColorKey
    budget: int = Field(ge=0, le=4)

    @field_validator("usages")
    @classmethod
    def usages_must_be_unique(cls, value: list[UsageKey]) -> list[UsageKey]:
        if len(value) != len(set(value)):
            raise ValueError("Pilihan penggunaan tidak boleh duplikat.")
        return value


class FaceResultOut(BaseModel):
    """Hasil analisis bentuk wajah. face_shape: oval | lonjong | kotak | bulat | hati."""
    face_shape: FaceShapeKey
    confidence: float
    probabilities: dict[str, float]
    low_confidence: bool          # keyakinan < FACE_MIN_CONFIDENCE
    ambiguous: bool               # dua kelas teratas hampir seimbang
    runner_up: FaceShapeKey | None = None  # kelas terdekat kedua
    warnings: list[str] = []      # saran kualitas foto (menoleh, mulut terbuka, dst.)
