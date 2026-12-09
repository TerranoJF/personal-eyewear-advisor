from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class ProductBase(BaseModel):
    sku: str = Field(min_length=1, max_length=40)
    name: str = Field(min_length=1, max_length=120)
    brand: str = Field(min_length=1, max_length=80)
    origin: str = ""
    material: str = ""
    subtitle: str = ""
    description: str = ""
    price: int = Field(ge=0)
    old_price: int | None = None
    shape: str
    shape_label: str = ""
    style: str
    usage: list[str]
    color: str
    color_name: str = ""
    face_shapes: list[str]
    lens_mm: int = 0
    bridge_mm: int = 0
    temple_mm: int = 0
    weight_g: float = 0
    stock: int = Field(default=0, ge=0)
    bridge_type: str = ""
    lens_type: str = ""
    status: Literal["active", "inactive", "pending", "revision"] = "active"
    badge: str | None = None
    featured: bool = False
    popularity: int = 0
    purchase_url: str | None = None
    variants: list[dict] | None = None
    code: str | None = None
    kind: str | None = None
    submitted_by: str | None = None
    submitted_ago: str | None = None
    revision_note: str | None = None


class ProductIn(ProductBase):
    pass


class ImageOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    slot: str
    url: str
    thumb_url: str
    width: int = 0
    height: int = 0


class ProductOut(ProductBase):
    model_config = ConfigDict(from_attributes=True)
    id: int
    images: list[ImageOut] = []  # sudah terurut: front, side, worn, detail


class StatusIn(BaseModel):
    status: Literal["active", "inactive", "pending", "revision"]
    revision_note: str | None = None


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class SessionOut(BaseModel):
    session_id: str


class PreferencesIn(BaseModel):
    """Preferensi advisor yang disimpan pada advisor_session (UC-02)."""
    face_shape: str
    usages: list[str] = Field(min_length=1)
    style: str
    color: str
    budget: int = Field(ge=0, le=4)


class FaceResultOut(BaseModel):
    """Hasil analisis bentuk wajah. face_shape: oval | lonjong | kotak | bulat | hati."""
    face_shape: str
    confidence: float
    probabilities: dict[str, float]
    low_confidence: bool          # keyakinan < FACE_MIN_CONFIDENCE
    ambiguous: bool               # dua kelas teratas hampir seimbang
    runner_up: str | None = None  # kelas terdekat kedua
    warnings: list[str] = []      # saran kualitas foto (menoleh, mulut terbuka, dst.)
